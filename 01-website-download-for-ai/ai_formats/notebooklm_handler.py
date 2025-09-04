#!/usr/bin/env python3
"""
NotebookLM Format Handler - Generates markdown files split for NotebookLM compatibility

This handler takes markdown content and splits it into multiple files with a hard limit
of 450k words per file. The split logic is designed to be simple and maintainable.

Features:
- Word counting with 450k word limit per file
- Sequential file splitting
- Preserves content integrity
- Maintainable split logic

Author: Jaroslaw Tabor with AI Assistant
License: MIT
"""

import os
import re
from pathlib import Path
from typing import Dict, Any, List, Tuple
from .base_handler import BaseFormatHandler


class NotebookLMHandler(BaseFormatHandler):
    """NotebookLM format handler for word-limited file splitting"""
    
    def __init__(self):
        super().__init__()
        self.format_name = "NotebookLM Split"
        self.file_extension = ".md"
        self.ai_models = ["NotebookLM", "Google AI"]
        
        # NotebookLM specific settings
        self.max_words_per_file = 450000  # 450k words hard limit
    
    def generate(self, website_data: Dict[str, Any]) -> str:
        """
        Generate NotebookLM compatible files by splitting markdown content
        
        Returns the path to the first generated file (for compatibility)
        """
        # First generate the full markdown content using MarkdownHandler logic
        full_content = self._generate_full_markdown(website_data)
        
        # Split the content into chunks based on word count
        content_chunks = self._split_content_by_words(full_content)
        
        # This method is expected to return a single string, but we're generating multiple files
        # We'll return the content of the first file and handle file generation in the parent class
        return content_chunks[0] if content_chunks else ""
    
    def generate_multiple_files(self, website_data: Dict[str, Any], base_output_path: str) -> List[str]:
        """
        Generate multiple NotebookLM files with word limit splitting
        
        Args:
            website_data: Website data structure
            base_output_path: Base path for output files (without extension)
            
        Returns:
            List of generated file paths
        """
        # Generate full markdown content
        full_content = self._generate_full_markdown(website_data)
        
        # Split content into chunks
        content_chunks = self._split_content_by_words(full_content)
        
        # Generate file paths and save chunks
        generated_files = []
        base_path = Path(base_output_path)
        
        for i, chunk in enumerate(content_chunks, 1):
            if len(content_chunks) == 1:
                # Single file, use original name
                file_path = f"{base_path}.md"
            else:
                # Multiple files, add part number
                file_path = f"{base_path}_part{i:02d}.md"
            
            # Save chunk to file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(chunk)
            
            generated_files.append(file_path)
        
        return generated_files
    
    def _generate_full_markdown(self, website_data: Dict[str, Any]) -> str:
        """Generate full markdown content similar to MarkdownHandler"""
        sections = []
        
        # Header
        domain = website_data['metadata'].get('domain', 'Unknown Website')
        sections.append(f"# Website: {domain}")
        sections.append("")
        
        # Metadata summary
        sections.append(self._format_metadata_summary(website_data['metadata']))
        sections.append("")
        
        # Site structure
        sections.append("## Site Structure")
        sections.append("")
        sections.append(self._format_site_structure_simple(website_data['site_structure']))
        sections.append("")
        
        # Separator
        sections.append("---")
        sections.append("")
        
        # Page content
        sections.append("## Page Content")
        sections.append("")
        sections.append(self._format_pages_simple(website_data['pages']))
        
        return '\n'.join(sections)
    
    def _format_metadata_summary(self, metadata: Dict[str, Any]) -> str:
        """Format metadata as simple summary"""
        lines = []
        
        download_date = metadata.get('download_date', '')[:10] if metadata.get('download_date') else 'Unknown'
        lines.append(f"**Downloaded:** {download_date}")
        lines.append(f"**Pages:** {metadata.get('total_pages', 0)}")
        lines.append(f"**WordPress:** {'Yes' if metadata.get('is_wordpress') else 'No'}")
        
        return ' | '.join(lines)
    
    def _format_site_structure_simple(self, structure: List[Dict]) -> str:
        """Format site structure as simple list"""
        if not structure:
            return "No site structure available."
        
        lines = []
        for page in structure:
            title = page.get('title', 'Untitled')
            url_path = page.get('url', '').split('/')[-1] or 'Home'
            level_indent = "  " * page.get('level', 0)
            lines.append(f"{level_indent}- {title} ({url_path})")
        
        return '\n'.join(lines)
    
    def _format_pages_simple(self, pages: List[Dict]) -> str:
        """Format pages as simple markdown sections"""
        if not pages:
            return "No pages available."
        
        sections = []
        sorted_pages = sorted(pages, key=lambda x: (x.get('level', 0), x.get('title', '')))
        
        for page in sorted_pages:
            sections.append(self._format_single_page_simple(page))
            sections.append("")
        
        return '\n'.join(sections)
    
    def _format_single_page_simple(self, page: Dict) -> str:
        """Format a single page as simple markdown"""
        lines = []
        
        title = page.get('title', 'Untitled')
        url = page.get('url', '')
        
        lines.append(f"### {title}")
        lines.append("")
        lines.append(f"**URL:** {url}")
        lines.append("")
        
        content = page.get('content', '').strip()
        if content:
            lines.append(content)
        else:
            lines.append("*No content available*")
        
        return '\n'.join(lines)
    
    def _split_content_by_words(self, content: str) -> List[str]:
        """
        Split content into chunks based on word count limit
        
        This is the core splitting logic that can be easily modified later.
        """
        if not content:
            return [""]
        
        words = content.split()
        total_words = len(words)
        
        # If content fits in one file, return as-is
        if total_words <= self.max_words_per_file:
            return [content]
        
        # Split into chunks
        chunks = []
        current_chunk_words = []
        current_word_count = 0
        
        for word in words:
            # Check if adding this word would exceed the limit
            if current_word_count + 1 > self.max_words_per_file and current_chunk_words:
                # Save current chunk and start new one
                chunks.append(' '.join(current_chunk_words))
                current_chunk_words = [word]
                current_word_count = 1
            else:
                # Add word to current chunk
                current_chunk_words.append(word)
                current_word_count += 1
        
        # Add the last chunk if it has content
        if current_chunk_words:
            chunks.append(' '.join(current_chunk_words))
        
        return chunks
    
    def count_words(self, text: str) -> int:
        """Count words in text (utility method for external use)"""
        if not text:
            return 0
        return len(text.split())
    
    def get_max_words_per_file(self) -> int:
        """Get the current word limit (for external configuration)"""
        return self.max_words_per_file
    
    def set_max_words_per_file(self, limit: int):
        """Set the word limit (for external configuration)"""
        if limit > 0:
            self.max_words_per_file = limit
    
    def validate_output(self, content: str) -> bool:
        """Validate NotebookLM content"""
        if not content or len(content.strip()) < 10:
            return False
        
        # Check word count doesn't exceed limit
        word_count = self.count_words(content)
        return word_count <= self.max_words_per_file
