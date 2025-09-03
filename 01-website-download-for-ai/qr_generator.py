#!/usr/bin/env python3
"""
QR Code Generator for Terminal Display

Generates QR codes that can be displayed in the terminal and scanned with smartphone cameras.
Supports multiple display formats: ASCII blocks, compact characters, and full blocks.

Author: AI Assistant
License: MIT
"""

import qrcode
from typing import Optional, Literal
from rich.console import Console
from rich.panel import Panel
from rich import box

class TerminalQRGenerator:
    """Generate and display QR codes in the terminal"""
    
    def __init__(self):
        """Initialize the QR generator"""
        self.console = Console()
    
    def generate_qr_ascii(self, data: str, format_type: Literal["blocks", "compact", "full"] = "blocks") -> str:
        """
        Generate QR code as ASCII art for terminal display
        
        Args:
            data: The data to encode (URL, text, etc.)
            format_type: Display format - "blocks", "compact", or "full"
                - blocks: Uses █ and space for high contrast, properly squared
                - compact: Uses half-blocks for space efficiency and square appearance
                - full: Uses full block characters for maximum visibility
        
        Returns:
            ASCII representation of the QR code with proper aspect ratio
        """
        # Create QR code with optimal settings for terminal display
        qr = qrcode.QRCode(
            version=1,  # Start small and auto-adjust
            error_correction=qrcode.constants.ERROR_CORRECT_M,  # Medium error correction
            box_size=1,  # Will be handled by character choice
            border=2,   # Minimal border for terminal
        )
        
        qr.add_data(data)
        qr.make(fit=True)
        
        # Get the QR code matrix
        matrix = qr.get_matrix()
        
        # Process matrix to create square-looking QR codes in terminal
        # Terminal characters are roughly 2:1 height to width ratio
        # We'll use different techniques based on format type
        
        if format_type == "compact":
            # Use Unicode half-blocks to create proper squares
            return self._generate_halfblock_qr(matrix)
        elif format_type == "blocks":
            # Use double-width full blocks
            return self._generate_doublewidth_qr(matrix, "██", "  ")
        else:  # full
            # Use triple-width blocks for maximum visibility
            return self._generate_doublewidth_qr(matrix, "███", "   ")
    
    def _generate_halfblock_qr(self, matrix) -> str:
        """Generate QR using Unicode half-blocks for better aspect ratio"""
        ascii_lines = []
        
        # Process matrix in pairs of rows to create square-like appearance
        for i in range(0, len(matrix), 2):
            line = ""
            row1 = matrix[i]
            row2 = matrix[i + 1] if i + 1 < len(matrix) else [False] * len(row1)
            
            for j in range(len(row1)):
                cell1 = row1[j]  # Top half
                cell2 = row2[j]  # Bottom half
                
                if cell1 and cell2:
                    line += "██"  # Both filled - full block (double width)
                elif cell1 and not cell2:
                    line += "▀▀"  # Top filled - upper half block (double width)
                elif not cell1 and cell2:
                    line += "▄▄"  # Bottom filled - lower half block (double width)
                else:
                    line += "  "  # Neither filled - space (double width)
            
            ascii_lines.append(line)
        
        return "\n".join(ascii_lines)
    
    def _generate_doublewidth_qr(self, matrix, filled_char: str, empty_char: str) -> str:
        """Generate QR using double-width characters"""
        ascii_lines = []
        
        for row in matrix:
            line = ""
            for cell in row:
                line += filled_char if cell else empty_char
            ascii_lines.append(line)
        
        return "\n".join(ascii_lines)
    
    def display_qr_with_info(self, 
                           url: str, 
                           title: str = "☕ Support This Project!", 
                           description: str = "Scan with your smartphone camera",
                           format_type: Literal["blocks", "compact", "full"] = "blocks",
                           show_url: bool = True) -> None:
        """
        Display QR code with informational panel
        
        Args:
            url: URL to encode in QR code
            title: Title for the panel
            description: Description text
            format_type: QR code display format
            show_url: Whether to show the URL text
        """
        # Generate QR code
        qr_ascii = self.generate_qr_ascii(url, format_type)
        
        # Build panel content
        content_parts = []
        
        # Add title if different from panel title
        if title != "☕ Support This Project!":
            content_parts.append(f"[bold yellow]{title}[/bold yellow]")
        
        # Add description
        content_parts.append(f"[white]{description}[/white]")
        
        # Add QR code
        content_parts.append(f"[white]{qr_ascii}[/white]")
        
        # Add URL if requested
        if show_url:
            content_parts.append(f"[cyan]🌐 {url}[/cyan]")
        
        # Add scanning instruction
        content_parts.append("[dim]Point your camera at the QR code above[/dim]")
        
        # Join content with proper spacing
        panel_content = "\n\n".join(content_parts)
        
        # Display panel
        panel = Panel(
            panel_content,
            title="[bold]📱 Quick Support[/bold]",
            title_align="center",
            box=box.ROUNDED,
            style="yellow",
            expand=False
        )
        
        self.console.print(panel, justify="center")
    
    def create_support_qr_panel(self, format_type: Literal["blocks", "compact", "full"] = "compact") -> Panel:
        """
        Create a support QR code panel for embedding in other displays
        
        Args:
            format_type: QR code display format
            
        Returns:
            Rich Panel object with QR code
        """
        url = "https://buycoffee.to/ai-tools"
        qr_ascii = self.generate_qr_ascii(url, format_type)
        
        content = f"""[bold yellow]☕ Support This Project![/bold yellow]

[white]Help keep this tool free and awesome![/white]

[white]{qr_ascii}[/white]

[cyan]🌐 buycoffee.to/ai-tools[/cyan]

[dim]Scan with your smartphone camera[/dim]"""
        
        return Panel(
            content,
            title="[bold]📱 Quick Donation[/bold]",
            title_align="center",
            box=box.ROUNDED,
            style="yellow",
            width=60
        )
    
    def show_quick_support_qr(self, format_type: Literal["blocks", "compact", "full"] = "blocks") -> None:
        """
        Show a quick support QR code with minimal text
        
        Args:
            format_type: QR code display format
        """
        self.display_qr_with_info(
            url="https://buycoffee.to/ai-tools",
            title="☕ Support This Project!",
            description="Help keep this tool free and awesome!",
            format_type=format_type,
            show_url=True
        )

# Convenience functions for easy integration
def show_support_qr(format_type: Literal["blocks", "compact", "full"] = "blocks") -> None:
    """Show support QR code - convenient function for imports with fallback"""
    try:
        generator = TerminalQRGenerator()
        generator.show_quick_support_qr(format_type)
    except Exception:
        # Fallback to simple text display if QR generation fails
        from rich.console import Console
        from rich.panel import Panel
        from rich import box
        
        console = Console()
        content = f"""[bold yellow]☕ Support This Project![/bold yellow]

[white]Help keep this tool free and awesome![/white]

[red]QR Code display failed[/red]
[yellow]Please visit manually:[/yellow]

[cyan]🌐 buycoffee.to/ai-tools[/cyan]

[dim]Thank you for your support![/dim]"""
        
        panel = Panel(
            content,
            title="[bold]📱 Quick Support[/bold]",
            title_align="center",
            box=box.ROUNDED,
            style="yellow"
        )
        
        console.print(panel, justify="center")

def create_support_panel(format_type: Literal["blocks", "compact", "full"] = "compact") -> Panel:
    """Create support QR panel - convenient function for imports with fallback"""
    try:
        generator = TerminalQRGenerator()
        return generator.create_support_qr_panel(format_type)
    except Exception:
        # Fallback to text-only panel if QR generation fails
        content = f"""[bold yellow]☕ Support This Project![/bold yellow]

[white]Help keep this tool free and awesome![/white]

[red]QR Code display failed[/red]
[yellow]Please visit manually:[/yellow]

[cyan]🌐 buycoffee.to/ai-tools[/cyan]

[dim]Thank you for your support![/dim]"""
        
        return Panel(
            content,
            title="[bold]📱 Quick Donation[/bold]",
            title_align="center",
            box=box.ROUNDED,
            style="yellow",
            width=60
        )

def generate_qr_for_url(url: str, format_type: Literal["blocks", "compact", "full"] = "blocks") -> str:
    """Generate QR code ASCII for any URL - convenient function"""
    generator = TerminalQRGenerator()
    return generator.generate_qr_ascii(url, format_type)

# Test function
def main():
    """Test the QR generator"""
    generator = TerminalQRGenerator()
    
    print("Testing different QR code formats:\n")
    
    # Test different formats
    formats = ["compact", "blocks", "full"]
    for fmt in formats:
        print(f"Format: {fmt}")
        generator.show_quick_support_qr(fmt)
        print("\n" + "="*50 + "\n")

if __name__ == "__main__":
    main()
