#!/usr/bin/env python3
"""
Interactive File Browser - Beautiful terminal file browser implementation

Based on the Universal Terminal File Browser Implementation Guide.
Provides intuitive navigation with keyboard shortcuts and numbered selections.

Author: AI Assistant
License: MIT
"""

import os
import math
from pathlib import Path
from typing import List, Tuple, Dict, Optional, Any

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box
from colorama import init, Fore, Back, Style

# Initialize colorama for cross-platform color support
init()

class FileBrowser:
    """Interactive file browser with beautiful terminal UI"""
    
    def __init__(self):
        """Initialize the file browser"""
        self.console = Console()
        
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
    def show_header(self, title: str, subtitle: str = ""):
        """Display a beautiful header with title and subtitle"""
        self.console.print()
        header_content = f"[bold purple]{title}[/bold purple]"
        if subtitle:
            header_content += f"\n[dim]{subtitle}[/dim]"
        
        panel = Panel(
            header_content,
            box=box.DOUBLE,
            expand=False,
            style="purple"
        )
        self.console.print(panel, justify="center")
        self.console.print()
        
    def show_error(self, message: str):
        """Display error message with styling"""
        self.console.print(f"[bold red]❌ {message}[/bold red]")
        
    def show_success(self, message: str):
        """Display success message with styling"""
        self.console.print(f"[bold green]✅ {message}[/bold green]")
        
    def show_info(self, message: str):
        """Display info message with styling"""
        self.console.print(f"[cyan]ℹ️  {message}[/cyan]")
        
    def prompt_input(self, message: str) -> str:
        """Get user input with styled prompt"""
        return self.console.input(f"[cyan]🎯 {message}:[/cyan] ")
        
    def pause_for_user(self):
        """Pause execution and wait for user input"""
        self.console.input("[dim]Press Enter to continue...[/dim]")
        
    def format_file_size(self, size_bytes: int) -> str:
        """Format file size in human-readable format"""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 2)
        return f"{s} {size_names[i]}"
        
    def get_file_emoji(self, file_path: Path) -> str:
        """Get appropriate emoji for file type"""
        if file_path.is_dir():
            return "📁"
        
        suffix = file_path.suffix.lower()
        emoji_map = {
            '.txt': '📄', '.md': '📝', '.py': '🐍', '.js': '📜', '.html': '🌐',
            '.css': '🎨', '.json': '📋', '.xml': '📋', '.yaml': '📋', '.yml': '📋',
            '.pdf': '📕', '.doc': '📘', '.docx': '📘', '.xls': '📗', '.xlsx': '📗',
            '.jpg': '🖼️', '.jpeg': '🖼️', '.png': '🖼️', '.gif': '🖼️', '.svg': '🖼️',
            '.mp3': '🎵', '.mp4': '🎬', '.avi': '🎬', '.mov': '🎬',
            '.zip': '📦', '.tar': '📦', '.gz': '📦', '.rar': '📦',
            '.exe': '⚙️', '.app': '⚙️', '.deb': '📦', '.rpm': '📦'
        }
        
        return emoji_map.get(suffix, '📄')
        
    def build_directory_items(self, current_path: Path) -> List[Tuple[str, str, Path]]:
        """Build list of directory items with formatting"""
        items = []
        
        # Add parent directory if not at root
        if current_path.parent != current_path:
            items.append(("📁 ..", "directory", current_path.parent))
        
        try:
            all_items = list(current_path.iterdir())
            
            # Add directories first
            dirs = [p for p in all_items if p.is_dir() and not p.name.startswith('.')]
            dirs.sort(key=lambda x: x.name.lower())
            for d in dirs:
                items.append((f"📁 {d.name}", "directory", d))
            
            # Add files
            files = [p for p in all_items if p.is_file() and not p.name.startswith('.')]
            files.sort(key=lambda x: x.name.lower())
            for f in files:
                try:
                    size = self.format_file_size(f.stat().st_size)
                    emoji = self.get_file_emoji(f)
                    items.append((f"{emoji} {f.name}", f"file ({size})", f))
                except (OSError, PermissionError):
                    items.append((f"📄 {f.name}", "file (unknown size)", f))
                    
        except (OSError, PermissionError) as e:
            self.show_error(f"Cannot read directory: {e}")
            items.append(("❌ Error reading directory", "error", None))
        
        return items
        
    def display_page(self, items: List[Tuple[str, str, Path]], current_page: int, 
                    items_per_page: int, total_pages: int):
        """Display current page of items in a beautiful table"""
        start_idx = current_page * items_per_page
        end_idx = min(start_idx + items_per_page, len(items))
        page_items = items[start_idx:end_idx]
        
        if not page_items:
            self.show_info("No items to display")
            return
            
        # Create table
        table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
        table.add_column("#", style="cyan", width=3)
        table.add_column("Name", style="white", min_width=40)
        table.add_column("Type", style="dim", width=25)
        
        for i, (name, item_type, path) in enumerate(page_items, 1):
            # Color coding for different types
            if item_type == "directory":
                name_style = "bold cyan"
                type_style = "cyan"
            elif item_type.startswith("file"):
                name_style = "white"
                type_style = "dim white"
            else:
                name_style = "red"
                type_style = "red"
                
            table.add_row(
                str(i),
                f"[{name_style}]{name}[/{name_style}]",
                f"[{type_style}]{item_type}[/{type_style}]"
            )
        
        # Add header with pagination info
        total_items = len(items)
        header_text = f"📂 Directory Contents - Page {current_page + 1} of {total_pages} ({total_items} total items)"
        
        panel = Panel(
            table,
            title=header_text,
            box=box.ROUNDED,
            style="cyan"
        )
        
        self.console.print(panel)
        self.console.print()
        
    def show_empty_directory(self):
        """Show message for empty directory"""
        panel = Panel(
            "[dim]This directory is empty[/dim]",
            title="📂 Directory Contents",
            box=box.ROUNDED,
            style="yellow"
        )
        self.console.print(panel)
        self.console.print()
        
    def show_navigation_options(self, has_pagination: bool = False):
        """Display navigation options"""
        options = [
            "[cyan]Enter number[/cyan] - Select item",
            "[cyan]'q' or 'quit'[/cyan] - Exit browser",
            "[cyan]'.' or 'type'[/cyan] - Type path manually"
        ]
        
        if has_pagination:
            options.extend([
                "[cyan]'n' or 'next'[/cyan] - Next page",
                "[cyan]'p' or 'prev'[/cyan] - Previous page",
                "[cyan]'f' or 'first'[/cyan] - First page",
                "[cyan]'l' or 'last'[/cyan] - Last page"
            ])
            
        self.console.print("[bold]Navigation Options:[/bold]")
        for option in options:
            self.console.print(f"   {option}")
        self.console.print()
        
    def get_user_choice(self) -> str:
        """Get user choice with styled prompt"""
        return self.prompt_input("Select option").strip()
        
    def handle_error(self, error: Exception, current_path: Path) -> Path:
        """Handle errors gracefully"""
        if isinstance(error, PermissionError):
            self.show_error("Permission denied accessing this directory!")
            self.pause_for_user()
            return current_path.parent if current_path.parent != current_path else current_path
        else:
            self.show_error(f"Error: {error}")
            self.pause_for_user()
            return current_path
            
    def process_choice(self, choice: str, items: List[Tuple[str, str, Path]], 
                      current_path: Path, current_page: int, total_pages: int) -> Dict[str, Any]:
        """Process user choice and return action"""
        choice = choice.lower()
        
        # Exit commands
        if choice in ['q', 'quit']:
            return {'action': 'return', 'value': None}
        
        # Manual path entry
        if choice in ['.', 'type']:
            typed_path = self.prompt_input("Enter file path")
            if typed_path:
                path_obj = Path(typed_path)
                if path_obj.exists():
                    if path_obj.is_file():
                        return {'action': 'return', 'value': str(path_obj.resolve())}
                    else:
                        return {'action': 'navigate', 'path': path_obj.resolve()}
                else:
                    self.show_error("Path not found!")
                    self.pause_for_user()
                    return {'action': 'continue'}
            return {'action': 'continue'}
        
        # Pagination commands
        if choice in ['n', 'next'] and total_pages > 1:
            new_page = min(current_page + 1, total_pages - 1)
            return {'action': 'page', 'page': new_page}
        
        if choice in ['p', 'prev'] and total_pages > 1:
            new_page = max(current_page - 1, 0)
            return {'action': 'page', 'page': new_page}
        
        if choice in ['f', 'first'] and total_pages > 1:
            return {'action': 'page', 'page': 0}
        
        if choice in ['l', 'last'] and total_pages > 1:
            return {'action': 'page', 'page': total_pages - 1}
        
        # Numeric selection
        try:
            # Calculate the actual index in the current page
            start_idx = current_page * 15  # items_per_page default
            idx = int(choice) - 1
            
            if 0 <= idx < len(items[start_idx:start_idx + 15]):
                actual_idx = start_idx + idx
                name, item_type, path = items[actual_idx]
                
                if path is None:  # Error item
                    self.show_error("Cannot access this item!")
                    self.pause_for_user()
                    return {'action': 'continue'}
                
                if item_type == "directory":
                    return {'action': 'navigate', 'path': path.resolve()}
                else:
                    return {'action': 'return', 'value': str(path.resolve())}
            else:
                self.show_error("Invalid selection!")
                self.pause_for_user()
                return {'action': 'continue'}
                
        except ValueError:
            self.show_error("Please enter a valid number or command!")
            self.pause_for_user()
            return {'action': 'continue'}
            
    def browse_files(self, start_path: str = ".", items_per_page: int = 15) -> Optional[str]:
        """
        Interactive file browser with navigation and pagination
        
        Args:
            start_path: Starting directory path
            items_per_page: Number of items to display per page
            
        Returns:
            Selected file path as string, or None if cancelled
        """
        current_path = Path(start_path).resolve()
        current_page = 0
        
        while True:
            # Clear screen and show header
            self.clear_screen()
            self.show_header("📁 File Browser", f"Current directory: {current_path}")
            
            try:
                # Build items list
                items = self.build_directory_items(current_path)
                
                # Handle pagination
                if items:
                    total_pages = math.ceil(len(items) / items_per_page)
                    current_page = max(0, min(current_page, total_pages - 1))
                    
                    # Display current page
                    self.display_page(items, current_page, items_per_page, total_pages)
                else:
                    self.show_empty_directory()
                    current_page = 0
                    total_pages = 1
                
                # Show navigation options
                self.show_navigation_options(total_pages > 1)
                
                # Get user choice
                choice = self.get_user_choice()
                
                # Process choice
                result = self.process_choice(choice, items, current_path, current_page, total_pages)
                
                if result['action'] == 'return':
                    return result['value']
                elif result['action'] == 'navigate':
                    current_path = result['path']
                    current_page = 0
                elif result['action'] == 'page':
                    current_page = result['page']
                # 'continue' action just continues the loop
                    
            except Exception as e:
                current_path = self.handle_error(e, current_path)
                current_page = 0
