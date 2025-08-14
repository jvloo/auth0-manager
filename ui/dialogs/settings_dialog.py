"""Settings dialog for Auth0 Manager"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path


class SettingsDialog:
    """Settings dialog window"""
    
    def __init__(self, parent, config_manager):
        """Initialize settings dialog"""
        self.config_manager = config_manager
        self.settings = config_manager.settings
        
        # Create dialog
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Settings")
        self.dialog.geometry("600x500")
        self.dialog.resizable(False, False)
        
        # Make modal
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Create UI
        self.create_ui()
        
        # Load current settings
        self.load_settings()
        
        # Center on parent
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (500 // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_ui(self):
        """Create the settings UI"""
        # Create notebook for categories
        notebook = ttk.Notebook(self.dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # General tab
        general_frame = ttk.Frame(notebook)
        notebook.add(general_frame, text="General")
        self.create_general_settings(general_frame)
        
        # Export tab
        export_frame = ttk.Frame(notebook)
        notebook.add(export_frame, text="Export")
        self.create_export_settings(export_frame)
        
        # Cleanup tab
        cleanup_frame = ttk.Frame(notebook)
        notebook.add(cleanup_frame, text="Cleanup")
        self.create_cleanup_settings(cleanup_frame)
        
        # Logging tab
        logging_frame = ttk.Frame(notebook)
        notebook.add(logging_frame, text="Logging")
        self.create_logging_settings(logging_frame)
        
        # Button frame
        button_frame = ttk.Frame(self.dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        ttk.Button(
            button_frame,
            text="Save",
            command=self.save_settings
        ).pack(side=tk.RIGHT, padx=5)
        
        ttk.Button(
            button_frame,
            text="Cancel",
            command=self.dialog.destroy
        ).pack(side=tk.RIGHT)
    
    def create_general_settings(self, parent):
        """Create general settings tab"""
        frame = ttk.Frame(parent, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Auto-refresh
        self.auto_refresh_var = tk.BooleanVar()
        ttk.Checkbutton(
            frame,
            text="Auto-refresh data when switching tabs",
            variable=self.auto_refresh_var
        ).pack(anchor=tk.W, pady=5)
        
        # Confirm delete
        self.confirm_delete_var = tk.BooleanVar()
        ttk.Checkbutton(
            frame,
            text="Always confirm before deletion",
            variable=self.confirm_delete_var
        ).pack(anchor=tk.W, pady=5)
        
        # Save credentials
        self.save_creds_var = tk.BooleanVar()
        ttk.Checkbutton(
            frame,
            text="Save domain and client ID (not secret)",
            variable=self.save_creds_var
        ).pack(anchor=tk.W, pady=5)
        
        # Theme
        theme_frame = ttk.Frame(frame)
        theme_frame.pack(anchor=tk.W, pady=(20, 5))
        
        ttk.Label(theme_frame, text="Theme:").pack(side=tk.LEFT, padx=(0, 10))
        self.theme_var = tk.StringVar()
        theme_combo = ttk.Combobox(
            theme_frame,
            textvariable=self.theme_var,
            values=["light", "dark"],
            state="readonly",
            width=15
        )
        theme_combo.pack(side=tk.LEFT)
        theme_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_theme())
    
    def create_export_settings(self, parent):
        """Create export settings tab"""
        frame = ttk.Frame(parent, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Default format
        format_frame = ttk.Frame(frame)
        format_frame.pack(anchor=tk.W, pady=5)
        
        ttk.Label(format_frame, text="Default format:").pack(side=tk.LEFT, padx=(0, 10))
        self.export_format_var = tk.StringVar()
        ttk.Combobox(
            format_frame,
            textvariable=self.export_format_var,
            values=["json", "csv"],
            state="readonly",
            width=10
        ).pack(side=tk.LEFT)
        
        # Export directory
        dir_frame = ttk.Frame(frame)
        dir_frame.pack(fill=tk.X, pady=(20, 5))
        
        ttk.Label(dir_frame, text="Default export directory:").pack(anchor=tk.W)
        
        path_frame = ttk.Frame(dir_frame)
        path_frame.pack(fill=tk.X, pady=5)
        
        self.export_dir_var = tk.StringVar()
        ttk.Entry(path_frame, textvariable=self.export_dir_var).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(
            path_frame,
            text="Browse",
            command=self.browse_export_dir
        ).pack(side=tk.LEFT, padx=(5, 0))
    
    def create_cleanup_settings(self, parent):
        """Create cleanup settings tab"""
        frame = ttk.Frame(parent, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Default exclusions
        ttk.Label(frame, text="Default exclusion patterns (comma-separated):").pack(anchor=tk.W)
        
        self.exclusions_text = tk.Text(frame, height=4, width=50)
        self.exclusions_text.pack(fill=tk.X, pady=5)
        
        # Inactive days
        days_frame = ttk.Frame(frame)
        days_frame.pack(anchor=tk.W, pady=(20, 5))
        
        ttk.Label(days_frame, text="Inactive days threshold:").pack(side=tk.LEFT, padx=(0, 10))
        self.inactive_days_var = tk.IntVar()
        ttk.Spinbox(
            days_frame,
            from_=30,
            to=365,
            textvariable=self.inactive_days_var,
            width=10
        ).pack(side=tk.LEFT)
    
    def create_logging_settings(self, parent):
        """Create logging settings tab"""
        frame = ttk.Frame(parent, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # Enable logging
        self.log_actions_var = tk.BooleanVar()
        ttk.Checkbutton(
            frame,
            text="Enable action logging",
            variable=self.log_actions_var
        ).pack(anchor=tk.W, pady=5)
        
        # Log level
        level_frame = ttk.Frame(frame)
        level_frame.pack(anchor=tk.W, pady=(20, 5))
        
        ttk.Label(level_frame, text="Log level:").pack(side=tk.LEFT, padx=(0, 10))
        self.log_level_var = tk.StringVar()
        ttk.Combobox(
            level_frame,
            textvariable=self.log_level_var,
            values=["DEBUG", "INFO", "WARNING", "ERROR"],
            state="readonly",
            width=15
        ).pack(side=tk.LEFT)
        
        # Log directory
        dir_frame = ttk.Frame(frame)
        dir_frame.pack(fill=tk.X, pady=(20, 5))
        
        ttk.Label(dir_frame, text="Log directory:").pack(anchor=tk.W)
        
        path_frame = ttk.Frame(dir_frame)
        path_frame.pack(fill=tk.X, pady=5)
        
        self.log_dir_var = tk.StringVar()
        ttk.Entry(path_frame, textvariable=self.log_dir_var).pack(side=tk.LEFT, fill=tk.X, expand=True)
        ttk.Button(
            path_frame,
            text="View Logs",
            command=self.view_logs
        ).pack(side=tk.LEFT, padx=(5, 0))
    
    def load_settings(self):
        """Load current settings into UI"""
        # General
        self.auto_refresh_var.set(self.settings.auto_refresh)
        self.confirm_delete_var.set(self.settings.confirm_delete)
        self.save_creds_var.set(self.settings.save_credentials)
        self.theme_var.set(self.settings.theme)
        
        # Export
        self.export_format_var.set(self.settings.default_export_format)
        self.export_dir_var.set(self.settings.export_directory)
        
        # Cleanup
        self.exclusions_text.insert('1.0', self.settings.default_exclusions)
        self.inactive_days_var.set(self.settings.inactive_days_threshold)
        
        # Logging
        self.log_actions_var.set(self.settings.log_actions)
        self.log_level_var.set(self.settings.log_level)
        self.log_dir_var.set(self.settings.log_directory)
    
    def save_settings(self):
        """Save settings and close dialog"""
        # Update settings object
        self.settings.auto_refresh = self.auto_refresh_var.get()
        self.settings.confirm_delete = self.confirm_delete_var.get()
        self.settings.save_credentials = self.save_creds_var.get()
        self.settings.theme = self.theme_var.get()
        
        self.settings.default_export_format = self.export_format_var.get()
        self.settings.export_directory = self.export_dir_var.get()
        
        self.settings.default_exclusions = self.exclusions_text.get('1.0', 'end-1c')
        self.settings.inactive_days_threshold = self.inactive_days_var.get()
        
        self.settings.log_actions = self.log_actions_var.get()
        self.settings.log_level = self.log_level_var.get()
        self.settings.log_directory = self.log_dir_var.get()
        
        # Apply theme
        self.apply_theme()
        
        # Save to file
        if self.config_manager.save_settings(self.settings):
            messagebox.showinfo("Success", "Settings saved successfully")
            self.dialog.destroy()
        else:
            messagebox.showerror("Error", "Failed to save settings")
    
    def browse_export_dir(self):
        """Browse for export directory"""
        directory = filedialog.askdirectory()
        if directory:
            self.export_dir_var.set(directory)
    
    def view_logs(self):
        """Open log directory"""
        log_dir = self.config_manager.get_log_directory()
        if log_dir.exists():
            import subprocess
            import platform
            
            if platform.system() == 'Windows':
                subprocess.Popen(['explorer', str(log_dir)])
            elif platform.system() == 'Darwin':  # macOS
                subprocess.Popen(['open', str(log_dir)])
            else:  # Linux
                subprocess.Popen(['xdg-open', str(log_dir)])
        else:
            messagebox.showinfo("No Logs", "Log directory does not exist yet")
    
    def apply_theme(self):
        """Apply the selected theme"""
        theme = self.theme_var.get()
        root = self.dialog.winfo_toplevel()
        
        if theme == "dark":
            # Dark mode colors
            bg_color = "#2b2b2b"
            fg_color = "#ffffff"
            select_bg = "#404040"
            entry_bg = "#3c3c3c"
            
            try:
                # Apply to all windows
                for window in [root, self.dialog]:
                    window.configure(bg=bg_color)
                    self.apply_theme_to_widgets(window, bg_color, fg_color, select_bg, entry_bg)
                
                # Update ttk style
                style = ttk.Style()
                style.theme_use('clam')
                style.configure(".", background=bg_color, foreground=fg_color)
                style.configure("TLabel", background=bg_color, foreground=fg_color)
                style.configure("TFrame", background=bg_color)
                style.configure("TLabelframe", background=bg_color, foreground=fg_color)
                style.configure("TButton", background=select_bg, foreground=fg_color)
                style.map("TButton", background=[('active', '#505050')])
                style.configure("TCheckbutton", background=bg_color, foreground=fg_color)
                style.configure("TEntry", fieldbackground=entry_bg, foreground=fg_color)
                style.configure("TCombobox", fieldbackground=entry_bg, foreground=fg_color)
                style.configure("TNotebook", background=bg_color)
                style.configure("TNotebook.Tab", background=select_bg, foreground=fg_color)
                style.map("TNotebook.Tab", background=[('selected', bg_color)])
            except Exception:
                pass  # Ignore theme errors
        else:
            # Light mode - restore defaults
            try:
                style = ttk.Style()
                style.theme_use('default')
                root.configure(bg='SystemButtonFace')
                self.dialog.configure(bg='SystemButtonFace')
            except Exception:
                pass
    
    def apply_theme_to_widgets(self, widget, bg, fg, select_bg, entry_bg):
        """Recursively apply theme to widgets"""
        try:
            if isinstance(widget, tk.Widget) and not isinstance(widget, (ttk.Widget, tk.Toplevel)):
                widget_class = widget.winfo_class()
                if widget_class in ['Frame', 'Label', 'Button', 'Checkbutton']:
                    widget.configure(bg=bg, fg=fg)
                elif widget_class in ['Entry', 'Text']:
                    widget.configure(bg=entry_bg, fg=fg, insertbackground=fg)
            
            for child in widget.winfo_children():
                if not isinstance(child, tk.Toplevel):
                    self.apply_theme_to_widgets(child, bg, fg, select_bg, entry_bg)
        except tk.TclError:
            pass