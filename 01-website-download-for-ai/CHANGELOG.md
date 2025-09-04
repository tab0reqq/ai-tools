# Changelog
All notable changes to the Website Downloader project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## Version Numbering Convention

This project follows [Semantic Versioning](https://semver.org/):

- **MAJOR** version (X.0.0): Incompatible API changes
- **MINOR** version (0.X.0): New functionality in a backwards compatible manner
- **PATCH** version (0.0.X): Backwards compatible bug fixes

## Change Categories

- **Added**: New features
- **Changed**: Changes in existing functionality
- **Deprecated**: Soon-to-be removed features
- **Removed**: Removed features
- **Fixed**: Bug fixes
- **Security**: Security vulnerability fixes

## Links

- [Keep a Changelog](https://keepachangelog.com/)
- [Semantic Versioning](https://semver.org/)
- [Project Repository](https://github.com/username/website-downloader)
- [Issue Tracker](https://github.com/username/website-downloader/issues)

---

## [0.9.2] - 2025-01-03

### Added
- **🧠 AI-Optimized File Generation**: Complete AI consolidation system for LLM integration
- **XML Format Handler**: Hierarchical structure with inline AI commands for Claude/NotebookLM
- **JSON-LD Format Handler**: Schema.org compliant structured data for Gemini Pro/GPT models
- **Enhanced Markdown Handler**: AI-annotated format for Grok and general AI tools
- **Modular AI Architecture**: Extensible format system with base handler interface
- **AI Format Selection Menu**: User-friendly interface to choose optimal formats
- **Complete Website Processing**: AI files contain entire website structure (no page limits)
- **Multi-format Generation**: Option to generate all formats simultaneously
- **Polish Donation Prompts**: Localized support messaging for Polish-speaking users
- **AI File Integration**: Generate AI files during download or from existing reports

### Enhanced
- **Menu System**: Added AI-optimized download options to all workflows
- **Progress Tracking**: AI file generation progress with format-specific updates
- **User Experience**: Wait prompts after AI generation to prevent menu flashing
- **File Organization**: AI files with timestamped naming convention
- **Error Handling**: Comprehensive error management for AI consolidation process

### Technical Improvements
- **ai_consolidator.py**: Core orchestration module for AI file generation
- **ai_formats/ package**: Modular format handlers with abstract base class
- **Clean Integration**: AI features integrated into existing download workflows
- **Memory Management**: Efficient processing of large website datasets

## [0.9.1] - 2025-01-02

### Baseline Release
- **Core Website Downloader**: Fully functional website downloading capabilities
- **Concurrent Processing**: Multi-threaded downloads with auto-optimization
- **Progress Tracking**: Real-time download statistics and progress bars
- **File Management**: Organized output structure with timestamped directories
- **Settings Interface**: Comprehensive configuration with interactive menus
- **CSV Support**: Export and import URL lists for selective downloading
- **WordPress Detection**: Intelligent WordPress site analysis and optimization
- **Sitemap Processing**: Automatic sitemap discovery and parsing
- **Clean Deployment**: Safe repository cleaning with --dry-run option

---

*Changelog maintained by: Jarosław Tabor*  
*Last updated: 2025-01-03 12:00:00 UTC*
