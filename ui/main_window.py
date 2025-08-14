"""Main application window for Auth0 Manager"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from core import Auth0Client
from config import ConfigManager
from utils import setup_logging, get_logger
from ui.tabs import LoginTab, UserManagementTab, OrganizationTab, SettingsTab
from ui.dialogs import ScopeHelpDialog


class Auth0ManagerApp:
    """Main application window"""
    
    def __init__(self, root: tk.Tk):
        """Initialize the application
        
        Args:
            root: Tkinter root window
        """
        self.root = root
        self.root.title("Auth0 Manager")
        self.root.geometry("1400x800")
        
        # Initialize components
        self.config_manager = ConfigManager()
        self.auth_client = None
        self.is_connected = False
        
        # Setup logging
        log_dir = self.config_manager.get_log_directory()
        self.logger = setup_logging(
            log_dir=log_dir,
            log_level=self.config_manager.settings.log_level,
            log_to_file=self.config_manager.settings.log_actions
        )
        
        # Create UI
        self.setup_ui()
        
        # Load saved credentials
        self.load_saved_credentials()
        
        # Start with login tab
        self.notebook.select(0)
    
    def setup_ui(self):
        """Setup the main UI"""
        # Configure styles FIRST before creating any widgets
        self.configure_styles()
        
        # Create menu bar
        self.create_menu_bar()
        
        # Main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Create notebook for tabs (no border)
        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Create tabs
        self.login_tab = LoginTab(self.notebook, self)
        self.user_tab = UserManagementTab(self.notebook, self)
        self.org_tab = OrganizationTab(self.notebook, self)
        
        # Add tabs to notebook
        self.notebook.add(self.login_tab.frame, text="Authentication")
        self.notebook.add(self.user_tab.frame, text="Users", state='disabled')
        self.notebook.add(self.org_tab.frame, text="Organizations", state='disabled')
        
        # Bind tab change event
        self.notebook.bind("<<NotebookTabChanged>>", self.on_tab_changed)
        
        # Create status bar
        self.create_status_bar(main_container)
        
        # Simple clean styling
        self.apply_minimal_styling()
    
    def configure_styles(self):
        """Configure all styles for the application"""
        import platform
        
        # Set root window background to white
        self.root.configure(bg='#ffffff')
        
        style = ttk.Style()
        
        # Choose theme based on platform
        available_themes = style.theme_names()
        system = platform.system()
        
        # Don't override theme - respect the one set by run.py
        current_theme = style.theme_use()
        
        print(f"Platform: {system}")
        print(f"Available themes: {available_themes}")
        print(f"Using theme: {current_theme} (from run.py)")
        
        # Configure notebook with improved shadow
        style.configure('TNotebook', 
                       background='#ffffff',  # White background for content area
                       borderwidth=2,         # Thicker border for better shadow
                       relief='raised',       # Raised relief for shadow effect
                       tabmargins=[2, 5, 2, 0])
        
        style.configure('TNotebook.Tab', 
                       font=('TkDefaultFont', 10), 
                       padding=[30, 10, 30, 10],  # Increased padding for tabs
                       background='#d9d9d9',
                       foreground='#333333',
                       borderwidth=1,
                       relief='raised')       # Raised relief for tab shadow
        
        # Map tab states for better shadow effects
        style.map('TNotebook.Tab',
                 background=[('selected', '#ffffff'),    # Active tab is white
                           ('active', '#e8e8e8'),       # Hovered tab is lighter
                           ('!active', '#d9d9d9')],     # Inactive tabs are grey
                 relief=[('selected', 'raised'),         # Selected tab raised
                       ('active', 'raised'),           # Hovered tab raised  
                       ('!active', 'flat')])           # Inactive tabs flat
        
        # Configure ALL widget types to have white background
        style.configure('.', background='#ffffff')  # Default for all widgets
        style.configure('TFrame', background='#ffffff')
        style.configure('Frame', background='#ffffff')
        style.configure('TLabelFrame', background='#f5f5f5', relief='solid', borderwidth=1)  # Light grey for form sections
        style.configure('TLabelFrame.Label', background='#f5f5f5', foreground='#333333', font=('TkDefaultFont', 9, 'bold'))  # Bold titles
        style.configure('Labelframe.Label', background='#f5f5f5')
        # Labels inside LabelFrames should have light grey background to match
        # We'll handle this by updating the apply_white_theme method
        style.configure('TLabel', background='#ffffff', foreground='#333333')  # Default for main content
        style.configure('Label', background='#ffffff')
        style.configure('TCheckbutton', background='#f5f5f5', foreground='#333333', focuscolor='none', indicatoron=1)  # Match LabelFrame background, show tick
        style.configure('TRadiobutton', background='#f5f5f5', foreground='#333333', focuscolor='none', indicatoron=1)  # Match LabelFrame background
        
        # Remove focus highlighting for checkboxes and radiobuttons
        # Note: These will be overridden by fix_checkbox_backgrounds for white areas
        style.map('TCheckbutton',
                 background=[('focus', '#f5f5f5'),   # Default for LabelFrame areas
                           ('active', '#f5f5f5'),    # Remove hover highlighting
                           ('hover', '#f5f5f5')])    # Remove hover highlighting
        style.map('TRadiobutton',
                 background=[('focus', '#f5f5f5'),   # Default for LabelFrame areas
                           ('active', '#f5f5f5'),    # Remove hover highlighting  
                           ('hover', '#f5f5f5')])    # Remove hover highlighting
        style.configure('TEntry', fieldbackground='#ffffff', borderwidth=1, relief='solid', insertcolor='#333333')
        style.configure('TCombobox', fieldbackground='#ffffff', background='#ffffff', foreground='#333333')
        
        # Configure buttons with light grey background
        style.configure('TButton', 
                       background='#e8e8e8',
                       borderwidth=1,
                       relief='raised')
        style.map('TButton',
                 background=[('active', '#f0f0f0'),
                            ('pressed', '#d0d0d0')])
        
        # Configure Treeview (table) with light grey background
        style.configure('Treeview',
                       background='#f5f5f5',
                       fieldbackground='#f5f5f5',
                       foreground='#333333',
                       borderwidth=1,
                       relief='solid')
        style.configure('Treeview.Heading',
                       background='#e0e0e0',
                       foreground='#333333',
                       relief='raised',
                       borderwidth=1)
        style.map('Treeview',
                 background=[('selected', '#0078d4')],
                 foreground=[('selected', '#ffffff')])
        style.map('Treeview.Heading',
                 background=[('active', '#d0d0d0')])
        
        # Map states for selected and hover effects
        style.map('TNotebook.Tab',
                 background=[('selected', '#ffffff'),
                            ('active', '#e8e8e8'),
                            ('!selected', '#d9d9d9')],
                 foreground=[('selected', '#000000'),
                            ('active', '#000000'),
                            ('disabled', '#999999')],
                 expand=[('selected', [0, 0, 0, 2])])
    
    def apply_white_theme(self):
        """Force apply white theme to all widgets"""
        # Configure all frames to have white background
        def configure_widget_colors(widget, parent_is_labelframe=False):
            """Recursively configure widget colors"""
            try:
                widget_class = widget.winfo_class()
                if widget_class in ['Frame', 'TFrame']:
                    widget.configure(background='#ffffff')
                elif widget_class in ['Labelframe', 'TLabelframe']:
                    # Force light grey background for form sections
                    try:
                        widget.configure(background='#f5f5f5')
                    except:
                        try:
                            widget.configure(bg='#f5f5f5')
                        except:
                            pass
                    parent_is_labelframe = True
                elif widget_class in ['Label', 'TLabel']:
                    # Most labels should have white background
                    # Only form field labels should have light grey
                    try:
                        widget_text = widget.cget('text') if hasattr(widget, 'cget') else ''
                        # Form field labels (like "Domain:", "Client ID:", etc.)
                        if parent_is_labelframe and widget_text.endswith(':'):
                            widget.configure(background='#f5f5f5')
                        else:
                            widget.configure(background='#ffffff')
                    except:
                        try:
                            widget.configure(background='#ffffff')
                        except:
                            pass
                elif widget_class in ['Entry', 'TEntry']:
                    widget.configure(background='#ffffff')
                elif widget_class == 'Text':
                    widget.configure(background='#ffffff')
                elif widget_class == 'Treeview':
                    # Force light grey background for tables
                    try:
                        widget.configure(background='#f5f5f5')
                    except:
                        pass
                elif widget_class in ['Checkbutton', 'TCheckbutton']:
                    # Checkbuttons inside LabelFrames get light grey background
                    bg_color = '#f5f5f5' if parent_is_labelframe else '#ffffff'
                    widget.configure(background=bg_color)
                elif widget_class in ['Radiobutton', 'TRadiobutton']:
                    # Radiobuttons inside LabelFrames get light grey background
                    bg_color = '#f5f5f5' if parent_is_labelframe else '#ffffff'
                    widget.configure(background=bg_color)
            except:
                pass
            
            # Process children
            for child in widget.winfo_children():
                configure_widget_colors(child, parent_is_labelframe)
        
        # Apply to all widgets
        configure_widget_colors(self.root)
    
    def force_tab_styling(self):
        """Force consistent tab styling across all tabs"""
        try:
            style = ttk.Style()
            
            # Force tab padding for ALL tabs
            style.configure('TNotebook.Tab', 
                           font=('TkDefaultFont', 10), 
                           padding=[30, 10, 30, 10],
                           background='#d9d9d9',
                           foreground='#333333')
            
            # Re-apply LabelFrame styling
            style.configure('TLabelFrame', 
                           background='#f5f5f5', 
                           relief='solid', 
                           borderwidth=1)
            style.configure('TLabelFrame.Label', 
                           background='#f5f5f5', 
                           foreground='#333333',
                           font=('TkDefaultFont', 9, 'bold'))  # Bold titles
            
            # Re-apply Treeview styling
            style.configure('Treeview',
                           background='#f5f5f5',
                           fieldbackground='#f5f5f5',
                           foreground='#333333')
            
            # Force update all widgets
            self.notebook.update_idletasks()
            self.root.update_idletasks()
            
        except Exception as e:
            print(f"Could not force styling: {e}")
    
    def debug_styles(self):
        """Debug what styles are actually applied"""
        try:
            style = ttk.Style()
            print(f"\n🔍 Style Debug:")
            print(f"Current theme: {style.theme_use()}")
            
            # Check TLabelFrame style
            labelframe_config = style.configure('TLabelFrame')
            print(f"TLabelFrame config: {labelframe_config}")
            
            # Check Treeview style  
            treeview_config = style.configure('Treeview')
            print(f"Treeview config: {treeview_config}")
            
            # Check TNotebook.Tab style
            tab_config = style.configure('TNotebook.Tab')
            print(f"TNotebook.Tab config: {tab_config}")
            
        except Exception as e:
            print(f"Debug failed: {e}")
    
    def force_widget_refresh(self):
        """Force all widgets to refresh and pick up new styles"""
        def refresh_widget(widget):
            try:
                widget_class = widget.winfo_class()
                if widget_class in ['TLabelframe', 'Treeview', 'TNotebook']:
                    # Force the widget to re-read its style
                    widget.configure(style='')  # Reset style
                    if widget_class == 'TLabelframe':
                        widget.configure(style='TLabelFrame')
                    elif widget_class == 'Treeview':
                        widget.configure(style='Treeview')
                    elif widget_class == 'TNotebook':
                        widget.configure(style='TNotebook')
                        
                # Force update
                widget.update_idletasks()
                
            except Exception as e:
                pass
            
            # Process children
            for child in widget.winfo_children():
                refresh_widget(child)
        
        # Refresh all widgets
        refresh_widget(self.root)
        
        # Force final update
        self.root.update()
        print("🔄 Forced widget refresh complete")
    
    def apply_simple_fixes(self):
        """Simple direct fixes without over-engineering"""
        style = ttk.Style()
        
        # Fix checkbox style globally
        style.configure('TCheckbutton', background='#ffffff')
        
        # Fix LabelFrame backgrounds
        self.fix_labelframe_backgrounds(self.root)
        
        # Fix table backgrounds and styling 
        self.fix_table_backgrounds(self.root)
        self.improve_table_styles()
        
        # Fix checkboxes to have white background
        self.fix_checkbox_backgrounds(self.root)
        
        # Fix tab padding LAST - after everything else is done
        self.root.after(100, self.fix_tab_padding)  # Delay to ensure all widgets are ready
        
        print("✅ Applied simple fixes")
    
    def force_complete_refresh(self):
        """Directly apply all light theme styles without theme switching"""
        try:
            style = ttk.Style()
            
            print(f"🔄 Applying direct light theme styles...")
            
            # Directly apply all the styles we want for light theme
            self.apply_direct_light_theme_styles()
            
            # Force widget updates
            self.root.update_idletasks()
            
            print(f"✅ Direct light theme styles applied")
                
        except Exception as e:
            print(f"❌ Direct theme styling failed: {e}")
    
    def apply_direct_light_theme_styles(self):
        """Apply all light theme styles directly"""
        style = ttk.Style()
        
        # Root window
        self.root.configure(bg='#ffffff')
        
        # Configure notebook with improved shadow
        style.configure('TNotebook', 
                       background='#ffffff',
                       borderwidth=2,
                       relief='raised',
                       tabmargins=[2, 5, 2, 0])
        
        # Tab styling with shadow effects
        style.configure('TNotebook.Tab', 
                       font=('TkDefaultFont', 10), 
                       padding=[30, 10, 30, 10],
                       background='#d9d9d9',
                       foreground='#333333',
                       borderwidth=1,
                       relief='raised')
        
        # Tab state mapping
        style.map('TNotebook.Tab',
                 background=[('selected', '#ffffff'),
                           ('active', '#e8e8e8'),
                           ('!active', '#d9d9d9')],
                 relief=[('selected', 'raised'),
                       ('active', 'raised'),
                       ('!active', 'flat')])
        
        # Frames
        style.configure('TFrame', background='#ffffff')
        style.configure('Frame', background='#ffffff')
        
        # LabelFrames with light grey background and bold titles
        style.configure('TLabelFrame', 
                       background='#f5f5f5', 
                       relief='solid', 
                       borderwidth=1)
        style.configure('TLabelFrame.Label', 
                       background='#f5f5f5', 
                       foreground='#333333',
                       font=('TkDefaultFont', 9, 'bold'))
        
        # Labels
        style.configure('TLabel', background='#ffffff', foreground='#333333')
        style.configure('Label', background='#ffffff')
        
        # Entries
        style.configure('TEntry', 
                       fieldbackground='#ffffff', 
                       borderwidth=1, 
                       relief='solid', 
                       insertcolor='#333333')
        
        # Buttons with light grey background
        style.configure('TButton', 
                       background='#e8e8e8',
                       borderwidth=1,
                       relief='raised')
        style.map('TButton',
                 background=[('active', '#f0f0f0'),
                            ('pressed', '#d0d0d0')])
        
        # Checkboxes
        style.configure('TCheckbutton', 
                       background='#f5f5f5', 
                       foreground='#333333', 
                       focuscolor='none', 
                       indicatoron=1)
        
        # Remove checkbox focus highlighting
        style.map('TCheckbutton',
                 background=[('focus', '#f5f5f5'),
                           ('active', '#f5f5f5'),
                           ('hover', '#f5f5f5')])
        
        # Treeview (tables) with improved styling
        style.configure('Treeview',
                       background='#f8f8f8',
                       foreground='#333333',
                       fieldbackground='#f8f8f8',
                       borderwidth=0,
                       font=('TkDefaultFont', 9),
                       rowheight=24)
        
        # Table headers - grayish
        style.configure('Treeview.Heading',
                       background='#e0e0e0',
                       foreground='#333333',
                       borderwidth=1,
                       relief='flat',
                       font=('TkDefaultFont', 9, 'bold'),
                       focuscolor='')
        
        # Table selection
        style.map('Treeview',
                 background=[('selected', '#0078d4'),
                           ('focus', '#cce8ff')],
                 foreground=[('selected', '#ffffff')])
        
        # Table headers hover
        style.map('Treeview.Heading',
                 background=[('active', '#d5d5d5'),
                           ('pressed', '#d0d0d0')],
                 relief=[('active', 'flat'),
                       ('pressed', 'flat')])
        
        # Scrollbars
        style.configure('Vertical.TScrollbar',
                       background='#f0f0f0',
                       borderwidth=1,
                       relief='flat',
                       arrowcolor='#666666',
                       troughcolor='#f8f8f8')
        
        style.configure('Horizontal.TScrollbar',
                       background='#f0f0f0',
                       borderwidth=1,
                       relief='flat',
                       arrowcolor='#666666',
                       troughcolor='#f8f8f8')
        
        print("🎨 Applied all direct light theme styles")
    
    def fix_labelframe_backgrounds(self, widget):
        """Directly set LabelFrame backgrounds to light grey"""
        if widget.winfo_class() == 'TLabelframe':
            try:
                widget.configure(background='#f5f5f5')
            except:
                pass
        
        for child in widget.winfo_children():
            self.fix_labelframe_backgrounds(child)
    
    def fix_table_backgrounds(self, widget):
        """Directly set table backgrounds and styling"""
        if widget.winfo_class() == 'Treeview':
            try:
                # Apply only the most compatible styling options
                config_options = {}
                
                # Try each option individually
                try:
                    widget.configure(font=('TkDefaultFont', 9))
                    config_options['font'] = ('TkDefaultFont', 9)
                except:
                    pass
                    
                try:
                    widget.configure(selectbackground='#0078d4')
                    config_options['selectbackground'] = '#0078d4'
                except:
                    pass
                    
                try:
                    widget.configure(selectforeground='#ffffff')
                    config_options['selectforeground'] = '#ffffff'
                except:
                    pass
                    
                try:
                    widget.configure(foreground='#333333')
                    config_options['foreground'] = '#333333'
                except:
                    pass
                
                try:
                    widget.configure(background='#fafafa')
                    config_options['background'] = '#fafafa'
                except:
                    pass
                
                # Configure the table's heading style if possible
                try:
                    widget.heading('#0', text=widget.heading('#0')['text'])  # Force refresh
                except:
                    pass
                
                applied_options = ', '.join(config_options.keys())
                print(f"🎨 Applied table styling ({applied_options}) to {widget}")
            except Exception as e:
                print(f"Failed to style table: {e}")
        
        for child in widget.winfo_children():
            self.fix_table_backgrounds(child)
    
    def fix_checkbox_backgrounds(self, widget):
        """Directly set checkbox backgrounds to white - simplified for winnative theme"""
        if widget.winfo_class() == 'TCheckbutton':
            try:
                # For winnative theme, just try direct configuration
                # Don't create custom styles as they may not have proper layouts
                
                # Try direct background configuration
                try:
                    widget.configure(background='#ffffff')
                except:
                    pass
                
                # Try to remove focus color
                try:
                    widget.configure(focuscolor='')
                except:
                    pass
                    
                print(f"🎨 Applied basic checkbox styling to {widget}")
                
            except Exception as e:
                print(f"Failed to configure checkbox: {e}")
        
        for child in widget.winfo_children():
            self.fix_checkbox_backgrounds(child)
    
    def fix_tab_padding(self):
        """Fix tab padding with delay to ensure it sticks"""
        try:
            style = ttk.Style()
            
            # Force tab styling multiple times to override any interference
            for i in range(3):  # Try 3 times
                style.configure('TNotebook.Tab', 
                               font=('TkDefaultFont', 10),
                               padding=[30, 8, 30, 8],  # Consistent padding for ALL tabs
                               background='#d9d9d9',
                               foreground='#333333')
                self.root.update_idletasks()
                
            # Also try to update the notebook itself
            self.notebook.configure(style='TNotebook')
            self.notebook.update_idletasks()
            
            print("🔧 Fixed tab padding (delayed)")
        except Exception as e:
            print(f"Tab padding fix failed: {e}")
    
    def improve_table_styles(self):
        """Improve table header and body styling"""
        try:
            style = ttk.Style()
            
            # Configure table body (rows) - lighter grayish
            style.configure('Treeview',
                           background='#f8f8f8',  # Lighter grayish for body
                           foreground='#333333',
                           fieldbackground='#f8f8f8',
                           borderwidth=0,
                           font=('TkDefaultFont', 9),
                           rowheight=24)  # Increase row height for better readability
            
            # Configure table headers - more grayish, darker than body
            style.configure('Treeview.Heading',
                           background='#e0e0e0',  # More grayish for headers (darker than body)
                           foreground='#333333',
                           borderwidth=1,
                           relief='flat',  # Flat relief, not raised like buttons
                           font=('TkDefaultFont', 9, 'bold'),
                           focuscolor='')  # Remove focus outline
            
            # Configure selection and hover states
            style.map('Treeview',
                     background=[('selected', '#0078d4'),
                               ('focus', '#cce8ff')],
                     foreground=[('selected', '#ffffff')])
            
            # Make headers less button-like
            style.map('Treeview.Heading',
                     background=[('active', '#d5d5d5'),  # Subtle hover
                               ('pressed', '#d0d0d0')],   # Minimal press effect
                     relief=[('active', 'flat'),         # Keep flat on hover
                           ('pressed', 'flat')])         # Keep flat when pressed
            
            # Fix scrollbar styling - make vertical scrollbar match horizontal
            style.configure('Vertical.TScrollbar',
                           background='#f0f0f0',
                           borderwidth=1,
                           relief='flat',
                           arrowcolor='#666666',
                           troughcolor='#f8f8f8')
            
            style.configure('Horizontal.TScrollbar',
                           background='#f0f0f0',
                           borderwidth=1,
                           relief='flat',
                           arrowcolor='#666666',
                           troughcolor='#f8f8f8')
            
            print("🎨 Improved table styles and scrollbars")
            
        except Exception as e:
            print(f"Table style improvement failed: {e}")
    
    def create_menu_bar(self):
        """Create application menu bar"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # File menu
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Connect", command=self.connect_to_auth0, accelerator="Ctrl+K")
        file_menu.add_command(label="Disconnect", command=self.disconnect_auth0)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.quit_application, accelerator="Ctrl+Q")
        
        # Settings button (direct, no dropdown)
        menubar.add_command(label="Settings", command=self.show_settings)
        
        # Help menu
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="Documentation", command=self.show_documentation, accelerator="F1")
        help_menu.add_command(label="About", command=self.show_about)
        
        # Bind keyboard shortcuts (keeping them functional even without menu items)
        self.root.bind('<Control-k>', lambda e: self.connect_to_auth0())
        self.root.bind('<Control-q>', lambda e: self.quit_application())
        self.root.bind('<Control-comma>', lambda e: self.show_settings())
        self.root.bind('<F1>', lambda e: self.show_documentation())
        self.root.bind('<F5>', lambda e: self.refresh_current_tab())
        self.root.bind('<Control-f>', lambda e: self.focus_search())
        self.root.bind('<Control-a>', lambda e: self.select_all_items())
        self.root.bind('<Control-h>', lambda e: self.select_highlighted_items())
        self.root.bind('<Control-d>', lambda e: self.deselect_all_items())
        self.root.bind('<Control-e>', lambda e: self.export_current_tab())
    
    def create_status_bar(self, parent):
        """Create modern status bar"""
        # Status bar container with border and moderate margins
        status_container = ttk.Frame(parent, relief=tk.RIDGE, borderwidth=1)
        status_container.pack(fill=tk.X, side=tk.BOTTOM, padx=6, pady=(0, 8))  # Moderate margins
        
        self.status_bar = ttk.Frame(status_container)
        self.status_bar.pack(fill=tk.X, padx=8, pady=4)  # Increase internal padding
        
        # Connection status section
        connection_frame = ttk.Frame(self.status_bar)
        connection_frame.pack(side=tk.LEFT, padx=(8, 4))
        
        self.status_icon = ttk.Label(
            connection_frame,
            text="●",
            font=('TkDefaultFont', 10),
            foreground="red"
        )
        self.status_icon.pack(side=tk.LEFT, padx=(0, 4))
        
        self.status_connection = ttk.Label(
            connection_frame,
            text="Disconnected",
            font=('TkDefaultFont', 9, 'bold')
        )
        self.status_connection.pack(side=tk.LEFT)
        
        # Separator
        ttk.Separator(self.status_bar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=4)
        
        # Domain info
        self.status_domain = ttk.Label(
            self.status_bar,
            text="",
            font=('TkDefaultFont', 9)
        )
        self.status_domain.pack(side=tk.LEFT, padx=4)
        
        # Separator (only visible when domain is shown)
        self.domain_separator = ttk.Separator(self.status_bar, orient=tk.VERTICAL)
        
        # Activity status (center, expandable)
        self.status_activity = ttk.Label(
            self.status_bar,
            text="Ready",
            font=('TkDefaultFont', 9),
            foreground="gray"
        )
        self.status_activity.pack(side=tk.LEFT, padx=8, fill=tk.X, expand=True)
        
        # Progress bar (hidden by default)
        self.progress_bar = ttk.Progressbar(
            self.status_bar,
            mode='indeterminate',
            length=120,
            style='Thin.Horizontal.TProgressbar'
        )
        
        # Configure thin progress bar style
        style = ttk.Style()
        style.configure('Thin.Horizontal.TProgressbar', thickness=3)
        
        # Stats separator
        ttk.Separator(self.status_bar, orient=tk.VERTICAL).pack(side=tk.RIGHT, fill=tk.Y, padx=4)
        
        # Quick stats section
        stats_frame = ttk.Frame(self.status_bar)
        stats_frame.pack(side=tk.RIGHT, padx=(4, 8))
        
        # Users count
        self.users_label = ttk.Label(
            stats_frame,
            text="Users:",
            font=('TkDefaultFont', 9),
            foreground="gray"
        )
        self.users_label.pack(side=tk.LEFT)
        
        self.users_count = ttk.Label(
            stats_frame,
            text=" 0",
            font=('TkDefaultFont', 9)
        )
        self.users_count.pack(side=tk.LEFT, padx=(0, 8))
        
        # Organizations count
        self.orgs_label = ttk.Label(
            stats_frame,
            text="Orgs:",
            font=('TkDefaultFont', 9),
            foreground="gray"
        )
        self.orgs_label.pack(side=tk.LEFT)
        
        self.orgs_count = ttk.Label(
            stats_frame,
            text=" 0",
            font=('TkDefaultFont', 9)
        )
        self.orgs_count.pack(side=tk.LEFT)
    
    def connect_to_auth0(self, domain: Optional[str] = None,
                        client_id: Optional[str] = None,
                        client_secret: Optional[str] = None) -> bool:
        """Connect to Auth0
        
        Args:
            domain: Auth0 domain (optional, uses login tab values if not provided)
            client_id: Client ID (optional)
            client_secret: Client secret (optional)
            
        Returns:
            True if connection successful
        """
        # Get credentials from login tab if not provided
        if not all([domain, client_id, client_secret]):
            creds = self.login_tab.get_credentials()
            if not creds:
                return False
            domain, client_id, client_secret = creds
        
        # Create Auth0 client with credentials
        self.auth_client = Auth0Client(domain, client_id, client_secret)
        
        # Test connection
        self.update_status("Testing connection...")
        self.show_progress(True)
        
        try:
            if self.auth_client.test_connection():
                self.is_connected = True
                self.on_connection_success(domain)
                return True
            else:
                self.handle_connection_error()
                return False
        except Exception as e:
            self.handle_connection_error(str(e))
            return False
        finally:
            self.show_progress(False)
    
    def on_connection_success(self, domain: str):
        """Handle successful connection"""
        # Update status
        self.status_icon.config(foreground="green")
        self.status_connection.config(text=f"Connected: {domain}")
        self.status_domain.config(text="")
        # Hide domain separator since we show domain in status text
        self.domain_separator.pack_forget()
        self.update_status("Connected successfully")
        
        # Check available features
        features = self.auth_client.get_available_features()
        missing_scopes = self.auth_client.get_missing_scopes()
        
        # Update login tab
        self.login_tab.on_connection_success()
        
        # Enable tabs based on available scopes
        if features['view_users']:
            self.notebook.tab(1, state='normal')  # Users tab
            self.logger.info("User management enabled")
        else:
            self.notebook.tab(1, state='disabled')
            self.logger.warning("User management disabled - missing read:users scope")
        
        if features['view_organizations']:
            self.notebook.tab(2, state='normal')  # Organizations tab
            self.logger.info("Organization management enabled")
        else:
            self.notebook.tab(2, state='disabled')
            self.logger.warning("Organization management disabled - missing read:organizations scope")
        
        # Show warning if some features are unavailable
        if missing_scopes:
            warning_msg = "Some features are limited due to missing scopes:\n\n"
            for feature, scopes in missing_scopes.items():
                warning_msg += f"• {feature}: {', '.join(scopes)}\n"
            warning_msg += "\nWould you like instructions on adding these scopes?"
            
            if messagebox.askyesno("Limited Access", warning_msg):
                ScopeHelpDialog(self.root, domain)
        
        # Save credentials if requested
        if self.config_manager.settings.save_credentials:
            creds = self.login_tab.get_credentials()
            if creds:
                self.config_manager.save_credentials(creds[0], creds[1])
        
        # Log
        self.logger.info(f"Connected to Auth0 tenant: {domain}")
        
        # Switch to Users tab by default and auto-fetch users
        if features['view_users']:
            self.notebook.select(1)  # Users tab
            self.user_tab.initial_fetch()  # Auto-fetch users
            self.root.after(500, self.update_stats)  # Update stats after data loads
        elif features['view_organizations']:
            self.notebook.select(2)  # Organizations tab
        else:
            self.notebook.select(0)  # Stay on login tab
    
    def disconnect_auth0(self):
        """Disconnect from Auth0"""
        self.is_connected = False
        self.auth_client = None
        
        # Update status
        self.status_icon.config(foreground="red")
        self.status_connection.config(text="Disconnected")
        self.status_domain.config(text="")
        # Hide domain separator when disconnected
        self.domain_separator.pack_forget()
        self.update_status("Disconnected")
        
        # Disable tabs
        self.notebook.tab(1, state='disabled')
        self.notebook.tab(2, state='disabled')
        
        # Update login tab
        self.login_tab.on_disconnection()
        
        # Clear data in tabs
        self.user_tab.clear_data()
        self.org_tab.clear_data()
        
        # Switch to login tab
        self.notebook.select(0)
        
        self.logger.info("Disconnected from Auth0")
    
    def on_tab_changed(self, event):
        """Handle tab change event"""
        if self.is_connected:
            current = self.notebook.index(self.notebook.select())
            if current == 2:  # Organizations tab
                # Fetch organizations on first access
                if hasattr(self.org_tab, 'initial_fetch'):
                    self.org_tab.initial_fetch()
                elif not self.org_tab.has_data() and self.config_manager.settings.auto_refresh:
                    self.org_tab.scan_organizations()
    
    def refresh_current_tab(self):
        """Refresh current tab's data"""
        if not self.is_connected:
            return
        
        current = self.notebook.index(self.notebook.select())
        if current == 1:  # Users tab
            self.user_tab.load_users()
        elif current == 2:  # Organizations tab
            self.org_tab.scan_organizations()
    
    def export_users(self):
        """Export users"""
        if not self.is_connected:
            messagebox.showwarning("Not Connected", 
                                 "Please connect to Auth0 first")
            return
        
        self.user_tab.export_all_users()
    
    def export_organizations(self):
        """Export organizations"""
        if not self.is_connected:
            messagebox.showwarning("Not Connected",
                                 "Please connect to Auth0 first")
            return
        
        self.org_tab.export_organizations()
    
    def load_saved_credentials(self):
        """Load saved credentials"""
        creds = self.config_manager.load_credentials()
        if creds:
            self.login_tab.set_credentials(
                creds.get('domain', ''),
                creds.get('client_id', '')
            )
    
    def update_status(self, message: str):
        """Update status bar message"""
        self.status_activity.config(text=message)
    
    def show_progress(self, show: bool):
        """Show or hide progress bar"""
        if show:
            self.progress_bar.pack(side=tk.LEFT, padx=5)
            self.progress_bar.start(10)
        else:
            self.progress_bar.stop()
            self.progress_bar.pack_forget()
            self.update_status("Ready")
    
    def show_documentation(self):
        """Show documentation window in Windows Help style"""
        self.doc_window = tk.Toplevel(self.root)
        self.doc_window.title("Auth0 Manager Help")
        self.doc_window.geometry("900x600")
        self.doc_window.minsize(700, 400)
        
        # Main container
        main_frame = ttk.Frame(self.doc_window)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create paned window for resizable panels
        paned = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Navigation tree
        left_frame = ttk.Frame(paned, relief=tk.FLAT)
        paned.add(left_frame, weight=1)
        
        # Tree header
        tree_header = ttk.Label(left_frame, text="Contents", font=('Segoe UI', 10, 'bold'))
        tree_header.pack(anchor=tk.W, padx=10, pady=(10, 5))
        
        # Navigation tree
        tree_frame = ttk.Frame(left_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=(10, 0), pady=(0, 10))
        
        tree_scroll = ttk.Scrollbar(tree_frame)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.help_tree = ttk.Treeview(tree_frame, yscrollcommand=tree_scroll.set, show='tree')
        self.help_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.config(command=self.help_tree.yview)
        
        # Right panel - Content area
        right_frame = ttk.Frame(paned, relief=tk.FLAT)
        paned.add(right_frame, weight=3)
        
        # Content header frame
        header_frame = ttk.Frame(right_frame)
        header_frame.pack(fill=tk.X, padx=15, pady=(10, 0))
        
        self.content_title = ttk.Label(header_frame, text="Welcome to Auth0 Manager Help", 
                                      font=('Segoe UI', 14, 'bold'))
        self.content_title.pack(anchor=tk.W)
        
        # Separator
        ttk.Separator(right_frame, orient='horizontal').pack(fill=tk.X, padx=15, pady=10)
        
        # Content area with scrollbar
        content_container = ttk.Frame(right_frame)
        content_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 10))
        
        content_scroll = ttk.Scrollbar(content_container)
        content_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.content_text = tk.Text(
            content_container, 
            wrap=tk.WORD, 
            yscrollcommand=content_scroll.set,
            font=('Segoe UI', 10),
            bg='white',
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.content_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        content_scroll.config(command=self.content_text.yview)
        
        # Help content
        self.help_content = {
            'welcome': {
                'title': 'Welcome to Auth0 Manager Help',
                'content': """Welcome to Auth0 Manager!

This application provides a simple graphical interface for managing your Auth0 users and organizations without writing code or using the terminal.

Select a topic from the contents on the left to learn more about specific features.

Quick Start:
1. Enter your Auth0 credentials in the Authentication tab
2. Click Connect to establish a connection
3. The Users tab will open automatically and fetch all users
4. Use the action buttons at the bottom of each tab to perform operations

For keyboard shortcuts, see the Keyboard Shortcuts section."""
            },
            'getting_started': {
                'title': 'Getting Started',
                'content': """Getting Started with Auth0 Manager

Prerequisites:
• An Auth0 account
• A Machine-to-Machine application in Auth0
• Management API credentials (Client ID and Secret)

Steps to Connect:
1. Launch Auth0 Manager
2. In the Authentication tab, enter:
   • Your Auth0 domain (e.g., your-tenant.auth0.com)
   • Client ID from your M2M application
   • Client Secret
3. Click Connect or press Ctrl+K
4. The application will connect and switch to the Users tab automatically

First Time Setup:
• Ensure your M2M application has the necessary Management API scopes
• Common required scopes: read:users, read:organizations, delete:users
• See the Auth0 Setup section for detailed scope configuration"""
            },
            'keyboard': {
                'title': 'Keyboard Shortcuts',
                'content': """Keyboard Shortcuts

Connection:
• Ctrl+K - Connect to Auth0
• Ctrl+Q - Quit application

Navigation:
• F1 - Open this help window
• F5 - Refresh current tab
• Ctrl+F - Focus search field

Selection:
• Ctrl+A - Select all items
• Ctrl+H - Select highlighted items (cursor selection)
• Ctrl+D - Deselect all items

Operations:
• Ctrl+E - Export current tab data
• Delete - Delete selected items (with confirmation)

Tips:
• Use Ctrl+Click to select multiple individual items
• Use Shift+Click to select a range of items
• Then use Ctrl+H to mark all highlighted items as selected"""
            },
            'users': {
                'title': 'User Management',
                'content': """Managing Users

Search Options:
The Users tab provides three search modes:

1. Wildcard Search:
   • Use * for pattern matching
   • Example: john* finds all users starting with "john"
   
2. Regex Search:
   • Use regular expressions
   • Example: ^admin.*@company.com
   
3. Lucene Query:
   • Advanced Auth0 query syntax
   • Example: email:"*@company.com" AND created_at:[2024-01-01 TO *]

Bulk Operations:
• Select Multiple Users: Use Ctrl+Click or Shift+Click
• Mark Selected: Click "Select Highlighted" button
• Export: Save selected users to CSV or JSON
• Block/Unblock: Change user status in bulk
• Delete: Remove multiple users (requires confirmation)

Tips:
• The table shows email verification and blocked status
• Use filters to find specific user groups
• Always export data before bulk deletions"""
            },
            'organizations': {
                'title': 'Organization Management',
                'content': """Managing Organizations

Scanning Organizations:
• Click "Scan" to fetch all organizations and their member counts
• The scan uses smart caching to reduce API calls
• Empty organizations are highlighted in red

Exclusion Patterns:
• Protect important organizations from accidental deletion
• Default exclusions: test, demo, sandbox, staging
• Add custom patterns in the filter field
• Patterns are case-insensitive

Cleanup Operations:
• Dry Run: Preview what would be deleted without making changes
• Delete: Permanently remove selected organizations
• Export: Save organization data for reporting

Best Practices:
• Always run a dry run before actual deletion
• Use exclusion patterns for production organizations
• Export data before bulk operations
• Monitor the member count column"""
            },
            'rate_limiting': {
                'title': 'Rate Limiting',
                'content': """Rate Limiting and Performance

Proactive Protection:
Auth0 Manager includes built-in rate limiting protection:

• Pre-flight Checks: Validates API capacity before operations
• Smart Caching: 60-second cache reduces API calls by 70-90%
• Automatic Throttling: Slows down when approaching limits
• Emergency Stop: Halts operations at critical quota levels

Visual Indicators:
• Status bar shows remaining API quota
• Warning messages at low quota levels
• Operations cancelled if quota is too low

Tips for Better Performance:
• Use "Clear Cache" only when you need fresh data
• Let caching work - subsequent refreshes use cached data
• For large operations, work in smaller batches
• Monitor the status bar for quota information

If You Hit Rate Limits:
• Wait 60 seconds for quota to reset
• Use cached data when available
• Reduce batch sizes
• Consider upgrading your Auth0 plan for higher limits"""
            },
            'export': {
                'title': 'Export Options',
                'content': """Exporting Data

Supported Formats:

JSON Format:
• Complete data with all fields
• Preserves data types and structure
• Best for backup and migration
• Can be imported into other systems

CSV Format:
• Compatible with Excel and spreadsheets
• Simplified flat structure
• Best for reporting and analysis
• Easy to share with non-technical users

Export Types:
• All Data: Export entire user or organization list
• Selected Items: Export only checked items
• Filtered Results: Export current search results
• Empty Organizations: Special report for cleanup

Export Location:
• Choose location when exporting
• Default location can be set in Settings
• Files are named with timestamp

Tips:
• Always export before bulk deletions
• Use CSV for business reports
• Use JSON for technical backups
• Check file size for large exports"""
            },
            'troubleshooting': {
                'title': 'Troubleshooting',
                'content': """Troubleshooting Common Issues

Connection Problems:

"Connection Failed" Error:
• Verify domain format (no https:// prefix)
• Check Client ID and Secret are correct
• Ensure your M2M app is active in Auth0
• Verify network connectivity

"Insufficient Scope" Error:
• Your M2M app needs Management API scopes
• Go to Auth0 Dashboard > Applications > Your App > APIs
• Add required scopes (read:users, read:organizations, etc.)
• Save and try connecting again

Rate Limiting Issues:

"429 Too Many Requests" Error:
• Wait 60 seconds for rate limit to reset
• Enable caching in Settings
• Reduce operation batch size
• Consider Auth0 plan upgrade

Performance Issues:

Slow Loading:
• Check network connection
• Clear application cache
• Reduce search result size
• Use filters to limit data

Application Crashes:
• Check log files in Settings > Logging
• Restart the application
• Clear saved credentials and reconnect
• Contact support with error details"""
            },
            'settings': {
                'title': 'Settings',
                'content': """Application Settings

General Settings:
• Auto-refresh: Automatically load data when switching tabs
• Confirm Delete: Always show confirmation before deletions
• Save Credentials: Remember domain and Client ID (not Secret)
• Theme: Switch between light and dark modes

Export Settings:
• Default Format: Choose JSON or CSV as default
• Export Directory: Set default save location
• Include Metadata: Add export timestamp and filters

Cleanup Settings:
• Default Exclusions: Patterns to exclude from cleanup
• Inactive Days: Threshold for inactive user detection
• Dry Run Default: Always preview before deletion

Logging Settings:
• Enable Logging: Track all operations
• Log Level: Set verbosity (DEBUG, INFO, WARNING, ERROR)
• Log Directory: Location for log files
• View Logs: Open log directory

Dark Mode:
• Changes application appearance
• Reduces eye strain in low light
• Applies immediately when selected
• Saves preference for next launch"""
            }
        }
        
        # Populate tree
        self.help_tree.insert('', 'end', 'welcome', text='Welcome', tags=('topic',))
        self.help_tree.insert('', 'end', 'getting_started', text='Getting Started', tags=('topic',))
        self.help_tree.insert('', 'end', 'keyboard', text='Keyboard Shortcuts', tags=('topic',))
        self.help_tree.insert('', 'end', 'users', text='User Management', tags=('topic',))
        self.help_tree.insert('', 'end', 'organizations', text='Organization Management', tags=('topic',))
        self.help_tree.insert('', 'end', 'rate_limiting', text='Rate Limiting', tags=('topic',))
        self.help_tree.insert('', 'end', 'export', text='Export Options', tags=('topic',))
        self.help_tree.insert('', 'end', 'settings', text='Settings', tags=('topic',))
        self.help_tree.insert('', 'end', 'troubleshooting', text='Troubleshooting', tags=('topic',))
        
        # Bind tree selection
        self.help_tree.bind('<<TreeviewSelect>>', self.on_help_topic_selected)
        
        # Select and show welcome by default
        self.help_tree.selection_set('welcome')
        self.help_tree.focus('welcome')
        self.show_help_content('welcome')
    
    def on_help_topic_selected(self, event):
        """Handle help topic selection"""
        selection = self.help_tree.selection()
        if selection:
            topic_id = selection[0]
            self.show_help_content(topic_id)
    
    def show_help_content(self, topic_id):
        """Display help content for selected topic"""
        if topic_id in self.help_content:
            content = self.help_content[topic_id]
            self.content_title.config(text=content['title'])
            
            # Clear and insert new content
            self.content_text.config(state='normal')
            self.content_text.delete('1.0', tk.END)
            self.content_text.insert('1.0', content['content'])
            self.content_text.config(state='disabled')
    
    def show_about(self):
        """Show about dialog with clickable links"""
        import webbrowser
        from datetime import datetime
        current_year = datetime.now().year
        
        # Format copyright year range
        if current_year > 2025:
            copyright_text = f"© 2025-{current_year} Xavier Loo"
        else:
            copyright_text = "© 2025 Xavier Loo"
        
        # Create custom about dialog
        about_window = tk.Toplevel(self.root)
        about_window.title("About Auth0 Manager")
        about_window.geometry("400x350")
        about_window.resizable(False, False)
        about_window.transient(self.root)
        about_window.grab_set()
        
        # Center the window
        about_window.update_idletasks()
        x = (about_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (about_window.winfo_screenheight() // 2) - (350 // 2)
        about_window.geometry(f"+{x}+{y}")
        
        # Main frame
        main_frame = ttk.Frame(about_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(main_frame, text="Auth0 Manager", font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 5))
        
        # Version
        version_label = ttk.Label(main_frame, text="Version 1.0.0")
        version_label.pack(pady=(0, 15))
        
        # Description
        desc_label = ttk.Label(main_frame, 
                              text="Manage Auth0 users and organizations\nwithout coding or terminal",
                              justify=tk.CENTER)
        desc_label.pack(pady=(0, 20))
        
        # Contact info frame
        contact_frame = ttk.LabelFrame(main_frame, text="Contact & Links", padding="10")
        contact_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Author
        author_label = ttk.Label(contact_frame, text="Author: Xavier Loo")
        author_label.pack(anchor=tk.W)
        
        # Email (clickable)
        email_frame = ttk.Frame(contact_frame)
        email_frame.pack(anchor=tk.W, pady=2)
        ttk.Label(email_frame, text="Email: ").pack(side=tk.LEFT)
        email_link = ttk.Label(email_frame, text="projects@xavierloo.com", 
                              foreground="blue", cursor="hand2")
        email_link.pack(side=tk.LEFT)
        email_link.bind("<Button-1>", lambda e: webbrowser.open("mailto:projects@xavierloo.com"))
        
        # Website (clickable)
        website_frame = ttk.Frame(contact_frame)
        website_frame.pack(anchor=tk.W, pady=2)
        ttk.Label(website_frame, text="Website: ").pack(side=tk.LEFT)
        website_link = ttk.Label(website_frame, text="projects.xavierloo.com", 
                                foreground="blue", cursor="hand2")
        website_link.pack(side=tk.LEFT)
        website_link.bind("<Button-1>", lambda e: webbrowser.open("https://projects.xavierloo.com"))
        
        # GitHub (clickable)
        github_frame = ttk.Frame(contact_frame)
        github_frame.pack(anchor=tk.W, pady=2)
        ttk.Label(github_frame, text="GitHub: ").pack(side=tk.LEFT)
        github_link = ttk.Label(github_frame, text="github.com/xavierloo", 
                               foreground="blue", cursor="hand2")
        github_link.pack(side=tk.LEFT)
        github_link.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/xavierloo"))
        
        # Copyright and license
        copyright_label = ttk.Label(main_frame, text=f"{copyright_text}\nLicensed under MIT License",
                                   justify=tk.CENTER)
        copyright_label.pack(pady=(0, 15))
        
        # OK button
        ok_button = ttk.Button(about_window, text="OK", width=10,
                              command=about_window.destroy)
        ok_button.pack(pady=(0, 15))
        
        # Focus on OK button
        ok_button.focus_set()
        
        # Bind Enter key to close
        about_window.bind('<Return>', lambda e: about_window.destroy())
        about_window.bind('<Escape>', lambda e: about_window.destroy())
    
    def handle_connection_error(self, error_msg: str = None):
        """Handle connection errors"""
        if error_msg and "insufficient_scope" in error_msg.lower():
            # Show scope configuration help
            result = messagebox.askyesno(
                "Insufficient Permissions",
                "Your Auth0 application doesn't have the required API scopes.\n\n"
                "Would you like to see instructions on how to add them?"
            )
            if result:
                # Get domain from login tab
                domain = self.login_tab.domain_var.get() if hasattr(self.login_tab, 'domain_var') else None
                ScopeHelpDialog(self.root, domain)
        else:
            # Generic error
            messagebox.showerror(
                "Connection Failed",
                "Failed to connect to Auth0.\n\n"
                "Please check:\n"
                "• Domain is correct (without https://)\n"
                "• Client ID and Secret are valid\n"
                "• Your application has the required scopes"
            )
    
    def quit_application(self):
        """Quit the application"""
        if self.is_connected:
            if messagebox.askyesno("Confirm Exit", 
                                  "Are you sure you want to exit?"):
                self.root.quit()
        else:
            self.root.quit()
    
    def show_settings(self):
        """Show settings dialog"""
        from ui.dialogs.settings_dialog import SettingsDialog
        SettingsDialog(self.root, self.config_manager)
    
    # ========== Helper Methods ==========
    
    def focus_search(self):
        """Focus on search field in current tab"""
        current = self.notebook.index(self.notebook.select())
        if current == 1 and hasattr(self.user_tab, 'email_var'):
            # Focus on user search
            self.user_tab.email_var.set("")
            self.notebook.focus_set()
        elif current == 2 and hasattr(self.org_tab, 'name_filter_var'):
            # Focus on org search
            self.org_tab.name_filter_var.set("")
            self.notebook.focus_set()
    
    def select_all_items(self):
        """Select all items in current tab"""
        current = self.notebook.index(self.notebook.select())
        if current == 1 and hasattr(self.user_tab, 'select_all'):
            self.user_tab.select_all()
        elif current == 2 and hasattr(self.org_tab, 'select_all'):
            self.org_tab.select_all()
    
    def select_highlighted_items(self):
        """Select highlighted items in current tab"""
        current = self.notebook.index(self.notebook.select())
        if current == 1 and hasattr(self.user_tab, 'select_highlighted'):
            self.user_tab.select_highlighted()
        elif current == 2 and hasattr(self.org_tab, 'select_highlighted'):
            self.org_tab.select_highlighted()
    
    def deselect_all_items(self):
        """Deselect all items in current tab"""
        current = self.notebook.index(self.notebook.select())
        if current == 1 and hasattr(self.user_tab, 'deselect_all'):
            self.user_tab.deselect_all()
        elif current == 2 and hasattr(self.org_tab, 'deselect_all'):
            self.org_tab.deselect_all()
    
    def export_current_tab(self):
        """Export data from current tab"""
        current = self.notebook.index(self.notebook.select())
        if current == 1:
            self.export_users()
        elif current == 2:
            self.export_organizations()
    
    def update_stats(self):
        """Update statistics in status bar"""
        users_count = len(self.user_tab.all_users) if hasattr(self.user_tab, 'all_users') else 0
        orgs_count = len(self.org_tab.organizations) if hasattr(self.org_tab, 'organizations') else 0
        self.users_count.config(text=f" {users_count}")
        self.orgs_count.config(text=f" {orgs_count}")
    
    def apply_minimal_styling(self):
        """Ultra-simple styling - optimized for default theme"""
        try:
            style = ttk.Style()
            
            # Root window
            self.root.configure(bg='#ffffff')
            
            # Essential styles that work well with default theme
            style.configure('TLabelFrame.Label', font=('TkDefaultFont', 9, 'bold'))
            
            # Add a few more compatible styles for default theme
            style.configure('TLabelFrame', background='#f5f5f5')
            style.configure('TFrame', background='#ffffff')
            
            # Better tab appearance
            style.configure('TNotebook.Tab', padding=[20, 8, 20, 8])
            
            print("✅ Minimal styling applied for default theme")
            
        except Exception as e:
            print(f"⚠️ Minimal styling failed: {e}")