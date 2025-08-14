"""Settings tab for Auth0 Manager"""

import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

from ui.tabs.base_tab import BaseTab


class SettingsTab(BaseTab):
    """Tab for application settings"""
    
    def setup_ui(self):
        """Setup the settings tab UI"""
        # Main container with scrollbar
        canvas = tk.Canvas(self.frame)
        scrollbar = ttk.Scrollbar(self.frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Container for settings
        container = ttk.Frame(scrollable_frame, padding="20")
        container.pack(fill=tk.BOTH, expand=True)
        
        # Application settings
        self.create_app_settings(container)
        
        # Export settings
        self.create_export_settings(container)
        
        # Cleanup settings
        self.create_cleanup_settings(container)
        
        # Logging settings
        self.create_logging_settings(container)
        
        # Save button
        ttk.Button(
            container,
            text="Save Settings",
            command=self.save_settings
        ).pack(pady=20)
        
        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_app_settings(self, parent):
        """Create application settings section"""
        frame = ttk.LabelFrame(parent, text="Application Settings", padding="15")
        frame.pack(fill=tk.X, pady=(0, 20))
        
        self.auto_refresh_var = tk.BooleanVar(
            value=self.config_manager.settings.auto_refresh
        )
        ttk.Checkbutton(
            frame,
            text="Auto-refresh data on tab change",
            variable=self.auto_refresh_var
        ).pack(anchor=tk.W, pady=2)
        
        self.confirm_delete_var = tk.BooleanVar(
            value=self.config_manager.settings.confirm_delete
        )
        ttk.Checkbutton(
            frame,
            text="Always confirm before deletion",
            variable=self.confirm_delete_var
        ).pack(anchor=tk.W, pady=2)
        
        self.save_creds_var = tk.BooleanVar(
            value=self.config_manager.settings.save_credentials
        )
        ttk.Checkbutton(
            frame,
            text="Save domain and client ID",
            variable=self.save_creds_var
        ).pack(anchor=tk.W, pady=2)
        
        # Theme selection
        theme_frame = ttk.Frame(frame)
        theme_frame.pack(anchor=tk.W, pady=(10, 0))
        
        ttk.Label(theme_frame, text="Theme:").pack(side=tk.LEFT, padx=(0, 10))
        self.theme_var = tk.StringVar(value=self.config_manager.settings.theme)
        theme_combo = ttk.Combobox(
            theme_frame,
            textvariable=self.theme_var,
            values=["light", "dark"],
            state="readonly",
            width=10
        )
        theme_combo.pack(side=tk.LEFT)
        theme_combo.bind('<<ComboboxSelected>>', lambda e: self.apply_theme())
    
    def create_export_settings(self, parent):
        """Create export settings section"""
        frame = ttk.LabelFrame(parent, text="Export Settings", padding="15")
        frame.pack(fill=tk.X, pady=(0, 20))
        
        # Default format
        format_frame = ttk.Frame(frame)
        format_frame.pack(anchor=tk.W)
        
        ttk.Label(format_frame, text="Default format:").pack(side=tk.LEFT, padx=(0, 10))
        
        self.export_format_var = tk.StringVar(
            value=self.config_manager.settings.default_export_format
        )
        ttk.Radiobutton(
            format_frame,
            text="JSON",
            variable=self.export_format_var,
            value="JSON"
        ).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(
            format_frame,
            text="CSV",
            variable=self.export_format_var,
            value="CSV"
        ).pack(side=tk.LEFT, padx=5)
        
        # Export directory
        dir_frame = ttk.Frame(frame)
        dir_frame.pack(anchor=tk.W, pady=(10, 0))
        
        ttk.Label(dir_frame, text="Export directory:").pack(anchor=tk.W)
        self.export_dir_var = tk.StringVar(
            value=self.config_manager.settings.export_directory
        )
        ttk.Entry(dir_frame, textvariable=self.export_dir_var, width=50).pack(side=tk.LEFT)
        ttk.Button(
            dir_frame,
            text="Browse",
            command=self.browse_export_dir
        ).pack(side=tk.LEFT, padx=5)
    
    def create_cleanup_settings(self, parent):
        """Create cleanup settings section"""
        frame = ttk.LabelFrame(parent, text="Cleanup Settings", padding="15")
        frame.pack(fill=tk.X, pady=(0, 20))
        
        # Default exclusions
        ttk.Label(frame, text="Default exclusion patterns:").pack(anchor=tk.W)
        self.exclusions_text = tk.Text(frame, height=3, width=60)
        self.exclusions_text.pack(pady=5)
        self.exclusions_text.insert('1.0', self.config_manager.settings.default_exclusions)
        
        # Inactive days
        days_frame = ttk.Frame(frame)
        days_frame.pack(anchor=tk.W, pady=(10, 0))
        
        ttk.Label(days_frame, text="Inactive days threshold:").pack(side=tk.LEFT)
        
        self.inactive_days_var = tk.IntVar(
            value=self.config_manager.settings.inactive_days_threshold
        )
        ttk.Scale(
            days_frame,
            from_=30,
            to=365,
            variable=self.inactive_days_var,
            orient=tk.HORIZONTAL,
            length=200
        ).pack(side=tk.LEFT, padx=10)
        
        ttk.Label(days_frame, textvariable=self.inactive_days_var).pack(side=tk.LEFT)
        ttk.Label(days_frame, text="days").pack(side=tk.LEFT, padx=5)
    
    def create_logging_settings(self, parent):
        """Create logging settings section"""
        frame = ttk.LabelFrame(parent, text="Logging Settings", padding="15")
        frame.pack(fill=tk.X, pady=(0, 20))
        
        self.log_actions_var = tk.BooleanVar(
            value=self.config_manager.settings.log_actions
        )
        ttk.Checkbutton(
            frame,
            text="Log all actions to file",
            variable=self.log_actions_var
        ).pack(anchor=tk.W, pady=2)
        
        # Log level
        level_frame = ttk.Frame(frame)
        level_frame.pack(anchor=tk.W, pady=(10, 0))
        
        ttk.Label(level_frame, text="Log level:").pack(side=tk.LEFT, padx=(0, 10))
        self.log_level_var = tk.StringVar(
            value=self.config_manager.settings.log_level
        )
        ttk.Combobox(
            level_frame,
            textvariable=self.log_level_var,
            values=["DEBUG", "INFO", "WARNING", "ERROR"],
            state="readonly",
            width=10
        ).pack(side=tk.LEFT)
        
        # Log directory
        dir_frame = ttk.Frame(frame)
        dir_frame.pack(anchor=tk.W, pady=(10, 0))
        
        ttk.Label(dir_frame, text="Log directory:").pack(anchor=tk.W)
        self.log_dir_var = tk.StringVar(
            value=self.config_manager.settings.log_directory
        )
        ttk.Entry(dir_frame, textvariable=self.log_dir_var, width=50).pack(side=tk.LEFT)
        ttk.Button(
            dir_frame,
            text="View Logs",
            command=self.view_logs
        ).pack(side=tk.LEFT, padx=5)
    
    def browse_export_dir(self):
        """Browse for export directory"""
        from tkinter import filedialog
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
    
    def save_settings(self):
        """Save all settings"""
        # Update settings object
        settings = self.config_manager.settings
        
        settings.auto_refresh = self.auto_refresh_var.get()
        settings.confirm_delete = self.confirm_delete_var.get()
        settings.save_credentials = self.save_creds_var.get()
        settings.theme = self.theme_var.get()
        
        settings.default_export_format = self.export_format_var.get()
        settings.export_directory = self.export_dir_var.get()
        
        settings.default_exclusions = self.exclusions_text.get('1.0', 'end-1c')
        settings.inactive_days_threshold = self.inactive_days_var.get()
        
        settings.log_actions = self.log_actions_var.get()
        settings.log_level = self.log_level_var.get()
        settings.log_directory = self.log_dir_var.get()
        
        # Apply theme if changed
        self.apply_theme()
        
        # Save to file
        if self.config_manager.save_settings(settings):
            messagebox.showinfo("Success", "Settings saved successfully")
            self.logger.info("Settings saved")
        else:
            messagebox.showerror("Error", "Failed to save settings")
    
    def apply_theme(self):
        """Apply the selected theme to the application"""
        theme = self.theme_var.get()
        root = self.frame.winfo_toplevel()
        
        if theme == "dark":
            # Dark mode colors
            bg_color = "#2b2b2b"
            fg_color = "#ffffff"
            select_bg = "#404040"
            entry_bg = "#3c3c3c"
            
            # Apply to root and all frames
            try:
                root.configure(bg=bg_color)
                self.apply_theme_to_widgets(root, bg_color, fg_color, select_bg, entry_bg)
                
                # Update ttk style
                style = ttk.Style()
                style.theme_use('clam')
                style.configure(".", background=bg_color, foreground=fg_color)
                style.configure("TLabel", background=bg_color, foreground=fg_color)
                style.configure("TFrame", background=bg_color)
                style.configure("TLabelframe", background=bg_color, foreground=fg_color)
                style.configure("TLabelframe.Label", background=bg_color, foreground=fg_color)
                style.configure("TButton", background=select_bg, foreground=fg_color)
                style.map("TButton", background=[('active', '#505050')])
                style.configure("TCheckbutton", background=bg_color, foreground=fg_color)
                style.configure("TRadiobutton", background=bg_color, foreground=fg_color)
                style.configure("TEntry", fieldbackground=entry_bg, foreground=fg_color)
                style.configure("TCombobox", fieldbackground=entry_bg, foreground=fg_color)
                style.configure("Treeview", background=entry_bg, foreground=fg_color, fieldbackground=entry_bg)
                style.configure("Treeview.Heading", background=select_bg, foreground=fg_color)
            except Exception as e:
                self.logger.warning(f"Could not fully apply dark theme: {e}")
        else:
            # Light mode - restore defaults
            try:
                style = ttk.Style()
                style.theme_use('default')
                root.configure(bg='SystemButtonFace')
                self.apply_theme_to_widgets(root, 'SystemButtonFace', 'SystemWindowText', 'SystemHighlight', 'SystemWindow')
            except Exception as e:
                self.logger.warning(f"Could not restore light theme: {e}")
    
    def apply_theme_to_widgets(self, widget, bg, fg, select_bg, entry_bg):
        """Recursively apply theme to all widgets"""
        try:
            # Apply to current widget if it's a tk widget
            if isinstance(widget, tk.Widget) and not isinstance(widget, (ttk.Widget, tk.Toplevel)):
                widget_class = widget.winfo_class()
                if widget_class in ['Frame', 'Label', 'Button', 'Checkbutton', 'Radiobutton']:
                    widget.configure(bg=bg, fg=fg)
                elif widget_class in ['Entry', 'Text', 'Listbox']:
                    widget.configure(bg=entry_bg, fg=fg, insertbackground=fg)
                elif widget_class == 'Menu':
                    widget.configure(bg=bg, fg=fg, activebackground=select_bg, activeforeground=fg)
            
            # Recursively apply to children
            for child in widget.winfo_children():
                if not isinstance(child, tk.Toplevel):
                    self.apply_theme_to_widgets(child, bg, fg, select_bg, entry_bg)
        except tk.TclError:
            pass  # Some widgets might not support all options
    
    def refresh(self):
        """Refresh settings from config"""
        settings = self.config_manager.settings
        
        self.auto_refresh_var.set(settings.auto_refresh)
        self.confirm_delete_var.set(settings.confirm_delete)
        self.save_creds_var.set(settings.save_credentials)
        self.theme_var.set(settings.theme)
        
        self.export_format_var.set(settings.default_export_format)
        self.export_dir_var.set(settings.export_directory)
        
        self.exclusions_text.delete('1.0', tk.END)
        self.exclusions_text.insert('1.0', settings.default_exclusions)
        self.inactive_days_var.set(settings.inactive_days_threshold)
        
        self.log_actions_var.set(settings.log_actions)
        self.log_level_var.set(settings.log_level)
        self.log_dir_var.set(settings.log_directory)