#!/usr/bin/env python3
"""
Website Downloader - Download entire websites for static browsing and AI analysis

This script downloads all pages from a website (same domain only) and creates:
1. Static HTML files for browsing
2. Markdown files for AI parsing

Author: AI Assistant
License: MIT
"""

import os
import sys
import time
import re
import json
import xml.etree.ElementTree as ET
import csv
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote
from typing import Set, List, Dict, Optional, Tuple
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

import requests
from bs4 import BeautifulSoup
import html2text
from rich.console import Console
from rich.progress import Progress, TaskID, SpinnerColumn, TextColumn, BarColumn, DownloadColumn, TransferSpeedColumn, TimeRemainingColumn
from rich.panel import Panel
from rich.table import Table
from rich.layout import Layout
from rich.live import Live
from rich import box
from colorama import init, Fore, Back, Style
from pathvalidate import sanitize_filename
from dotenv import load_dotenv
import psutil

# Try to import QR code generator
try:
    from qr_generator import TerminalQRGenerator, create_support_panel
    HAS_QR_SUPPORT = True
except ImportError:
    HAS_QR_SUPPORT = False

# Initialize colorama for cross-platform color support
init()

# Load environment variables
load_dotenv()

class WebsiteDownloader:
    """Main website downloader class with interactive features"""
    
    def __init__(self):
        """Initialize the downloader with configuration"""
        self.console = Console()
        self.session = requests.Session()
        self.visited_urls: Set[str] = set()
        self.failed_urls: Set[str] = set()
        self.downloaded_files: List[Dict] = []
        self.sitemap_urls: Set[str] = set()
        self.crawled_urls: Set[str] = set()  # Track URLs discovered through crawling
        self.is_wordpress: bool = False
        self.wordpress_info: Dict = {}
        
        # Configuration from environment or defaults
        self.user_agent = os.getenv('USER_AGENT', 'Mozilla/5.0 (compatible; WebsiteDownloader/1.0)')
        self.request_delay = float(os.getenv('REQUEST_DELAY', '1'))
        self.max_retries = int(os.getenv('MAX_RETRIES', '3'))
        self.timeout = int(os.getenv('TIMEOUT', '30'))
        self.max_pages = int(os.getenv('MAX_PAGES', '50'))  # System limit
        self.max_file_size = os.getenv('MAX_FILE_SIZE', '5MB')  # System limit
        
        # Base output directory - will be set per session
        self.base_output_dir = None
        self.static_output_dir = None
        self.markdown_output_dir = None
        
        # Setup session headers
        self.session.headers.update({
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        
        # Setup basic logging (will be enhanced per session)
        self.logger = logging.getLogger(__name__)
        self.logger.setLevel(logging.INFO)
        
        # Concurrency settings (after logger is initialized)
        self.max_concurrent_downloads = self._get_concurrent_workers()
        self.download_stats = {
            'completed': 0,
            'failed': 0,
            'active_workers': 0,
            'total_bytes': 0,
            'start_time': None
        }
        self._stats_lock = threading.Lock()
        
        # Add console handler for immediate feedback
        if not self.logger.handlers:
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
        
        # HTML to Markdown converter setup
        self.html2text = html2text.HTML2Text()
        self.html2text.ignore_links = False
        self.html2text.ignore_images = False
        self.html2text.ignore_emphasis = False
        self.html2text.body_width = 0  # Don't wrap lines
        self.html2text.unicode_snob = True
        
    def _get_concurrent_workers(self) -> int:
        """Calculate optimal number of concurrent workers using best practices"""
        env_value = os.getenv('MAX_CONCURRENT_DOWNLOADS', 'auto').strip().lower()
        
        if env_value == 'auto':
            return self._calculate_optimal_workers()
        
        try:
            # Manual override from environment
            manual_workers = int(env_value)
            return max(1, min(manual_workers, 50))  # Safety bounds
        except ValueError:
            self.logger.warning(f"Invalid MAX_CONCURRENT_DOWNLOADS value: {env_value}, using auto")
            return self._calculate_optimal_workers()
    
    def _calculate_optimal_workers(self) -> int:
        """Calculate optimal workers using comprehensive system analysis"""
        try:
            # 1. Get system information
            logical_cores = psutil.cpu_count(logical=True) or os.cpu_count() or 4
            physical_cores = psutil.cpu_count(logical=False) or logical_cores // 2 or 2
            
            # 2. Check available memory
            memory = psutil.virtual_memory()
            available_memory_gb = memory.available / (1024**3)
            
            # 3. Check current system load
            cpu_percent = psutil.cpu_percent(interval=1)  # 1-second sample
            
            # 4. Platform-specific considerations
            platform_multiplier = self._get_platform_multiplier()
            
            # 5. I/O-bound task calculation (web downloads are highly I/O-bound)
            # Formula: (2 * cores) + 1 for I/O-bound tasks, but with constraints
            base_workers = min((2 * physical_cores) + 1, logical_cores)
            
            # 6. Memory constraint (assume ~50MB per worker for our use case)
            memory_limit = max(2, int(available_memory_gb * 1024 / 50))  # 50MB per worker
            
            # 7. System load adjustment
            load_factor = self._calculate_load_factor(cpu_percent)
            
            # 8. Apply all constraints
            optimal_workers = int(base_workers * platform_multiplier * load_factor)
            optimal_workers = min(optimal_workers, memory_limit)
            
            # 9. Final safety bounds
            optimal_workers = max(2, min(optimal_workers, 16))  # 2-16 range
            
            # 10. Log the decision for transparency
            self.logger.info(f"Worker calculation: cores={physical_cores}, memory={available_memory_gb:.1f}GB, "
                           f"cpu_load={cpu_percent:.1f}%, platform={sys.platform}, workers={optimal_workers}")
            
            return optimal_workers
            
        except Exception as e:
            self.logger.warning(f"Error calculating optimal workers: {e}, using safe default")
            return 4  # Conservative fallback
    
    def _get_platform_multiplier(self) -> float:
        """Get platform-specific multiplier for worker calculation"""
        platform = sys.platform.lower()
        
        if platform.startswith('win'):
            # Windows has higher context switching overhead
            return 0.8
        elif platform.startswith('darwin'):
            # macOS generally handles concurrency well
            return 1.0
        elif platform.startswith('linux'):
            # Linux typically handles high concurrency best
            return 1.1
        else:
            # Unknown platform, be conservative
            return 0.8
    
    def _calculate_load_factor(self, cpu_percent: float) -> float:
        """Calculate load factor based on current CPU usage"""
        if cpu_percent < 20:
            # System is idle, can handle more workers
            return 1.2
        elif cpu_percent < 50:
            # Normal load, standard worker count
            return 1.0
        elif cpu_percent < 80:
            # High load, reduce workers
            return 0.7
        else:
            # System under stress, minimal workers
            return 0.5
    
    def _create_support_panel(self) -> Panel:
        """Create beautiful support panel for display during downloads"""
        # Use text-only panel during downloads for better readability
        support_text = """[bold yellow]☕ Support This Project![/bold yellow]

[white]Help keep this tool free and awesome![/white]
[cyan]🌐 Support: [link=https://buycoffee.to/ai-tools]buycoffee.to/ai-tools[/link][/cyan]

[dim]Your support helps maintain and improve this tool ❤️[/dim]"""
        
        return Panel(
            support_text,
            box=box.ROUNDED,
            style="yellow",
            title="[bold]💝 Show Some Love[/bold]",
            title_align="center",
            width=60
        )
    
    def _reset_download_stats(self):
        """Reset download stats for a new download session"""
        with self._stats_lock:
            self.download_stats = {
                'completed': 0,
                'failed': 0,
                'active_workers': 0,
                'total_bytes': 0,
                'start_time': None
            }
            
    def _update_download_stats(self, completed: bool = False, failed: bool = False, bytes_downloaded: int = 0):
        """Thread-safe update of download statistics"""
        with self._stats_lock:
            if completed:
                self.download_stats['completed'] += 1
            if failed:
                self.download_stats['failed'] += 1
            self.download_stats['total_bytes'] += bytes_downloaded
    
    def _create_stats_table(self) -> Table:
        """Create beautiful statistics table"""
        table = Table(box=box.MINIMAL, show_header=False, expand=True)
        table.add_column("Metric", style="cyan", width=20)
        table.add_column("Value", style="white", width=25)
        
        # Calculate download speed
        elapsed = time.time() - (self.download_stats['start_time'] or time.time())
        speed = self.download_stats['total_bytes'] / max(elapsed, 1)
        
        table.add_row("🔥 Workers", f"{self.max_concurrent_downloads}")
        table.add_row("✅ Completed", f"{self.download_stats['completed']}")
        table.add_row("❌ Failed", f"{self.download_stats['failed']}")
        table.add_row("📊 Speed", f"{self._format_speed(speed)}")
        table.add_row("💾 Downloaded", f"{self._format_bytes(self.download_stats['total_bytes'])}")
        
        return table
    
    def _format_speed(self, bytes_per_second: float) -> str:
        """Format download speed in human readable format"""
        if bytes_per_second < 1024:
            return f"{bytes_per_second:.1f} B/s"
        elif bytes_per_second < 1024 * 1024:
            return f"{bytes_per_second / 1024:.1f} KB/s"
        else:
            return f"{bytes_per_second / (1024 * 1024):.1f} MB/s"
    
    def _format_bytes(self, bytes_size: int) -> str:
        """Format bytes in human readable format"""
        if bytes_size < 1024:
            return f"{bytes_size} B"
        elif bytes_size < 1024 * 1024:
            return f"{bytes_size / 1024:.1f} KB"
        else:
            return f"{bytes_size / (1024 * 1024):.1f} MB"
        
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
        
    def show_header(self, title: str, subtitle: str = ""):
        """Display a beautiful header with title and subtitle"""
        self.console.print()
        header_content = f"[bold cyan]{title}[/bold cyan]"
        if subtitle:
            header_content += f"\n[dim]{subtitle}[/dim]"
        
        panel = Panel(
            header_content,
            box=box.ROUNDED,
            expand=False,
            style="cyan"
        )
        self.console.print(panel, justify="center")
        self.console.print()
        
    def show_error(self, message: str):
        """Display error message with styling"""
        self.console.print(f"[bold red]❌ Error:[/bold red] {message}")
        
    def show_success(self, message: str):
        """Display success message with styling"""
        self.console.print(f"[bold green]✅ Success:[/bold green] {message}")
        
    def show_info(self, message: str):
        """Display info message with styling"""
        self.console.print(f"[cyan]ℹ️  Info:[/cyan] {message}")
        
    def prompt_input(self, message: str) -> str:
        """Get user input with styled prompt"""
        return self.console.input(f"[cyan]🎯 {message}:[/cyan] ")
        
    def pause_for_user(self, show_qr: bool = True):
        """Pause execution and wait for user input with optional QR code support"""
        if show_qr and HAS_QR_SUPPORT:
            try:
                # Show QR code during pause moments for better engagement
                qr_generator = TerminalQRGenerator()
                qr_generator.show_quick_support_qr("compact")
                self.console.print()  # Add spacing
            except Exception as e:
                self.logger.warning(f"Failed to show QR code during pause: {e}")
        
        self.console.input("[dim]Press Enter to continue...[/dim]")
        
    def is_same_domain(self, url1: str, url2: str) -> bool:
        """Check if two URLs belong to the same domain"""
        domain1 = urlparse(url1).netloc.lower()
        domain2 = urlparse(url2).netloc.lower()
        
        # Remove www. prefix for comparison
        domain1 = domain1.replace('www.', '')
        domain2 = domain2.replace('www.', '')
        
        return domain1 == domain2
        
    def normalize_url(self, url: str) -> str:
        """Normalize URL by removing fragments and query parameters"""
        parsed = urlparse(url)
        # Remove fragment and normalize
        normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
        if parsed.query:
            normalized += f"?{parsed.query}"
        return normalized
        
    def is_valid_url(self, url: str) -> bool:
        """Check if URL is valid and should be processed"""
        parsed = urlparse(url)
        
        # Must have scheme and netloc
        if not parsed.scheme or not parsed.netloc:
            return False
            
        # Skip non-HTTP(S) URLs
        if parsed.scheme not in ['http', 'https']:
            return False
            
        # Skip common file extensions that aren't web pages
        skip_extensions = {
            '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx',
            '.zip', '.rar', '.tar', '.gz', '.7z',
            '.jpg', '.jpeg', '.png', '.gif', '.svg', '.ico', '.webp',
            '.mp3', '.mp4', '.avi', '.mov', '.wmv', '.flv',
            '.exe', '.dmg', '.deb', '.rpm'
        }
        
        path_lower = parsed.path.lower()
        if any(path_lower.endswith(ext) for ext in skip_extensions):
            return False
            
        return True
        
    def detect_wordpress(self, html_content: str, base_url: str) -> Dict:
        """Detect if the website is WordPress and gather info"""
        wordpress_info = {
            'is_wordpress': False,
            'version': None,
            'theme': None,
            'plugins': [],
            'wp_content_url': None,
            'admin_ajax_url': None
        }
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Check for WordPress generator meta tag
            generator = soup.find('meta', attrs={'name': 'generator'})
            if generator and 'wordpress' in generator.get('content', '').lower():
                wordpress_info['is_wordpress'] = True
                # Extract version
                content = generator.get('content', '')
                version_match = re.search(r'wordpress\s+([\d.]+)', content, re.IGNORECASE)
                if version_match:
                    wordpress_info['version'] = version_match.group(1)
            
            # Check for wp-content in links and scripts
            wp_content_links = soup.find_all(['link', 'script'], src=True) + soup.find_all(['link'], href=True)
            for element in wp_content_links:
                url = element.get('src') or element.get('href', '')
                if '/wp-content/' in url:
                    wordpress_info['is_wordpress'] = True
                    if not wordpress_info['wp_content_url']:
                        parsed_url = urlparse(urljoin(base_url, url))
                        wp_content_path = parsed_url.path.split('/wp-content/')[0] + '/wp-content/'
                        wordpress_info['wp_content_url'] = f"{parsed_url.scheme}://{parsed_url.netloc}{wp_content_path}"
                    
                    # Extract theme info
                    if '/wp-content/themes/' in url and not wordpress_info['theme']:
                        theme_match = re.search(r'/wp-content/themes/([^/]+)', url)
                        if theme_match:
                            wordpress_info['theme'] = theme_match.group(1)
                    
                    # Extract plugin info
                    if '/wp-content/plugins/' in url:
                        plugin_match = re.search(r'/wp-content/plugins/([^/]+)', url)
                        if plugin_match and plugin_match.group(1) not in wordpress_info['plugins']:
                            wordpress_info['plugins'].append(plugin_match.group(1))
            
            # Check for wp-admin/admin-ajax.php references
            if 'admin-ajax.php' in html_content:
                wordpress_info['is_wordpress'] = True
                wordpress_info['admin_ajax_url'] = urljoin(base_url, '/wp-admin/admin-ajax.php')
            
            # Check for WordPress-specific classes and IDs
            wp_indicators = [
                'wp-content', 'wp-admin', 'wordpress', 'wp-include',
                'post-', 'page-id-', 'category-', 'tag-', 'wp-'
            ]
            
            page_html = str(soup).lower()
            wp_matches = sum(1 for indicator in wp_indicators if indicator in page_html)
            if wp_matches >= 3:  # If multiple WordPress indicators found
                wordpress_info['is_wordpress'] = True
                
        except Exception as e:
            self.logger.warning(f"Error detecting WordPress: {e}")
            
        return wordpress_info
        
    def find_sitemaps(self, base_url: str) -> List[str]:
        """Find sitemap URLs for the website"""
        sitemaps = []
        base_domain = urlparse(base_url).netloc
        base_scheme = urlparse(base_url).scheme
        
        # Common sitemap locations
        common_sitemaps = [
            '/sitemap.xml',
            '/sitemap_index.xml',
            '/sitemaps.xml',
            '/sitemap1.xml',
            '/sitemap.txt'
        ]
        
        # WordPress-specific sitemaps (if WordPress detected)
        if self.is_wordpress:
            wp_sitemaps = [
                '/wp-sitemap.xml',
                '/sitemap_posts.xml',
                '/sitemap_pages.xml',
                '/sitemap_categories.xml',
                '/sitemap_tags.xml',
                '/post-sitemap.xml',
                '/page-sitemap.xml',
                '/category-sitemap.xml',
                '/tag-sitemap.xml'
            ]
            common_sitemaps.extend(wp_sitemaps)
        
        # Check robots.txt for sitemap declarations
        try:
            robots_url = urljoin(base_url, '/robots.txt')
            response = self.session.get(robots_url, timeout=10)
            if response.status_code == 200:
                for line in response.text.split('\n'):
                    if line.lower().startswith('sitemap:'):
                        sitemap_url = line.split(':', 1)[1].strip()
                        if self.is_same_domain(sitemap_url, base_url):
                            sitemaps.append(sitemap_url)
        except:
            pass
        
        # Check common sitemap locations
        for sitemap_path in common_sitemaps:
            sitemap_url = f"{base_scheme}://{base_domain}{sitemap_path}"
            try:
                response = self.session.head(sitemap_url, timeout=10)
                if response.status_code == 200:
                    sitemaps.append(sitemap_url)
            except:
                continue
                
        return list(set(sitemaps))  # Remove duplicates
        
    def parse_sitemap(self, sitemap_url: str) -> Set[str]:
        """Parse XML sitemap and extract URLs"""
        urls = set()
        
        try:
            response = self.session.get(sitemap_url, timeout=30)
            response.raise_for_status()
            
            # Check if it's XML
            content_type = response.headers.get('content-type', '').lower()
            if 'xml' not in content_type and not sitemap_url.endswith('.xml'):
                # Might be a text sitemap
                for line in response.text.split('\n'):
                    line = line.strip()
                    if line and line.startswith('http'):
                        if self.is_same_domain(line, sitemap_url):
                            urls.add(self.normalize_url(line))
                return urls
            
            # Parse XML sitemap
            root = ET.fromstring(response.content)
            
            # Handle different XML namespaces
            namespaces = {
                'sitemap': 'http://www.sitemaps.org/schemas/sitemap/0.9',
                'image': 'http://www.google.com/schemas/sitemap-image/1.1',
                'news': 'http://www.google.com/schemas/sitemap-news/0.9'
            }
            
            # Check if this is a sitemap index (contains other sitemaps)
            sitemap_elements = root.findall('.//sitemap:sitemap', namespaces)
            if sitemap_elements:
                self.show_info(f"Found sitemap index with {len(sitemap_elements)} sitemaps")
                for sitemap_elem in sitemap_elements:
                    loc_elem = sitemap_elem.find('sitemap:loc', namespaces)
                    if loc_elem is not None and loc_elem.text:
                        sub_sitemap_url = loc_elem.text.strip()
                        if self.is_same_domain(sub_sitemap_url, sitemap_url):
                            # Recursively parse sub-sitemaps
                            sub_urls = self.parse_sitemap(sub_sitemap_url)
                            urls.update(sub_urls)
            
            # Extract URLs from regular sitemap
            url_elements = root.findall('.//sitemap:url', namespaces)
            for url_elem in url_elements:
                loc_elem = url_elem.find('sitemap:loc', namespaces)
                if loc_elem is not None and loc_elem.text:
                    url = loc_elem.text.strip()
                    if self.is_same_domain(url, sitemap_url) and self.is_valid_url(url):
                        urls.add(self.normalize_url(url))
            
            # Removed individual sitemap logging to reduce duplicate output
            # Total will be shown at the end
            
        except ET.ParseError as e:
            self.logger.warning(f"XML parsing error for sitemap {sitemap_url}: {e}")
        except Exception as e:
            self.logger.warning(f"Error parsing sitemap {sitemap_url}: {e}")
            
        return urls
        
    def extract_links(self, html_content: str, base_url: str) -> Set[str]:
        """Extract all links from HTML content"""
        links = set()
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all anchor tags with href attributes
            for link in soup.find_all('a', href=True):
                href = link['href'].strip()
                if not href or href.startswith('#'):
                    continue
                    
                # Convert relative URLs to absolute
                absolute_url = urljoin(base_url, href)
                normalized_url = self.normalize_url(absolute_url)
                
                # Only add if it's a valid URL and same domain
                if self.is_valid_url(normalized_url) and self.is_same_domain(normalized_url, base_url):
                    links.add(normalized_url)
                    
        except Exception as e:
            self.logger.warning(f"Error extracting links from {base_url}: {e}")
            
        return links
        
    def download_page(self, url: str) -> Optional[Tuple[str, str]]:
        """Download a single page and return (content, content_type)"""
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()
                
                # Check content type
                content_type = response.headers.get('content-type', '').lower()
                if 'text/html' not in content_type:
                    self.logger.info(f"Skipping non-HTML content: {url} ({content_type})")
                    return None
                    
                return response.text, content_type
                
            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Attempt {attempt + 1} failed for {url}: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    self.logger.error(f"Failed to download {url} after {self.max_retries} attempts")
                    self.failed_urls.add(url)
                    return None
                    
        return None
    
    def _download_page_worker(self, url: str, base_domain: str) -> Dict:
        """Worker function for concurrent downloads"""
        try:
            # Download page
            result = self.download_page(url)
            if not result:
                self._update_download_stats(failed=True)
                return {'url': url, 'success': False, 'error': 'Download failed'}
            
            content, content_type = result
            content_size = len(content)
            
            # Save static file
            static_path = self.save_static_file(url, content, base_domain)
            
            # Save markdown file
            markdown_path = self.save_markdown_file(url, content, base_domain)
            
            # Update stats
            self._update_download_stats(completed=True, bytes_downloaded=content_size)
            
            # Extract new links for further crawling
            new_links = self.extract_links(content, url)
            
            return {
                'url': url,
                'success': True,
                'static_path': static_path,
                'markdown_path': markdown_path,
                'size': content_size,
                'new_links': new_links
            }
            
        except Exception as e:
            self.logger.error(f"Worker error for {url}: {e}")
            self._update_download_stats(failed=True)
            return {'url': url, 'success': False, 'error': str(e)}
        finally:
            # Respect rate limiting
            time.sleep(self.request_delay)
    
    def _ai_download_page_worker(self, url: str, base_domain: str) -> Dict:
        """Worker function for concurrent AI-optimized downloads (markdown only)"""
        try:
            # Download page
            result = self.download_page(url)
            if not result:
                self._update_download_stats(failed=True)
                return {'url': url, 'success': False, 'error': 'Download failed'}
            
            content, content_type = result
            content_size = len(content)
            
            # For AI processing, we only need the markdown file (no static HTML needed)
            markdown_path = self.save_markdown_file(url, content, base_domain)
            
            # Update stats
            self._update_download_stats(completed=True, bytes_downloaded=content_size)
            
            # IMPORTANT: Extract new links for crawling expansion (just like regular download!)
            new_links = self.extract_links(content, url)
            
            return {
                'url': url,
                'success': True,
                'markdown_path': markdown_path,
                'size': content_size,
                'new_links': new_links  # Now includes discovered links for expansion!
            }
            
        except Exception as e:
            self.logger.error(f"AI worker error for {url}: {e}")
            self._update_download_stats(failed=True)
            return {'url': url, 'success': False, 'error': str(e)}
        finally:
            # Respect rate limiting (same as regular downloads)
            time.sleep(self.request_delay)
        
    def setup_session_logging(self, base_output_dir: str):
        """Setup session-specific logging with file handler in the output directory"""
        log_file = Path(base_output_dir) / "website_downloader.log"
        
        # Remove any existing file handlers to avoid duplicates
        for handler in self.logger.handlers[:]:
            if isinstance(handler, logging.FileHandler):
                self.logger.removeHandler(handler)
                handler.close()
        
        # Clean up any old log file in main directory (legacy)
        old_log_file = Path("website_downloader.log")
        if old_log_file.exists():
            try:
                old_log_file.unlink()
                self.logger.info("Cleaned up old log file from main directory")
            except Exception:
                pass  # Ignore if we can't delete it
        
        # Add new file handler for this session
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        self.logger.info(f"Session logging started: {log_file}")
        
    def create_output_directories(self, base_domain: str) -> Tuple[str, str, str]:
        """Create timestamped output directories for this session"""
        timestamp = datetime.now().strftime('%Y-%m-%d-%H%M%S')
        session_dir = f"output/{sanitize_filename(base_domain)}-{timestamp}"
        
        self.base_output_dir = session_dir
        self.static_output_dir = f"{session_dir}/static_html"
        self.markdown_output_dir = f"{session_dir}/markdown"
        
        # Create directories
        Path(self.static_output_dir).mkdir(parents=True, exist_ok=True)
        Path(self.markdown_output_dir).mkdir(parents=True, exist_ok=True)
        
        # Setup session-specific logging
        self.setup_session_logging(self.base_output_dir)
        
        return self.base_output_dir, self.static_output_dir, self.markdown_output_dir
        
    def save_static_file(self, url: str, content: str, base_domain: str) -> str:
        """Save HTML content as static file"""
        parsed = urlparse(url)
        
        # Create directory structure within static_html
        domain_dir = Path(self.static_output_dir)
        
        # Create file path from URL path
        url_path = parsed.path.strip('/')
        if not url_path or url_path.endswith('/'):
            url_path += 'index.html'
        elif not url_path.endswith('.html') and '.' not in Path(url_path).name:
            url_path += '.html'
            
        file_path = domain_dir / url_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Process HTML content for static browsing
        soup = BeautifulSoup(content, 'html.parser')
        
        # Convert absolute URLs to relative for same-domain links
        for link in soup.find_all('a', href=True):
            href = link['href']
            if self.is_same_domain(href, url):
                # Convert to relative path
                link_parsed = urlparse(href)
                link_path = link_parsed.path.strip('/')
                if not link_path or link_path.endswith('/'):
                    link_path += 'index.html'
                elif not link_path.endswith('.html') and '.' not in Path(link_path).name:
                    link_path += '.html'
                link['href'] = '/' + link_path
                
        # Save processed HTML
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(str(soup))
            
        return str(file_path)
        
    def save_markdown_file(self, url: str, content: str, base_domain: str) -> str:
        """Convert HTML to Markdown and save"""
        parsed = urlparse(url)
        
        # Create directory structure within markdown
        domain_dir = Path(self.markdown_output_dir)
        
        # Create file path from URL path
        url_path = parsed.path.strip('/')
        if not url_path:
            url_path = 'index'
        elif url_path.endswith('/'):
            url_path += 'index'
            
        # Remove .html extension if present and add .md
        url_path = re.sub(r'\.html?$', '', url_path)
        file_path = domain_dir / f"{url_path}.md"
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert HTML to Markdown
        try:
            # Extract meaningful content
            soup = BeautifulSoup(content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style", "nav", "footer"]):
                script.decompose()
                
            # Convert to markdown
            markdown_content = self.html2text.handle(str(soup))
            
            # Add metadata header
            metadata = f"""---
url: {url}
title: {soup.title.string if soup.title else 'Untitled'}
domain: {base_domain}
downloaded: {time.strftime('%Y-%m-%d %H:%M:%S')}
---

"""
            
            full_content = metadata + markdown_content
            
            # Save markdown file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(full_content)
                
        except Exception as e:
            # Log detailed error for debugging but create a safe fallback
            self.logger.warning(f"HTML parsing issue for {url}: {e}")
            
            # Try to create a basic markdown file with just the raw content
            try:
                basic_content = f"# Content from {url}\n\n*Note: HTML parsing encountered issues, showing raw content*\n\n"
                if content:
                    # Simple text extraction as fallback
                    soup = BeautifulSoup(content, 'html.parser')
                    text_content = soup.get_text(separator='\n', strip=True)
                    basic_content += text_content[:5000] + "..." if len(text_content) > 5000 else text_content
                
                metadata = f"""---
url: {url}
title: Content from {urlparse(url).netloc}
domain: {base_domain}
downloaded: {time.strftime('%Y-%m-%d %H:%M:%S')}
parsing_issue: true
---

"""
                
                full_content = metadata + basic_content
                
                # Save fallback markdown file
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(full_content)
                    
            except Exception as fallback_error:
                self.logger.error(f"Complete failure processing {url}: {fallback_error}")
                return ""
            
        return str(file_path)
        
    def generate_sitemap_md(self, base_domain: str, all_urls: List[str]) -> Tuple[str, str]:
        """Generate sitemap.md files for both static and markdown outputs"""
        
        # Sort URLs for better organization
        sorted_urls = sorted(all_urls)
        
        # Generate content for sitemap.md
        sitemap_content = f"""# Sitemap for {base_domain}

Generated on: {time.strftime('%Y-%m-%d %H:%M:%S')}
Total pages: {len(sorted_urls)}
WordPress site: {'Yes' if self.is_wordpress else 'No'}
"""
        
        if self.is_wordpress and self.wordpress_info.get('version'):
            sitemap_content += f"WordPress version: {self.wordpress_info['version']}\n"
        if self.is_wordpress and self.wordpress_info.get('theme'):
            sitemap_content += f"WordPress theme: {self.wordpress_info['theme']}\n"
            
        sitemap_content += "\n## Pages\n\n"
        
        # Static sitemap - relative links to HTML files
        static_sitemap_content = sitemap_content
        static_sitemap_content += "| Page | Local File |\n|------|------------|\n"
        
        # Markdown sitemap - relative links to MD files
        markdown_sitemap_content = sitemap_content
        markdown_sitemap_content += "| Page | Local File |\n|------|------------|\n"
        
        for url in sorted_urls:
            parsed = urlparse(url)
            page_title = parsed.path.strip('/') or 'Home'
            
            # Create relative paths for static HTML
            url_path = parsed.path.strip('/')
            if not url_path or url_path.endswith('/'):
                static_file = (url_path + 'index.html').lstrip('/')
            elif not url_path.endswith('.html') and '.' not in Path(url_path).name:
                static_file = url_path + '.html'
            else:
                static_file = url_path
            
            # Create relative paths for markdown
            url_path_md = parsed.path.strip('/')
            if not url_path_md:
                md_file = 'index.md'
            elif url_path_md.endswith('/'):
                md_file = url_path_md + 'index.md'
            else:
                md_file = re.sub(r'\.html?$', '', url_path_md) + '.md'
            
            static_sitemap_content += f"| {page_title} | [{static_file}]({static_file}) |\n"
            markdown_sitemap_content += f"| {page_title} | [{md_file}]({md_file}) |\n"
        
        # Save static sitemap
        static_sitemap_path = Path(self.static_output_dir) / "sitemap.md"
        with open(static_sitemap_path, 'w', encoding='utf-8') as f:
            f.write(static_sitemap_content)
        
        # Save markdown sitemap
        markdown_sitemap_path = Path(self.markdown_output_dir) / "sitemap.md"
        with open(markdown_sitemap_path, 'w', encoding='utf-8') as f:
            f.write(markdown_sitemap_content)
        
        return str(static_sitemap_path), str(markdown_sitemap_path)
        
    def export_urls_to_csv(self, urls: List[str], base_domain: str) -> str:
        """Export URLs to CSV file for manual selection (sitemap-based)"""
        csv_filename = f"urls_to_download_{sanitize_filename(base_domain)}.csv"
        # Save CSV file in the session-specific output directory
        if self.base_output_dir:
            csv_path = Path(self.base_output_dir) / csv_filename
        else:
            # Fallback to current directory if session directory not set
            csv_path = Path(csv_filename)
        
        with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            # Add header comment
            writer.writerow(['# SITEMAP-BASED URL STRUCTURE - This contains estimated URLs from sitemaps only'])
            writer.writerow(['# To get complete URL structure, download the website first'])
            writer.writerow(['Number', 'URL', 'Queue'])
            
            for i, url in enumerate(urls, 1):
                # Default to 'yes' for first max_pages, 'no' for the rest
                queue_status = 'yes' if i <= self.max_pages else 'no'
                writer.writerow([i, url, queue_status])
        
        return str(csv_path)
    
    def _get_url_source(self, url: str) -> str:
        """Determine the source of a URL: sitemap, crawl, or both"""
        in_sitemap = url in self.sitemap_urls
        in_crawled = url in self.crawled_urls
        
        if in_sitemap and in_crawled:
            return "both"
        elif in_sitemap:
            return "sitemap"
        elif in_crawled:
            return "crawl"
        else:
            # Fallback for edge cases (e.g., start URL, manual additions)
            return "crawl"
    
    def export_complete_url_structure(self, base_domain: str, downloaded_files: List[Dict]) -> str:
        """Export complete URL structure discovered during crawling"""
        csv_filename = f"complete_url_structure_{sanitize_filename(base_domain)}.csv"
        csv_path = Path(self.base_output_dir) / csv_filename
        
        with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            # Add header comment
            writer.writerow(['# COMPLETE URL STRUCTURE - All URLs discovered during actual crawling'])
            writer.writerow(['# This is the real, complete structure of the website'])
            writer.writerow(['Number', 'URL', 'Status', 'File_Size_Bytes', 'Static_Path', 'Markdown_Path', 'URL_Source'])
            
            row_num = 1
            
            # Add successfully downloaded files
            for file_info in downloaded_files:
                writer.writerow([
                    row_num,
                    file_info['url'],
                    'Downloaded',
                    file_info.get('size', 0),
                    file_info.get('static_path', ''),
                    file_info.get('markdown_path', ''),
                    self._get_url_source(file_info['url'])
                ])
                row_num += 1
            
            # Add failed URLs if any
            for failed_url in self.failed_urls:
                writer.writerow([
                    row_num,
                    failed_url,
                    'Failed',
                    0,
                    '',
                    '',
                    self._get_url_source(failed_url)
                ])
                row_num += 1
        
        return str(csv_path)
    
    def load_urls_from_csv(self, csv_path: str) -> List[str]:
        """Load URLs from CSV file, only those marked as 'yes' in queue column"""
        urls_to_download = []
        
        try:
            with open(csv_path, 'r', encoding='utf-8') as csvfile:
                # Read all lines and skip comment lines starting with #
                lines = csvfile.readlines()
                data_lines = [line for line in lines if not line.strip().startswith('#')]
                
                # Create a new string from non-comment lines
                csv_data = ''.join(data_lines)
                
                # Use StringIO to create a file-like object for csv.DictReader
                from io import StringIO
                csv_file = StringIO(csv_data)
                
                reader = csv.DictReader(csv_file)
                for row in reader:
                    if row.get('Queue', '').lower() in ['yes', 'y', '1', 'true']:
                        urls_to_download.append(row['URL'])
                        
            self.show_success(f"Loaded {len(urls_to_download)} URLs from CSV file")
            return urls_to_download
            
        except Exception as e:
            self.show_error(f"Error loading CSV file: {e}")
            return []
    
    def detect_technologies(self, html_content: str, base_url: str) -> Dict:
        """Detect technologies, tracking, and analytics platforms used on the website"""
        technologies = {
            'cms': [],
            'analytics': [],
            'tracking': [],
            'frameworks': [],
            'libraries': [],
            'advertising': [],
            'social_media': [],
            'ecommerce': [],
            'security': [],
            'fonts': [],
            'cdn': [],
            'other': []
        }
        
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            page_text = str(soup).lower()
            
            # Analytics and Tracking
            analytics_patterns = {
                'Google Analytics': [r'google-analytics\.com', r'gtag\(', r'ga\('],
                'Google Tag Manager': [r'googletagmanager\.com'],
                'Facebook Pixel': [r'facebook\.net/tr', r'fbq\('],
                'Adobe Analytics': [r'omniture\.com', r'adobe\.com.*analytics'],
                'Hotjar': [r'hotjar\.com'],
                'Mixpanel': [r'mixpanel\.com'],
                'Segment': [r'segment\.(io|com)'],
                'Matomo': [r'matomo\.', r'piwik\.'],
                'Yandex Metrica': [r'metrica\.yandex'],
                'Clicky': [r'clicky\.com'],
            }
            
            for tech, patterns in analytics_patterns.items():
                if any(re.search(pattern, page_text) for pattern in patterns):
                    technologies['analytics'].append(tech)
            
            # Advertising
            advertising_patterns = {
                'Google AdSense': [r'googlesyndication\.com'],
                'Google Ads': [r'googleadservices\.com'],
                'Facebook Ads': [r'facebook\.com.*ads'],
                'Amazon Associates': [r'amazon-adsystem\.com'],
                'Media.net': [r'media\.net'],
            }
            
            for tech, patterns in advertising_patterns.items():
                if any(re.search(pattern, page_text) for pattern in patterns):
                    technologies['advertising'].append(tech)
            
            # Frameworks and Libraries
            framework_patterns = {
                'jQuery': [r'jquery'],
                'React': [r'react', r'reactjs'],
                'Vue.js': [r'vue\.js', r'vuejs'],
                'Angular': [r'angular'],
                'Bootstrap': [r'bootstrap'],
                'Foundation': [r'foundation'],
                'Tailwind CSS': [r'tailwindcss'],
                'D3.js': [r'd3\.js', r'd3\.min\.js'],
            }
            
            for tech, patterns in framework_patterns.items():
                if any(re.search(pattern, page_text) for pattern in patterns):
                    technologies['frameworks'].append(tech)
            
            # CDN
            cdn_patterns = {
                'Cloudflare': [r'cloudflare'],
                'AWS CloudFront': [r'cloudfront\.net'],
                'MaxCDN': [r'maxcdn\.com'],
                'jsDelivr': [r'jsdelivr\.net'],
                'cdnjs': [r'cdnjs\.cloudflare\.com'],
            }
            
            for tech, patterns in cdn_patterns.items():
                if any(re.search(pattern, page_text) for pattern in patterns):
                    technologies['cdn'].append(tech)
            
            # E-commerce
            ecommerce_patterns = {
                'Shopify': [r'shopify', r'myshopify\.com'],
                'WooCommerce': [r'woocommerce', r'wc-'],
                'Magento': [r'magento'],
                'PrestaShop': [r'prestashop'],
                'BigCommerce': [r'bigcommerce'],
                'Stripe': [r'stripe\.com'],
                'PayPal': [r'paypal\.com'],
            }
            
            for tech, patterns in ecommerce_patterns.items():
                if any(re.search(pattern, page_text) for pattern in patterns):
                    technologies['ecommerce'].append(tech)
            
            # Social Media
            social_patterns = {
                'Facebook': [r'facebook\.com'],
                'Twitter': [r'twitter\.com', r'x\.com'],
                'LinkedIn': [r'linkedin\.com'],
                'Instagram': [r'instagram\.com'],
                'YouTube': [r'youtube\.com'],
                'TikTok': [r'tiktok\.com'],
            }
            
            for tech, patterns in social_patterns.items():
                if any(re.search(pattern, page_text) for pattern in patterns):
                    technologies['social_media'].append(tech)
            
            # Remove duplicates
            for category in technologies:
                technologies[category] = list(set(technologies[category]))
                
        except Exception as e:
            self.logger.warning(f"Error detecting technologies: {e}")
        
        return technologies
    
    def generate_comprehensive_summary(self, report: Dict):
        """Generate comprehensive summary for marketers and data scientists"""
        base_domain = report['base_domain']
        
        # Analyze first downloaded page for technology detection
        technologies = {}
        if report['downloaded_files']:
            first_file = report['downloaded_files'][0]
            try:
                with open(first_file['static_path'], 'r', encoding='utf-8') as f:
                    content = f.read()
                    technologies = self.detect_technologies(content, first_file['url'])
            except Exception as e:
                self.logger.warning(f"Could not analyze technologies: {e}")
        
        # Create comprehensive summary
        summary = {
            'website_analysis': {
                'domain': base_domain,
                'total_pages_found': report['total_pages'],  # Fixed: Use actual unique pages discovered, not sitemap + crawled
                'pages_downloaded': report['successful_downloads'],
                'download_date': datetime.now().isoformat(),
                'is_wordpress': report.get('is_wordpress', False),
                'wordpress_info': report.get('wordpress_info', {}),
            },
            'technologies_detected': technologies,
            'seo_analysis': {
                'sitemap_available': report.get('sitemap_urls_found', 0) > 0,
                'total_internal_links': len(report.get('downloaded_files', [])),
            },
            'content_analysis': {
                'total_files_size': sum(f.get('size', 0) for f in report.get('downloaded_files', [])),
                'average_page_size': sum(f.get('size', 0) for f in report.get('downloaded_files', [])) / max(1, len(report.get('downloaded_files', []))),
            },
            'download_performance': {
                'success_rate': (report['successful_downloads'] / max(1, report['total_pages'])) * 100,
                'failed_downloads': report['failed_urls'],
            }
        }
        
        # Save as JSON
        summary_json_path = Path(self.base_output_dir) / "comprehensive_summary.json"
        with open(summary_json_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        # Save as Markdown for easy reading
        summary_md_path = Path(self.base_output_dir) / "comprehensive_summary.md"
        with open(summary_md_path, 'w', encoding='utf-8') as f:
            f.write(self.generate_summary_markdown(summary))
        
        self.show_success(f"Comprehensive summary saved to: {summary_json_path} and {summary_md_path}")
    
    def generate_summary_markdown(self, summary: Dict) -> str:
        """Generate markdown format of comprehensive summary"""
        md_content = f"""# Website Analysis Report
        
## Website Overview
- **Domain**: {summary['website_analysis']['domain']}
- **Analysis Date**: {summary['website_analysis']['download_date'][:10]}
- **Total Pages Found**: {summary['website_analysis']['total_pages_found']}
- **Pages Downloaded**: {summary['website_analysis']['pages_downloaded']}
- **WordPress Site**: {'Yes' if summary['website_analysis']['is_wordpress'] else 'No'}

## Technology Stack
"""
        
        # Add technology sections
        tech_data = summary.get('technologies_detected', {})
        for category, items in tech_data.items():
            if items:
                category_name = category.replace('_', ' ').title()
                md_content += f"\\n### {category_name}\\n"
                for item in items:
                    md_content += f"- {item}\\n"
        
        md_content += f"""
## SEO Analysis
- **Sitemap Available**: {'Yes' if summary['seo_analysis']['sitemap_available'] else 'No'}
- **Internal Links Found**: {summary['seo_analysis']['total_internal_links']}

## Content Analysis
- **Total Content Size**: {self.format_bytes(summary['content_analysis']['total_files_size'])}
- **Average Page Size**: {self.format_bytes(summary['content_analysis']['average_page_size'])}

## Download Performance
- **Success Rate**: {summary['download_performance']['success_rate']:.1f}%
- **Failed Downloads**: {summary['download_performance']['failed_downloads']}

---
*Generated by Website Downloader - AI Tools*
"""
        return md_content
    
    def format_bytes(self, bytes_size: float) -> str:
        """Format bytes to human readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024:
                return f"{bytes_size:.1f} {unit}"
            bytes_size /= 1024
        return f"{bytes_size:.1f} TB"
        
    def crawl_website(self, start_url: str) -> Dict:
        """Main crawling function"""
        self.show_header("🕷️  Website Crawler", f"Starting crawl of: {start_url}")
        
        # Normalize start URL
        start_url = self.normalize_url(start_url)
        base_domain = urlparse(start_url).netloc
        
        # Initialize tracking and reset stats for new session
        urls_to_visit = [start_url]
        self.visited_urls.clear()
        self.failed_urls.clear()
        self.downloaded_files.clear()
        self.sitemap_urls.clear()
        self.crawled_urls.clear()
        self._reset_download_stats()  # Reset stats for new download session
        self.is_wordpress = False
        self.wordpress_info = {}
        
        # Create timestamped output directories for this session
        base_output_dir, static_output_dir, markdown_output_dir = self.create_output_directories(base_domain)
        self.show_success(f"Created output directory: {base_output_dir}")
        
        # Step 1: Download the homepage to detect WordPress and get initial info
        self.show_info("Analyzing website structure...")
        homepage_result = self.download_page(start_url)
        if homepage_result:
            homepage_content, _ = homepage_result
            
            # Detect WordPress
            self.wordpress_info = self.detect_wordpress(homepage_content, start_url)
            self.is_wordpress = self.wordpress_info['is_wordpress']
            
            if self.is_wordpress:
                wp_version = self.wordpress_info.get('version', 'Unknown')
                wp_theme = self.wordpress_info.get('theme', 'Unknown')
                self.show_success(f"WordPress detected! Version: {wp_version}, Theme: {wp_theme}")
            else:
                self.show_info("No WordPress installation detected")
        
        # Step 2: Find and parse sitemaps
        self.show_info("Searching for sitemaps...")
        found_sitemaps = self.find_sitemaps(start_url)
        
        if found_sitemaps:
            self.show_success(f"Found {len(found_sitemaps)} sitemap(s)")
            
            # Prioritize sitemap indexes to avoid duplicate processing
            sitemap_indexes = [url for url in found_sitemaps if 'index' in url.lower()]
            other_sitemaps = [url for url in found_sitemaps if 'index' not in url.lower()]
            
            # Process sitemap indexes first (they will recursively process individual sitemaps)
            if sitemap_indexes:
                for sitemap_url in sitemap_indexes:
                    self.show_info(f"Parsing sitemap: {sitemap_url}")
                    sitemap_urls = self.parse_sitemap(sitemap_url)
                    self.sitemap_urls.update(sitemap_urls)
            else:
                # Only process individual sitemaps if no sitemap index was found
                for sitemap_url in other_sitemaps:
                    self.show_info(f"Parsing sitemap: {sitemap_url}")
                    sitemap_urls = self.parse_sitemap(sitemap_url)
                    self.sitemap_urls.update(sitemap_urls)
                
            if self.sitemap_urls:
                self.show_success(f"Extracted {len(self.sitemap_urls)} URLs from sitemaps")
                # Add sitemap URLs to the crawling queue (but avoid duplicates)
                # Convert to set for efficient deduplication, then back to list
                url_set = set(urls_to_visit)
                for url in self.sitemap_urls:
                    url_set.add(url)
                urls_to_visit = list(url_set)
        else:
            self.show_info("No sitemaps found, will rely on link crawling")
        
        # Present user with options regardless of URL count
        total_urls_found = len(urls_to_visit)
        
        # Show what was found
        if total_urls_found > self.max_pages:
            self.show_info(f"Found {total_urls_found} URLs to download (exceeds system limit of {self.max_pages})")
        else:
            self.show_info(f"Found {total_urls_found} URLs to download")
        
        # Always present user with options
        self.console.print("\n[bold]What would you like to do?[/bold]")
        self.console.print("   [cyan]1.[/cyan] Download website")
        self.console.print("   [cyan]2.[/cyan] Download AI-optimized file")
        self.console.print("   [cyan]3.[/cyan] Export sitemap URLs to CSV (estimated structure)")
        self.console.print("   [cyan]4.[/cyan] Export sitemap URLs to CSV & start downloading")
        self.console.print("   [cyan]5.[/cyan] Cancel")
        
        choice = self.console.input("\n[cyan]🎯 Your choice (1-5):[/cyan] ").strip()
        
        # Handle user choice
        csv_exported = False
        csv_path = None
        
        if choice == "2":
            # Generate AI-optimized file only (full website crawl for AI processing)
            self.console.print(f"\n[bold green]Generating AI-optimized file for {len(urls_to_visit)} pages[/bold green]")
            
            # Create report for full AI generation
            ai_report = {
                'base_domain': base_domain,
                'start_url': start_url,
                'total_pages': len(urls_to_visit),
                'successful_downloads': 0,
                'failed_urls': 0,
                'sitemap_urls_found': len(self.sitemap_urls),
                'is_wordpress': self.is_wordpress,
                'wordpress_info': self.wordpress_info,
                'base_output_dir': self.create_output_directories(base_domain)[0],
                'downloaded_files': []
            }
            
            # Process ALL discovered URLs + expand via link crawling for AI optimization! 🚀
            self.show_info("Processing pages with full crawling expansion for comprehensive AI optimization...")
            failed_count = 0
            
            # Track all URLs to visit (will grow as we discover new links!)
            urls_queue = list(urls_to_visit)
            processed_urls = set()
            all_discovered_links = set()
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(),
                TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
                console=self.console
            ) as progress:
                # Start with initial estimate, but this will grow!
                task = progress.add_task("🧠 AI optimization with full crawl expansion...", total=len(urls_queue))
                
                while urls_queue and len(processed_urls) < self.max_pages:
                    # Get next batch of URLs to process (respect max_pages limit)
                    batch_size = min(len(urls_queue), self.max_pages - len(processed_urls))
                    current_batch = urls_queue[:batch_size]
                    urls_queue = urls_queue[batch_size:]  # Remove processed URLs from queue
                    
                    if not current_batch:
                        break
                    
                    # Process current batch concurrently 
                    with ThreadPoolExecutor(max_workers=self.max_concurrent_downloads) as executor:
                        future_to_url = {
                            executor.submit(self._ai_download_page_worker, url, base_domain): url 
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
                                self.show_error(f"Failed to process {url}: {e}")
                                failed_count += 1
                                ai_report['failed_urls'] += 1
                            
                            # Update progress
                            progress.advance(task)
                        
                        # Add newly discovered links to queue (if not already processed/queued)
                        new_urls_to_add = []
                        for link in batch_new_links:
                            if (link not in processed_urls and 
                                link not in urls_queue and
                                len(processed_urls) + len(urls_queue) + len(new_urls_to_add) < self.max_pages):
                                new_urls_to_add.append(link)
                        
                        if new_urls_to_add:
                            urls_queue.extend(new_urls_to_add)
                            # Update progress total to reflect newly discovered URLs
                            new_total = progress.tasks[task].total + len(new_urls_to_add)
                            progress.update(task, total=new_total)
                            self.show_info(f"Discovered {len(new_urls_to_add)} new pages to crawl...")
                
                # Update final totals
                ai_report['total_pages'] = len(processed_urls)
                ai_report['discovered_links_count'] = len(all_discovered_links)
            
            # Show comprehensive processing summary
            self.console.print(f"\n[green]✅ Processed {ai_report['successful_downloads']} pages successfully[/green]")
            if failed_count > 0:
                self.console.print(f"[yellow]⚠️  Failed to process {failed_count} pages[/yellow]")
            
            # Show crawling expansion results
            initial_count = len(urls_to_visit)  # Original sitemap/discovered URLs
            final_count = ai_report['successful_downloads'] 
            expansion_count = final_count - initial_count
            
            self.console.print(f"[cyan]📊 Crawling Summary:[/cyan]")
            self.console.print(f"   • Initial URLs (sitemaps/analysis): {initial_count}")
            self.console.print(f"   • Additional URLs (link crawling): {expansion_count}")
            self.console.print(f"   • Total URLs processed: {final_count}")
            self.console.print(f"   • Total links discovered: {ai_report.get('discovered_links_count', 0)}")
            
            if expansion_count > 0:
                self.console.print(f"[green]🎉 Link crawling discovered {expansion_count} additional pages![/green]")
            else:
                self.console.print(f"[yellow]ℹ️  No additional pages found via link crawling[/yellow]")
            
            # Generate AI files with proper error handling
            try:
                from ai_consolidator import AIConsolidator
                ai_consolidator = AIConsolidator()
                generated_files = ai_consolidator.consolidate_website_content(ai_report)
                
                if generated_files:
                    self.show_success("AI-optimized files generated successfully!")
                    for format_type, file_path in generated_files.items():
                        self.console.print(f"   • [cyan]{format_type.upper()}:[/cyan] {file_path}")
                else:
                    self.show_info("No AI files were generated")
                    
            except ImportError as e:
                self.show_error(f"AI consolidation module not available: {e}")
                generated_files = {}
            except Exception as e:
                self.show_error(f"AI file generation failed: {e}")
                self.logger.error(f"AI consolidation error: {e}", exc_info=True)
                generated_files = {}
            
            # Wait for user interaction before returning to main menu
            self.console.input("\n[dim]Press Enter to continue...[/dim]")
            
            return {'cancelled': True, 'ai_files_generated': generated_files}
            
        elif choice == "3":
            # Generate CSV only (sitemap-based URLs)
            csv_path = self.export_urls_to_csv(urls_to_visit, base_domain)
            self.show_success(f"Sitemap-based URLs exported to: {csv_path}")
            self.console.print("\n[yellow]⚠️  Note: This CSV contains URLs from sitemaps only (estimated structure).[/yellow]")
            self.console.print("[cyan]To get the complete URL structure, download the website first, then use the export option.[/cyan]")
            self.console.print("\n[dim]You can edit this CSV file and use 'Download from CSV' option in the main menu.[/dim]")
            self.pause_for_user()
            return {'cancelled': True, 'csv_exported': csv_path}
            
        elif choice == "4":
            # Generate CSV (sitemap-based) and download
            csv_path = self.export_urls_to_csv(urls_to_visit, base_domain)
            self.show_success(f"Sitemap-based URLs exported to: {csv_path}")
            self.console.print("[yellow]⚠️  Note: This CSV contains estimated URLs from sitemaps.[/yellow]")
            csv_exported = True
            # Continue to download
            
        elif choice == "5":
            self.show_info("Download cancelled by user")
            return {'cancelled': True}
            
        elif choice != "1":
            self.show_error("Invalid choice. Cancelling download.")
            return {'cancelled': True}
        
        # If we're downloading, check limits and adjust if necessary
        if total_urls_found > self.max_pages:
            urls_to_visit = urls_to_visit[:self.max_pages]
            self.show_info(f"Limited download to first {len(urls_to_visit)} pages due to system limit")
        
        # Final confirmation and countdown for all download options (1 and 3)
        self.console.print(f"\n[bold green]Ready to download {len(urls_to_visit)} pages[/bold green]")
        if csv_exported:
            self.console.print(f"[dim]CSV file saved to: {csv_path}[/dim]")
        self.console.print("[dim]Starting download in:[/dim]")
        
        for i in range(5, 0, -1):
            self.console.print(f"[yellow]{i}...[/yellow]", end=" ")
            time.sleep(1)
        
        self.console.print(f"\n[bold green]🚀 Starting concurrent download with {self.max_concurrent_downloads} workers![/bold green]\n")
        
        # Initialize stats
        self.download_stats['start_time'] = time.time()
        
        # Create layout for beautiful concurrent display
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=8),
            Layout(name="progress", size=3),
            Layout(name="stats", size=8),
            Layout(name="support", size=8)
        )
        
        # Set up components
        layout["support"].update(self._create_support_panel())
        
        with Live(layout, refresh_per_second=2, screen=True) as live:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(bar_width=40),
                "[progress.percentage]{task.percentage:>3.1f}%",
                "•",
                DownloadColumn(),
                "•",
                TransferSpeedColumn(),
                "•",
                TimeRemainingColumn(),
                console=self.console,
                transient=False
            ) as progress:
                
                # Add progress task
                task = progress.add_task("[cyan]🕷️  Crawling website...", total=len(urls_to_visit))
                layout["progress"].update(progress)
                
                # Header with beautiful title
                header_panel = Panel(
                    f"[bold cyan]🕷️  Website Downloader - Concurrent Mode[/bold cyan]\n"
                    f"[white]Downloading: {base_domain}[/white]\n"
                    f"[dim]Workers: {self.max_concurrent_downloads} • Total Pages: {len(urls_to_visit)}[/dim]",
                    box=box.ROUNDED,
                    style="cyan"
                )
                layout["header"].update(header_panel)
                
                # Process URLs concurrently
                all_new_links = set()
                
                with ThreadPoolExecutor(max_workers=self.max_concurrent_downloads) as executor:
                    # Submit initial batch
                    future_to_url = {
                        executor.submit(self._download_page_worker, url, base_domain): url 
                        for url in urls_to_visit[:self.max_pages]
                    }
                    
                    # Process completed downloads
                    for future in as_completed(future_to_url):
                        url = future_to_url[future]
                        self.visited_urls.add(url)
                        
                        try:
                            result = future.result()
                            
                            if result['success']:
                                # Track downloaded file
                                self.downloaded_files.append({
                                    'url': result['url'],
                                    'static_path': result['static_path'],
                                    'markdown_path': result['markdown_path'],
                                    'size': result['size']
                                })
                                
                                # Collect new links for potential future crawling
                                all_new_links.update(result['new_links'])
                                # Track URLs discovered through crawling for source attribution
                                self.crawled_urls.update(result['new_links'])
                            
                            # Update progress and UI
                            progress.update(task, advance=1)
                            layout["stats"].update(Panel(
                                self._create_stats_table(),
                                title="[bold]📊 Live Statistics[/bold]",
                                box=box.ROUNDED,
                                style="green"
                            ))
                            
                        except Exception as e:
                            self.logger.error(f"Error processing result for {url}: {e}")
                            progress.update(task, advance=1)
                
                # Final update
                progress.update(task, description="[green]✅ Download completed!")
                layout["stats"].update(Panel(
                    self._create_stats_table(),
                    title="[bold]🎉 Final Statistics[/bold]",
                    box=box.ROUNDED,
                    style="green"
                ))
                
                # Show completion message
                time.sleep(2)  # Let user see final stats
                
        # Generate sitemap.md files
        all_downloaded_urls = [file_info['url'] for file_info in self.downloaded_files]
        if all_downloaded_urls:
            self.show_info("Generating sitemap files...")
            static_sitemap_path, markdown_sitemap_path = self.generate_sitemap_md(base_domain, all_downloaded_urls)
            self.show_success("Sitemap files generated successfully")
        
        # Generate summary report
        report = {
            'start_url': start_url,
            'base_domain': base_domain,
            'total_pages': len(self.visited_urls),
            'successful_downloads': len(self.downloaded_files),
            'failed_urls': len(self.failed_urls),
            'sitemap_urls_found': len(self.sitemap_urls),
            'is_wordpress': self.is_wordpress,
            'wordpress_info': self.wordpress_info,
            'base_output_dir': self.base_output_dir,
            'static_output_dir': self.static_output_dir,
            'markdown_output_dir': self.markdown_output_dir,
            'downloaded_files': self.downloaded_files
        }
        
        # Save report in the session directory
        report_path = Path(self.base_output_dir) / "download_report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
            
        # Also save comprehensive summary for marketers/data scientists
        self.generate_comprehensive_summary(report)
            
        return report
        
    def show_download_summary(self, report: Dict):
        """Display download summary in a beautiful table"""
        self.clear_screen()
        self.show_header("📊 Download Summary")
        
        # Create summary table
        table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="white")
        
        table.add_row("🌐 Website", report['start_url'])
        table.add_row("🏠 Domain", report['base_domain'])
        table.add_row("📄 Total Pages", str(report['total_pages']))
        table.add_row("✅ Successful Downloads", str(report['successful_downloads']))
        table.add_row("❌ Failed Downloads", str(report['failed_urls']))
        table.add_row("🗺️ Sitemap URLs Found", str(report.get('sitemap_urls_found', 0)))
        
        # WordPress information
        if report.get('is_wordpress'):
            wp_info = report.get('wordpress_info', {})
            table.add_row("⚡ WordPress Site", "Yes")
            if wp_info.get('version'):
                table.add_row("📌 WordPress Version", wp_info['version'])
            if wp_info.get('theme'):
                table.add_row("🎨 WordPress Theme", wp_info['theme'])
            if wp_info.get('plugins'):
                plugins_str = ", ".join(wp_info['plugins'][:3])  # Show first 3 plugins
                if len(wp_info['plugins']) > 3:
                    plugins_str += f" (and {len(wp_info['plugins']) - 3} more)"
                table.add_row("🔌 WordPress Plugins", plugins_str)
        else:
            table.add_row("⚡ WordPress Site", "No")
        
        table.add_row("📁 Output Directory", report['base_output_dir'])
        table.add_row("📄 Static HTML", report['static_output_dir'])
        table.add_row("📝 Markdown", report['markdown_output_dir'])
        
        self.console.print(table)
        self.console.print()
        
        if report['failed_urls'] > 0:
            log_file = Path(report['base_output_dir']) / "website_downloader.log"
            self.show_error(f"Some pages failed to download. Check {log_file} for details.")
        else:
            self.show_success("All pages downloaded successfully!")
        
        # Offer additional options
        if report.get('downloaded_files'):
            self.console.print("\n[bold]Additional Options:[/bold]")
            self.console.print("   [cyan]1.[/cyan] Generate AI-optimized single file")
            self.console.print("   [cyan]2.[/cyan] Export complete URL structure to CSV")
            self.console.print("   [cyan]3.[/cyan] Skip additional options")
            
            choice = self.console.input("\n[cyan]🎯 Your choice (1-3):[/cyan] ").strip()
            
            if choice == "1":
                # Generate AI-optimized files with proper error handling
                try:
                    from ai_consolidator import AIConsolidator
                    ai_consolidator = AIConsolidator()
                    generated_files = ai_consolidator.consolidate_website_content(report)
                    
                    if generated_files:
                        self.console.print(f"\n[green]✅ AI-optimized files generated successfully![/green]")
                    else:
                        self.console.print(f"\n[yellow]⚠️  No AI files were generated[/yellow]")
                        
                except ImportError as e:
                    self.show_error(f"AI consolidation module not available: {e}")
                    generated_files = {}
                except Exception as e:
                    self.show_error(f"AI file generation failed: {e}")
                    self.logger.error(f"AI consolidation error: {e}", exc_info=True)
                    generated_files = {}
                    
                # Ask about CSV export after AI files (regardless of success)
                if generated_files:  # Only ask if AI files were generated successfully
                    csv_choice = self.console.input(
                        "\n[cyan]🎯 Also export URL structure to CSV? (y/n):[/cyan] "
                    ).strip().lower()
                    
                    if csv_choice in ['y', 'yes']:
                        csv_path = self.export_complete_url_structure(
                            report['base_domain'], 
                            report['downloaded_files']
                        )
                        self.show_success(f"URL structure exported to: {csv_path}")
                        
            elif choice == "2":
                csv_path = self.export_complete_url_structure(
                    report['base_domain'], 
                    report['downloaded_files']
                )
                self.show_success(f"Complete URL structure exported to: {csv_path}")
                self.console.print("[cyan]This CSV contains all URLs that were actually discovered and downloaded.[/cyan]")
            
        self.pause_for_user()
        
    def crawl_from_csv(self, csv_path: str) -> Dict:
        """Download pages from a CSV file"""
        self.show_header("📄 CSV Download", f"Loading URLs from: {csv_path}")
        
        # Load URLs from CSV
        urls_to_visit = self.load_urls_from_csv(csv_path)
        if not urls_to_visit:
            return {'error': 'No valid URLs found in CSV file'}
        
        # Get domain from first URL
        start_url = urls_to_visit[0]
        base_domain = urlparse(start_url).netloc
        
        # Initialize tracking and reset stats for new session
        self.visited_urls.clear()
        self.failed_urls.clear()
        self.downloaded_files.clear()
        self.sitemap_urls.clear()
        self.crawled_urls.clear()
        self._reset_download_stats()  # Reset stats for new download session
        self.is_wordpress = False
        self.wordpress_info = {}
        
        # Create timestamped output directories for this session
        base_output_dir, static_output_dir, markdown_output_dir = self.create_output_directories(base_domain)
        self.show_success(f"Created output directory: {base_output_dir}")
        
        # Final confirmation before download
        self.console.print(f"\n[bold green]Ready to download {len(urls_to_visit)} pages from CSV[/bold green]")
        self.console.print("[dim]Starting download in:[/dim]")
        for i in range(5, 0, -1):
            self.console.print(f"[yellow]{i}...[/yellow]", end=" ")
            time.sleep(1)
        
        self.console.print(f"\n[bold green]🚀 Starting concurrent CSV download with {self.max_concurrent_downloads} workers![/bold green]\n")
        
        # Initialize stats
        self.download_stats['start_time'] = time.time()
        
        # Create layout for beautiful concurrent display
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=8),
            Layout(name="progress", size=3),
            Layout(name="stats", size=8),
            Layout(name="support", size=8)
        )
        
        # Set up components
        layout["support"].update(self._create_support_panel())
        
        with Live(layout, refresh_per_second=2, screen=True) as live:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                BarColumn(bar_width=40),
                "[progress.percentage]{task.percentage:>3.1f}%",
                "•",
                DownloadColumn(),
                "•",
                TransferSpeedColumn(),
                "•",
                TimeRemainingColumn(),
                console=self.console,
                transient=False
            ) as progress:
                
                # Add progress task
                task = progress.add_task("[cyan]📄 Processing CSV URLs...", total=len(urls_to_visit))
                layout["progress"].update(progress)
                
                # Header with beautiful title
                header_panel = Panel(
                    f"[bold cyan]📄 CSV Download - Concurrent Mode[/bold cyan]\n"
                    f"[white]Source: {csv_path}[/white]\n"
                    f"[dim]Workers: {self.max_concurrent_downloads} • Total Pages: {len(urls_to_visit)}[/dim]",
                    box=box.ROUNDED,
                    style="cyan"
                )
                layout["header"].update(header_panel)
                
                with ThreadPoolExecutor(max_workers=self.max_concurrent_downloads) as executor:
                    # Submit all downloads
                    future_to_url = {
                        executor.submit(self._download_page_worker, url, base_domain): url 
                        for url in urls_to_visit
                    }
                    
                    # Process completed downloads
                    for future in as_completed(future_to_url):
                        url = future_to_url[future]
                        self.visited_urls.add(url)
                        
                        try:
                            result = future.result()
                            
                            if result['success']:
                                # Track downloaded file
                                self.downloaded_files.append({
                                    'url': result['url'],
                                    'static_path': result['static_path'],
                                    'markdown_path': result['markdown_path'],
                                    'size': result['size']
                                })
                            
                            # Update progress and UI
                            progress.update(task, advance=1)
                            layout["stats"].update(Panel(
                                self._create_stats_table(),
                                title="[bold]📊 Live Statistics[/bold]",
                                box=box.ROUNDED,
                                style="green"
                            ))
                            
                        except Exception as e:
                            self.logger.error(f"Error processing result for {url}: {e}")
                            progress.update(task, advance=1)
                
                # Final update
                progress.update(task, description="[green]✅ CSV download completed!")
                layout["stats"].update(Panel(
                    self._create_stats_table(),
                    title="[bold]🎉 Final Statistics[/bold]",
                    box=box.ROUNDED,
                    style="green"
                ))
                
                # Show completion message
                time.sleep(2)  # Let user see final stats
                
        # Generate sitemap.md files
        all_downloaded_urls = [file_info['url'] for file_info in self.downloaded_files]
        if all_downloaded_urls:
            self.show_info("Generating sitemap files...")
            static_sitemap_path, markdown_sitemap_path = self.generate_sitemap_md(base_domain, all_downloaded_urls)
            self.show_success("Sitemap files generated successfully")
        
        # Generate summary report
        report = {
            'start_url': start_url,
            'base_domain': base_domain,
            'total_pages': len(self.visited_urls),
            'successful_downloads': len(self.downloaded_files),
            'failed_urls': len(self.failed_urls),
            'sitemap_urls_found': 0,  # N/A for CSV downloads
            'is_wordpress': self.is_wordpress,
            'wordpress_info': self.wordpress_info,
            'base_output_dir': self.base_output_dir,
            'static_output_dir': self.static_output_dir,
            'markdown_output_dir': self.markdown_output_dir,
            'downloaded_files': self.downloaded_files,
            'csv_source': csv_path
        }
        
        # Save report in the session directory
        report_path = Path(self.base_output_dir) / "download_report.json"
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
            
        # Also save comprehensive summary for marketers/data scientists
        self.generate_comprehensive_summary(report)
            
        return report
