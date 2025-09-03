#!/usr/bin/env python3
"""
Website Downloader - Main Application

Interactive terminal application for downloading entire websites.
Creates both static HTML files for browsing and Markdown files for AI analysis.

Features:
- Interactive file browser for selecting output directories
- Beautiful terminal UI with progress indicators
- Domain-restricted crawling (same domain only)
- Dual output formats (HTML + Markdown)
- Comprehensive error handling and logging

Author: AI Assistant
License: MIT
"""

import os
import sys
from pathlib import Path
from urllib.parse import urlparse

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box
from colorama import init

from website_downloader import WebsiteDownloader
from file_browser import FileBrowser

# Try to import animation module
try:
    from animations import play_doom_animation
    HAS_ANIMATIONS = True
except ImportError:
    HAS_ANIMATIONS = False

# Initialize colorama for cross-platform color support
init()

class WebsiteDownloaderApp:
    """Main application class with interactive terminal interface"""
    
    def __init__(self):
        """Initialize the application"""
        self.console = Console()
        self.downloader = WebsiteDownloader()
        self.file_browser = FileBrowser()
        
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
    def show_welcome(self):
        """Display welcome screen with application info"""
        self.clear_screen()
        
        welcome_text = """[bold cyan]🕷️  Website Downloader[/bold cyan]
        
[white]Download entire websites with smart controls and comprehensive analysis[/white]

[bold]Core Features:[/bold]
• 🌐 Complete website downloads (same domain only)
• 🗺️ Intelligent sitemap detection and parsing
• 📁 Interactive file browser for easy navigation
• 🎨 Beautiful terminal interface with progress tracking

[bold]Smart Controls:[/bold]
• 🚦 System limits with user options for large sites
• 📋 CSV export/import for selective downloading
• ⏱️ User confirmation with cancellation options
• ⚙️  Configurable settings via .env variables

[bold]Advanced Analysis:[/bold]
• 📊 Technology stack detection (analytics, frameworks, CDNs)
• 📈 Comprehensive reports for marketers & data scientists
• ⚡ WordPress detection with theme/plugin analysis
• 📄 Timestamped session directories for organization

[bold]Output Formats:[/bold]
1. [cyan]Static HTML[/cyan] - Perfect for offline browsing
2. [cyan]Markdown Files[/cyan] - Optimized for AI parsing and analysis
3. [cyan]Analysis Reports[/cyan] - JSON & Markdown summaries

[bold]Support & Connect:[/bold]
☕ Support this project: [link=https://buycoffee.to/ai-tools]buycoffee.to/ai-tools[/link]
🌐 Connect with me: [link=http://jarektabor.pl]jarektabor.pl[/link] - Jarosław Tabor

[dim]Press Enter to continue...[/dim]"""

        panel = Panel(
            welcome_text,
            box=box.DOUBLE,
            expand=False,
            style="cyan",
            title="[bold]Welcome[/bold]"
        )
        
        self.console.print(panel, justify="center")
        self.console.input()
        
    def get_website_url(self) -> str:
        """Get website URL from user with validation"""
        while True:
            self.clear_screen()
            self.console.print(Panel(
                "[bold cyan]🌐 Website URL Input[/bold cyan]\n\n"
                "[white]Enter the URL of the website you want to download.[/white]\n"
                "[dim]The downloader will follow all links within the same domain.[/dim]",
                box=box.ROUNDED,
                style="cyan"
            ))
            
            url = self.console.input("\n[cyan]🎯 Website URL:[/cyan] ").strip()
            
            if not url:
                self.console.print("[red]❌ Please enter a URL![/red]")
                self.console.input("[dim]Press Enter to try again...[/dim]")
                continue
                
            # Add protocol if missing
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
                
            # Validate URL format
            try:
                parsed = urlparse(url)
                if not parsed.netloc:
                    raise ValueError("Invalid URL format")
                    
                # Confirm with user
                self.console.print(f"\n[green]✅ URL validated:[/green] {url}")
                confirm = self.console.input("[cyan]Proceed with this URL? (y/n):[/cyan] ").strip().lower()
                
                if confirm in ['y', 'yes', '']:
                    return url
                    
            except Exception as e:
                self.console.print(f"[red]❌ Invalid URL: {e}[/red]")
                self.console.input("[dim]Press Enter to try again...[/dim]")
                
    def show_main_menu(self) -> str:
        """Show main menu and get user choice"""
        self.clear_screen()
        
        menu_text = """[bold cyan]📋 Main Menu[/bold cyan]

[bold]What would you like to do?[/bold]

[cyan]1.[/cyan] Download a website
[cyan]2.[/cyan] Download from CSV file
[cyan]3.[/cyan] Browse downloaded files
[cyan]4.[/cyan] View application settings
[cyan]5.[/cyan] Exit application

[dim]Choose an option (1-5):[/dim]"""

        panel = Panel(
            menu_text,
            box=box.ROUNDED,
            style="cyan"
        )
        
        self.console.print(panel)
        return self.console.input("\n[cyan]🎯 Your choice:[/cyan] ").strip()
        
    def show_settings(self):
        """Display current application settings"""
        self.clear_screen()
        
        # Create settings table
        table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
        table.add_column("Setting", style="cyan", width=25)
        table.add_column("Value", style="white", width=40)
        table.add_column("Description", style="dim", width=30)
        
        settings = [
            ("User Agent", self.downloader.user_agent, "Browser identification"),
            ("Request Delay", f"{self.downloader.request_delay}s", "Delay between requests"),
            ("Max Retries", str(self.downloader.max_retries), "Failed request retries"),
            ("Timeout", f"{self.downloader.timeout}s", "Request timeout"),
            ("Max Pages", str(self.downloader.max_pages), "Maximum pages to download"),
            ("Static Output", self.downloader.static_output_dir, "HTML files directory"),
            ("Markdown Output", self.downloader.markdown_output_dir, "Markdown files directory")
        ]
        
        for setting, value, description in settings:
            # Truncate long values
            display_value = value[:35] + "..." if len(value) > 35 else value
            table.add_row(setting, display_value, description)
            
        panel = Panel(
            table,
            title="[bold]⚙️  Application Settings[/bold]",
            box=box.ROUNDED,
            style="cyan"
        )
        
        self.console.print(panel)
        self.console.print("\n[dim]Settings can be modified in the .env file[/dim]")
        self.console.input("\n[dim]Press Enter to continue...[/dim]")
        
    def browse_downloaded_files(self):
        """Browse downloaded files using the interactive file browser"""
        self.clear_screen()
        
        self.console.print(Panel(
            "[bold cyan]📁 File Browser[/bold cyan]\n\n"
            "[white]Use the interactive file browser to explore downloaded content.[/white]\n"
            "[dim]Navigate with numbers, use 'q' to quit the browser.[/dim]",
            box=box.ROUNDED,
            style="cyan"
        ))
        
        # Let user choose starting directory
        start_options = [
            ("1", "Current directory", "."),
            ("2", "Output folder", "output"),
            ("3", "Custom path", None)
        ]
        
        self.console.print("\n[bold]Starting directory options:[/bold]")
        for option, desc, path in start_options:
            status = ""
            if path and Path(path).exists():
                status = "[green]✅[/green]"
            elif path:
                status = "[red]❌[/red]"
            self.console.print(f"   [cyan]{option}.[/cyan] {desc} {status}")
            
        choice = self.console.input("\n[cyan]🎯 Select starting directory (1-4):[/cyan] ").strip()
        
        start_path = "."
        if choice == "2" and Path("output").exists():
            start_path = "output"
        elif choice == "3":
            custom_path = self.console.input("[cyan]Enter custom path:[/cyan] ").strip()
            if custom_path and Path(custom_path).exists():
                start_path = custom_path
            else:
                self.console.print("[red]❌ Path not found, using current directory[/red]")
                
        # Launch file browser
        selected_file = self.file_browser.browse_files(start_path)
        
        if selected_file:
            self.clear_screen()
            self.console.print(f"[green]✅ Selected file:[/green] {selected_file}")
            
            # Ask what to do with the selected file
            self.console.print("\n[bold]What would you like to do?[/bold]")
            self.console.print("   [cyan]1.[/cyan] View file path only")
            self.console.print("   [cyan]2.[/cyan] Open file in default application")
            self.console.print("   [cyan]3.[/cyan] Show file information")
            
            action = self.console.input("\n[cyan]🎯 Your choice (1-3):[/cyan] ").strip()
            
            if action == "2":
                try:
                    import subprocess
                    if sys.platform == "darwin":  # macOS
                        subprocess.run(["open", selected_file])
                    elif sys.platform == "win32":  # Windows
                        os.startfile(selected_file)
                    else:  # Linux
                        subprocess.run(["xdg-open", selected_file])
                    self.console.print("[green]✅ File opened in default application[/green]")
                except Exception as e:
                    self.console.print(f"[red]❌ Could not open file: {e}[/red]")
            elif action == "3":
                self.show_file_info(selected_file)
                
        else:
            self.clear_screen()
            self.console.print("[yellow]⚠️  File selection cancelled[/yellow]")
            
        self.console.input("\n[dim]Press Enter to continue...[/dim]")
        
    def show_file_info(self, file_path: str):
        """Display detailed file information"""
        try:
            path_obj = Path(file_path)
            stat = path_obj.stat()
            
            # Create info table
            table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
            table.add_column("Property", style="cyan")
            table.add_column("Value", style="white")
            
            table.add_row("File Name", path_obj.name)
            table.add_row("Full Path", str(path_obj.absolute()))
            table.add_row("File Size", self.file_browser.format_file_size(stat.st_size))
            table.add_row("File Type", "Directory" if path_obj.is_dir() else "File")
            table.add_row("Extension", path_obj.suffix or "None")
            table.add_row("Modified", str(path_obj.stat().st_mtime))
            
            panel = Panel(
                table,
                title="[bold]📄 File Information[/bold]",
                box=box.ROUNDED,
                style="cyan"
            )
            
            self.console.print(panel)
            
        except Exception as e:
            self.console.print(f"[red]❌ Error reading file info: {e}[/red]")
            
    def download_from_csv(self):
        """Download pages from a CSV file using file browser"""
        self.clear_screen()
        
        self.console.print(Panel(
            "[bold cyan]📄 Download from CSV File[/bold cyan]\n\n"
            "[white]Select a CSV file containing URLs to download.[/white]\n"
            "[dim]The CSV should have columns: Number, URL, Queue (yes/no)[/dim]",
            box=box.ROUNDED,
            style="cyan"
        ))
        
        # Use file browser to select CSV file
        selected_file = self.file_browser.browse_files(".")
        
        if not selected_file:
            self.console.print("[yellow]⚠️  No file selected[/yellow]")
            self.console.input("[dim]Press Enter to continue...[/dim]")
            return
            
        # Validate it's a CSV file
        if not selected_file.lower().endswith('.csv'):
            self.console.print("[red]❌ Selected file is not a CSV file![/red]")
            self.console.input("[dim]Press Enter to continue...[/dim]")
            return
            
        try:
            # Execute CSV download
            self.console.print(f"\n[green]✅ Selected CSV file:[/green] {selected_file}")
            report = self.downloader.crawl_from_csv(selected_file)
            
            if 'error' in report:
                self.console.print(f"[red]❌ Error: {report['error']}[/red]")
            else:
                # Show summary
                self.downloader.show_download_summary(report)
                
                # Ask if user wants to browse the downloaded files
                browse = self.console.input(
                    "\n[cyan]🎯 Would you like to browse the downloaded files? (y/n):[/cyan] "
                ).strip().lower()
                
                if browse in ['y', 'yes', '']:
                    self.browse_downloaded_files()
                    
        except KeyboardInterrupt:
            self.console.print("\n[yellow]⚠️  Download cancelled by user[/yellow]")
            self.console.input("[dim]Press Enter to continue...[/dim]")
        except Exception as e:
            self.console.print(f"\n[red]❌ Download failed: {e}[/red]")
            self.console.input("[dim]Press Enter to continue...[/dim]")
            
    def run_download(self, url: str):
        """Execute the website download process"""
        try:
            # Start download
            report = self.downloader.crawl_website(url)
            
            # Handle cancelled downloads
            if report.get('cancelled'):
                if report.get('csv_exported'):
                    self.console.print(f"\n[cyan]📄 Sitemap-based CSV exported: {report['csv_exported']}[/cyan]")
                    self.console.print("[yellow]⚠️  Note: This contains estimated URLs from sitemaps only.[/yellow]")
                    self.console.print("[dim]You can edit this CSV and use 'Download from CSV' option.[/dim]")
                return
            
            # Show summary
            self.downloader.show_download_summary(report)
            
            # Ask if user wants to browse the downloaded files
            browse = self.console.input(
                "\n[cyan]🎯 Would you like to browse the downloaded files? (y/n):[/cyan] "
            ).strip().lower()
            
            if browse in ['y', 'yes', '']:
                self.browse_downloaded_files()
                
        except KeyboardInterrupt:
            self.console.print("\n[yellow]⚠️  Download cancelled by user[/yellow]")
            self.console.input("[dim]Press Enter to continue...[/dim]")
        except Exception as e:
            self.console.print(f"\n[red]❌ Download failed: {e}[/red]")
            self.console.input("[dim]Press Enter to continue...[/dim]")
            
    def run(self):
        """Main application loop"""
        # Play animation if available
        if HAS_ANIMATIONS:
            try:
                play_doom_animation()
            except Exception as e:
                # If animation fails, continue without it
                pass
                
        self.show_welcome()
        
        while True:
            choice = self.show_main_menu()
            
            if choice == "1":
                url = self.get_website_url()
                self.run_download(url)
            elif choice == "2":
                self.download_from_csv()
            elif choice == "3":
                self.browse_downloaded_files()
            elif choice == "4":
                self.show_settings()
            elif choice in ["5", "q", "quit", "exit"]:
                self.clear_screen()
                self.console.print(Panel(
                    "[bold cyan]👋 Thank you for using Website Downloader![/bold cyan]\n\n"
                    "[white]Your downloaded content is saved in:[/white]\n"
                                    f"• [cyan]Downloads:[/cyan] output/\n\n"
                    "[dim]Have a great day![/dim]",
                    box=box.ROUNDED,
                    style="green"
                ))
                break
            else:
                self.console.print("[red]❌ Invalid choice. Please select 1-5.[/red]")
                self.console.input("[dim]Press Enter to continue...[/dim]")

def main():
    """Main entry point"""
    try:
        app = WebsiteDownloaderApp()
        app.run()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
