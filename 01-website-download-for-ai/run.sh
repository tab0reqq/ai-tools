#!/bin/bash

# Website Downloader - Setup and Run Script
# This script sets up the Python environment and runs the website downloader
# 
# Features:
# - Creates virtual environment if it doesn't exist
# - Installs dependencies automatically
# - Sets up environment configuration
# - Runs the main application
#
# Author: AI Assistant
# License: MIT

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
BOLD='\033[1m'
NC='\033[0m' # No Color

# Script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Configuration
VENV_DIR="venv"
PYTHON_CMD="python3"
PIP_CMD="pip"

# Function to print colored output
print_status() {
    echo -e "${CYAN}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "\n${BOLD}${BLUE}========================================${NC}"
    echo -e "${BOLD}${BLUE} $1${NC}"
    echo -e "${BOLD}${BLUE}========================================${NC}\n"
}

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check Python version
check_python_version() {
    if command_exists python3; then
        PYTHON_CMD="python3"
    elif command_exists python; then
        PYTHON_CMD="python"
    else
        print_error "Python is not installed or not in PATH"
        echo "Please install Python 3.7+ and try again"
        exit 1
    fi

    # Check Python version
    PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2)
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

    if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 7 ]); then
        print_error "Python 3.7+ is required. Found: $PYTHON_VERSION"
        exit 1
    fi

    print_success "Python $PYTHON_VERSION detected"
}

# Function to create virtual environment
setup_virtual_environment() {
    if [ ! -d "$VENV_DIR" ]; then
        print_status "Creating virtual environment..."
        $PYTHON_CMD -m venv "$VENV_DIR"
        print_success "Virtual environment created"
    else
        print_status "Virtual environment already exists"
    fi

    # Activate virtual environment
    print_status "Activating virtual environment..."
    source "$VENV_DIR/bin/activate"
    
    # Update pip
    print_status "Updating pip..."
    python -m pip install --upgrade pip >/dev/null 2>&1
    print_success "Virtual environment activated and pip updated"
}

    # Function to install dependencies
install_dependencies() {
    if [ -f "requirements.txt" ]; then
        print_status "Installing dependencies from requirements.txt..."
        pip install -r requirements.txt
        print_success "Dependencies installed successfully"
    else
        print_warning "requirements.txt not found, installing basic dependencies..."
        pip install requests beautifulsoup4 html2text rich colorama pathvalidate python-dotenv psutil
        print_success "Basic dependencies installed"
    fi
}

# Function to setup environment file
setup_environment() {
    if [ ! -f ".env" ]; then
        if [ -f "env.example" ]; then
            print_status "Creating .env file from template..."
            cp env.example .env
            print_success ".env file created from template"
            print_warning "Please review and modify .env file if needed"
        else
            print_status "Creating default .env file..."
            cat > .env << EOF
# Website Downloader Configuration
USER_AGENT=Mozilla/5.0 (compatible; WebsiteDownloader/1.0)
REQUEST_DELAY=1
MAX_RETRIES=3
TIMEOUT=30
MAX_PAGES=50
MAX_FILE_SIZE=5MB
MAX_CONCURRENT_DOWNLOADS=auto
EOF
            print_success "Default .env file created"
        fi
    else
        print_status ".env file already exists"
    fi
}

# Function to create output directories
create_directories() {
    print_status "Creating output directories..."
    
    # Only create the main output directory and logs
    # Individual session directories are created by the application as needed
    mkdir -p logs output
    print_success "Output directories created: logs, output"
}

# Function to run the application
run_application() {
    print_status "Starting Website Downloader..."
    echo ""
    
    # Make sure we're in the virtual environment
    if [ -z "$VIRTUAL_ENV" ]; then
        source "$VENV_DIR/bin/activate"
    fi
    
    # Run the main application
    python main.py
}

# Function to show help
show_help() {
    echo -e "${BOLD}Website Downloader - Setup and Run Script${NC}\n"
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -h, --help     Show this help message"
    echo "  -s, --setup    Setup environment only (don't run)"
    echo "  -c, --clean    Clean ALL data for GitHub deployment (removes user data, logs, .env, output/, CSV files, etc.)"
    echo "  -r, --run      Run application (default)"
    echo ""
    echo "Examples:"
    echo "  $0              # Setup and run application"
    echo "  $0 --setup      # Setup environment only"
    echo "  $0 --clean      # Clean for GitHub deployment (removes ALL user data)"
    echo ""
}

# Function to clean installation and prepare for deployment
clean_install() {
    print_header "🧹 Cleaning for GitHub Deployment"
    print_status "Removing all user data, credentials, and temporary files..."
    
    # Remove virtual environment
    if [ -d "$VENV_DIR" ]; then
        rm -rf "$VENV_DIR"
        print_success "Virtual environment removed"
    fi
    
    # Remove environment files (credentials/secrets) - CRITICAL for security
    if [ -f ".env" ]; then
        rm -f ".env"
        print_success "Environment file (.env) removed - SECRETS CLEANED"
    fi
    
    # Remove any backup or alternative env files
    rm -f .env.* env.local env.production env.development .environment
    if ls .env.* env.local env.production env.development .environment 1> /dev/null 2>&1; then
        print_success "Additional environment files removed"
    fi
    
    # Remove user-specific data files and reports
    rm -f download_report_*.json comprehensive_summary.json comprehensive_summary.md
    if ls download_report_*.json comprehensive_summary.json comprehensive_summary.md 1> /dev/null 2>&1; then
        print_success "Download report and analysis files removed"
    fi
    
    # Remove CSV export files (both old and new formats)
    # Note: user_agents.json is kept as it's configuration, not user data
    rm -f urls_to_download_*.csv complete_url_structure_*.csv
    if ls urls_to_download_*.csv complete_url_structure_*.csv 1> /dev/null 2>&1; then
        print_success "CSV export files removed"
    fi
    
    # Remove demo and development files
    if [ -f "demo_concurrency.py" ]; then
        rm -f demo_concurrency.py
        print_success "Demo files removed"
    fi
    
    # Remove log files and directories (including session-specific logs)
    rm -f *.log website_downloader.log
    if [ -d "logs" ]; then
        rm -rf logs/*
        print_success "Log files cleaned"
    fi
    
    # Clean logs from output directories (session-specific)
    find output -name "*.log" -delete 2>/dev/null || true
    find output -name "website_downloader.log" -delete 2>/dev/null || true
    
    # Remove downloaded content directories (legacy directories)
    if [ -d "static_sites" ]; then
        rm -rf static_sites
        print_success "Legacy static_sites directory removed"
    fi
    
    if [ -d "markdown_output" ]; then
        rm -rf markdown_output
        print_success "Legacy markdown_output directory removed"
    fi
    
    # Remove new timestamped output directory
    if [ -d "output" ]; then
        rm -rf output/*
        print_success "Output directory cleaned"
    fi
    
    # Remove Python cache files
    find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
    find . -name "*.pyc" -delete 2>/dev/null || true
    find . -name "*.pyo" -delete 2>/dev/null || true
    print_success "Python cache files removed"
    
    # Remove backup files
    rm -f *.backup
    if ls *.backup 1> /dev/null 2>&1; then
        print_success "Backup files removed"
    fi
    
    # Remove OS-specific files
    find . -name ".DS_Store" -delete 2>/dev/null || true
    find . -name "._*" -delete 2>/dev/null || true
    find . -name "Thumbs.db" -delete 2>/dev/null || true
    print_success "OS-specific files removed"
    
    # Remove temporary files
    rm -f *.tmp *.temp
    if [ -d "temp" ]; then
        rm -rf temp
    fi
    
    # Final security scan for potential secrets in source code
    print_status "🔍 Scanning source code for potential secrets..."
    
    # Check for common secret patterns in Python files
    SECRET_PATTERNS="password|api_key|secret|token|auth|credential|private_key"
    SUSPICIOUS_FILES=$(grep -r -i -l "$SECRET_PATTERNS" *.py 2>/dev/null | grep -v "__pycache__" || true)
    
    if [ -n "$SUSPICIOUS_FILES" ]; then
        print_warning "⚠️  POTENTIAL SECRETS FOUND in source files:"
        echo "$SUSPICIOUS_FILES" | while read -r file; do
            print_warning "   - $file (contains potential secret patterns)"
        done
        print_warning "⚠️  MANUAL REVIEW REQUIRED before committing!"
    else
        print_success "✅ No obvious secret patterns found in source code"
    fi
    
    print_success "🎉 Repository cleaned and ready for GitHub deployment!"
    print_status "All sensitive data, user data, and temporary files have been removed."
    print_status "✅ Environment files (.env) - REMOVED"
    print_status "✅ User downloads and reports - REMOVED"
    print_status "✅ Session logs and temporary files - REMOVED"
    print_status "✅ Virtual environment and cache - REMOVED"
    print_status "✅ Demo and development files - REMOVED"
    print_status "✅ Source code security scan - COMPLETED"
    print_warning "⚠️  FINAL CHECK: Review the code before committing to ensure no secrets are hardcoded!"
    print_warning "⚠️  VERIFY: Check that no API keys, passwords, or sensitive data remain in source code!"
}

# Main execution
main() {
    print_header "🕷️  Website Downloader Setup"
    
    # Parse command line arguments
    SETUP_ONLY=false
    CLEAN_INSTALL=false
    
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                show_help
                exit 0
                ;;
            -s|--setup)
                SETUP_ONLY=true
                shift
                ;;
            -c|--clean)
                CLEAN_INSTALL=true
                shift
                ;;
            -r|--run)
                # Default behavior
                shift
                ;;
            *)
                print_error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done
    
    # Clean install if requested (exit after cleaning for deployment)
    if [ "$CLEAN_INSTALL" = true ]; then
        clean_install
        exit 0
    fi
    
    # Setup steps
    check_python_version
    setup_virtual_environment
    install_dependencies
    setup_environment
    create_directories
    
    print_success "Setup completed successfully!"
    
    # Run application unless setup-only was requested
    if [ "$SETUP_ONLY" = false ]; then
        echo ""
        print_header "🚀 Running Application"
        run_application
    else
        echo ""
        print_success "Setup complete! Run '$0' to start the application."
    fi
}

# Trap to deactivate virtual environment on exit
# Note: Check if we're in conda environment first to avoid deprecation warning
trap 'if [ -n "$VIRTUAL_ENV" ] && [ -z "$CONDA_DEFAULT_ENV" ]; then deactivate; fi' EXIT

# Run main function with all arguments
main "$@"
