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

- **🌐 Complete Website Download** - Downloads all pages from a website (same domain only)
- **🗺️ Intelligent Sitemap Detection** - Automatically finds and parses XML sitemaps
- **⚡ WordPress Detection & Support** - Detects WordPress sites and finds WP-specific sitemaps
- **📁 Interactive File Browser** - Beautiful terminal file browser with pagination and navigation
- **📄 Dual Output Formats**:
  - Static HTML files for offline browsing
  - AI-friendly Markdown files for parsing and analysis
  - Sitemap.md files for both formats with relative links
- **🎨 Beautiful Terminal UI** - Rich interface with progress bars, tables, and panels
- **⚙️ Configurable Settings** - Environment-based configuration
- **🔒 Safe Domain Filtering** - Only downloads from the same domain to prevent abuse
- **📊 Comprehensive Reporting** - Detailed download reports with WordPress info and statistics
- **🛡️ Robust Error Handling** - Graceful handling of network errors and edge cases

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

# Clean for GitHub deployment (removes ALL user data, logs, .env files)
./run.sh --clean

# Show help
./run.sh --help
```

## 📖 Usage Guide

### Main Menu Options

1. **Download a website** - Enter a URL and download the entire site
2. **Browse downloaded files** - Use the interactive file browser
3. **View application settings** - Check current configuration
4. **Exit application** - Quit the program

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

1. Run `./run.sh`
2. Choose option 1 (Download a website)
3. Enter URL: `https://example.com`
4. Watch the beautiful progress indicators
5. Browse downloaded files with option 2
6. View results in `static_sites/` and `markdown_output/`

## 📁 Output Structure

### Static HTML Files (`static_sites/`)
```
static_sites/
└── example.com/
    ├── index.html
    ├── sitemap.md          # ← Navigation sitemap with HTML links
    ├── about.html
    ├── contact/
    │   └── index.html
    └── blog/
        ├── post1.html
        └── post2.html
```

Perfect for:
- 🌐 Offline browsing
- 📱 Local website testing
- 🔗 Preserving link structure
- 🗺️ Easy navigation via sitemap.md

### Markdown Files (`markdown_output/`)
```
markdown_output/
└── example.com/
    ├── index.md
    ├── sitemap.md          # ← Navigation sitemap with MD links
    ├── about.md
    ├── contact/
    │   └── index.md
    └── blog/
        ├── post1.md
        └── post2.md
```

Each Markdown file includes:
- 📋 Metadata header (URL, title, domain, timestamp)
- 📝 Clean, formatted content
- 🤖 AI-optimized structure

The `sitemap.md` includes:
- 📊 Site statistics and WordPress info
- 🗺️ Complete page listing with relative links
- ⚡ WordPress version and theme detection

Perfect for:
- 🤖 AI analysis and processing
- 📊 Content analysis
- 🔍 Search and indexing
- 📋 Site structure understanding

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

# Download limits
MAX_PAGES=1000          # Maximum pages to download
MAX_FILE_SIZE=50MB      # Maximum file size (not implemented yet)

# Output directories
STATIC_OUTPUT_DIR=static_sites
MARKDOWN_OUTPUT_DIR=markdown_output

# Optional authentication (if needed)
# AUTH_USERNAME=your_username
# AUTH_PASSWORD=your_password
```

### Default Settings

| Setting | Default Value | Description |
|---------|---------------|-------------|
| Request Delay | 1 second | Polite crawling delay |
| Max Retries | 3 attempts | Network error resilience |
| Timeout | 30 seconds | Request timeout |
| Max Pages | 1000 pages | Prevent runaway downloads |
| User Agent | Custom string | Respectful identification |

## 🧹 Preparing for GitHub Deployment

Before committing your project to GitHub, use the clean command to remove all sensitive data and user-generated content:

```bash
./run.sh --clean
```

### What gets cleaned:
- 🔐 **Credentials**: `.env` files (keeps `env.example`)
- 📊 **User Data**: Download reports, logs, downloaded content
- 🗑️ **Temporary Files**: Python cache, backup files, OS-specific files
- 💾 **Virtual Environment**: Complete `venv/` directory

### What stays (for GitHub):
- ✅ **Source Code**: All `.py` files
- ✅ **Documentation**: `README.md`, `LICENSE`
- ✅ **Configuration**: `requirements.txt`, `env.example`
- ✅ **Project Structure**: Empty output directories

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
- **`website_downloader.log`** - Detailed operation logs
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
  "static_output_dir": "static_sites/example.com",
  "markdown_output_dir": "markdown_output/example.com",
  "downloaded_files": [...]
}
```

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- 🔧 Additional output formats
- 🎨 More UI themes
- 🔍 Search functionality
- 📱 Mobile-friendly output
- 🔐 Advanced authentication
- 🚀 Performance optimizations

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

1. Check the logs in `website_downloader.log`
2. Review the download report JSON files
3. Use `./run.sh --help` for script options
4. Check environment configuration in `.env`

## 🎯 Use Cases

### For Developers
- 📱 Offline testing of websites
- 🔧 Website migration and archival
- 🧪 Performance testing with static content

### For Researchers
- 📊 Content analysis and research
- 🤖 AI training data preparation
- 📈 Website structure analysis

### For Content Creators
- 📝 Content backup and archival
- 🔍 Competitive analysis
- 📋 Content auditing

### For AI/ML Projects
- 🤖 Training data collection
- 📝 Text analysis and NLP
- 🔍 Content classification

---