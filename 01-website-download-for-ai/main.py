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

Author: Jaroslaw Tabor with the help ofAI Assistant
License: MIT
"""

import os
import sys
import json
from pathlib import Path
from urllib.parse import urlparse

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import box
from colorama import init

from website_downloader import WebsiteDownloader
from file_browser import FileBrowser
from system_analyzer import SystemAnalyzer
from ai_consolidator import AIConsolidator

# Try to import QR code generator
try:
    from qr_generator import TerminalQRGenerator, show_support_qr, create_support_panel
    HAS_QR_SUPPORT = True
except ImportError:
    HAS_QR_SUPPORT = False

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
        self.system_analyzer = SystemAnalyzer(self.console)
        self.ai_consolidator = AIConsolidator()
        
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
    def show_welcome(self):
        """Display welcome screen with application info"""
        self.clear_screen()
        
        welcome_text = """[bold cyan]🧠 AI-Ready Website Downloader[/bold cyan]
        
[bold yellow]⭐ The Only Website Downloader That Creates AI-Optimized Files![/bold yellow]

[bold green]🧠 Unique AI Features:[/bold green]
• [cyan]XML Format[/cyan] - Perfect for Claude & NotebookLM with inline AI commands
• [cyan]JSON-LD Format[/cyan] - Ideal for Gemini Pro & GPT models with structured data
• [cyan]Enhanced Markdown[/cyan] - Great for Grok & general AI tools with annotations
• [yellow]Smart Structure Preservation[/yellow] - Complete website hierarchy maintained

[bold]Professional Features:[/bold]
• 🌐 Complete website downloads with intelligent discovery
• 🗺️ Auto-detects sitemaps, WordPress, and technology stacks
• ⚡ Auto-optimized performance based on your system resources
• 🛡️ Safe deployment with enhanced cleaning and dry-run options

[bold]AI-Ready Output Formats:[/bold]
1. [cyan]AI-Optimized Files[/cyan] - Single files ready for any AI model ⭐
2. [cyan]Static HTML[/cyan] - Perfect for offline browsing  
3. [cyan]Standard Markdown[/cyan] - Clean text conversion
4. [cyan]Technology Analysis[/cyan] - Comprehensive website profiling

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
        
        # Show QR code support screen as a separate step
        if HAS_QR_SUPPORT:
            try:
                self.clear_screen()
                show_support_qr("compact")
                self.console.input()
            except Exception as e:
                pass  # Silently fail if QR generation fails
        
    def get_website_url(self) -> str | None:
        """Get website URL from user with validation, returns None if user wants to go back"""
        while True:
            self.clear_screen()
            self.console.print(Panel(
                "[bold cyan]🌐 Website URL Input[/bold cyan]\n\n"
                "[white]Enter the URL of the website you want to download.[/white]\n"
                "[dim]The downloader will follow all links within the same domain.[/dim]\n\n"
                "[yellow]💡 Tip:[/yellow] Type [bold]'back'[/bold] or [bold]'menu'[/bold] to return to main menu",
                box=box.ROUNDED,
                style="cyan"
            ))
            
            url = self.console.input("\n[cyan]🎯 Website URL:[/cyan] ").strip()
            
            if not url:
                self.console.print("[red]❌ Please enter a URL![/red]")
                self.console.input("[dim]Press Enter to try again...[/dim]")
                continue
                
            # Check for back navigation
            if url.lower() in ['back', 'menu', 'return', 'main']:
                return None  # Signal to return to main menu
                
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
                
                # Show QR code during error pause
                if HAS_QR_SUPPORT:
                    try:
                        self.console.print()
                        show_support_qr("compact")
                        self.console.print()
                    except Exception:
                        pass
                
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
        
        # Show QR code in main menu for easy access
        if HAS_QR_SUPPORT:
            try:
                self.console.print()
                show_support_qr("compact")
            except Exception:
                pass
        
        return self.console.input("\n[cyan]🎯 Your choice:[/cyan] ").strip()
        
    def show_settings(self):
        """Display interactive application settings"""
        # First show initial calculation animation screen
        self.system_analyzer.show_calculation_animation()
        
        while True:
            self.clear_screen()
            
            # Create settings table with live calculations
            table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
            table.add_column("Setting", style="cyan", width=25)
            table.add_column("Current Value", style="white", width=20)
            table.add_column("Live/Auto Value", style="green", width=20)
            table.add_column("Description", style="dim", width=25)
            
            # Get live calculation for comparison
            live_workers = self.downloader._calculate_optimal_workers()
            env_setting = os.getenv('MAX_CONCURRENT_DOWNLOADS', 'auto').strip().lower()
            
            settings = [
                ("User Agent", self.downloader.user_agent[:20] + "...", "", "Browser identification"),
                ("Request Delay", f"{self.downloader.request_delay}s", "", "Delay between requests"),
                ("Max Retries", str(self.downloader.max_retries), "", "Failed request retries"),
                ("Timeout", f"{self.downloader.timeout}s", "", "Request timeout"),
                ("Max Pages", str(self.downloader.max_pages), "", "Maximum pages to download"),
                ("Concurrent Workers", 
                 f"{self.downloader.max_concurrent_downloads}" + (f" ({env_setting})" if env_setting != 'auto' else ""),
                 f"{live_workers} (auto)", 
                 "Parallel download workers"),
                ("Static Output", (self.downloader.static_output_dir or "output/")[:15] + "...", "", "HTML files directory"),
                ("Markdown Output", (self.downloader.markdown_output_dir or "output/")[:15] + "...", "", "Markdown files directory")
            ]
            
            for setting, current, live, description in settings:
                table.add_row(setting, current, live, description)
                
            panel = Panel(
                table,
                title="[bold]⚙️  Interactive Application Settings[/bold]",
                box=box.ROUNDED,
                style="cyan"
            )
            
            self.console.print(panel)
            
            # Show options
            self.console.print("\n[bold cyan]Settings Options:[/bold cyan]")
            self.console.print("1. 🔄 [cyan]Recalculate concurrency (live calculation)[/cyan]")
            self.console.print("2. ⚙️  [yellow]Manual concurrency override (modify with caution)[/yellow]")
            self.console.print("3. 📊 [magenta]Configure download limits (pages & file size)[/magenta]")
            self.console.print("4. 🌐 [blue]Configure user agent & request settings[/blue]")
            self.console.print("5. 📄 [dim]View .env file location[/dim]")
            self.console.print("6. ↩️  [green]Return to main menu[/green]")
            
            # Show text-only support message instead of QR code
            self.console.print("\n[bold yellow]☕ Support this project:[/bold yellow]")
            self.console.print("[cyan]🌐 https://buycoffee.to/ai-tools[/cyan]")
            self.console.print("[dim]Help keep this tool free and awesome![/dim]")
            
            choice = self.console.input("\n[cyan]🎯 Your choice:[/cyan] ").strip()
            
            if choice == "1":
                self._recalculate_concurrency()
            elif choice == "2":
                self._manual_concurrency_override()
            elif choice == "3":
                self._configure_download_limits()
            elif choice == "4":
                self._configure_request_settings()
            elif choice == "5":
                self._show_env_info()
            elif choice == "6":
                break
            else:
                self.console.print("[red]❌ Invalid choice. Please try again.[/red]")
                self.console.input("[dim]Press Enter to continue...[/dim]")
    
    def _recalculate_concurrency(self):
        """Recalculate and apply optimal concurrency settings"""
        # Show recalculation animation
        self.system_analyzer.show_recalculation_animation()
        
        self.clear_screen()
        self.console.print("\n[cyan]🔄 Recalculating optimal concurrency...[/cyan]")
        
        # Get detailed system info for display
        system_info = self.system_analyzer.get_system_info()
        
        logical_cores = system_info['logical_cores']
        physical_cores = system_info['physical_cores']
        available_memory_gb = system_info['available_memory_gb']
        cpu_percent = system_info['cpu_percent']
        
        # Show analysis
        analysis_table = Table(box=box.MINIMAL, show_header=False)
        analysis_table.add_column("Metric", style="cyan", width=20)
        analysis_table.add_column("Value", style="white", width=15)
        analysis_table.add_column("Impact", style="dim", width=35)
        
        analysis_table.add_row("🖥️  Physical Cores", str(physical_cores), "Base calculation factor")
        analysis_table.add_row("⚡ Logical Cores", str(logical_cores), "Hyperthreading consideration")
        analysis_table.add_row("💾 Available Memory", f"{available_memory_gb:.1f}GB", "Memory limit check (~50MB per worker)")
        analysis_table.add_row("📊 Current CPU Load", f"{cpu_percent:.1f}%", "Load adjustment factor")
        analysis_table.add_row("🖱️  Platform", system_info['platform'], "OS-specific optimization")
        
        self.console.print(analysis_table)
        
        # Calculate and show result
        old_workers = self.downloader.max_concurrent_downloads
        new_workers = self.downloader._calculate_optimal_workers()
        
        self.console.print(f"\n[yellow]Current workers:[/yellow] {old_workers}")
        self.console.print(f"[green]Recommended workers:[/green] {new_workers}")
        
        if old_workers != new_workers:
            confirm = self.console.input(f"\n[cyan]Apply new setting ({new_workers} workers)? (y/n):[/cyan] ").strip().lower()
            if confirm in ['y', 'yes', '']:
                self.downloader.max_concurrent_downloads = new_workers
                self._save_setting('MAX_CONCURRENT_DOWNLOADS', str(new_workers))
                self.console.print("[green]✅ Concurrency updated and saved![/green]")
            else:
                self.console.print("[yellow]⚠️  No changes applied[/yellow]")
        else:
            self.console.print("[green]✅ Current setting is already optimal![/green]")
            
        self.console.input("\n[dim]Press Enter to continue...[/dim]")
    
    def _manual_concurrency_override(self):
        """Allow manual override of concurrency with warnings"""
        self.console.print("\n[yellow]⚠️  Manual Concurrency Override[/yellow]")
        self.console.print("[red]🚨 WARNING: Manual override can impact system performance![/red]")
        
        current = self.downloader.max_concurrent_downloads
        recommended = self.downloader._calculate_optimal_workers()
        
        self.console.print(f"\n[cyan]Current setting:[/cyan] {current} workers")
        self.console.print(f"[green]Recommended setting:[/green] {recommended} workers")
        
        self.console.print(f"\n[bold]Safety Guidelines:[/bold]")
        self.console.print("• [green]1-4 workers:[/green] Safe for any system")
        self.console.print("• [yellow]5-12 workers:[/yellow] Good for modern systems")
        self.console.print("• [orange]13-20 workers:[/orange] High-end systems only")
        self.console.print("• [red]21+ workers:[/red] Risk of system freeze!")
        
        try:
            new_value = self.console.input(f"\n[cyan]Enter new worker count (1-50, or 'cancel'):[/cyan] ").strip()
            
            if new_value.lower() == 'cancel':
                self.console.print("[yellow]Operation cancelled[/yellow]")
                self.console.input("\n[dim]Press Enter to continue...[/dim]")
                return
                
            new_workers = int(new_value)
            
            if not (1 <= new_workers <= 50):
                self.console.print("[red]❌ Value must be between 1 and 50[/red]")
                self.console.input("\n[dim]Press Enter to continue...[/dim]")
                return
            
            # Show warnings based on value
            if new_workers > recommended * 2:
                self.console.print(f"[red]🚨 DANGER: {new_workers} workers is {new_workers/recommended:.1f}x the recommended value![/red]")
                self.console.print("[red]This may freeze your machine or crash the application![/red]")
                confirm = self.console.input("[red]Are you ABSOLUTELY sure? Type 'OVERRIDE' to confirm:[/red] ")
                if confirm != 'OVERRIDE':
                    self.console.print("[yellow]Override cancelled for safety[/yellow]")
                    self.console.input("\n[dim]Press Enter to continue...[/dim]")
                    return
            elif new_workers > recommended * 1.5:
                self.console.print(f"[yellow]⚠️  WARNING: {new_workers} workers is above recommended ({recommended})[/yellow]")
                confirm = self.console.input("[yellow]Continue with override? (y/n):[/yellow] ").strip().lower()
                if confirm not in ['y', 'yes']:
                    self.console.print("[yellow]Override cancelled[/yellow]")
                    self.console.input("\n[dim]Press Enter to continue...[/dim]")
                    return
            
            # Apply the override
            self.downloader.max_concurrent_downloads = new_workers
            self._save_setting('MAX_CONCURRENT_DOWNLOADS', str(new_workers))
            self.console.print(f"[green]✅ Concurrency manually set to {new_workers} workers and saved![/green]")
            
        except ValueError:
            self.console.print("[red]❌ Invalid input. Please enter a number.[/red]")
        
        self.console.input("\n[dim]Press Enter to continue...[/dim]")
    
    def _show_env_info(self):
        """Show .env file information"""
        self.console.print("\n[cyan]📄 Environment Configuration[/cyan]")
        
        env_path = os.path.join(os.getcwd(), '.env')
        env_example_path = os.path.join(os.getcwd(), 'env.example')
        
        if os.path.exists(env_path):
            self.console.print(f"[green]✅ .env file found:[/green] {env_path}")
        else:
            self.console.print(f"[yellow]⚠️  .env file not found:[/yellow] {env_path}")
            self.console.print("[dim]Copy env.example to .env to customize settings[/dim]")
        
        if os.path.exists(env_example_path):
            self.console.print(f"[cyan]📋 Template file:[/cyan] {env_example_path}")
        
        self.console.print(f"\n[bold]To make permanent concurrency changes:[/bold]")
        self.console.print(f"1. Edit or create: [cyan]{env_path}[/cyan]")
        self.console.print(f"2. Add line: [yellow]MAX_CONCURRENT_DOWNLOADS=your_value[/yellow]")
        self.console.print(f"3. Use [yellow]auto[/yellow] for automatic calculation")
        self.console.print(f"4. Or use a specific number (e.g., [yellow]8[/yellow])")
        
        self.console.input("\n[dim]Press Enter to continue...[/dim]")
    
    def _configure_download_limits(self):
        """Configure max pages and max file size limits"""
        while True:
            self.clear_screen()
            
            # Show current values
            self.console.print(Panel(
                "[bold magenta]📊 Download Limits Configuration[/bold magenta]\n\n"
                "[white]Configure system limits to protect resources and ensure stability[/white]",
                box=box.ROUNDED,
                style="magenta"
            ))
            
            # Current settings table
            limits_table = Table(box=box.MINIMAL, show_header=True, header_style="bold cyan")
            limits_table.add_column("Setting", style="cyan", width=20)
            limits_table.add_column("Current Value", style="white", width=15)
            limits_table.add_column("Recommended Range", style="green", width=20)
            limits_table.add_column("Purpose", style="dim", width=25)
            
            limits_table.add_row("Max Pages", str(self.downloader.max_pages), "10-100", "Prevents endless crawling")
            limits_table.add_row("Max File Size", str(self.downloader.max_file_size), "1MB-10MB", "Avoids memory issues")
            
            self.console.print(limits_table)
            
            # Options
            self.console.print("\n[bold cyan]Configuration Options:[/bold cyan]")
            self.console.print("1. 📄 [cyan]Configure Max Pages[/cyan]")
            self.console.print("2. 📁 [yellow]Configure Max File Size[/yellow]")
            self.console.print("3. ↩️  [green]Back to settings[/green]")
            
            choice = self.console.input("\n[cyan]🎯 Your choice:[/cyan] ").strip()
            
            if choice == "1":
                self._configure_max_pages()
            elif choice == "2":
                self._configure_max_file_size()
            elif choice == "3":
                break
            else:
                self.console.print("[red]❌ Invalid choice. Please try again.[/red]")
                self.console.input("[dim]Press Enter to continue...[/dim]")
    
    def _configure_max_pages(self):
        """Configure maximum pages setting with best practices"""
        self.console.print("\n[cyan]📄 Max Pages Configuration[/cyan]")
        
        # Best practices explanation
        best_practices = Panel(
            "[bold yellow]📚 Best Practices & Recommendations[/bold yellow]\n\n"
            "[green]Small Sites (1-10 pages):[/green] Set to 25-50 pages\n"
            "• Perfect for company websites, portfolios\n"
            "• Fast downloads, minimal resource usage\n\n"
            "[yellow]Medium Sites (10-100 pages):[/yellow] Set to 100-300 pages\n"
            "• Good for blogs, documentation sites\n"
            "• Balanced performance and coverage\n\n"
            "[orange]Large Sites (100+ pages):[/orange] Set to 500-1000 pages\n"
            "• For news sites, large e-commerce\n"
            "• Requires careful monitoring\n\n"
            "[red]Enterprise Sites:[/red] Use CSV export for selective download\n"
            "• Sites with 1000+ pages should use CSV workflow\n"
            "• Allows targeted content selection",
            box=box.ROUNDED,
            style="blue"
        )
        self.console.print(best_practices)
        
        current_value = self.downloader.max_pages
        self.console.print(f"\n[yellow]Current setting:[/yellow] {current_value} pages")
        
        try:
            new_value = self.console.input(f"\n[cyan]Enter new max pages (10-2000, or 'cancel'):[/cyan] ").strip()
            
            if new_value.lower() == 'cancel':
                self.console.print("[yellow]Configuration cancelled[/yellow]")
                self.console.input("\n[dim]Press Enter to continue...[/dim]")
                return
                
            new_pages = int(new_value)
            
            if not (10 <= new_pages <= 2000):
                self.console.print("[red]❌ Value must be between 10 and 2000[/red]")
                self.console.input("\n[dim]Press Enter to continue...[/dim]")
                return
            
            # Show recommendations based on value
            if new_pages > 1000:
                self.console.print(f"[red]⚠️  {new_pages} pages is very high - consider CSV export for large sites[/red]")
            elif new_pages > 500:
                self.console.print(f"[yellow]⚠️  {new_pages} pages may take significant time and resources[/yellow]")
            else:
                self.console.print(f"[green]✅ {new_pages} pages is a reasonable limit[/green]")
            
            confirm = self.console.input(f"\n[cyan]Apply new setting ({new_pages} pages)? (y/n):[/cyan] ").strip().lower()
            if confirm in ['y', 'yes', '']:
                self.downloader.max_pages = new_pages
                self._save_setting('MAX_PAGES', str(new_pages))
                self.console.print("[green]✅ Max pages updated and saved![/green]")
            else:
                self.console.print("[yellow]⚠️  No changes applied[/yellow]")
                
        except ValueError:
            self.console.print("[red]❌ Invalid input. Please enter a number.[/red]")
        
        self.console.input("\n[dim]Press Enter to continue...[/dim]")
    
    def _configure_max_file_size(self):
        """Configure maximum file size setting with best practices"""
        self.console.print("\n[yellow]📁 Max File Size Configuration[/yellow]")
        
        # Best practices explanation
        best_practices = Panel(
            "[bold yellow]📚 File Size Best Practices[/bold yellow]\n\n"
            "[green]Small Files (1MB-2MB):[/green] Conservative, safe approach\n"
            "• Protects against memory issues\n"
            "• Good for low-spec systems\n"
            "• Skips large media files\n\n"
            "[yellow]Medium Files (3MB-5MB):[/yellow] Balanced approach (Recommended)\n"
            "• Captures most web content\n"
            "• Includes images and documents\n"
            "• Good performance on modern systems\n\n"
            "[orange]Large Files (6MB-10MB):[/orange] Comprehensive download\n"
            "• Includes high-res images, videos\n"
            "• Requires sufficient RAM\n"
            "• May slow down processing\n\n"
            "[red]Very Large (10MB+):[/red] Use with extreme caution\n"
            "• Risk of memory exhaustion\n"
            "• Very slow processing\n"
            "• Only for specific use cases",
            box=box.ROUNDED,
            style="blue"
        )
        self.console.print(best_practices)
        
        current_value = self.downloader.max_file_size
        self.console.print(f"\n[yellow]Current setting:[/yellow] {current_value}")
        
        try:
            new_value = self.console.input(f"\n[cyan]Enter new max file size (e.g., '5MB', '512KB', or 'cancel'):[/cyan] ").strip()
            
            if new_value.lower() == 'cancel':
                self.console.print("[yellow]Configuration cancelled[/yellow]")
                self.console.input("\n[dim]Press Enter to continue...[/dim]")
                return
            
            # Parse file size
            if not self._validate_file_size(new_value):
                self.console.print("[red]❌ Invalid format. Use formats like: 1MB, 5MB, 512KB, 2GB[/red]")
                self.console.input("\n[dim]Press Enter to continue...[/dim]")
                return
            
            # Convert to bytes for comparison
            size_bytes = self._parse_file_size_to_bytes(new_value)
            
            # Show recommendations
            if size_bytes > 10 * 1024 * 1024:  # > 10MB
                self.console.print(f"[red]⚠️  {new_value} is very large - may cause memory issues[/red]")
            elif size_bytes > 5 * 1024 * 1024:  # > 5MB
                self.console.print(f"[yellow]⚠️  {new_value} is above recommended range[/yellow]")
            else:
                self.console.print(f"[green]✅ {new_value} is within recommended range[/green]")
            
            confirm = self.console.input(f"\n[cyan]Apply new setting ({new_value})? (y/n):[/cyan] ").strip().lower()
            if confirm in ['y', 'yes', '']:
                self.downloader.max_file_size = new_value
                self._save_setting('MAX_FILE_SIZE', new_value)
                self.console.print("[green]✅ Max file size updated and saved![/green]")
            else:
                self.console.print("[yellow]⚠️  No changes applied[/yellow]")
                
        except Exception as e:
            self.console.print(f"[red]❌ Error: {e}[/red]")
        
        self.console.input("\n[dim]Press Enter to continue...[/dim]")
    
    def _configure_request_settings(self):
        """Configure user agent and request settings"""
        while True:
            self.clear_screen()
            
            # Show current values
            self.console.print(Panel(
                "[bold blue]🌐 Request Settings Configuration[/bold blue]\n\n"
                "[white]Configure how the downloader behaves when making requests[/white]",
                box=box.ROUNDED,
                style="blue"
            ))
            
            # Current settings table
            settings_table = Table(box=box.MINIMAL, show_header=True, header_style="bold cyan")
            settings_table.add_column("Setting", style="cyan", width=20)
            settings_table.add_column("Current Value", style="white", width=40)
            settings_table.add_column("Recommended", style="green", width=15)
            
            settings_table.add_row("User Agent", self.downloader.user_agent[:35] + "...", "Browser-like")
            settings_table.add_row("Request Delay", f"{self.downloader.request_delay}s", "1-2s")
            settings_table.add_row("Timeout", f"{self.downloader.timeout}s", "30s")
            
            self.console.print(settings_table)
            
            # Options
            self.console.print("\n[bold cyan]Configuration Options:[/bold cyan]")
            self.console.print("1. 🖥️  [cyan]Configure User Agent[/cyan]")
            self.console.print("2. ⏱️  [yellow]Configure Request Delay[/yellow]")
            self.console.print("3. ⏰ [orange]Configure Timeout[/orange]")
            self.console.print("4. ↩️  [green]Back to settings[/green]")
            
            choice = self.console.input("\n[cyan]🎯 Your choice:[/cyan] ").strip()
            
            if choice == "1":
                self._configure_user_agent()
            elif choice == "2":
                self._configure_request_delay()
            elif choice == "3":
                self._configure_timeout()
            elif choice == "4":
                break
            else:
                self.console.print("[red]❌ Invalid choice. Please try again.[/red]")
                self.console.input("[dim]Press Enter to continue...[/dim]")
    
    def _configure_user_agent(self):
        """Configure user agent with predefined options or custom"""
        self.console.print("\n[cyan]🖥️  User Agent Configuration[/cyan]")
        
        # Load user agents from JSON file
        user_agents = self._load_user_agents()
        
        # Show options
        ua_panel = Panel(
            "[bold yellow]🌐 User Agent Options[/bold yellow]\n\n"
            "[green]Why User Agents Matter:[/green]\n"
            "• Websites serve different content to different browsers\n"
            "• Some sites block requests with generic/bot user agents\n"
            "• Proper user agents improve download success rates\n\n"
            "[yellow]Choose a realistic user agent for better compatibility:[/yellow]",
            box=box.ROUNDED,
            style="blue"
        )
        self.console.print(ua_panel)
        
        # Group by category for better organization
        desktop_agents = {k: v for k, v in user_agents.items() if v.get('category') == 'desktop'}
        mobile_agents = {k: v for k, v in user_agents.items() if v.get('category') == 'mobile'}
        tablet_agents = {k: v for k, v in user_agents.items() if v.get('category') == 'tablet'}
        
        option_num = 1
        option_map = {}
        
        # Display desktop options
        if desktop_agents:
            self.console.print(f"\n[bold yellow]🖥️ Desktop Browsers:[/bold yellow]")
            for key, ua_info in desktop_agents.items():
                self.console.print(f"[cyan]{option_num}.[/cyan] [white]{ua_info['name']}[/white]")
                self.console.print(f"   [dim]{ua_info['description']}[/dim]")
                self.console.print(f"   [dim]{ua_info['ua'][:80]}...[/dim]")
                option_map[str(option_num)] = (key, ua_info)
                option_num += 1
        
        # Display mobile options  
        if mobile_agents:
            self.console.print(f"\n[bold yellow]📱 Mobile Browsers:[/bold yellow]")
            for key, ua_info in mobile_agents.items():
                self.console.print(f"[cyan]{option_num}.[/cyan] [white]{ua_info['name']}[/white]")
                self.console.print(f"   [dim]{ua_info['description']}[/dim]")
                self.console.print(f"   [dim]{ua_info['ua'][:80]}...[/dim]")
                option_map[str(option_num)] = (key, ua_info)
                option_num += 1
        
        # Display tablet options
        if tablet_agents:
            self.console.print(f"\n[bold yellow]📊 Tablet Browsers:[/bold yellow]")
            for key, ua_info in tablet_agents.items():
                self.console.print(f"[cyan]{option_num}.[/cyan] [white]{ua_info['name']}[/white]")
                self.console.print(f"   [dim]{ua_info['description']}[/dim]")
                self.console.print(f"   [dim]{ua_info['ua'][:80]}...[/dim]")
                option_map[str(option_num)] = (key, ua_info)
                option_num += 1
        
        custom_option = str(option_num)
        cancel_option = str(option_num + 1)
        
        self.console.print(f"\n[cyan]{custom_option}.[/cyan] [white]Custom User Agent[/white]")
        self.console.print(f"   [dim]Paste your own user agent string[/dim]")
        
        self.console.print(f"\n[cyan]{cancel_option}.[/cyan] [white]Cancel[/white]")
        
        choice = self.console.input(f"\n[cyan]🎯 Select option (1-{cancel_option}):[/cyan] ").strip()
        
        if choice in option_map:
            key, selected = option_map[choice]
            self.console.print(f"\n[green]Selected:[/green] {selected['name']}")
            self.console.print(f"[dim]Platform:[/dim] {selected.get('platform', 'Unknown')}")
            confirm = self.console.input(f"[cyan]Apply this user agent? (y/n):[/cyan] ").strip().lower()
            
            if confirm in ['y', 'yes', '']:
                self.downloader.user_agent = selected['ua']
                self.downloader.session.headers.update({'User-Agent': selected['ua']})
                self._save_setting('USER_AGENT', selected['ua'])
                self.console.print("[green]✅ User agent updated and saved![/green]")
        
        elif choice == custom_option:
            custom_ua = self.console.input(f"\n[cyan]Enter custom user agent:[/cyan] ").strip()
            if custom_ua:
                self.console.print(f"\n[yellow]Custom User Agent:[/yellow] {custom_ua[:60]}...")
                confirm = self.console.input(f"[cyan]Apply this user agent? (y/n):[/cyan] ").strip().lower()
                
                if confirm in ['y', 'yes', '']:
                    self.downloader.user_agent = custom_ua
                    self.downloader.session.headers.update({'User-Agent': custom_ua})
                    self._save_setting('USER_AGENT', custom_ua)
                    self.console.print("[green]✅ Custom user agent applied and saved![/green]")
        
        elif choice == cancel_option:
            self.console.print("[yellow]Configuration cancelled[/yellow]")
        
        else:
            self.console.print("[red]❌ Invalid choice[/red]")
        
        self.console.input("\n[dim]Press Enter to continue...[/dim]")
    
    def _load_user_agents(self):
        """Load user agents from JSON configuration file"""
        import json
        import os
        
        user_agents_file = os.path.join(os.path.dirname(__file__), 'user_agents.json')
        
        try:
            with open(user_agents_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('user_agents', {})
        except (FileNotFoundError, json.JSONDecodeError) as e:
            self.console.print(f"[yellow]⚠️ Warning: Could not load user_agents.json: {e}[/yellow]")
            self.console.print("[yellow]Using fallback user agents...[/yellow]")
            
            # Fallback user agents if file is missing or corrupted
            return {
                "macbook_fallback": {
                    "name": "MacBook (Safari)",
                    "ua": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.6 Safari/605.1.15",
                    "description": "Fallback macOS user agent",
                    "category": "desktop",
                    "platform": "macOS"
                },
                "windows_fallback": {
                    "name": "Windows (Chrome)",
                    "ua": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "description": "Fallback Windows user agent",
                    "category": "desktop", 
                    "platform": "Windows"
                }
            }
    
    def _configure_request_delay(self):
        """Configure request delay with best practices"""
        self.console.print("\n[yellow]⏱️  Request Delay Configuration[/yellow]")
        
        # Best practices explanation
        delay_panel = Panel(
            "[bold yellow]⏱️  Request Delay Best Practices[/bold yellow]\n\n"
            "[green]0.5-1.0 seconds:[/green] Aggressive but usually acceptable\n"
            "• Fast downloads but may trigger rate limiting\n"
            "• Good for small personal sites\n\n"
            "[yellow]1.0-2.0 seconds:[/yellow] Balanced approach (Recommended)\n"
            "• Respectful to server resources\n"
            "• Rarely triggers anti-bot measures\n"
            "• Good for most websites\n\n"
            "[orange]2.0-5.0 seconds:[/orange] Conservative approach\n"
            "• Very respectful crawling\n"
            "• Good for large or strict websites\n"
            "• Slower but safer\n\n"
            "[red]5.0+ seconds:[/red] Extremely cautious\n"
            "• Use for sensitive or protected sites\n"
            "• Very slow but minimal detection risk",
            box=box.ROUNDED,
            style="blue"
        )
        self.console.print(delay_panel)
        
        current_delay = self.downloader.request_delay
        self.console.print(f"\n[yellow]Current delay:[/yellow] {current_delay}s")
        
        try:
            new_value = self.console.input(f"\n[cyan]Enter new request delay in seconds (0.1-10.0, or 'cancel'):[/cyan] ").strip()
            
            if new_value.lower() == 'cancel':
                self.console.print("[yellow]Configuration cancelled[/yellow]")
                self.console.input("\n[dim]Press Enter to continue...[/dim]")
                return
                
            new_delay = float(new_value)
            
            if not (0.1 <= new_delay <= 10.0):
                self.console.print("[red]❌ Value must be between 0.1 and 10.0 seconds[/red]")
                self.console.input("\n[dim]Press Enter to continue...[/dim]")
                return
            
            # Show recommendations
            if new_delay < 1.0:
                self.console.print(f"[yellow]⚠️  {new_delay}s is aggressive - may trigger rate limiting[/yellow]")
            elif new_delay > 3.0:
                self.console.print(f"[yellow]ℹ️  {new_delay}s is very conservative - downloads will be slower[/yellow]")
            else:
                self.console.print(f"[green]✅ {new_delay}s is a good balance[/green]")
            
            confirm = self.console.input(f"\n[cyan]Apply new delay ({new_delay}s)? (y/n):[/cyan] ").strip().lower()
            if confirm in ['y', 'yes', '']:
                self.downloader.request_delay = new_delay
                self._save_setting('REQUEST_DELAY', str(new_delay))
                self.console.print("[green]✅ Request delay updated and saved![/green]")
            else:
                self.console.print("[yellow]⚠️  No changes applied[/yellow]")
                
        except ValueError:
            self.console.print("[red]❌ Invalid input. Please enter a decimal number.[/red]")
        
        self.console.input("\n[dim]Press Enter to continue...[/dim]")
    
    def _configure_timeout(self):
        """Configure timeout with best practices"""
        self.console.print("\n[orange]⏰ Timeout Configuration[/orange]")
        
        # Best practices explanation
        timeout_panel = Panel(
            "[bold yellow]⏰ Timeout Best Practices[/bold yellow]\n\n"
            "[green]10-20 seconds:[/green] Aggressive timeout\n"
            "• Faster failure detection\n"
            "• May miss slow-loading pages\n"
            "• Good for fast, reliable networks\n\n"
            "[yellow]20-30 seconds:[/yellow] Balanced timeout (Recommended)\n"
            "• Good balance of speed and reliability\n"
            "• Handles most network conditions\n"
            "• Standard web browser timeout range\n\n"
            "[orange]30-60 seconds:[/orange] Patient timeout\n"
            "• Accommodates slow servers\n"
            "• Good for unreliable networks\n"
            "• Less likely to miss content\n\n"
            "[red]60+ seconds:[/red] Very patient\n"
            "• For extremely slow connections\n"
            "• May indicate network issues\n"
            "• Consider if this is necessary",
            box=box.ROUNDED,
            style="blue"
        )
        self.console.print(timeout_panel)
        
        current_timeout = self.downloader.timeout
        self.console.print(f"\n[yellow]Current timeout:[/yellow] {current_timeout}s")
        
        try:
            new_value = self.console.input(f"\n[cyan]Enter new timeout in seconds (5-120, or 'cancel'):[/cyan] ").strip()
            
            if new_value.lower() == 'cancel':
                self.console.print("[yellow]Configuration cancelled[/yellow]")
                self.console.input("\n[dim]Press Enter to continue...[/dim]")
                return
                
            new_timeout = int(new_value)
            
            if not (5 <= new_timeout <= 120):
                self.console.print("[red]❌ Value must be between 5 and 120 seconds[/red]")
                self.console.input("\n[dim]Press Enter to continue...[/dim]")
                return
            
            # Show recommendations
            if new_timeout < 20:
                self.console.print(f"[yellow]⚠️  {new_timeout}s may be too short for slow websites[/yellow]")
            elif new_timeout > 60:
                self.console.print(f"[yellow]ℹ️  {new_timeout}s is very patient - consider if necessary[/yellow]")
            else:
                self.console.print(f"[green]✅ {new_timeout}s is a good timeout value[/green]")
            
            confirm = self.console.input(f"\n[cyan]Apply new timeout ({new_timeout}s)? (y/n):[/cyan] ").strip().lower()
            if confirm in ['y', 'yes', '']:
                self.downloader.timeout = new_timeout
                self._save_setting('TIMEOUT', str(new_timeout))
                self.console.print("[green]✅ Timeout updated and saved![/green]")
            else:
                self.console.print("[yellow]⚠️  No changes applied[/yellow]")
                
        except ValueError:
            self.console.print("[red]❌ Invalid input. Please enter a whole number.[/red]")
        
        self.console.input("\n[dim]Press Enter to continue...[/dim]")
    
    def _validate_file_size(self, size_str):
        """Validate file size format"""
        import re
        pattern = r'^(\d+(?:\.\d+)?)(KB|MB|GB)$'
        return bool(re.match(pattern, size_str.upper()))
    
    def _parse_file_size_to_bytes(self, size_str):
        """Convert file size string to bytes"""
        import re
        match = re.match(r'^(\d+(?:\.\d+)?)(KB|MB|GB)$', size_str.upper())
        if not match:
            raise ValueError("Invalid file size format")
        
        value = float(match.group(1))
        unit = match.group(2)
        
        multipliers = {'KB': 1024, 'MB': 1024**2, 'GB': 1024**3}
        return int(value * multipliers[unit])
    
    def _save_setting(self, key, value):
        """Save a setting to the .env file, creating it if it doesn't exist"""
        import os
        from pathlib import Path
        
        env_file = Path('.env')
        
        # Read existing .env file or create new content
        if env_file.exists():
            with open(env_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        else:
            lines = []
        
        # Find and update existing setting or add new one
        setting_found = False
        for i, line in enumerate(lines):
            if line.strip().startswith(f'{key}='):
                lines[i] = f'{key}={value}\n'
                setting_found = True
                break
        
        if not setting_found:
            # Add new setting
            lines.append(f'{key}={value}\n')
        
        # Write back to .env file
        try:
            with open(env_file, 'w', encoding='utf-8') as f:
                f.writelines(lines)
        except Exception as e:
            self.console.print(f"[yellow]⚠️ Warning: Could not save setting to .env file: {e}[/yellow]")
    
    def _get_current_env_value(self, key, default=None):
        """Get the current value from environment or .env file"""
        import os
        return os.getenv(key, default)
    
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
        
        # Show QR code during file browser pause
        if HAS_QR_SUPPORT:
            try:
                self.console.print()
                show_support_qr("compact")
                self.console.print()
            except Exception:
                pass
            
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
        """Download pages from a CSV file using file browser with AI options"""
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
        
        # Load and analyze URLs from CSV
        urls_to_download = self.downloader.load_urls_from_csv(selected_file)
        if not urls_to_download:
            self.console.print("[red]❌ No valid URLs found in CSV file![/red]")
            self.console.input("[dim]Press Enter to continue...[/dim]")
            return
        
        self.console.print(f"\n[green]✅ Found {len(urls_to_download)} URLs to process[/green]")
        
        # Present user with options for CSV processing
        self.console.print("\n[bold]What would you like to do?[/bold]")
        self.console.print("   [cyan]1.[/cyan] Download website (full crawl)")
        self.console.print("   [cyan]2.[/cyan] Download AI-optimized file")
        self.console.print("   [cyan]3.[/cyan] Cancel")
        
        choice = self.console.input("\n[cyan]🎯 Your choice (1-3):[/cyan] ").strip()
        
        try:
            if choice == "1":
                # Execute CSV download
                self.console.print(f"\n[green]✅ Selected CSV file:[/green] {selected_file}")
                report = self.downloader.crawl_from_csv(selected_file)
                
                if 'error' in report:
                    self.console.print(f"[red]❌ Error: {report['error']}[/red]")
                else:
                    # Show summary
                    self.downloader.show_download_summary(report)
                    
            elif choice == "2":
                # Generate AI-optimized files from ALL CSV URLs
                self.console.print(f"\n[bold green]Generating AI-optimized file for {len(urls_to_download)} URLs[/bold green]")
                
                # Get domain from first URL
                from urllib.parse import urlparse
                base_domain = urlparse(urls_to_download[0]).netloc
                
                # Create report for full AI generation
                ai_report = {
                    'base_domain': base_domain,
                    'start_url': urls_to_download[0],
                    'total_pages': len(urls_to_download),
                    'successful_downloads': 0,
                    'failed_urls': 0,
                    'sitemap_urls_found': 0,
                    'is_wordpress': False,
                    'wordpress_info': {},
                    'base_output_dir': self.downloader.create_output_directories(base_domain)[0],
                    'downloaded_files': []
                }
                
                # Process CSV URLs + expand via link crawling for comprehensive AI optimization! 🚀
                self.console.print("[cyan]Processing CSV URLs with full crawling expansion for comprehensive AI optimization...[/cyan]")
                failed_count = 0
                
                from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
                from concurrent.futures import ThreadPoolExecutor, as_completed
                
                # Track all URLs to visit (will grow as we discover new links!)
                urls_queue = list(urls_to_download)
                processed_urls = set()
                all_discovered_links = set()
                
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    BarColumn(),
                    TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                    console=self.console
                ) as progress:
                    # Start with CSV URLs, but this will grow!
                    task = progress.add_task("🧠 CSV AI optimization with full crawl expansion...", total=len(urls_queue))
                    
                    while urls_queue and len(processed_urls) < self.downloader.max_pages:
                        # Get next batch of URLs to process (respect max_pages limit)
                        batch_size = min(len(urls_queue), self.downloader.max_pages - len(processed_urls))
                        current_batch = urls_queue[:batch_size]
                        urls_queue = urls_queue[batch_size:]  # Remove processed URLs from queue
                        
                        if not current_batch:
                            break
                        
                        # Process current batch concurrently
                        with ThreadPoolExecutor(max_workers=self.downloader.max_concurrent_downloads) as executor:
                            future_to_url = {
                                executor.submit(self.downloader._ai_download_page_worker, url, base_domain): url 
                                for url in current_batch
                            }
                            
                            batch_new_links = set()
                            
                            # Process completed downloads as they finish
                            for future in as_completed(future_to_url):
                                url = future_to_url[future]
                                processed_urls.add(url)  # Mark as processed
                                
                                try:
                                    result = future.result()
                                    
                                    if result['success']:
                                        ai_report['downloaded_files'].append({
                                            'url': result['url'],
                                            'markdown_path': result['markdown_path'],
                                            'size': result['size']
                                        })
                                        ai_report['successful_downloads'] += 1
                                        
                                        # Collect newly discovered links for expansion!
                                        new_links = result.get('new_links', set())
                                        batch_new_links.update(new_links)
                                        all_discovered_links.update(new_links)
                                    else:
                                        failed_count += 1
                                        ai_report['failed_urls'] += 1
                                        
                                except Exception as e:
                                    self.console.print(f"[red]❌ Failed to process {url}: {e}[/red]")
                                    failed_count += 1
                                    ai_report['failed_urls'] += 1
                                
                                # Update progress
                                progress.advance(task)
                            
                            # Add newly discovered links to queue (if not already processed/queued)
                            new_urls_to_add = []
                            for link in batch_new_links:
                                if (link not in processed_urls and 
                                    link not in urls_queue and
                                    len(processed_urls) + len(urls_queue) + len(new_urls_to_add) < self.downloader.max_pages):
                                    new_urls_to_add.append(link)
                            
                            if new_urls_to_add:
                                urls_queue.extend(new_urls_to_add)
                                # Update progress total to reflect newly discovered URLs
                                new_total = progress.tasks[task].total + len(new_urls_to_add)
                                progress.update(task, total=new_total)
                                self.console.print(f"[cyan]Discovered {len(new_urls_to_add)} new pages to crawl...[/cyan]")
                    
                    # Update final totals
                    ai_report['total_pages'] = len(processed_urls) 
                    ai_report['discovered_links_count'] = len(all_discovered_links)
                
                # Show comprehensive processing summary
                self.console.print(f"\n[green]✅ Processed {ai_report['successful_downloads']} URLs successfully[/green]")
                if failed_count > 0:
                    self.console.print(f"[yellow]⚠️  Failed to process {failed_count} URLs[/yellow]")
                
                # Show crawling expansion results
                initial_count = len(urls_to_download)  # Original CSV URLs
                final_count = ai_report['successful_downloads']
                expansion_count = final_count - initial_count
                
                self.console.print(f"[cyan]📊 CSV Crawling Summary:[/cyan]")
                self.console.print(f"   • Initial URLs (from CSV): {initial_count}")
                self.console.print(f"   • Additional URLs (link crawling): {expansion_count}")
                self.console.print(f"   • Total URLs processed: {final_count}")
                self.console.print(f"   • Total links discovered: {ai_report.get('discovered_links_count', 0)}")
                
                if expansion_count > 0:
                    self.console.print(f"[green]🎉 Link crawling discovered {expansion_count} additional pages beyond your CSV![/green]")
                else:
                    self.console.print(f"[yellow]ℹ️  No additional pages found via link crawling[/yellow]")
                
                # Generate AI files with proper error handling
                try:
                    generated_files = self.ai_consolidator.consolidate_website_content(ai_report)
                    
                    if generated_files:
                        self.console.print(f"\n[green]🎉 AI-optimized files generated successfully![/green]")
                        for format_type, file_path in generated_files.items():
                            self.console.print(f"   • [cyan]{format_type.upper()}:[/cyan] {file_path}")
                    else:
                        self.console.print(f"\n[yellow]⚠️  No AI files were generated[/yellow]")
                        
                except Exception as e:
                    self.console.print(f"\n[red]❌ AI file generation failed: {e}[/red]")
                    generated_files = {}
                
                # Wait for user interaction before returning to main menu
                self.console.input("\n[dim]Press Enter to continue...[/dim]")
                    
            elif choice == "3":
                self.console.print("[yellow]⚠️  CSV processing cancelled[/yellow]")
                return
            else:
                self.console.print("[red]❌ Invalid choice. Operation cancelled.[/red]")
                return
                    
        except KeyboardInterrupt:
            self.console.print("\n[yellow]⚠️  Download cancelled by user[/yellow]")
            
            # Show QR code during CSV cancellation pause
            if HAS_QR_SUPPORT:
                try:
                    self.console.print()
                    show_support_qr("compact")
                    self.console.print()
                except Exception:
                    pass
            
        except Exception as e:
            self.console.print(f"\n[red]❌ Operation failed: {e}[/red]")
            
            # Show QR code during CSV error pause
            if HAS_QR_SUPPORT:
                try:
                    self.console.print()
                    show_support_qr("compact")
                    self.console.print()
                except Exception:
                    pass
        
        self.console.input("\n[dim]Press Enter to continue...[/dim]")

            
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
            
            # Show QR code during download cancellation pause
            if HAS_QR_SUPPORT:
                try:
                    self.console.print()
                    show_support_qr("compact")
                    self.console.print()
                except Exception:
                    pass
            
            self.console.input("[dim]Press Enter to continue...[/dim]")
        except Exception as e:
            self.console.print(f"\n[red]❌ Download failed: {e}[/red]")
            
            # Show QR code during download error pause
            if HAS_QR_SUPPORT:
                try:
                    self.console.print()
                    show_support_qr("compact")
                    self.console.print()
                except Exception:
                    pass
            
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
                if url is not None:  # Only proceed if user didn't go back
                    self.run_download(url)
            elif choice == "2":
                self.download_from_csv()
            elif choice == "3":
                self.browse_downloaded_files()
            elif choice == "4":
                self.show_settings()
            elif choice in ["5", "q", "quit", "exit"]:
                self.clear_screen()
                
                # Clean exit message like initialization screen
                exit_text = """[bold cyan]👋 Thank you for using Website Downloader![/bold cyan]

[white]Your downloaded content is saved in:[/white]
• [cyan]Downloads:[/cyan] output/

[bold green]✨ This tool now creates AI-optimized files for:[/bold green]
• [cyan]NotebookLM[/cyan] (XML format)
• [cyan]Claude[/cyan] (XML with inline commands)  
• [cyan]Gemini Pro[/cyan] (JSON-LD structured data)
• [cyan]GPT models[/cyan] (JSON-LD format)
• [cyan]Grok[/cyan] (Enhanced Markdown)

[bold yellow]☕ Love this tool? Support the developer:[/bold yellow]
[cyan]🌐 https://buycoffee.to/ai-tools[/cyan]

[dim]Your support helps develop more AI integrations! ❤️[/dim]
[dim]Press Enter to continue...[/dim]"""

                panel = Panel(
                    exit_text,
                    box=box.DOUBLE,
                    expand=False,
                    style="green",
                    title="[bold]🕷️ AI-Ready Website Downloader[/bold]"
                )
                
                self.console.print(panel, justify="center")
                self.console.input()
                
                # Show QR code support screen as a separate step (like initialization)
                if HAS_QR_SUPPORT:
                    try:
                        self.clear_screen()
                        show_support_qr("compact")
                        self.console.input()
                    except Exception:
                        pass  # Silently fail if QR generation fails
                        
                break
            else:
                self.console.print("[red]❌ Invalid choice. Please select 1-5.[/red]")
                
                # Show QR code during invalid choice pause
                if HAS_QR_SUPPORT:
                    try:
                        self.console.print()
                        show_support_qr("compact")
                        self.console.print()
                    except Exception:
                        pass
                
                self.console.input("[dim]Press Enter to continue...[/dim]")

def main():
    """Main entry point"""
    try:
        app = WebsiteDownloaderApp()
        app.run()
    except KeyboardInterrupt:
        print("\n\n👋 Goodbye! Support: https://buycoffee.to/ai-tools")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
