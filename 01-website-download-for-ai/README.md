# 🕷️ Website Downloader

[![Python 3.8+](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Beautiful Terminal UI](https://img.shields.io/badge/UI-Rich%20Terminal-brightgreen.svg)](https://github.com/Textualize/rich)

**Smart Website Downloader with AI-Ready Output** - Download entire websites with intelligent controls, comprehensive analysis, and beautiful terminal interface.

Perfect for AI training data, offline browsing, content analysis, and website archiving.

---

## ✨ Key Features

### 🎯 **Smart Download Controls**
- **System Limits Protection**: Automatic safeguards against runaway downloads
- **User Choice Options**: When limits are exceeded, choose how to proceed
- **CSV Export/Import**: Selective downloading with full URL management
- **Progress Tracking**: Beautiful real-time progress bars and statistics
- **Back Navigation**: Easy return to main menu from any step

### 🧠 **AI-Ready Output Formats**
- **Static HTML**: Perfect for offline browsing and preservation
- **Markdown Conversion**: Clean, structured text optimized for AI processing
- **Comprehensive Analysis**: Technology detection and website profiling
- **JSON Reports**: Machine-readable download summaries

### ⚙️ **Advanced Configuration System**
- **Interactive Settings Menu**: Live system analysis and configuration
- **Intelligent Concurrency**: Automatic worker calculation based on system resources
- **Manual Override Options**: Fine-tune settings with safety warnings
- **Best Practice Guidance**: Built-in recommendations for optimal performance
- **Real-time Adjustments**: Modify settings without restarting

### 🌐 **Professional Request Handling**
- **Realistic User Agents**: Predefined options for MacBook, Windows, and Ubuntu
- **Custom User Agent Support**: Paste your own browser identification
- **Smart Delay Configuration**: Respectful crawling with best practice guidance
- **Timeout Management**: Balance speed and reliability
- **Rate Limiting Protection**: Avoid triggering anti-bot measures

### 📊 **Resource Management**
- **Page Limit Controls**: Prevent endless crawling with smart limits
- **File Size Controls**: Avoid memory issues with configurable limits
- **Download Statistics**: Reset per-session to show current progress only
- **System Analysis**: Live CPU, memory, and load monitoring

### 🛡️ **Built-in Safety**
- **Domain Restrictions**: Only downloads from the same domain
- **Respectful Crawling**: Configurable delays and limits
- **Resource Protection**: Memory and CPU safeguards
- **Smart Error Handling**: Robust failure recovery

### 🎨 **Beautiful Interface**
- **Rich Terminal UI**: Colorful, intuitive command-line interface
- **Interactive Menus**: Easy navigation through all features
- **Animated Loading Screens**: Professional system analysis animations
- **Real-time Feedback**: Live progress and status updates
- **File Browser Integration**: Easy exploration of downloaded content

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
   - Browse downloaded files with integrated file browser

4. **Configure Settings**
   - Access advanced settings from main menu
   - Live system analysis shows optimal concurrency
   - Configure user agent, delays, and limits
   - All changes include best practice guidance

---

## 📖 How to Use

### Main Menu Options

1. **Download a website** - Full website crawling with back navigation
2. **Download from CSV file** - Selective URL downloading  
3. **Browse downloaded files** - Integrated file explorer
4. **View application settings** - Advanced interactive configuration
5. **Exit application** - Clean shutdown with support message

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

Before committing your project to GitHub, use the clean command to remove all sensitive data and user-generated content:

```bash
./run.sh --clean
```

### What gets cleaned:
- 🔐 **Credentials**: `.env` files (keeps `env.example`)
- 📊 **User Data**: Download reports, logs, `output/` directory, CSV exports (`urls_to_download_*.csv`)
- 🗂️ **Legacy Directories**: `static_sites/`, `markdown_output/` (old structure)
- 🗑️ **Temporary Files**: Python cache, backup files, OS-specific files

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
│     Your support helps maintain and improve this tool ❤️   │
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
    │   ├── index.html
    │   ├── about.html
    │   └── contact.html
    ├── markdown/              # AI-friendly Markdown
    │   ├── index.md
    │   ├── about.md
    │   └── contact.md
    ├── comprehensive_summary.json    # Machine-readable analysis
    ├── comprehensive_summary.md      # Human-readable report
    ├── download_report.json          # Download statistics
    ├── complete_url_structure_example.com.csv  # URL inventory
    └── website_downloader.log        # Session log
```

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
```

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

---

**Happy downloading!** 🕷️✨

Made with 🧠 using Cursor AI.

## Support and Connect

If you find this project useful, consider supporting me by buying me a coffee at:
[buycoffee.to/ai-tools](https://buycoffee.to/ai-tools).

Feel free to connect with me:
- **Name**: Jarosław Tabor
- **Website**: [jarektabor.pl](http://jarektabor.pl)