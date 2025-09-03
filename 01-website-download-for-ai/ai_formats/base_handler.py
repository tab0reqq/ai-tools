#!/usr/bin/env python3
"""
Base Format Handler - Abstract base class for AI format handlers

This module defines the interface that all format handlers must implement
to ensure consistency and maintainability across different AI-optimized formats.

Author: Jaroslaw Tabor with AI Assistant
License: MIT
"""

from abc import ABC, abstractmethod
from typing import Dict, Any


class BaseFormatHandler(ABC):
    """Abstract base class for AI format handlers"""
    
    def __init__(self):
        """Initialize the format handler"""
        self.format_name = "base"
        self.file_extension = ".txt"
        self.ai_models = []
    
    @abstractmethod
    def generate(self, website_data: Dict[str, Any]) -> str:
        """
        Generate AI-optimized content from website data
        
        Args:
            website_data: Structured website data containing:
                - metadata: Website metadata (domain, date, etc.)
                - pages: List of page data dictionaries
                - site_structure: Hierarchical site structure
        
        Returns:
            String content formatted for AI processing
        """
        pass
    
    def _format_metadata_section(self, metadata: Dict[str, Any]) -> str:
        """Helper method to format metadata section (can be overridden)"""
        return ""
    
    def _format_page_content(self, page: Dict[str, Any]) -> str:
        """Helper method to format individual page content (can be overridden)"""
        return ""
    
    def _format_site_structure(self, structure: list) -> str:
        """Helper method to format site structure (can be overridden)"""
        return ""
    
    def _sanitize_content(self, content: str) -> str:
        """Sanitize content for format-specific requirements"""
        # Remove or escape problematic characters
        # This can be overridden by specific handlers
        return content.strip()
    
    def _add_inline_commands(self, content: str, command: str) -> str:
        """Add format-specific inline commands (to be overridden)"""
        return content
    
    def validate_output(self, content: str) -> bool:
        """
        Validate the generated content (can be overridden for format-specific validation)
        
        Args:
            content: Generated content string
            
        Returns:
            True if content is valid, False otherwise
        """
        return len(content.strip()) > 0
