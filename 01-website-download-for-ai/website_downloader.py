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
from pathlib import Path
from urllib.parse import urljoin, urlparse, unquote
from typing import Set, List, Dict, Optional, Tuple
import logging

import requests
from bs4 import BeautifulSoup
import html2text
from rich.console import Console
from rich.progress import Progress, TaskID
from rich.panel import Panel
from rich.table import Table
from rich import box
from colorama import init, Fore, Back, Style
from pathvalidate import sanitize_filename
from dotenv import load_dotenv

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
        self.is_wordpress: bool = False
        self.wordpress_info: Dict = {}
        
        # Configuration from environment or defaults
        self.user_agent = os.getenv('USER_AGENT', 'Mozilla/5.0 (compatible; WebsiteDownloader/1.0)')
        self.request_delay = float(os.getenv('REQUEST_DELAY', '1'))
        self.max_retries = int(os.getenv('MAX_RETRIES', '3'))
        self.timeout = int(os.getenv('TIMEOUT', '30'))
        self.max_pages = int(os.getenv('MAX_PAGES', '1000'))
        self.static_output_dir = os.getenv('STATIC_OUTPUT_DIR', 'static_sites')
        self.markdown_output_dir = os.getenv('MARKDOWN_OUTPUT_DIR', 'markdown_output')
        
        # Setup session headers
        self.session.headers.update({
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('website_downloader.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # HTML to Markdown converter setup
        self.html2text = html2text.HTML2Text()
        self.html2text.ignore_links = False
        self.html2text.ignore_images = False
        self.html2text.ignore_emphasis = False
        self.html2text.body_width = 0  # Don't wrap lines
        self.html2text.unicode_snob = True
        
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
            box=box.DOUBLE,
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
        
    def pause_for_user(self):
        """Pause execution and wait for user input"""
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
            
            self.show_info(f"Extracted {len(urls)} URLs from sitemap: {sitemap_url}")
            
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
        
    def save_static_file(self, url: str, content: str, base_domain: str) -> str:
        """Save HTML content as static file"""
        parsed = urlparse(url)
        
        # Create directory structure
        domain_dir = Path(self.static_output_dir) / sanitize_filename(base_domain)
        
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
        
        # Create directory structure
        domain_dir = Path(self.markdown_output_dir) / sanitize_filename(base_domain)
        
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
            self.logger.error(f"Error converting {url} to markdown: {e}")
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
        static_sitemap_path = Path(self.static_output_dir) / sanitize_filename(base_domain) / "sitemap.md"
        static_sitemap_path.parent.mkdir(parents=True, exist_ok=True)
        with open(static_sitemap_path, 'w', encoding='utf-8') as f:
            f.write(static_sitemap_content)
        
        # Save markdown sitemap
        markdown_sitemap_path = Path(self.markdown_output_dir) / sanitize_filename(base_domain) / "sitemap.md"
        markdown_sitemap_path.parent.mkdir(parents=True, exist_ok=True)
        with open(markdown_sitemap_path, 'w', encoding='utf-8') as f:
            f.write(markdown_sitemap_content)
        
        return str(static_sitemap_path), str(markdown_sitemap_path)
        
    def crawl_website(self, start_url: str) -> Dict:
        """Main crawling function"""
        self.show_header("🕷️  Website Crawler", f"Starting crawl of: {start_url}")
        
        # Normalize start URL
        start_url = self.normalize_url(start_url)
        base_domain = urlparse(start_url).netloc
        
        # Initialize tracking
        urls_to_visit = [start_url]
        self.visited_urls.clear()
        self.failed_urls.clear()
        self.downloaded_files.clear()
        self.sitemap_urls.clear()
        self.is_wordpress = False
        self.wordpress_info = {}
        
        # Create output directories
        Path(self.static_output_dir).mkdir(exist_ok=True)
        Path(self.markdown_output_dir).mkdir(exist_ok=True)
        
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
            for sitemap_url in found_sitemaps:
                self.show_info(f"Parsing sitemap: {sitemap_url}")
                sitemap_urls = self.parse_sitemap(sitemap_url)
                self.sitemap_urls.update(sitemap_urls)
                
            if self.sitemap_urls:
                self.show_success(f"Extracted {len(self.sitemap_urls)} URLs from sitemaps")
                # Add sitemap URLs to the crawling queue (but avoid duplicates)
                for url in self.sitemap_urls:
                    if url not in urls_to_visit:
                        urls_to_visit.append(url)
        else:
            self.show_info("No sitemaps found, will rely on link crawling")
        
        with Progress() as progress:
            task = progress.add_task("[cyan]Downloading pages...", total=None)
            
            while urls_to_visit and len(self.visited_urls) < self.max_pages:
                current_url = urls_to_visit.pop(0)
                
                if current_url in self.visited_urls:
                    continue
                    
                self.visited_urls.add(current_url)
                progress.update(task, description=f"[cyan]Downloading: {current_url[:60]}...")
                
                # Download page
                result = self.download_page(current_url)
                if not result:
                    continue
                    
                content, content_type = result
                
                # Save static file
                static_path = self.save_static_file(current_url, content, base_domain)
                
                # Save markdown file
                markdown_path = self.save_markdown_file(current_url, content, base_domain)
                
                # Track downloaded file
                self.downloaded_files.append({
                    'url': current_url,
                    'static_path': static_path,
                    'markdown_path': markdown_path,
                    'size': len(content)
                })
                
                # Extract new links
                new_links = self.extract_links(content, current_url)
                for link in new_links:
                    if link not in self.visited_urls and link not in urls_to_visit:
                        urls_to_visit.append(link)
                
                # Update progress
                progress.update(task, advance=1, total=len(self.visited_urls) + len(urls_to_visit))
                
                # Respect rate limiting
                time.sleep(self.request_delay)
                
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
            'static_output_dir': str(Path(self.static_output_dir) / sanitize_filename(base_domain)),
            'markdown_output_dir': str(Path(self.markdown_output_dir) / sanitize_filename(base_domain)),
            'downloaded_files': self.downloaded_files
        }
        
        # Save report
        report_path = Path(f"download_report_{sanitize_filename(base_domain)}.json")
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, indent=2, ensure_ascii=False)
            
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
        
        table.add_row("📁 Static Output", report['static_output_dir'])
        table.add_row("📝 Markdown Output", report['markdown_output_dir'])
        
        self.console.print(table)
        self.console.print()
        
        if report['failed_urls'] > 0:
            self.show_error(f"Some pages failed to download. Check website_downloader.log for details.")
        else:
            self.show_success("All pages downloaded successfully!")
            
        self.pause_for_user()
