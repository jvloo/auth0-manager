"""
UI styles for Auth0 Manager

Author: Xavier Loo
Email: projects@xavierloo.com
Website: projects.xavierloo.com
Copyright (c) 2025 Xavier Loo
License: MIT
"""

# Color scheme
COLORS = {
    # Primary colors
    'primary': '#2563eb',           # Professional blue
    'primary_hover': '#1d4ed8',     # Darker blue for hover
    'primary_light': '#dbeafe',     # Light blue for selections
    
    # Status colors
    'success': '#10b981',            # Green
    'warning': '#f59e0b',            # Amber
    'danger': '#ef4444',             # Red
    'info': '#3b82f6',               # Blue
    
    # Background colors
    'bg_primary': '#ffffff',         # Main background
    'bg_secondary': '#f9fafb',       # Secondary background
    'bg_tertiary': '#f3f4f6',        # Tertiary background
    'bg_sidebar': '#1f2937',         # Dark sidebar
    
    # Text colors
    'text_primary': '#111827',       # Main text
    'text_secondary': '#6b7280',     # Secondary text
    'text_muted': '#9ca3af',         # Muted text
    'text_light': '#ffffff',         # Light text for dark backgrounds
    
    # Border colors
    'border': '#e5e7eb',             # Default border
    'border_dark': '#d1d5db',        # Darker border
    
    # Table colors
    'table_header': '#f3f4f6',       # Table header background
    'table_row': '#ffffff',          # Table row
    'table_row_alt': '#f9fafb',      # Alternating row
    'table_hover': '#f3f4f6',        # Hover row
    'table_selected': '#dbeafe',     # Selected row
    
    # Special states
    'disabled': '#e5e7eb',
    'blocked': '#fef2f2',            # Light red background
    'unverified': '#fef3c7',         # Light amber background
    'empty': '#fee2e2',              # Light red for empty orgs
}

# Typography
FONTS = {
    'default': ('Segoe UI', 9),
    'heading': ('Segoe UI', 11, 'bold'),
    'subheading': ('Segoe UI', 10, 'bold'),
    'small': ('Segoe UI', 8),
    'mono': ('Consolas', 9),
    'button': ('Segoe UI', 9),
    'status': ('Segoe UI', 8),
}

# Spacing
PADDING = {
    'small': 5,
    'medium': 10,
    'large': 15,
    'xlarge': 20,
}

# Component styles
STYLES = {
    'button': {
        'font': FONTS['button'],
        'relief': 'flat',
        'cursor': 'hand2',
        'padx': PADDING['medium'],
        'pady': PADDING['small'],
    },
    
    'button_primary': {
        'bg': COLORS['primary'],
        'fg': COLORS['text_light'],
        'activebackground': COLORS['primary_hover'],
        'activeforeground': COLORS['text_light'],
    },
    
    'button_secondary': {
        'bg': COLORS['bg_tertiary'],
        'fg': COLORS['text_primary'],
        'activebackground': COLORS['border'],
    },
    
    'button_danger': {
        'bg': COLORS['danger'],
        'fg': COLORS['text_light'],
        'activebackground': '#dc2626',
    },
    
    'button_success': {
        'bg': COLORS['success'],
        'fg': COLORS['text_light'],
        'activebackground': '#059669',
    },
    
    'entry': {
        'font': FONTS['default'],
        'relief': 'flat',
        'borderwidth': 1,
        'highlightthickness': 1,
        'highlightcolor': COLORS['primary'],
        'highlightbackground': COLORS['border'],
    },
    
    'label': {
        'font': FONTS['default'],
        'fg': COLORS['text_primary'],
        'bg': COLORS['bg_primary'],
    },
    
    'frame': {
        'bg': COLORS['bg_primary'],
    },
    
    'sidebar': {
        'bg': COLORS['bg_sidebar'],
        'width': 250,
    },
    
    'toolbar': {
        'bg': COLORS['bg_secondary'],
        'height': 40,
        'relief': 'flat',
        'borderwidth': 0,
    },
    
    'statusbar': {
        'bg': COLORS['bg_tertiary'],
        'height': 25,
        'relief': 'flat',
        'borderwidth': 1,
    },
}

# Icon mappings (using Unicode symbols)
ICONS = {
    'connect': '🔌',
    'disconnect': '🔌',
    'refresh': '🔄',
    'search': '🔍',
    'filter': '🔽',
    'add': '➕',
    'delete': '🗑️',
    'edit': '✏️',
    'save': '💾',
    'export': '📤',
    'import': '📥',
    'user': '👤',
    'users': '👥',
    'organization': '🏢',
    'settings': '⚙️',
    'help': '❓',
    'info': 'ℹ️',
    'warning': '⚠️',
    'error': '❌',
    'success': '✅',
    'block': '🚫',
    'verify': '✓',
    'select_all': '☑',
    'deselect_all': '☐',
    'folder': '📁',
    'database': '🗄️',
    'key': '🔑',
    'lock': '🔒',
    'unlock': '🔓',
    'eye': '👁️',
    'eye_closed': '👁️‍🗨️',
    'download': '⬇',
    'upload': '⬆',
    'chevron_right': '▶',
    'chevron_down': '▼',
    'menu': '☰',
    'close': '✕',
    'minimize': '−',
    'maximize': '□',
    'restore': '◱',
}

def apply_style(widget, style_name):
    """Apply a predefined style to a widget"""
    if style_name in STYLES:
        style = STYLES[style_name]
        for key, value in style.items():
            if hasattr(widget, 'configure'):
                try:
                    widget.configure(**{key: value})
                except:
                    pass

def create_styled_button(parent, text, style='button_primary', icon=None, **kwargs):
    """Create a minimal styled button"""
    import tkinter as tk
    
    # Minimal button config
    config = {
        'font': ('Segoe UI', 9),
        'relief': 'flat',
        'cursor': 'hand2',
        'padx': 12,
        'pady': 6,
        'borderwidth': 0,
    }
    
    # Apply minimal styles
    if style == 'button_primary':
        config.update({
            'bg': COLORS['primary'],
            'fg': 'white',
            'activebackground': COLORS['primary_hover'],
        })
    elif style == 'button_secondary':
        config.update({
            'bg': 'white',
            'fg': COLORS['text_primary'],
            'activebackground': COLORS['bg_tertiary'],
            'borderwidth': 1,
            'highlightcolor': COLORS['border'],
        })
    elif style in STYLES:
        config.update(STYLES[style])
        
    config.update(kwargs)
    
    # Simple icon + text
    if icon and icon in ICONS:
        text = f"{ICONS[icon]} {text}"
    
    button = tk.Button(parent, text=text, **config)
    return button

def create_toolbar_button(parent, icon, text=None, command=None, **kwargs):
    """Create a toolbar button with icon and text"""
    import tkinter as tk
    
    config = {
        'font': ('Segoe UI', 10),
        'relief': 'flat',
        'bg': COLORS['bg_secondary'],
        'fg': COLORS['text_primary'],
        'activebackground': COLORS['primary_light'],
        'activeforeground': COLORS['primary'],
        'cursor': 'hand2',
        'padx': 12,
        'pady': 6,
        'compound': 'left',  # Icon on left, text on right
        'borderwidth': 0,
        'highlightthickness': 0,
    }
    config.update(kwargs)
    
    # Build button text with icon and label
    icon_symbol = ICONS.get(icon, '')
    if text:
        button_text = f"{icon_symbol}  {text}" if icon_symbol else text
    else:
        button_text = icon_symbol if icon_symbol else icon
    
    button = tk.Button(parent, text=button_text, command=command, **config)
    
    # Add hover effects
    def on_enter(e):
        button.config(bg=COLORS['primary_light'], fg=COLORS['primary'])
    
    def on_leave(e):
        button.config(bg=COLORS['bg_secondary'], fg=COLORS['text_primary'])
    
    button.bind('<Enter>', on_enter)
    button.bind('<Leave>', on_leave)
    
    return button

def create_tooltip(widget, text):
    """Create a tooltip for a widget"""
    import tkinter as tk
    
    def on_enter(event):
        tooltip = tk.Toplevel()
        tooltip.wm_overrideredirect(True)
        tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
        
        label = tk.Label(
            tooltip,
            text=text,
            font=FONTS['small'],
            bg=COLORS['bg_sidebar'],
            fg=COLORS['text_light'],
            padx=5,
            pady=2,
            relief='solid',
            borderwidth=1
        )
        label.pack()
        widget.tooltip = tooltip
    
    def on_leave(event):
        if hasattr(widget, 'tooltip'):
            widget.tooltip.destroy()
            del widget.tooltip
    
    widget.bind('<Enter>', on_enter)
    widget.bind('<Leave>', on_leave)

def style_treeview(tree):
    """Apply professional styling to a treeview widget"""
    import tkinter.ttk as ttk
    
    style = ttk.Style()
    
    # Configure treeview colors
    style.configure(
        "Treeview",
        background=COLORS['table_row'],
        foreground=COLORS['text_primary'],
        fieldbackground=COLORS['table_row'],
        font=FONTS['default']
    )
    
    style.configure(
        "Treeview.Heading",
        background=COLORS['table_header'],
        foreground=COLORS['text_primary'],
        font=FONTS['subheading'],
        relief='flat',
        borderwidth=0
    )
    
    style.map(
        "Treeview",
        background=[('selected', COLORS['table_selected'])],
        foreground=[('selected', COLORS['text_primary'])]
    )
    
    # Configure tags for different row states
    tree.tag_configure('odd', background=COLORS['table_row_alt'])
    tree.tag_configure('even', background=COLORS['table_row'])
    tree.tag_configure('selected', background=COLORS['table_selected'])
    tree.tag_configure('blocked', background=COLORS['blocked'])
    tree.tag_configure('unverified', background=COLORS['unverified'])
    tree.tag_configure('empty', background=COLORS['empty'])
    
def apply_alternating_rows(tree):
    """Apply alternating row colors to treeview"""
    for i, item in enumerate(tree.get_children()):
        tags = list(tree.item(item, 'tags'))
        # Remove old odd/even tags
        tags = [t for t in tags if t not in ('odd', 'even')]
        # Add new odd/even tag
        tags.append('odd' if i % 2 else 'even')
        tree.item(item, tags=tags)