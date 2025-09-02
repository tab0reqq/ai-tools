# Universal Terminal File Browser Implementation Guide

## Overview
You are tasked with implementing a beautiful, interactive file browsing system for terminal applications. This guide provides a comprehensive approach to create a file browser that is both functional and visually appealing, similar to modern file managers but optimized for command-line interfaces.

## Core Requirements

### 1. Visual Design & User Experience
- **Clean, modern interface** with clear visual hierarchy
- **Intuitive navigation** using keyboard shortcuts and numbered selections
- **Beautiful styling** with consistent color schemes and visual elements
- **Responsive pagination** for handling large directories
- **Visual file type indicators** (emojis, icons, or colored text)
- **File size display** in human-readable format
- **Clear status messages** and error handling

### 2. Navigation Features
- **Directory traversal** with parent directory access (`..`)
- **Numbered selection** for quick item access (1, 2, 3, etc.)
- **Pagination controls** for large directories:
  - `n`/`next` - Next page
  - `p`/`prev` - Previous page  
  - `f`/`first` - First page
  - `l`/`last` - Last page
- **Quick path entry** option to type paths directly
- **Graceful exit** with `q`/`quit` commands

### 3. Technical Implementation

#### Core Function Signature
```python
def browse_files(self, start_path: str = ".", items_per_page: int = 15) -> str:
    """
    Interactive file browser with navigation and pagination
    
    Args:
        start_path: Starting directory path
        items_per_page: Number of items to display per page
        
    Returns:
        Selected file path as string, or None if cancelled
    """
```

#### Essential Components

1. **Path Management**
   - Use `pathlib.Path` for cross-platform compatibility
   - Resolve absolute paths for consistency
   - Handle permission errors gracefully
   - Support both relative and absolute paths

2. **Directory Content Processing**
   - List directories first, then files
   - Sort items alphabetically (case-insensitive)
   - Filter hidden files (starting with `.`)
   - Handle file access errors gracefully
   - Display file sizes in human-readable format

3. **Pagination System**
   - Calculate total pages dynamically
   - Maintain current page state
   - Handle page bounds checking
   - Reset page when changing directories
   - Display page information clearly

4. **User Interface Layout**
   ```
   ╔══════════════════════════════════════════════════════════════════════════════╗
   ║                            📁 File Browser                                   ║
   ║                     Current directory: /path/to/dir                          ║
   ╚══════════════════════════════════════════════════════════════════════════════╝

   ┌─────────────────────────────────────────────────────────────────────────────┐
   │               📂 Directory Contents - Page 1 of 3 (45 total items)         │
   ├──┬──────────────────────────────────────────────┬─────────────────────────────┤
   │# │ Name                                         │ Type                        │
   ├──┼──────────────────────────────────────────────┼─────────────────────────────┤
   │1 │ 📁 ..                                        │ directory                   │
   │2 │ 📁 documents                                 │ directory                   │
   │3 │ 📁 images                                    │ directory                   │
   │4 │ config.json                                  │ file (2.3 KB)              │
   │5 │ readme.txt                                   │ file (1.2 KB)              │
   └──┴──────────────────────────────────────────────┴─────────────────────────────┘

   Navigation Options:
      Enter number - Select item
      'n' or 'next' - Next page
      'p' or 'prev' - Previous page
      'f' or 'first' - First page
      'l' or 'last' - Last page
      'q' or 'quit' - Exit browser
      '.' or 'type' - Type path manually

   🎯 Select option:
   ```

## Implementation Template

### Core Structure
```python
def browse_files(self, start_path=".", items_per_page=15):
    from pathlib import Path
    import math
    
    current_path = Path(start_path).resolve()
    current_page = 0
    
    while True:
        # Clear screen and show header
        self.clear_screen()
        self.show_header("📁 File Browser", f"Current directory: {current_path}")
        
        try:
            # Build items list
            items = self.build_directory_items(current_path)
            
            # Handle pagination
            if items:
                total_pages = math.ceil(len(items) / items_per_page)
                current_page = max(0, min(current_page, total_pages - 1))
                
                # Display current page
                self.display_page(items, current_page, items_per_page, total_pages)
            else:
                self.show_empty_directory()
                current_page = 0
            
            # Show navigation options
            self.show_navigation_options(total_pages > 1)
            
            # Get user choice
            choice = self.get_user_choice()
            
            # Process choice
            result = self.process_choice(choice, items, current_path, current_page, total_pages)
            
            if result['action'] == 'return':
                return result['value']
            elif result['action'] == 'navigate':
                current_path = result['path']
                current_page = 0
            elif result['action'] == 'page':
                current_page = result['page']
                
        except Exception as e:
            self.handle_error(e, current_path)
```

### Helper Methods Implementation

#### 1. Directory Content Processing
```python
def build_directory_items(self, current_path):
    items = []
    
    # Add parent directory if not at root
    if current_path.parent != current_path:
        items.append(("📁 ..", "directory", current_path.parent))
    
    try:
        all_items = list(current_path.iterdir())
        
        # Add directories first
        dirs = [p for p in all_items if p.is_dir() and not p.name.startswith('.')]
        dirs.sort(key=lambda x: x.name.lower())
        for d in dirs:
            items.append((f"📁 {d.name}", "directory", d))
        
        # Add files
        files = [p for p in all_items if p.is_file() and not p.name.startswith('.')]
        files.sort(key=lambda x: x.name.lower())
        for f in files:
            size = self.format_file_size(f.stat().st_size)
            items.append((f.name, f"file ({size})", f))
            
    except (OSError, PermissionError) as e:
        self.show_error(f"Cannot read directory: {e}")
        items.append(("Error reading directory", "error", None))
    
    return items
```

#### 2. File Size Formatting
```python
def format_file_size(self, size_bytes):
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    import math
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s} {size_names[i]}"
```

#### 3. Choice Processing
```python
def process_choice(self, choice, items, current_path, current_page, total_pages):
    choice = choice.strip().lower()
    
    # Exit commands
    if choice in ['q', 'quit']:
        return {'action': 'return', 'value': None}
    
    # Manual path entry
    if choice in ['.', 'type']:
        typed_path = self.prompt_input("Enter file path")
        if typed_path and Path(typed_path).exists():
            return {'action': 'return', 'value': typed_path}
        else:
            self.show_error("File not found!")
            return {'action': 'continue'}
    
    # Pagination commands
    if choice in ['n', 'next'] and total_pages > 1:
        new_page = min(current_page + 1, total_pages - 1)
        return {'action': 'page', 'page': new_page}
    
    if choice in ['p', 'prev'] and total_pages > 1:
        new_page = max(current_page - 1, 0)
        return {'action': 'page', 'page': new_page}
    
    if choice in ['f', 'first'] and total_pages > 1:
        return {'action': 'page', 'page': 0}
    
    if choice in ['l', 'last'] and total_pages > 1:
        return {'action': 'page', 'page': total_pages - 1}
    
    # Numeric selection
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(items):
            name, item_type, path = items[idx]
            
            if item_type == "directory":
                return {'action': 'navigate', 'path': path}
            else:
                return {'action': 'return', 'value': str(path)}
        else:
            self.show_error("Invalid selection!")
            return {'action': 'continue'}
            
    except ValueError:
        self.show_error("Please enter a valid number or command!")
        return {'action': 'continue'}
```

## Styling Guidelines

### Color Scheme
- **Headers**: Bold purple/blue for section headers
- **Directories**: Cyan/blue with folder emoji (📁)
- **Files**: White/default with file size in parentheses
- **Navigation**: Cyan for commands and options
- **Errors**: Red/bold red for error messages
- **Success**: Green for confirmations
- **Prompts**: Cyan with appropriate emoji (🎯)

### Visual Elements
- Use **emojis** for visual appeal: 📁 📂 📄 🎯 ❌ ✅ ⚠️
- **Consistent spacing** and alignment
- **Table borders** for organized display
- **Clear section separation** with headers and dividers

### Typography
- **Bold text** for headers and important information
- **Consistent indentation** for hierarchical information
- **Monospace** for file paths and technical details

## Error Handling

### Common Error Scenarios
1. **Permission denied** - Show error and navigate to parent
2. **File not found** - Display error message and continue
3. **Invalid input** - Show help message and retry
4. **Empty directories** - Show appropriate message
5. **System errors** - Graceful fallback with error details

### Error Display Pattern
```python
def handle_error(self, error, current_path):
    if isinstance(error, PermissionError):
        self.show_error("Permission denied accessing this directory!")
        return current_path.parent
    else:
        self.show_error(f"Error: {error}")
        self.pause_for_user()  # "Press Enter to continue..."
        return current_path
```

## Integration Points

### Framework Adaptation
When adapting this for different terminal frameworks:

1. **Rich (Python)**: Use `Console`, `Table`, `Panel` objects
2. **Blessed (Python)**: Use terminal formatting and positioning
3. **Inquirer (Node.js)**: Adapt to prompt-based interface
4. **Chalk (Node.js)**: Use for color styling
5. **Colorama (Python)**: Cross-platform color support

### Customization Options
- **Items per page**: Adjustable pagination size
- **Color themes**: Support for different color schemes
- **File filters**: Option to show/hide specific file types
- **Sorting options**: Name, size, date, type
- **Starting directory**: Configurable default path

## Advanced Features (Optional)

### Enhanced Functionality
- **File preview** for text files
- **Search functionality** within directories
- **Bookmarks** for frequently accessed paths
- **Recent locations** history
- **File type filtering** (show only specific extensions)
- **Batch operations** (multi-select)

### Performance Optimizations
- **Lazy loading** for large directories
- **Caching** of directory contents
- **Background loading** of file information
- **Memory management** for very large directories

## Testing Checklist

### Functionality Tests
- [ ] Navigate through nested directories
- [ ] Handle files and directories with special characters
- [ ] Test pagination with various directory sizes
- [ ] Verify error handling for permission issues
- [ ] Test manual path entry functionality
- [ ] Confirm proper file size formatting
- [ ] Validate cross-platform path handling

### User Experience Tests
- [ ] Clear visual hierarchy and readability
- [ ] Intuitive navigation commands
- [ ] Responsive pagination controls
- [ ] Helpful error messages
- [ ] Consistent styling throughout
- [ ] Proper handling of edge cases

## Example Usage Integration

```python
# In your main application
class MyTerminalApp:
    def __init__(self):
        self.file_browser = FileBrowser()  # Your implementation
    
    def select_file_action(self):
        print("File Selection Options:")
        print("1. Browse files interactively")
        print("2. Type file path manually")
        
        choice = input("Select option (1-2): ")
        
        if choice == "1":
            selected_file = self.file_browser.browse_files()
            if selected_file:
                print(f"Selected: {selected_file}")
                return selected_file
            else:
                print("File selection cancelled.")
                return None
        else:
            file_path = input("Enter file path: ")
            if Path(file_path).exists():
                return file_path
            else:
                print("File not found!")
                return None
```

This implementation guide provides a solid foundation for creating beautiful, functional file browsers in terminal applications. Adapt the styling and specific implementation details to match your application's framework and design requirements.
