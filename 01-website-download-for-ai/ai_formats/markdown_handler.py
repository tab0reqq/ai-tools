#!/usr/bin/env python3
"""
Enhanced Markdown Format Handler - Generates structured markdown optimized for Grok and general AI models

This handler creates a clean, structured markdown format with AI command comments
and clear hierarchical sections. Best suited for:
- Grok (xAI)
- General AI models
- Human readability
- Documentation and analysis tasks

Author: Jaroslaw Tabor with AI Assistant
License: MIT
"""

from typing import Dict, Any, List
from .base_handler import BaseFormatHandler


class MarkdownHandler(BaseFormatHandler):
    """Enhanced Markdown format handler for AI-optimized website consolidation"""
    
    def __init__(self):
        super().__init__()
        self.format_name = "Enhanced Markdown"
        self.file_extension = ".md"
        self.ai_models = ["Grok", "General AI", "Human Readable", "Documentation"]
    
    def generate(self, website_data: Dict[str, Any]) -> str:
        """Generate Enhanced Markdown formatted content optimized for AI processing"""
        sections = []
        
        # Add AI command header
        sections.append("<!-- AI_COMMAND: Website structure and content optimized for AI analysis -->")
        sections.append(self._format_metadata_header(website_data['metadata']))
        sections.append("")
        
        # Main title
        domain = website_data['metadata'].get('domain', 'Unknown Website')
        sections.append(f"# Website: {domain}")
        sections.append("")
        
        # Metadata summary
        sections.append(self._format_metadata_summary(website_data['metadata']))
        sections.append("")
        
        # Site structure
        sections.append("## Site Structure")
        sections.append("<!-- AI_COMMAND: Hierarchical website organization for navigation context -->")
        sections.append("")
        sections.append(self._format_site_structure_markdown(website_data['site_structure']))
        sections.append("")
        
        # Separator
        sections.append("---")
        sections.append("")
        
        # Page content
        sections.append("## Page Content")
        sections.append("<!-- AI_COMMAND: Individual page content for detailed analysis -->")
        sections.append("")
        sections.append(self._format_pages_markdown(website_data['pages']))
        
        return '\n'.join(sections)
    
    def _format_metadata_header(self, metadata: Dict[str, Any]) -> str:
        """Format metadata as AI command comments"""
        parts = []
        parts.append(f"<!-- AI_METADATA: domain={metadata.get('domain', '')}")
        parts.append(f"pages={metadata.get('total_pages', 0)}")
        parts.append(f"wordpress={'true' if metadata.get('is_wordpress') else 'false'}")
        parts.append(f"download_date={metadata.get('download_date', '')} -->")
        
        return ', '.join(parts[:-1]) + ', ' + parts[-1]
    
    def _format_metadata_summary(self, metadata: Dict[str, Any]) -> str:
        """Format metadata as readable summary"""
        lines = []
        
        # Basic info
        download_date = metadata.get('download_date', '')[:10] if metadata.get('download_date') else 'Unknown'
        lines.append(f"**Downloaded:** {download_date} | **Pages:** {metadata.get('total_pages', 0)}")
        
        # WordPress info
        if metadata.get('is_wordpress'):
            wp_info = metadata.get('wordpress_info', {})
            wp_details = []
            if wp_info.get('version'):
                wp_details.append(f"v{wp_info['version']}")
            if wp_info.get('theme'):
                wp_details.append(f"Theme: {wp_info['theme']}")
            
            wp_text = "WordPress: Yes"
            if wp_details:
                wp_text += f" ({', '.join(wp_details)})"
            lines.append(f" | **{wp_text}**")
        else:
            lines.append(" | **WordPress:** No")
        
        return ''.join(lines)
    
    def _format_site_structure_markdown(self, structure: List[Dict]) -> str:
        """Format site structure as hierarchical markdown list"""
        if not structure:
            return "No site structure available."
        
        lines = []
        
        # Group by level
        pages_by_level = {}
        for page in structure:
            level = page.get('level', 0)
            if level not in pages_by_level:
                pages_by_level[level] = []
            pages_by_level[level].append(page)
        
        # Track parent-child relationships
        children_by_parent = {}
        all_pages = {page['url']: page for page in structure}
        
        for page in structure:
            parent = page.get('parent')
            if parent:
                if parent not in children_by_parent:
                    children_by_parent[parent] = []
                children_by_parent[parent].append(page)
        
        # Build hierarchical structure starting from root pages
        root_pages = [page for page in structure if page.get('level', 0) == 0]
        
        for root_page in root_pages:
            lines.extend(self._format_page_hierarchy(root_page, children_by_parent, 0))
        
        return '\n'.join(lines) if lines else "No structured hierarchy available."
    
    def _format_page_hierarchy(self, page: Dict, children_by_parent: Dict, indent_level: int) -> List[str]:
        """Recursively format page hierarchy"""
        lines = []
        indent = "  " * indent_level
        
        # Format page entry
        title = page.get('title', 'Untitled')
        url_path = page.get('url', '').split('/')[-1] or 'Home'
        content_type = page.get('content_type', 'content')
        
        if content_type == 'homepage':
            icon = "🏠"
        elif content_type == 'about':
            icon = "ℹ️"
        elif content_type == 'contact':
            icon = "📞"
        elif content_type == 'blog':
            icon = "📝"
        else:
            icon = "📄"
        
        lines.append(f"{indent}- {icon} {title} ({url_path})")
        
        # Add children recursively
        children = children_by_parent.get(page['url'], [])
        for child in sorted(children, key=lambda x: x.get('title', '')):
            lines.extend(self._format_page_hierarchy(child, children_by_parent, indent_level + 1))
        
        return lines
    
    def _format_pages_markdown(self, pages: List[Dict]) -> str:
        """Format individual pages as markdown sections"""
        if not pages:
            return "No pages available."
        
        sections = []
        
        # Sort pages by level and title for better organization
        sorted_pages = sorted(pages, key=lambda x: (x.get('level', 0), x.get('title', '')))
        
        for i, page in enumerate(sorted_pages):
            sections.append(self._format_single_page_markdown(page, i + 1))
            sections.append("")  # Add spacing between pages
        
        return '\n'.join(sections)
    
    def _format_single_page_markdown(self, page: Dict, page_number: int) -> str:
        """Format a single page as markdown"""
        lines = []
        
        # Page start marker
        url = page.get('url', '')
        title = page.get('title', 'Untitled')
        content_type = page.get('content_type', 'content')
        
        lines.append(f"<!-- AI_PAGE_START: url={url}, title={title}, type={content_type}, number={page_number} -->")
        
        # Page header with icon
        if content_type == 'homepage':
            icon = "🏠"
        elif content_type == 'about':
            icon = "ℹ️"
        elif content_type == 'contact':
            icon = "📞"
        elif content_type == 'blog':
            icon = "📝"
        else:
            icon = "📄"
        
        lines.append(f"### {icon} {title}")
        lines.append("")
        
        # Page metadata
        lines.append(f"**URL:** {url}")
        lines.append(f"**Type:** {content_type.title()}")
        lines.append(f"**Level:** {page.get('level', 0)}")
        lines.append(f"**Words:** {page.get('word_count', 0):,}")
        lines.append(f"**Size:** {self._format_file_size(page.get('file_size', 0))}")
        
        if page.get('downloaded'):
            lines.append(f"**Downloaded:** {page['downloaded']}")
        
        lines.append("")
        
        # Content separator
        lines.append("**Content:**")
        lines.append("")
        
        # Add content with AI command markers
        lines.append("<!-- AI_COMMAND: Main content begins - analyze for key information -->")
        
        content = page.get('content', '').strip()
        if content:
            # Clean up content for better markdown formatting
            cleaned_content = self._clean_content_for_markdown(content)
            lines.append(cleaned_content)
        else:
            lines.append("*No content available*")
        
        lines.append("")
        lines.append("<!-- AI_COMMAND: Main content ends -->")
        
        # Page end marker
        lines.append(f"<!-- AI_PAGE_END: {url} -->")
        
        return '\n'.join(lines)
    
    def _clean_content_for_markdown(self, content: str) -> str:
        """Clean and format content for better markdown presentation"""
        if not content:
            return ""
        
        lines = content.split('\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line:
                # Ensure proper markdown formatting
                if line.startswith('#'):
                    # Increase heading level to avoid conflicts with main structure
                    line = '#' + line
                cleaned_lines.append(line)
            else:
                # Preserve paragraph breaks
                cleaned_lines.append("")
        
        # Remove excessive blank lines
        result = '\n'.join(cleaned_lines)
        while '\n\n\n' in result:
            result = result.replace('\n\n\n', '\n\n')
        
        return result.strip()
    
    def _format_file_size(self, bytes_size: int) -> str:
        """Format file size in human-readable format"""
        if bytes_size < 1024:
            return f"{bytes_size} B"
        elif bytes_size < 1024 * 1024:
            return f"{bytes_size / 1024:.1f} KB"
        else:
            return f"{bytes_size / (1024 * 1024):.1f} MB"
    
    def _sanitize_content(self, content: str) -> str:
        """Sanitize content for markdown compatibility"""
        if not content:
            return ""
        
        # Basic cleanup for markdown
        content = str(content)
        
        # Remove or replace problematic characters
        cleaned = ""
        for char in content:
            if ord(char) >= 32 or char in ['\n', '\t', '\r']:
                cleaned += char
            else:
                cleaned += ' '  # Replace control chars with space
        
        return cleaned.strip()
    
    def validate_output(self, content: str) -> bool:
        """Validate markdown content"""
        # Basic validation - check for required structure
        if not content or len(content.strip()) < 10:
            return False
        
        # Check for key markdown elements
        required_elements = [
            "# Website:",
            "## Site Structure",
            "## Page Content",
            "<!-- AI_COMMAND:"
        ]
        
        return all(element in content for element in required_elements)
