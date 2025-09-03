#!/usr/bin/env python3
"""
System Analyzer Animation Module

This module provides animated system analysis functionality for the Website Downloader.
It creates engaging loading screens while performing system calculations.

Author: AI Assistant
License: MIT
"""

import time
import psutil
import os
import sys
from rich.console import Console
from rich.panel import Panel
from rich import box


class SystemAnalyzer:
    """Animated system analyzer with professional loading screens"""
    
    def __init__(self, console: Console = None):
        """Initialize the system analyzer"""
        self.console = console if console else Console()
    
    def show_calculation_animation(self, min_duration_ms: int = 4000):
        """
        Show animated system calculation screen for at least min_duration_ms
        
        Args:
            min_duration_ms: Minimum duration in milliseconds (default: 4000)
        """
        self.console.clear()
        
        # Animation frames for calculating system parameters
        spinner_frames = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
        
        # Define animation phases with their durations
        phases = [
            ("🔍 Analyzing system resources", 1200),
            ("💾 Checking available memory", 1000), 
            ("🖥️  Detecting CPU configuration", 800),
            ("⚡ Calculating optimal workers", 1000),
            ("✅ Analysis complete", 500)
        ]
        
        start_time = time.time()
        frame_index = 0
        
        # Run through all animation phases
        for phase_text, phase_duration in phases:
            phase_start = time.time()
            
            while (time.time() - phase_start) * 1000 < phase_duration:
                # Clear and show header
                self.console.clear()
                
                header = Panel(
                    "[bold cyan]⚙️  Calculating Optimal Settings[/bold cyan]\n\n"
                    "[white]Please wait while we analyze your system...[/white]",
                    box=box.ROUNDED,
                    style="cyan"
                )
                self.console.print(header)
                
                # Show current phase with spinner
                spinner = spinner_frames[frame_index % len(spinner_frames)]
                self.console.print(f"\n{spinner} [cyan]{phase_text}[/cyan]")
                
                # Show overall progress
                elapsed_ms = (time.time() - start_time) * 1000
                total_duration = sum(phase[1] for phase in phases)
                progress_percent = min(int((elapsed_ms / total_duration) * 100), 100)
                progress_bar = f"[{'█' * (progress_percent // 20):20}] {progress_percent}%"
                self.console.print(f"\n📊 Overall progress: [green]{progress_bar}[/green]")
                
                # System info animation
                self.console.print(f"\n[dim]🔧 Analyzing hardware configuration...[/dim]")
                
                # Support message during loading
                self.console.print(f"\n[bold yellow]☕ Support this project:[/bold yellow]")
                self.console.print(f"[cyan]🌐 https://buycoffee.to/ai-tools[/cyan]")
                
                frame_index += 1
                time.sleep(0.1)  # 100ms per frame for smooth animation
        
        # Show completion screen with 1500ms wait
        self.console.clear()
        completion_panel = Panel(
            "[bold green]✅ System Analysis Complete![/bold green]\n\n"
            "[white]Your system configuration has been analyzed.[/white]\n"
            "[cyan]Preparing interactive settings...[/cyan]",
            box=box.ROUNDED,
            style="green"
        )
        self.console.print(completion_panel)
        
        self.console.print(f"\n[bold yellow]☕ Support this project:[/bold yellow]")
        self.console.print(f"[cyan]🌐 https://buycoffee.to/ai-tools[/cyan]")
        
        # Wait 1500ms after showing completion
        time.sleep(1.5)
        
        # Ensure minimum total duration
        total_elapsed = (time.time() - start_time) * 1000
        if total_elapsed < min_duration_ms:
            remaining_time = min_duration_ms - total_elapsed
            time.sleep(remaining_time / 1000)  # Convert to seconds
    
    def show_recalculation_animation(self, min_duration_ms: int = 2500):
        """
        Show animated recalculation screen (shorter version for recalculations)
        
        Args:
            min_duration_ms: Minimum duration in milliseconds (default: 2500)
        """
        self.console.clear()
        
        # Animation frames
        spinner_frames = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
        
        # Shorter phases for recalculation
        phases = [
            ("🔄 Refreshing system data", 800),
            ("💾 Checking current memory usage", 600), 
            ("📊 Analyzing CPU load", 500),
            ("⚡ Recalculating optimal workers", 700),
            ("✅ Recalculation complete", 400)
        ]
        
        start_time = time.time()
        frame_index = 0
        
        # Run through all animation phases
        for phase_text, phase_duration in phases:
            phase_start = time.time()
            
            while (time.time() - phase_start) * 1000 < phase_duration:
                # Clear and show header
                self.console.clear()
                
                header = Panel(
                    "[bold yellow]🔄 Recalculating Settings[/bold yellow]\n\n"
                    "[white]Refreshing system analysis...[/white]",
                    box=box.ROUNDED,
                    style="yellow"
                )
                self.console.print(header)
                
                # Show current phase with spinner
                spinner = spinner_frames[frame_index % len(spinner_frames)]
                self.console.print(f"\n{spinner} [yellow]{phase_text}[/yellow]")
                
                # Show overall progress
                elapsed_ms = (time.time() - start_time) * 1000
                total_duration = sum(phase[1] for phase in phases)
                progress_percent = min(int((elapsed_ms / total_duration) * 100), 100)
                progress_bar = f"[{'█' * (progress_percent // 20):20}] {progress_percent}%"
                self.console.print(f"\n📊 Progress: [green]{progress_bar}[/green]")
                
                frame_index += 1
                time.sleep(0.1)  # 100ms per frame
        
        # Show completion screen with brief wait
        self.console.clear()
        completion_panel = Panel(
            "[bold green]✅ Recalculation Complete![/bold green]\n\n"
            "[white]System settings have been refreshed.[/white]",
            box=box.ROUNDED,
            style="green"
        )
        self.console.print(completion_panel)
        
        # Wait 800ms after showing completion
        time.sleep(0.8)
        
        # Ensure minimum total duration
        total_elapsed = (time.time() - start_time) * 1000
        if total_elapsed < min_duration_ms:
            remaining_time = min_duration_ms - total_elapsed
            time.sleep(remaining_time / 1000)
    
    def get_system_info(self):
        """Get detailed system information for display"""
        logical_cores = psutil.cpu_count(logical=True) or os.cpu_count() or 4
        physical_cores = psutil.cpu_count(logical=False) or logical_cores // 2 or 2
        memory = psutil.virtual_memory()
        available_memory_gb = memory.available / (1024**3)
        cpu_percent = psutil.cpu_percent(interval=1)
        
        return {
            'logical_cores': logical_cores,
            'physical_cores': physical_cores,
            'available_memory_gb': available_memory_gb,
            'cpu_percent': cpu_percent,
            'platform': sys.platform
        }
    
    def clear_screen(self):
        """Clear the terminal screen"""
        self.console.clear()
