#!/usr/bin/env python3
"""
XML Format Handler - Generates XML structure optimized for Claude/Anthropic and NotebookLM

This handler creates a hierarchical XML structure that preserves website organization
while providing clear inline commands for AI processing. Best suited for:
- Claude (Anthropic) 
- NotebookLM (Google)
- Complex analysis tasks requiring structured data

Author: Jaroslaw Tabor with AI Assistant
License: MIT
"""

import xml.etree.ElementTree as ET
from xml.dom import minidom
from typing import Dict, Any
from .base_handler import BaseFormatHandler


class XMLHandler(BaseFormatHandler):
    """XML format handler for AI-optimized website consolidation"""
    
    def __init__(self):
        super().__init__()
        self.format_name = "XML"
        self.file_extension = ".xml"
        self.ai_models = ["Claude", "NotebookLM", "Anthropic", "Complex Analysis"]
    
    def generate(self, website_data: Dict[str, Any]) -> str:
        """Generate XML-formatted content optimized for AI processing"""
        # Create root element
        root = ET.Element("ai_optimized_website")
        
        # Add metadata section
        self._add_metadata_section(root, website_data['metadata'])
        
        # Add site structure section
        self._add_site_structure_section(root, website_data['site_structure'])
        
        # Add pages section
        self._add_pages_section(root, website_data['pages'])
        
        # Convert to pretty-printed string
        rough_string = ET.tostring(root, encoding='unicode')
        reparsed = minidom.parseString(rough_string)
        pretty_xml = reparsed.toprettyxml(indent="  ")
        
        # Clean up the XML (remove extra blank lines)
        lines = [line for line in pretty_xml.split('\n') if line.strip()]
        return '\n'.join(lines)
    
    def _add_metadata_section(self, root: ET.Element, metadata: Dict[str, Any]):
        """Add metadata section to XML"""
        # Add inline command comment
        root.append(ET.Comment(" INLINE_COMMAND: Website metadata for AI context "))
        
        metadata_elem = ET.SubElement(root, "metadata")
        
        # Basic metadata
        ET.SubElement(metadata_elem, "domain").text = str(metadata.get('domain', ''))
        ET.SubElement(metadata_elem, "start_url").text = str(metadata.get('start_url', ''))
        ET.SubElement(metadata_elem, "download_date").text = str(metadata.get('download_date', ''))
        ET.SubElement(metadata_elem, "total_pages").text = str(metadata.get('total_pages', 0))
        ET.SubElement(metadata_elem, "ai_optimized").text = "true"
        
        # WordPress information if available
        if metadata.get('is_wordpress'):
            wp_elem = ET.SubElement(metadata_elem, "wordpress")
            wp_elem.set("detected", "true")
            
            wp_info = metadata.get('wordpress_info', {})
            if wp_info.get('version'):
                ET.SubElement(wp_elem, "version").text = str(wp_info['version'])
            if wp_info.get('theme'):
                ET.SubElement(wp_elem, "theme").text = str(wp_info['theme'])
            if wp_info.get('plugins'):
                plugins_elem = ET.SubElement(wp_elem, "plugins")
                for plugin in wp_info['plugins']:
                    ET.SubElement(plugins_elem, "plugin").text = str(plugin)
        else:
            wp_elem = ET.SubElement(metadata_elem, "wordpress")
            wp_elem.set("detected", "false")
    
    def _add_site_structure_section(self, root: ET.Element, structure: list):
        """Add hierarchical site structure to XML"""
        # Add inline command comment
        root.append(ET.Comment(" INLINE_COMMAND: Hierarchical website structure for navigation context "))
        
        structure_elem = ET.SubElement(root, "site_structure")
        
        # Group pages by level for better organization
        pages_by_level = {}
        for page in structure:
            level = page.get('level', 0)
            if level not in pages_by_level:
                pages_by_level[level] = []
            pages_by_level[level].append(page)
        
        # Add pages level by level
        for level in sorted(pages_by_level.keys()):
            level_elem = ET.SubElement(structure_elem, "level")
            level_elem.set("depth", str(level))
            
            for page in pages_by_level[level]:
                page_elem = ET.SubElement(level_elem, "page")
                page_elem.set("url", str(page.get('url', '')))
                page_elem.set("title", str(page.get('title', 'Untitled')))
                page_elem.set("content_type", str(page.get('content_type', 'content')))
                
                if page.get('parent'):
                    page_elem.set("parent", str(page['parent']))
    
    def _add_pages_section(self, root: ET.Element, pages: list):
        """Add individual page content to XML"""
        # Add inline command comment
        root.append(ET.Comment(" INLINE_COMMAND: Individual page content optimized for AI analysis "))
        
        pages_elem = ET.SubElement(root, "pages")
        pages_elem.set("total_count", str(len(pages)))
        
        for page in pages:
            page_elem = ET.SubElement(pages_elem, "page")
            
            # Add page attributes
            page_elem.set("level", str(page.get('level', 0)))
            page_elem.set("content_type", str(page.get('content_type', 'content')))
            
            # Basic page information
            ET.SubElement(page_elem, "url").text = str(page.get('url', ''))
            ET.SubElement(page_elem, "title").text = self._sanitize_xml_text(page.get('title', 'Untitled'))
            ET.SubElement(page_elem, "domain").text = str(page.get('domain', ''))
            ET.SubElement(page_elem, "downloaded").text = str(page.get('downloaded', ''))
            
            # Content statistics
            stats_elem = ET.SubElement(page_elem, "content_stats")
            ET.SubElement(stats_elem, "word_count").text = str(page.get('word_count', 0))
            ET.SubElement(stats_elem, "file_size_bytes").text = str(page.get('file_size', 0))
            
            # Add inline command for content start
            page_elem.append(ET.Comment(" INLINE_COMMAND: Main page content begins "))
            
            # Main content
            content_elem = ET.SubElement(page_elem, "content")
            content_elem.text = self._sanitize_xml_text(page.get('content', ''))
            
            # Add inline command for content end
            page_elem.append(ET.Comment(" INLINE_COMMAND: Main page content ends "))
    
    def _sanitize_xml_text(self, text: str) -> str:
        """Sanitize text content for XML compatibility"""
        if not text:
            return ""
        
        # Replace problematic characters
        text = str(text)
        text = text.replace('&', '&amp;')
        text = text.replace('<', '&lt;')
        text = text.replace('>', '&gt;')
        text = text.replace('"', '&quot;')
        text = text.replace("'", '&apos;')
        
        # Remove control characters but keep newlines and tabs
        cleaned = ""
        for char in text:
            if ord(char) >= 32 or char in ['\n', '\t', '\r']:
                cleaned += char
            else:
                cleaned += ' '  # Replace control chars with space
        
        return cleaned.strip()
    
    def validate_output(self, content: str) -> bool:
        """Validate XML content"""
        try:
            # Try to parse the XML to ensure it's valid
            ET.fromstring(content)
            return True
        except ET.ParseError:
            return False
        except Exception:
            return False
