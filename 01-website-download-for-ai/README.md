**Happy downloading!** 🕷️✨

Made with my 🧠 with the help of Cursor AI.

## Support and Connect

If you find this project useful, consider supporting me by buying me a coffee at:
[buycoffee.to/ai-tools](https://buycoffee.to/ai-tools).

Feel free to connect with me:
- **Name**: Jarosław Tabor
- **Website**: [jarektabor.pl](http://jarektabor.pl)

# 🕷️ Website Downloader by Jarek Tabor

A powerful, interactive terminal application for downloading entire websites with beautiful UI and dual output formats.

## 🌟 Features

### Core Functionality
- **🌐 Complete Website Download** - Downloads all pages from a website (same domain only)
- **🗺️ Intelligent Sitemap Detection** - Automatically finds and parses XML sitemaps
- **⚡ WordPress Detection & Support** - Detects WordPress sites and finds WP-specific sitemaps
- **📁 Interactive File Browser** - Beautiful terminal file browser with pagination and navigation
- **🔒 Safe Domain Filtering** - Only downloads from the same domain to prevent abuse
- **🛡️ Robust Error Handling** - Graceful handling of network errors and edge cases

### Smart Download Management
- **🚦 System Limits & User Control** - Intelligent handling of large websites with user options
- **📋 CSV Export/Import** - Generate URL lists for manual selection and batch processing
- **⏱️ User Confirmation** - 5-second countdown with cancellation option before downloads
- **🎯 Selective Downloads** - Choose exactly which pages to download via CSV editing

### Advanced Output & Analysis
- **📄 Dual Output Formats**:
  - Static HTML files for offline browsing
  - AI-friendly Markdown files for parsing and analysis
  - Timestamped session directories for organization
- **📊 Comprehensive Technology Detection** - Identifies analytics, frameworks, CDNs, e-commerce platforms
- **🎨 Beautiful Terminal UI** - Rich interface with progress bars, tables, and panels
- **⚙️ Configurable Settings** - Environment-based configuration with system limits
- **📈 Marketing-Ready Reports** - Detailed analysis perfect for digital marketers and data scientists

## 🚀 Quick Start

### Prerequisites

- Python 3.7 or higher
- Internet connection
- Terminal/Command line access

### Installation & Usage

1. **Clone or download** this repository
2. **Run the application** with a single command:

```bash
./run.sh
```

That's it! The script will:
- ✅ Check Python version
- ✅ Create virtual environment
- ✅ Install dependencies
- ✅ Set up configuration
- ✅ Create output directories
- ✅ Launch the interactive application

### Alternative Commands

```bash
# Setup only (don't run)
./run.sh --setup

# Clean for GitHub deployment (removes ALL user data, logs, .env, output/, CSV files)
./run.sh --clean

# Show help
./run.sh --help
```

## 📖 Usage Guide

### Main Menu Options

1. **Download a website** - Enter a URL and download the entire site with smart options
2. **Download from CSV file** - Import and download from a pre-selected URL list
3. **Browse downloaded files** - Use the interactive file browser
4. **View application settings** - Check current configuration
5. **Exit application** - Quit the program

### Interactive File Browser

The file browser provides intuitive navigation:

- **Numbers (1, 2, 3...)** - Select items
- **'n' or 'next'** - Next page
- **'p' or 'prev'** - Previous page
- **'f' or 'first'** - First page
- **'l' or 'last'** - Last page
- **'q' or 'quit'** - Exit browser
- **'.' or 'type'** - Type path manually

### Example Usage Flow

#### Standard Website Download
1. Run `./run.sh`
2. Choose option 1 (Download a website)
3. Enter URL: `https://example.com`
4. After sitemap analysis, choose from:
   - **1) Download website** - Direct download
   - **2) Generate URL structure as CSV** - Export for manual editing
   - **3) Generate CSV & download** - Export and download in one step
   - **4) Cancel** - Exit
5. Watch the 5-second countdown (press Ctrl+C to cancel)
6. Monitor beautiful progress indicators
7. Browse results in timestamped `output/` folders

#### CSV-Based Selective Download
1. Run `./run.sh`
2. Choose option 2 (Download from CSV file)
3. Use file browser to select your CSV file
4. Watch download progress for selected URLs only
5. View results organized by session timestamp

## 📁 Output Structure

### New Timestamped Session Structure
Each download creates a unique timestamped directory to prevent conflicts:

```
output/
└── example.com-2025-01-02-143015/
    ├── static_html/
    │   ├── index.html
    │   ├── sitemap.md          # ← Navigation sitemap with HTML links
    │   ├── about.html
    │   ├── contact/
    │   │   └── index.html
    │   └── blog/
    │       ├── post1.html
    │       └── post2.html
    ├── markdown/
    │   ├── index.md
    │   ├── sitemap.md          # ← Navigation sitemap with MD links
    │   ├── about.md
    │   ├── contact/
    │   │   └── index.md
    │   └── blog/
    │       ├── post1.md
    │       └── post2.md
    ├── download_report.json    # ← Basic download statistics
    ├── comprehensive_summary.json  # ← Detailed analysis (JSON)
    ├── comprehensive_summary.md    # ← Human-readable report
    └── urls_to_download_*.csv      # ← CSV export files (when generated)
```

### Benefits of New Structure
- **🚫 No Conflicts** - Each session gets its own directory
- **📅 Chronological** - Easy to find downloads by date/time
- **📦 Complete** - All related files in one place
- **🔍 Organized** - Clear separation of formats and reports

### Static HTML Files
Perfect for:
- 🌐 Offline browsing
- 📱 Local website testing
- 🔗 Preserving link structure
- 🗺️ Easy navigation via sitemap.md

### Markdown Files
Each Markdown file includes:
- 📋 Metadata header (URL, title, domain, timestamp)
- 📝 Clean, formatted content
- 🤖 AI-optimized structure

Perfect for:
- 🤖 AI analysis and processing
- 📊 Content analysis
- 🔍 Search and indexing
- 📋 Site structure understanding

### Comprehensive Analysis Reports
The new comprehensive summary includes:
- **🔧 Technology Stack** - Analytics, frameworks, CDNs detected
- **📊 SEO Analysis** - Sitemap availability, internal links
- **📈 Performance Metrics** - Success rates, file sizes
- **⚡ WordPress Details** - Version, theme, plugins (if applicable)

### Example Sitemap.md Output
```markdown
# Sitemap for example.com

Generated on: 2025-01-02 14:30:15
Total pages: 25
WordPress site: Yes
WordPress version: 6.3.1
WordPress theme: twentytwentythree

## Pages

| Page | Local File |
|------|------------|
| Home | [index.md](index.md) |
| about | [about.md](about.md) |
| contact | [contact.md](contact.md) |
| blog/post-1 | [blog/post-1.md](blog/post-1.md) |
| blog/post-2 | [blog/post-2.md](blog/post-2.md) |
```

## ⚙️ Configuration

### Environment Variables

Create or modify `.env` file:

```bash
# Request settings
USER_AGENT=Mozilla/5.0 (compatible; WebsiteDownloader/1.0)
REQUEST_DELAY=1          # Seconds between requests
MAX_RETRIES=3           # Failed request retries
TIMEOUT=30              # Request timeout in seconds

# System limits (hard limits to protect resources)
# When a website has more pages than MAX_PAGES, the user will be prompted to:
# 1. Export all URLs to CSV for manual selection
# 2. Download only the first MAX_PAGES pages
# 3. Cancel the download
MAX_PAGES=50            # System limit - user gets options when exceeded
MAX_FILE_SIZE=5MB       # Maximum file size limit

# Note: Authentication features are planned for future releases
# See BACKLOG.md for upcoming authentication options
```

### Smart Limit Handling
When a website has more pages than `MAX_PAGES`, users get these options:
1. **Download website** - Download up to the limit
2. **Generate URL structure as CSV** - Export all URLs for manual selection
3. **Generate CSV & download** - Export CSV and download selected pages
4. **Cancel** - Exit without downloading

### Default Settings

| Setting | Default Value | Description |
|---------|---------------|-------------|
| Request Delay | 1 second | Polite crawling delay |
| Max Retries | 3 attempts | Network error resilience |
| Timeout | 30 seconds | Request timeout |
| Max Pages | 50 pages | System limit with user options |
| Max File Size | 5MB | File size limit |
| User Agent | Custom string | Respectful identification |

### CSV File Format
For selective downloads, CSV files use this format:
```csv
Number,URL,Queue
1,https://example.com,yes
2,https://example.com/about,yes
3,https://example.com/contact,no
4,https://example.com/products,yes
```
- **Number**: Sequential numbering
- **URL**: Full URL to download
- **Queue**: `yes` to download, `no` to skip

## 🧹 Preparing for GitHub Deployment

Before committing your project to GitHub, use the clean command to remove all sensitive data and user-generated content:

```bash
./run.sh --clean
```

### What gets cleaned:
- 🔐 **Credentials**: `.env` files (keeps `env.example`)
- 📊 **User Data**: Download reports, logs, `output/` directory, CSV exports (`urls_to_download_*.csv`)
- 🗂️ **Legacy Directories**: `static_sites/`, `markdown_output/` (old structure)
- 🗑️ **Temporary Files**: Python cache, backup files, OS-specific files
- 💾 **Virtual Environment**: Complete `venv/` directory

### What stays (for GitHub):
- ✅ **Source Code**: All `.py` files
- ✅ **Documentation**: `README.md`, `LICENSE`, `IMPROVEMENTS.md`
- ✅ **Configuration**: `requirements.txt`, `env.example`
- ✅ **Examples**: `sample_urls.csv` for CSV format reference

Perfect for creating a clean repository ready for public sharing! 🚀

## 🛠️ Technical Details

### Architecture

- **`main.py`** - Interactive terminal application
- **`website_downloader.py`** - Core downloading logic
- **`file_browser.py`** - Interactive file browser
- **`run.sh`** - Setup and execution script

### Dependencies

- **`requests`** - HTTP requests
- **`beautifulsoup4`** - HTML parsing
- **`html2text`** - HTML to Markdown conversion
- **`rich`** - Beautiful terminal UI
- **`colorama`** - Cross-platform colors
- **`pathvalidate`** - Safe file naming
- **`python-dotenv`** - Environment configuration

### Features in Detail

#### Domain Filtering
- Automatically detects base domain
- Filters out external links
- Handles www/non-www variants
- Prevents abuse and respects boundaries

#### Sitemap Detection & Processing
- Automatically checks `/sitemap.xml`, `/sitemap_index.xml`, and other common locations
- Parses `robots.txt` for sitemap declarations
- Supports WordPress-specific sitemaps (`/wp-sitemap.xml`, etc.)
- Handles sitemap indexes with recursive parsing
- Extracts URLs from both XML and text sitemaps
- Validates all URLs against domain restrictions

#### WordPress Detection
- Detects WordPress installations automatically
- Extracts WordPress version from generator meta tags
- Identifies active themes and plugins
- Finds WordPress-specific paths (`/wp-content/`, `/wp-admin/`)
- Searches for additional WordPress sitemap formats
- Displays WordPress information in reports and sitemaps

#### File Processing
- Converts relative links in HTML
- Sanitizes filenames for filesystem
- Handles special characters and Unicode
- Creates proper directory structure
- Generates navigation sitemaps for both output formats

#### Error Handling
- Network timeouts and retries
- Permission errors
- Invalid URLs
- XML parsing errors
- File system errors
- Graceful degradation

## 📊 Logging and Reports

### Log Files
- **`output/[domain]-[timestamp]/website_downloader.log`** - Detailed operation logs (session-specific)
- **`download_report_[domain].json`** - Structured download reports

### Report Contents
```json
{
  "start_url": "https://example.com",
  "base_domain": "example.com",
  "total_pages": 25,
  "successful_downloads": 23,
  "failed_urls": 2,
  "sitemap_urls_found": 15,
  "is_wordpress": true,
  "wordpress_info": {
    "is_wordpress": true,
    "version": "6.3.1",
    "theme": "twentytwentythree",
    "plugins": ["contact-form-7", "yoast-seo"],
    "wp_content_url": "https://example.com/wp-content/"
  },
  "base_output_dir": "output/example.com-2025-01-02-143015",
  "static_output_dir": "output/example.com-2025-01-02-143015/static_html",
  "markdown_output_dir": "output/example.com-2025-01-02-143015/markdown",
  "downloaded_files": [...]
}
```

### Comprehensive Analysis Report
The new `comprehensive_summary.json` includes:
```json
{
  "website_analysis": {
    "domain": "example.com",
    "total_pages_found": 45,
    "pages_downloaded": 23,
    "is_wordpress": true
  },
  "technologies_detected": {
    "analytics": ["Google Analytics", "Facebook Pixel"],
    "frameworks": ["jQuery", "Bootstrap"],
    "cdn": ["Cloudflare"],
    "ecommerce": ["WooCommerce"]
  },
  "seo_analysis": {
    "sitemap_available": true,
    "total_internal_links": 23
  },
  "download_performance": {
    "success_rate": 95.8,
    "failed_downloads": 1
  }
}
```

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- 🔧 Additional output formats (JSON, XML, etc.)
- 🎨 More UI themes and customization
- 🔍 Search functionality within downloaded content
- 📱 Mobile-friendly output formats
- 🔐 Authentication methods (see BACKLOG.md)
- 🚀 Performance optimizations and parallel downloads
- 🌐 Web interface for public deployment
- 📊 Advanced analytics and reporting features

## 📄 License

MIT License - see LICENSE file for details.

## 🆘 Troubleshooting

### Common Issues

**Python version error**
```bash
# Install Python 3.7+
# macOS: brew install python3
# Ubuntu: sudo apt install python3
# Windows: Download from python.org
```

**Permission denied**
```bash
chmod +x run.sh
```

**Virtual environment issues**
```bash
./run.sh --clean  # Clean for GitHub deployment
```

**Network errors**
- Check internet connection
- Verify URL is accessible
- Some sites may block automated requests

### Getting Help

1. Check the logs in `output/[domain]-[timestamp]/website_downloader.log`
2. Review the download report JSON files
3. Use `./run.sh --help` for script options
4. Check environment configuration in `.env`

## 🎯 Use Cases

### For Digital Marketers
- 📊 **Technology Stack Analysis** - Identify competitors' tools and platforms
- 🔍 **SEO Auditing** - Analyze site structure and optimization
- 📈 **Competitive Research** - Study competitor websites systematically
- 📋 **Content Strategy** - Analyze content patterns and structures

### For Developers
- 📱 **Offline Testing** - Test websites without internet connection
- 🔧 **Website Migration** - Archive and migrate existing sites
- 🧪 **Performance Testing** - Test with static content for speed analysis
- 📦 **Backup Solutions** - Create comprehensive website backups

### For Data Scientists & Researchers
- 📊 **Content Analysis** - Systematic website content research
- 🤖 **AI Training Data** - Collect structured web content for ML
- 📈 **Web Analytics** - Study website patterns and technologies
- 🔍 **Market Research** - Analyze industry website trends

### For Content Creators & Agencies
- 📝 **Content Auditing** - Comprehensive content inventory
- 🔍 **Competitive Analysis** - Study competitor content strategies
- 📋 **Client Reporting** - Generate detailed website analysis reports
- 💼 **Proposal Preparation** - Analyze client websites before pitching

### For AI/ML Projects
- 🤖 **Training Data Collection** - Gather clean, structured web content
- 📝 **NLP Processing** - Process website content for language models
- 🔍 **Content Classification** - Categorize and analyze web content
- 📊 **Technology Detection** - Build datasets of technology usage patterns

---