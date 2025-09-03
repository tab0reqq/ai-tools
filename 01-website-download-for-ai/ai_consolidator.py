#!/usr/bin/env python3
"""
AI Content Consolidator - Main orchestration module

This module provides the main interface for consolidating downloaded website content
into AI-optimized single files. It supports multiple formats and maintains a clean
separation between format-specific logic and the main consolidation process.

Supported formats:
- XML: Best for Claude/Anthropic, NotebookLM, complex analysis
- JSON-LD: Best for Gemini Pro, GPT models, structured data analysis  
- Enhanced Markdown: Best for Grok, general AI models, human readability

Author: Jaroslaw Tabor with AI Assistant
License: MIT
"""

import os
import json
import time
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn

# Import format handlers
from ai_formats.xml_handler import XMLHandler
from ai_formats.jsonld_handler import JSONLDHandler
from ai_formats.markdown_handler import MarkdownHandler

class AIConsolidator:
    """Main AI content consolidator with modular format support"""
    
    def __init__(self):
        """Initialize the consolidator with available format handlers"""
        self.console = Console()
        
        # Initialize format handlers
        self.handlers = {
            'xml': XMLHandler(),
            'json': JSONLDHandler(), 
            'markdown': MarkdownHandler()
        }
        
        # Format descriptions for user selection
        self.format_descriptions = {
            'xml': {
                'name': 'XML Structure',
                'best_for': 'Claude/Anthropic, NotebookLM, complex analysis',
                'description': 'Hierarchical XML with inline commands for structured AI processing',
                'extension': '.xml'
            },
            'json': {
                'name': 'JSON-LD Structure', 
                'best_for': 'Gemini Pro, GPT models, structured data',
                'description': 'Schema.org compliant JSON with linked data annotations',
                'extension': '.json'
            },
            'markdown': {
                'name': 'Enhanced Markdown',
                'best_for': 'Grok, general AI models, human readability', 
                'description': 'Structured markdown with AI command comments and clear sections',
                'extension': '.md'
            }
        }
    
    def show_format_selection_menu(self) -> List[str]:
        """Display format selection menu and return selected formats"""
        self.console.print(Panel(
            "[bold cyan]🧠 AI-Optimized File Generation[/bold cyan]\n\n"
            "[white]Generate single files optimized for different AI models.[/white]\n"
            "[dim]Perfect for NotebookLM, Claude, Gemini, and other AI tools.[/dim]",
            box=box.ROUNDED,
            style="cyan"
        ))
        
        # Create format selection table
        table = Table(box=box.MINIMAL, show_header=True, header_style="bold cyan")
        table.add_column("Option", style="cyan", width=8)
        table.add_column("Format", style="white", width=20)
        table.add_column("Best For", style="green", width=30)
        table.add_column("Description", style="dim", width=40)
        
        # Add format options
        for i, (key, info) in enumerate(self.format_descriptions.items(), 1):
            table.add_row(
                str(i),
                info['name'],
                info['best_for'],
                info['description']
            )
        
        # Add special options
        table.add_row("4", "All Formats", "Maximum compatibility", "Generate all three formats for any AI model")
        table.add_row("5", "Cancel", "Exit", "Return to main menu")
        
        self.console.print(table)
        
        # Get user selection
        while True:
            choice = self.console.input("\n[cyan]🎯 Select format(s) to generate (1-5):[/cyan] ").strip()
            
            if choice == "1":
                return ['xml']
            elif choice == "2": 
                return ['json']
            elif choice == "3":
                return ['markdown']
            elif choice == "4":
                return ['xml', 'json', 'markdown']
            elif choice == "5":
                return []
            else:
                self.console.print("[red]❌ Invalid choice. Please select 1-5.[/red]")
    
    def consolidate_website_content(self, report: Dict) -> Dict[str, str]:
        """
        Main consolidation function that processes downloaded website content
        
        Args:
            report: Download report containing website information and file paths
            
        Returns:
            Dictionary mapping format names to generated file paths
        """
        # Show format selection menu
        selected_formats = self.show_format_selection_menu()
        
        if not selected_formats:
            self.console.print("[yellow]⚠️  AI file generation cancelled[/yellow]")
            return {}
        
        # Show donation prompt with Polish text
        self._show_donation_prompt()
        
        # Prepare website data for consolidation
        self.console.print("\n[cyan]📊 Analyzing downloaded content...[/cyan]")
        website_data = self._prepare_website_data(report)
        
        # Generate selected formats
        generated_files = {}
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            console=self.console
        ) as progress:
            
            task = progress.add_task("🧠 Generating AI-optimized files...", total=len(selected_formats))
            
            for format_key in selected_formats:
                if format_key in self.handlers:
                    # Update progress
                    format_name = self.format_descriptions[format_key]['name']
                    progress.update(task, description=f"🧠 Generating {format_name}...")
                    
                    # Generate file
                    output_path = self._generate_format_file(format_key, website_data, report)
                    if output_path:
                        generated_files[format_key] = output_path
                        self.console.print(f"[green]✅ Generated {format_name}: {output_path}[/green]")
                    
                    progress.advance(task)
                    time.sleep(0.5)  # Brief pause for better UX
        
        # Show summary
        self._show_generation_summary(generated_files)
        
        return generated_files
    
    def _prepare_website_data(self, report: Dict) -> Dict[str, Any]:
        """Prepare and structure website data for AI processing"""
        website_data = {
            'metadata': {
                'domain': report['base_domain'],
                'start_url': report['start_url'],
                'download_date': datetime.now().isoformat(),
                'total_pages': report['successful_downloads'],
                'is_wordpress': report.get('is_wordpress', False),
                'wordpress_info': report.get('wordpress_info', {}),
                'ai_optimized': True
            },
            'pages': [],
            'site_structure': []
        }
        
        # Load and process each downloaded file
        for file_info in report.get('downloaded_files', []):
            page_data = self._extract_page_data(file_info)
            if page_data:
                website_data['pages'].append(page_data)
        
        # Build site structure map
        website_data['site_structure'] = self._build_site_structure(website_data['pages'])
        
        return website_data
    
    def _extract_page_data(self, file_info: Dict) -> Optional[Dict]:
        """Extract structured data from a single page file"""
        try:
            markdown_path = Path(file_info['markdown_path'])
            
            if not markdown_path.exists():
                return None
            
            with open(markdown_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Parse frontmatter and content
            if content.startswith('---'):
                parts = content.split('---', 2)
                if len(parts) >= 3:
                    frontmatter_text = parts[1].strip()
                    page_content = parts[2].strip()
                    
                    # Parse frontmatter
                    frontmatter = {}
                    for line in frontmatter_text.split('\n'):
                        if ':' in line:
                            key, value = line.split(':', 1)
                            frontmatter[key.strip()] = value.strip()
                    
                    return {
                        'url': frontmatter.get('url', file_info['url']),
                        'title': frontmatter.get('title', 'Untitled'),
                        'domain': frontmatter.get('domain', ''),
                        'downloaded': frontmatter.get('downloaded', ''),
                        'content': page_content,
                        'word_count': len(page_content.split()),
                        'file_size': file_info.get('size', 0),
                        'content_type': self._determine_content_type(frontmatter.get('url', '')),
                        'level': self._calculate_page_level(frontmatter.get('url', ''))
                    }
            
            return None
            
        except Exception as e:
            self.console.print(f"[red]❌ Error processing {file_info.get('url', 'unknown')}: {e}[/red]")
            return None
    
    def _determine_content_type(self, url: str) -> str:
        """Determine the type of content based on URL patterns"""
        url_lower = url.lower()
        path = url_lower.split('/')[-1] if '/' in url_lower else url_lower
        
        if not path or path == 'index' or url_lower.endswith('/'):
            return 'homepage'
        elif 'about' in url_lower:
            return 'about'
        elif 'contact' in url_lower:
            return 'contact'
        elif 'blog' in url_lower or 'news' in url_lower or 'post' in url_lower:
            return 'blog'
        elif 'product' in url_lower or 'service' in url_lower:
            return 'product'
        else:
            return 'content'
    
    def _calculate_page_level(self, url: str) -> int:
        """Calculate hierarchical level based on URL depth"""
        from urllib.parse import urlparse
        parsed = urlparse(url)
        path_parts = [part for part in parsed.path.split('/') if part]
        return len(path_parts)
    
    def _build_site_structure(self, pages: List[Dict]) -> List[Dict]:
        """Build hierarchical site structure from pages"""
        structure = []
        pages_by_level = {}
        
        # Group pages by level
        for page in pages:
            level = page['level']
            if level not in pages_by_level:
                pages_by_level[level] = []
            pages_by_level[level].append(page)
        
        # Build structure starting from root level
        for level in sorted(pages_by_level.keys()):
            for page in pages_by_level[level]:
                structure_item = {
                    'url': page['url'],
                    'title': page['title'],
                    'level': page['level'],
                    'content_type': page['content_type']
                }
                
                # Find parent for non-root pages
                if level > 0:
                    parent_url = self._find_parent_url(page['url'])
                    if parent_url:
                        structure_item['parent'] = parent_url
                
                structure.append(structure_item)
        
        return structure
    
    def _find_parent_url(self, url: str) -> Optional[str]:
        """Find the parent URL for a given URL"""
        from urllib.parse import urlparse
        parsed = urlparse(url)
        path_parts = [part for part in parsed.path.split('/') if part]
        
        if len(path_parts) <= 1:
            return f"{parsed.scheme}://{parsed.netloc}/"
        
        parent_path = '/'.join(path_parts[:-1])
        return f"{parsed.scheme}://{parsed.netloc}/{parent_path}"
    
    def _generate_format_file(self, format_key: str, website_data: Dict, report: Dict) -> Optional[str]:
        """Generate AI-optimized file in specified format"""
        try:
            handler = self.handlers[format_key]
            extension = self.format_descriptions[format_key]['extension']
            
            # Generate filename
            domain = website_data['metadata']['domain']
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"ai_optimized_{domain}_{format_key}_{timestamp}{extension}"
            output_path = Path(report['base_output_dir']) / filename
            
            # Generate content using format handler
            content = handler.generate(website_data)
            
            # Save to file
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return str(output_path)
            
        except Exception as e:
            self.console.print(f"[red]❌ Error generating {format_key} format: {e}[/red]")
            return None
    
    def _show_donation_prompt(self):
        """Show Polish donation prompt during AI file generation"""
        donation_panel = Panel(
            "[bold yellow]☕ Wesprzyj ten projekt![/bold yellow]\n\n"
            "[white]Pomóż utrzymać to narzędzie darmowe i wspaniałe![/white]\n"
            "[cyan]🌐 Wsparcie: [link=https://buycoffee.to/ai-tools]buycoffee.to/ai-tools[/link][/cyan]\n\n"
            "[dim]Twoje wsparcie pomaga rozwijać i ulepszać to narzędzie ❤️[/dim]",
            box=box.ROUNDED,
            style="yellow",
            title="[bold]💝 Pokaż trochę miłości[/bold]",
            title_align="center"
        )
        self.console.print(donation_panel)
        self.console.print()
    
    def _show_generation_summary(self, generated_files: Dict[str, str]):
        """Show summary of generated AI-optimized files"""
        if not generated_files:
            self.console.print("[red]❌ No files were generated[/red]")
            return
        
        self.console.print("\n" + "="*60)
        self.console.print(Panel(
            "[bold green]🎉 AI-Optimized Files Generated Successfully![/bold green]\n\n"
            "[white]Files ready for AI processing:[/white]",
            box=box.ROUNDED,
            style="green"
        ))
        
        # Create summary table
        table = Table(box=box.MINIMAL, show_header=True, header_style="bold cyan")
        table.add_column("Format", style="cyan", width=20)
        table.add_column("Best For", style="green", width=30)
        table.add_column("File Path", style="white", width=50)
        
        for format_key, file_path in generated_files.items():
            format_info = self.format_descriptions[format_key]
            table.add_row(
                format_info['name'],
                format_info['best_for'],
                str(Path(file_path).name)  # Show just filename for readability
            )
        
        self.console.print(table)
        
        # Show usage instructions
        self.console.print(f"\n[bold cyan]📋 Usage Instructions:[/bold cyan]")
        self.console.print("• [cyan]NotebookLM:[/cyan] Upload XML or JSON files directly")
        self.console.print("• [cyan]Claude:[/cyan] Copy-paste XML content for best results") 
        self.console.print("• [cyan]Gemini Pro:[/cyan] Use JSON-LD format for structured analysis")
        self.console.print("• [cyan]Grok:[/cyan] Enhanced Markdown works great")
        self.console.print("• [cyan]General Use:[/cyan] All formats preserve complete website structure")
        
        self.console.print(f"\n[dim]Files saved in: {Path(list(generated_files.values())[0]).parent}[/dim]")
