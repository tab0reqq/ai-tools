#!/usr/bin/env python3
"""
JSON-LD Format Handler - Generates structured JSON optimized for Gemini Pro and GPT models

This handler creates a Schema.org compliant JSON-LD structure that provides
linked data annotations and structured content. Best suited for:
- Gemini Pro (Google)
- GPT models (OpenAI)
- Structured data analysis
- Machine learning applications

Author: Jaroslaw Tabor with AI Assistant
License: MIT
"""

import json
from typing import Dict, Any, List
from .base_handler import BaseFormatHandler


class JSONLDHandler(BaseFormatHandler):
    """JSON-LD format handler for AI-optimized website consolidation"""
    
    def __init__(self):
        super().__init__()
        self.format_name = "JSON-LD"
        self.file_extension = ".json"
        self.ai_models = ["Gemini Pro", "GPT-4", "GPT-3.5", "Structured Analysis"]
    
    def generate(self, website_data: Dict[str, Any]) -> str:
        """Generate JSON-LD formatted content optimized for AI processing"""
        # Create main JSON-LD structure
        jsonld_data = {
            "@context": {
                "@vocab": "https://schema.org/",
                "ai": "https://ai-tools.schemas.org/",
                "inline_command": "ai:inline_command",
                "content_type": "ai:content_type",
                "level": "ai:level",
                "word_count": "ai:word_count",
                "download_date": "ai:download_date"
            },
            "@type": "WebSiteSnapshot",
            "inline_command": "Website structure and content optimized for AI analysis",
            "metadata": self._format_metadata(website_data['metadata']),
            "siteMap": self._format_site_structure(website_data['site_structure']),
            "webPages": self._format_pages(website_data['pages'])
        }
        
        # Return pretty-printed JSON
        return json.dumps(jsonld_data, indent=2, ensure_ascii=False, sort_keys=False)
    
    def _format_metadata(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """Format metadata section for JSON-LD"""
        formatted_metadata = {
            "@type": "WebSite",
            "name": metadata.get('domain', ''),
            "url": metadata.get('start_url', ''),
            "download_date": metadata.get('download_date', ''),
            "totalPages": metadata.get('total_pages', 0),
            "aiOptimized": True,
            "inline_command": "Website metadata and technical information"
        }
        
        # Add WordPress information if available
        if metadata.get('is_wordpress'):
            wp_info = metadata.get('wordpress_info', {})
            formatted_metadata["contentManagementSystem"] = {
                "@type": "SoftwareApplication",
                "name": "WordPress",
                "version": wp_info.get('version', 'Unknown'),
                "theme": wp_info.get('theme', 'Unknown'),
                "plugins": wp_info.get('plugins', [])
            }
        
        return formatted_metadata
    
    def _format_site_structure(self, structure: List[Dict]) -> List[Dict]:
        """Format site structure as hierarchical JSON-LD"""
        formatted_structure = []
        
        # Group by level for hierarchical representation
        pages_by_level = {}
        for page in structure:
            level = page.get('level', 0)
            if level not in pages_by_level:
                pages_by_level[level] = []
            pages_by_level[level].append(page)
        
        # Build hierarchical structure
        for level in sorted(pages_by_level.keys()):
            level_data = {
                "@type": "SiteMapLevel",
                "level": level,
                "inline_command": f"Website structure at depth level {level}",
                "pages": []
            }
            
            for page in pages_by_level[level]:
                page_ref = {
                    "@type": "WebPageReference",
                    "url": page.get('url', ''),
                    "name": page.get('title', 'Untitled'),
                    "content_type": page.get('content_type', 'content')
                }
                
                if page.get('parent'):
                    page_ref["parentPage"] = page['parent']
                
                level_data["pages"].append(page_ref)
            
            formatted_structure.append(level_data)
        
        return formatted_structure
    
    def _format_pages(self, pages: List[Dict]) -> List[Dict]:
        """Format individual pages as JSON-LD WebPage objects"""
        formatted_pages = []
        
        for page in pages:
            page_data = {
                "@type": "WebPage",
                "url": page.get('url', ''),
                "name": page.get('title', 'Untitled'),
                "inLanguage": "pl",  # Set Polish as default language
                "dateCreated": page.get('downloaded', ''),
                "content_type": page.get('content_type', 'content'),
                "level": page.get('level', 0),
                "inline_command": f"Content analysis for {page.get('content_type', 'content')} page",
                
                # Content statistics
                "contentStats": {
                    "@type": "ContentStats",
                    "word_count": page.get('word_count', 0),
                    "fileSizeBytes": page.get('file_size', 0)
                },
                
                # Main content
                "mainContent": {
                    "@type": "Article",
                    "inline_command": "Primary content for AI processing",
                    "text": self._sanitize_json_text(page.get('content', ''))
                },
                
                # Additional semantic information
                "isPartOf": {
                    "@type": "WebSite",
                    "url": page.get('domain', '')
                }
            }
            
            # Add page-specific type information
            if page.get('content_type') == 'homepage':
                page_data["@type"] = ["WebPage", "HomePage"]
            elif page.get('content_type') == 'about':
                page_data["@type"] = ["WebPage", "AboutPage"] 
            elif page.get('content_type') == 'contact':
                page_data["@type"] = ["WebPage", "ContactPage"]
            elif page.get('content_type') == 'blog':
                page_data["@type"] = ["WebPage", "BlogPosting"]
            
            formatted_pages.append(page_data)
        
        return formatted_pages
    
    def _sanitize_json_text(self, text: str) -> str:
        """Sanitize text content for JSON compatibility"""
        if not text:
            return ""
        
        # Ensure it's a string
        text = str(text)
        
        # Remove or replace problematic characters for JSON
        # Most characters are fine in JSON strings, but let's clean up control chars
        cleaned = ""
        for char in text:
            if ord(char) >= 32 or char in ['\n', '\t', '\r']:
                cleaned += char
            else:
                cleaned += ' '  # Replace control chars with space
        
        return cleaned.strip()
    
    def validate_output(self, content: str) -> bool:
        """Validate JSON-LD content"""
        try:
            # Try to parse the JSON to ensure it's valid
            json.loads(content)
            return True
        except json.JSONDecodeError:
            return False
        except Exception:
            return False
