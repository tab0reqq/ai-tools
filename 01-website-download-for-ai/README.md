# 🧠 AI-Ready Website Downloader

[![Python 3.8+](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![AI Optimized](https://img.shields.io/badge/AI-Optimized-brightgreen.svg)](https://github.com/Textualize/rich)

**The Only Website Downloader That Creates AI-Optimized Files** - Transform entire websites into perfectly formatted single files ready for NotebookLM, Claude, Gemini Pro, GPT, and Grok.

## 🎯 **What Makes This Different**

✨ **AI-First Design**: Creates 3 specialized formats (XML, JSON-LD, Enhanced Markdown) optimized for different AI models  
🧠 **Smart Structure Preservation**: Maintains complete website hierarchy with inline AI commands  
🚀 **One-Click AI Files**: Generate AI-ready consolidations during or after download  
⚡ **Intelligent Performance**: Auto-optimizes based on your system resources  
🛡️ **Production Ready**: Enhanced cleaning with dry-run safety for GitHub deployment

---

## 🧠 **Core AI Features**

### **AI-Optimized Single Files** (Our Unique Advantage)
Transform entire websites into AI-ready formats that preserve complete structure:

| Format | Best For | Key Features |
|--------|----------|-------------|
| **XML Structure** | Claude, NotebookLM | Hierarchical with inline AI commands |
| **JSON-LD Format** | Gemini Pro, GPT-4 | Schema.org compliant, structured data |
| **Enhanced Markdown** | Grok, General AI | Human-readable with AI annotations |

### **Smart Website Processing**
- **Intelligent Discovery**: Auto-detects sitemaps, WordPress, technology stack
- **Structure Preservation**: Maintains complete site hierarchy and relationships  
- **Inline AI Commands**: Guides AI models on content interpretation
- **Content Optimization**: Cleans and formats text for optimal AI processing

### **Professional Performance & Safety**
- **Auto-Optimized Concurrency**: Intelligent worker calculation based on system resources
- **Respectful Crawling**: Smart delays, realistic user agents, rate limiting protection  
- **Safe Deployment**: Enhanced cleaning with `--dry-run` preview option
- **Real-time Progress**: Beautiful terminal UI with live statistics and QR code support

---

## 🚀 Quick Start

1. **Clone & Setup**
   ```bash
   git clone <repository-url>
   cd website-downloader
   chmod +x run.sh
   ./run.sh
   ```

2. **First Run**
   - Application automatically sets up Python virtual environment
   - Installs all required dependencies
   - Shows animated system analysis
   - Launches beautiful terminal interface

3. **Download a Website**
   - Enter website URL (or type 'back' to return to menu)
   - Application analyzes your system for optimal performance
   - Choose download options based on site size
   - Monitor real-time progress with live statistics
   - Generate AI-optimized files during or after download

4. **🧠 Generate AI-Ready Files** ⭐ **Core Feature**
   ```bash
   # Choose "Generate AI-optimized single file" during website analysis
   # System processes ENTIRE website - no page limits!
   ```
   - **Complete Website Processing**: Crawls and processes ALL discovered pages
   - **XML**: Perfect for NotebookLM and Claude with inline AI commands  
   - **JSON-LD**: Ideal for Gemini Pro and GPT models with structured data
   - **Enhanced Markdown**: Great for Grok and general AI tools with annotations
   - **Comprehensive Coverage**: Single files containing complete website structure

5. **Configure & Deploy**
   ```bash
   ./run.sh --clean --dry-run  # Safe preview
   ./run.sh --clean           # Clean for GitHub
   ```

---

## 📖 How to Use

### Main Menu Options

1. **Download a website** - Full website crawling with comprehensive AI optimization options
2. **Download from CSV file** - Process specific URLs with full AI optimization (no limits!)  
3. **Browse downloaded files** - Integrated file explorer with AI file generation
4. **View application settings** - Advanced configuration with auto-optimization
5. **Exit application** - Enhanced exit with QR code support

### **🧠 AI Integration** ⭐

After website analysis (discovers ALL pages via sitemaps & links), you'll see:
- **Option 1**: Download website (traditional HTML/Markdown files)
- **Option 2**: **Generate AI-optimized file** (processes ENTIRE discovered website!) ⭐
- **Option 3**: Export sitemap URLs to CSV
- **Option 4**: Export CSV & start downloading  
- **Option 5**: Cancel

**Option 2 is our unique feature** - it crawls and processes every discovered page to create comprehensive AI-ready files!

### Settings Menu Features

**Main Settings Options:**
1. 🔄 **Recalculate concurrency** - Live system analysis with detailed metrics
2. ⚙️ **Manual concurrency override** - Fine-tuning with safety warnings
3. 📊 **Configure download limits** - Pages and file size management
4. 🌐 **Configure request settings** - User agents, delays, and timeouts
5. 📄 **View .env file location** - Environment configuration guidance
6. ↩️ **Return to main menu** - Easy navigation

**Download Limits Configuration:**
- **Max Pages**: Smart recommendations based on site type
- **Max File Size**: Memory-safe limits with best practices

**Request Settings Configuration:**  
- **User Agent Selection**: Realistic browser identification
- **Request Delay**: Respectful crawling with rate limit protection
- **Timeout Settings**: Balance of speed and reliability

### Download Process

The downloader follows this intelligent workflow:

1. **URL Input with Navigation** - Enter URL or type 'back' to return
2. **Animated System Analysis** - Professional loading with progress tracking
3. **URL Validation** - Ensures proper website format
4. **WordPress Detection** - Identifies and analyzes WordPress sites
5. **Sitemap Discovery** - Finds and parses XML sitemaps
6. **Smart Limits Check** - Protects against overwhelming downloads
7. **User Confirmation** - 5-second countdown with cancellation option
8. **Concurrent Downloads** - Optimized parallel processing
9. **Live Progress Tracking** - Real-time statistics (per-session only)
10. **Comprehensive Summary** - Detailed download report

---

## ⚙️ Configuration

### Interactive Settings Menu

Access the comprehensive settings interface from the main menu:

- **🔄 Live Concurrency Calculation**: Real-time system analysis
- **⚙️ Manual Override Options**: Fine-tune with safety warnings
- **📊 Download Limits Configuration**: Pages and file size controls
- **🌐 Request Settings**: User agent, delays, and timeouts
- **📄 Environment File Management**: Direct .env file guidance

### Environment Settings

Copy `env.example` to `.env` and customize:

```bash
cp env.example .env
```

### Comprehensive Settings

| Setting | Default | Best Practices | Description |
|---------|---------|----------------|-------------|
| `USER_AGENT` | Generic | Browser-like | Realistic browser identification |
| `REQUEST_DELAY` | 1s | 1-2s recommended | Respectful crawling delay |
| `MAX_RETRIES` | 3 | 3-5 recommended | Network error resilience |
| `TIMEOUT` | 30s | 20-30s recommended | Request timeout |
| `MAX_PAGES` | 50 | 10-100 by site size | System limit with user options |
| `MAX_FILE_SIZE` | 5MB | 3-5MB recommended | Individual file size limit |
| `MAX_CONCURRENT_DOWNLOADS` | auto | auto recommended | Intelligent worker calculation |

### User Agent Management

User agent strings are now managed in a separate `user_agents.json` configuration file for easy maintenance and extensibility.

**Predefined Options (organized by category):**

**🖥️ Desktop Browsers:**
- **MacBook M4 Pro (Safari 18.6)**: Modern macOS environment
- **Corporate Windows (Chrome 120)**: Typical business setup  
- **Ubuntu Laptop (Firefox 121)**: Linux development environment

**📱 Mobile Browsers:**
- **iPhone 12 (Safari 18.6)**: Mobile testing for responsive sites
- **Samsung Galaxy S23 (Chrome 120)**: Modern Android smartphone

**📊 Tablet Browsers:**
- **iPad Pro (Safari 18.6)**: Tablet testing and responsive design

**➕ Custom Option:** Paste your own user agent string

**🔧 Adding New User Agents:**
Edit `user_agents.json` to add new options:
```json
{
  "user_agents": {
    "your_device": {
      "name": "Your Device Name",
      "ua": "Your User Agent String",
      "description": "Description of the device/browser",
      "category": "desktop|mobile|tablet",
      "platform": "macOS|Windows|Linux|iOS|Android|iPadOS"
    }
  }
}
```

---

## 🎛️ Advanced Features

### System Limits and User Options

When a website exceeds the configured `MAX_PAGES` limit, users receive intelligent options:

1. **Generate URL structure as CSV** - Export all URLs for manual selection
2. **Generate CSV & download** - Export CSV and download selected pages
3. **Cancel** - Exit without downloading

### Default Settings

| Setting | Default Value | Description |
|---------|---------------|-------------|
| Request Delay | 1 second | Polite crawling delay |
| Max Retries | 3 attempts | Network error resilience |
| Timeout | 30 seconds | Request timeout |
| Max Pages | 50 pages | System limit with user options |
| Max File Size | 5MB | File size limit |
| User Agent | Custom string | Respectful identification |
| **Concurrent Workers** | **auto** | **Intelligent system analysis** |

#### 🚀 Concurrency Performance Examples

**Your System Performance (varies by hardware):**
```
Sequential Mode:  50 pages × 2s delay = 100+ seconds
Concurrent Mode:  50 pages ÷ N workers = 10-20 seconds
Result:          5-10x performance improvement! 🔥
```

**Intelligent Worker Calculation:**
- **12-core system**: ~14 workers (with load balancing)
- **8-core system**: ~9-12 workers (depending on load)  
- **4-core system**: ~6-8 workers (with memory limits)
- **2-core system**: ~4-5 workers (minimum efficiency)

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

Before committing your project to GitHub, use the enhanced clean command with built-in safety features:

### Safe Preview First (Recommended)
```bash
./run.sh --clean --dry-run  # Preview what would be deleted (completely safe)
```

### Actual Cleaning
```bash
./run.sh --clean  # Clean for GitHub deployment
```

### 🛡️ Enhanced Safety Features
- **Dry-run option**: Preview all deletions before executing
- **Source code protection**: Explicitly preserves all Python files and AI modules
- **Smart file detection**: Distinguishes between user data and source code
- **Comprehensive feedback**: Shows exactly what will be preserved vs. removed

### What gets cleaned:
- 🔐 **Credentials**: `.env` files (keeps `env.example`) 
- 📊 **User Data**: Download reports, logs, `output/` directory, CSV exports
- 🗂️ **Legacy Directories**: `static_sites/`, `markdown_output/` (old structure)
- 🗑️ **Temporary Files**: Python cache, backup files, OS-specific files
- 🧠 **AI Cache Files**: `ai_formats/__pycache__/` (regenerates automatically)

### 🛡️ What gets preserved:
- ✅ **AI Consolidation System**: `ai_consolidator.py` and `ai_formats/` directory
- ✅ **Core Application**: `main.py`, `website_downloader.py`, and all `.py` files
- ✅ **Documentation**: `README.md`, `LICENSE`, and configuration templates
- ✅ **Configuration**: `env.example`, `user_agents.json`, `requirements.txt`

### Script Options
```bash
./run.sh --help                 # Show all available options
./run.sh --clean --dry-run      # Safe preview of what would be deleted
./run.sh --clean               # Actually perform cleaning
./run.sh --setup              # Setup environment only
./run.sh                       # Normal run (default)
```

---

## 🎯 Real-time Progress Dashboard

```
┌─────────────────────────────────────────────────────────────┐
│ 🕷️  Downloading: example.com                               │
├─────────────────────────────────────────────────────────────┤
│ ████████████████████░░░░ 75% • 38/50 • 2.3MB/s • 00:05    │
├─────────────────────────────────────────────────────────────┤
│ 🔥 Workers: 14    ✅ Completed: 38    ❌ Failed: 0         │
│ 📊 Speed: 2.3MB/s    💾 Downloaded: 15.2MB                 │
├─────────────────────────────────────────────────────────────┤
│                ☕ Support This Project!                     │
│         Help keep this tool free and awesome!              │
│         🌐 Support: buycoffee.to/ai-tools                   │
│     Your support helps maintain and improve this tool      │
└─────────────────────────────────────────────────────────────┘
```

### Dashboard Features
- **🎯 Real-time Progress**: Live progress bars with completion percentage
- **⚡ Speed Monitoring**: Download speeds and transfer rates  
- **📊 Live Statistics**: Worker count, completed/failed downloads, total bytes (per-session)
- **💝 Support Integration**: Text-based support messages (no QR codes)
- **🎨 Beautiful Styling**: Rich terminal UI with colors and animations
- **🔄 Auto-refresh**: Updates every 0.5 seconds for smooth experience
- **🔄 Session Isolation**: Statistics reset for each new download

### Animation System
- **Professional Loading Screens**: Multi-phase system analysis
- **Progress Indicators**: Smooth spinner animations with progress bars
- **Timing Control**: Minimum display duration for better UX
- **Different Animations**: Initial setup vs recalculation contexts
- **System Feedback**: Real CPU, memory, and load analysis during animations

## 📊 Logging and Reports

### Log Files
- **`output/[domain]-[timestamp]/website_downloader.log`** - Detailed operation logs (session-specific)
- **`download_report_[domain].json`** - Structured download reports

### Report Contents
```json
{
  "start_url": "https://example.com",
  "base_domain": "example.com",
  "total_pages": 42,
  "successful_downloads": 40,
  "failed_urls": 2,
  "is_wordpress": true,
  "wordpress_info": {
    "version": "6.3.1",
    "theme": "twentytwentythree",
    "plugins": ["contact-form-7", "yoast-seo"]
  },
  "technologies_detected": {
    "analytics": ["Google Analytics", "Facebook Pixel"],
    "frameworks": ["React", "jQuery"],
    "cdn": ["Cloudflare"],
    "cms": ["WordPress"]
  }
}
```

## 🎨 Output Structure

Each download creates a timestamped directory:

```
output/
└── example.com-2024-01-15-143022/
    ├── static_html/           # Original HTML files
    ├── markdown/              # Standard Markdown conversion  
    ├── 🧠 ai_optimized_example.com_xml_20241203_143022.xml       # ⭐ XML for Claude/NotebookLM
    ├── 🧠 ai_optimized_example.com_json_20241203_143022.json     # ⭐ JSON-LD for Gemini/GPT  
    ├── 🧠 ai_optimized_example.com_markdown_20241203_143022.md   # ⭐ Enhanced MD for Grok
    ├── comprehensive_summary.json    # Technology analysis
    ├── download_report.json          # Session statistics
    └── website_downloader.log        # Detailed logs
```

**🎯 The AI-optimized files (marked with 🧠) are our unique value - single files containing complete website structure ready for any AI model!**

## 🧠 AI-Optimized File Generation ⭐

**This is what makes our tool unique** - we're the only website downloader that creates AI-ready single files optimized for different AI models. These files preserve complete website structure while being perfectly formatted for AI analysis.

### 📋 Available Formats

#### 1. XML Structure Format
- **Best for:** Claude (Anthropic), NotebookLM, complex analysis tasks
- **Features:** 
  - Hierarchical XML structure with inline AI commands
  - Complete metadata preservation
  - Clear content delineation with XML comments
  - Optimized for structured AI processing

#### 2. JSON-LD Format  
- **Best for:** Gemini Pro, GPT models, structured data analysis
- **Features:**
  - Schema.org compliant structure
  - Linked data annotations
  - Machine-readable format perfect for API integration
  - Comprehensive metadata and content statistics

#### 3. Enhanced Markdown Format
- **Best for:** Grok, general AI models, human-readable analysis
- **Features:**
  - Clean, structured markdown with AI command comments
  - Hierarchical content organization
  - Excellent readability for both humans and AI
  - Compatible with most documentation systems

### 🎯 How to Use AI Features

#### Method 1: Full Website AI Optimization (Recommended) ⭐
1. Select "Download a website" from main menu and enter your URL
2. When prompted with analysis options, choose "Generate AI-optimized single file" 
3. **The system will automatically:**
   - Discover ALL pages via sitemaps, links, and intelligent crawling
   - Process EVERY discovered page (no limits!)
   - Generate comprehensive AI-optimized files containing the complete website
4. Choose your preferred format(s) or select "All Formats" for maximum compatibility
5. Files contain the entire website structure - perfect for comprehensive AI analysis

#### Method 2: CSV-Based AI Optimization
1. Select "Download from CSV file" from main menu
2. Choose your CSV file with specific URLs
3. Select "Download AI-optimized file" option
4. **The system processes ALL URLs in your CSV file** (no 10-page limit!)
5. Perfect for targeted content selection or large enterprise sites

#### Method 3: From Existing Downloads (Legacy)  
1. Select "Browse downloaded files" from main menu 
2. Navigate to a completed download directory containing `download_report.json`
3. Generate AI files from previously downloaded content
4. Useful for creating different formats from existing downloads

#### Format Selection Guide
- **Choose XML** if using Claude (Anthropic) or NotebookLM
- **Choose JSON-LD** if using Gemini Pro or GPT models
- **Choose Enhanced Markdown** if using Grok or need human-readable format
- **Choose All Formats** for maximum compatibility across different AI tools

### 📄 AI File Examples

#### XML Format Structure:
```xml
<ai_optimized_website>
  <!-- INLINE_COMMAND: Website metadata for AI context -->
  <metadata>
    <domain>example.com</domain>
    <total_pages>42</total_pages>
    <wordpress detected="true">
      <version>6.3.1</version>
      <theme>twentytwentythree</theme>
    </wordpress>
  </metadata>
  
  <!-- INLINE_COMMAND: Hierarchical website structure -->
  <site_structure>
    <level depth="0">
      <page url="/" title="Home" content_type="homepage"/>
    </level>
  </site_structure>
  
  <!-- INLINE_COMMAND: Individual page content -->
  <pages total_count="42">
    <page level="0" content_type="homepage">
      <url>https://example.com</url>
      <title>Welcome to Example</title>
      <!-- INLINE_COMMAND: Main page content begins -->
      <content>Page content here...</content>
      <!-- INLINE_COMMAND: Main page content ends -->
    </page>
  </pages>
</ai_optimized_website>
```

#### Enhanced Markdown Structure:
```markdown
<!-- AI_COMMAND: Website optimized for AI analysis -->
<!-- AI_METADATA: domain=example.com, pages=42, wordpress=true -->

# Website: example.com
**Downloaded:** 2025-01-03 | **Pages:** 42 | **WordPress:** Yes

## Site Structure
<!-- AI_COMMAND: Hierarchical website organization -->
- 🏠 Home (/)
  - ℹ️ About Us (/about)
    - 📄 Our Team (/about/team)

---

## Page Content
<!-- AI_COMMAND: Individual page content for analysis -->

<!-- AI_PAGE_START: url=https://example.com, title=Home, type=homepage -->
### 🏠 Home
**URL:** https://example.com
**Content:** [Page content here...]
<!-- AI_PAGE_END -->
```

### 🎯 AI Model Recommendations

| AI Model/Tool | Recommended Format | Key Advantage |
|---------------|-------------------|---------------|
| **🔗 NotebookLM** | XML | Perfect structure preservation + inline commands |
| **🤖 Claude** | XML | Native XML parsing + AI command interpretation |
| **✨ Gemini Pro** | JSON-LD | Schema.org structured data + API-ready format |
| **💬 GPT-4/ChatGPT** | JSON-LD | Superior JSON handling + comprehensive metadata |
| **🚀 Grok** | Enhanced Markdown | Optimal readability + AI annotation support |
| **🎯 Any AI Tool** | All 3 formats | Maximum compatibility guarantee |

**💡 Pro Tip**: Choose "All Formats" for maximum flexibility across different AI workflows!

---

## 🔧 Development & Contributions

### Running for Development

```bash
# Install dependencies in development mode
pip install -r requirements.txt

# Run directly with Python
python main.py

# Or use the setup script
./run.sh --setup  # Setup only, don't run

# Safe testing and deployment
./run.sh --clean --dry-run  # Preview cleaning (safe)
./run.sh --clean           # Clean for deployment
```

### Modular Architecture

The project now features a fully modular AI consolidation system:

- **`ai_consolidator.py`** - Main orchestration module
- **`ai_formats/`** - Modular format handlers
  - `base_handler.py` - Abstract base class
  - `xml_handler.py` - XML format for Claude/NotebookLM
  - `jsonld_handler.py` - JSON-LD for Gemini/GPT
  - `markdown_handler.py` - Enhanced Markdown for Grok
- **Enhanced Safety** - Protected cleaning with dry-run option

### Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Style

This project follows Python best practices:
- Type hints for better code clarity
- Comprehensive error handling
- Clean separation of concerns
- Rich terminal UI for better user experience

---

## 📋 Requirements

- **Python 3.8+**
- **Internet connection** for downloads
- **Terminal support** for rich UI features

### Dependencies
All dependencies are automatically installed via `run.sh`:

- `requests` - HTTP client for downloads
- `beautifulsoup4` - HTML parsing and processing
- `rich` - Beautiful terminal UI components
- `html2text` - HTML to Markdown conversion
- `pathvalidate` - Safe filename validation
- `psutil` - System resource monitoring
- `python-dotenv` - Environment variable management

---

## ❗ Important Notes

### Ethical Usage
- **Respect robots.txt**: Always check website's robots.txt file
- **Be respectful**: Use appropriate delays between requests
- **Copyright awareness**: Respect intellectual property rights
- **Terms of service**: Check website terms before downloading

### Best Practices
- Start with small delay values and increase if needed
- Monitor system resources during large downloads
- Use CSV export for very large websites
- Keep downloads to same-domain only (built-in safety)

---

## 🐛 Troubleshooting

### Common Issues

1. **Permission Denied**
   ```bash
   chmod +x run.sh
   ```

2. **Python Version Issues**
   - Ensure Python 3.8+ is installed
   - Check with `python3 --version`

3. **Network Timeouts**
   - Increase `TIMEOUT` in `.env` file
   - Check internet connection stability

4. **Memory Issues**
   - Reduce `MAX_CONCURRENT_DOWNLOADS`
   - Lower `MAX_FILE_SIZE` limit
   - Use CSV export for large sites

5. **Access Denied by Website**
   - Try different user agent strings
   - Increase request delays
   - Check if site blocks automated tools

6. **AI File Generation Issues**
   - Ensure download completed successfully first
   - Check that `download_report.json` exists in download directory
   - Try generating individual formats instead of all formats

7. **Clean Script Concerns**
   - Always use `--dry-run` first to preview changes
   - Verify source code protection messages appear
   - AI consolidation files are explicitly protected

### Getting Help

- Check the session-specific log files in `output/[domain]-[timestamp]/website_downloader.log`
- Use the dry-run option for cleaning: `./run.sh --clean --dry-run`
- All AI files and source code are protected during cleaning operations

---

**Ready to create AI-optimized files from any website?** 🧠✨

**[Get started now!](#-quick-start)**

Made with 🧠 using Cursor AI.

## Support and Connect

**Help keep this tool free and awesome!**

If you find this project useful, your support helps maintain and improve this tool:
🌐 **Support:** [buycoffee.to/ai-tools](https://buycoffee.to/ai-tools)

Feel free to connect with me:
- **Name**: Jarosław Tabor
- **Website**: [jarektabor.pl](http://jarektabor.pl)