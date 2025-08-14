#!/usr/bin/env python3
"""
Auth0 Manager - Main entry point

Author: Xavier Loo
Email: projects@xavierloo.com
Website: projects.xavierloo.com
Copyright (c) 2025 Xavier Loo
License: MIT
"""

import tkinter as tk
from tkinter import ttk
import sys
from pathlib import Path

# Import from current directory structure
from ui import Auth0ManagerApp


def main():
    """Main application entry point"""
    # Create root window
    root = tk.Tk()
    
    # Force white background
    root.configure(bg='white')
    
    # Force use of default theme BEFORE creating any widgets
    style = ttk.Style(root)
    available_themes = style.theme_names()
    print(f"Available themes: {available_themes}")
    
    if 'default' in available_themes:
        style.theme_use('default')
        print("✅ Using default theme for better compatibility")
    elif 'clam' in available_themes:
        style.theme_use('clam')
        print("✅ Using clam theme (fallback)")
    else:
        print("❌ No compatible themes available")
        # Use whatever is available
        if available_themes:
            style.theme_use(available_themes[0])
            print(f"Using {available_themes[0]} theme")
    
    print(f"Current theme: {style.theme_use()}")
    
    # Set window properties
    root.title("Auth0 Manager")
    root.geometry("1400x800")
    
    # Try to set icon if available
    try:
        icon_path = Path(__file__).parent / "assets" / "icon.ico"
        if icon_path.exists():
            root.iconbitmap(str(icon_path))
    except:
        pass
    
    # Create and run application
    app = Auth0ManagerApp(root)
    
    # Center window on screen
    root.update_idletasks()
    width = root.winfo_width()
    height = root.winfo_height()
    x = (root.winfo_screenwidth() // 2) - (width // 2)
    y = (root.winfo_screenheight() // 2) - (height // 2)
    root.geometry(f'{width}x{height}+{x}+{y}')
    
    # Start main loop
    root.mainloop()


if __name__ == "__main__":
    main()