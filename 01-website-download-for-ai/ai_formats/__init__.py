"""
AI Formats Package

This package contains modular format handlers for generating AI-optimized 
single files from downloaded website content.

Each handler implements the BaseFormatHandler interface and provides
format-specific logic for structuring website data for optimal AI processing.

Available formats:
- XMLHandler: XML structure for Claude/Anthropic, NotebookLM
- JSONLDHandler: JSON-LD structure for Gemini Pro, GPT models  
- MarkdownHandler: Enhanced Markdown for Grok, general AI models

Author: Jaroslaw Tabor with AI Assistant
License: MIT
"""

from .base_handler import BaseFormatHandler
from .xml_handler import XMLHandler
from .jsonld_handler import JSONLDHandler
from .markdown_handler import MarkdownHandler

__all__ = [
    'BaseFormatHandler',
    'XMLHandler', 
    'JSONLDHandler',
    'MarkdownHandler'
]
