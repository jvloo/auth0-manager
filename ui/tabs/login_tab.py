"""Login/Authentication tab for Auth0 Manager"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, Tuple
from datetime import datetime

from ui.tabs.base_tab import BaseTab
from ui.dialogs import ScopeHelpDialog


class LoginTab(BaseTab):
    """Authentication tab for connecting to Auth0"""

    def setup_ui(self):
        """Setup the login tab UI with improved layout"""
        # Main container with padding
        main_container = ttk.Frame(self.frame, padding="20")
        main_container.pack(fill=tk.BOTH, expand=True)

        # Configure grid weights for centering
        main_container.grid_rowconfigure(0, weight=1)
        main_container.grid_rowconfigure(2, weight=1)
        main_container.grid_columnconfigure(0, weight=1)

        # Center content frame
        center_frame = ttk.Frame(main_container)
        center_frame.grid(row=1, column=0)

        # Title and subtitle
        self.create_header(center_frame)

        # Connection status card
        self.create_status_card(center_frame)

        # Credentials form
        self.create_credentials_form(center_frame)

        # Action buttons
        self.create_action_buttons(center_frame)

        # Activity log at bottom
        self.create_activity_log(main_container)

    def create_header(self, parent):
        """Create header with title and subtitle"""
        header_frame = ttk.Frame(parent)
        header_frame.grid(row=0, column=0, pady=(0, 30))

        # App title
        title = ttk.Label(
            header_frame,
            text="Auth0 Manager",
            font=('TkDefaultFont', 16, 'bold')
        )
        title.pack()

        # Subtitle
        subtitle = ttk.Label(
            header_frame,
            text="Connect to your Auth0 tenant to manage users and organizations",
            font=('TkDefaultFont', 10),
            foreground='gray'
        )
        subtitle.pack(pady=(5, 0))

    def create_status_card(self, parent):
        """Create connection status section matching form style"""
        # Status section using LabelFrame like Authentication Details
        status_frame = ttk.LabelFrame(
            parent,
            text=" Connection Status ",
            padding="15"
        )
        
        # Ensure bold title styling is applied
        try:
            style = ttk.Style()
            status_frame.configure(style='TLabelFrame')
        except:
            pass
        status_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 20))

        # Status container with padding
        status_container = ttk.Frame(status_frame)
        status_container.pack(pady=(0, 5))

        # Status with icon in simple layout
        self.status_icon = ttk.Label(
            status_container,
            text="●",
            font=('TkDefaultFont', 11),
            foreground='orange'
        )
        self.status_icon.pack(side=tk.LEFT, padx=(0, 8))

        self.status_label = ttk.Label(
            status_container,
            text="Not Connected",
            font=('TkDefaultFont', 10)
        )
        self.status_label.pack(side=tk.LEFT)

        # Domain info (shown when connected)
        self.domain_label = ttk.Label(
            status_frame,
            text="",
            font=('TkDefaultFont', 9),
            foreground='gray'
        )
        self.domain_label.pack(pady=(8, 0))

    def create_credentials_form(self, parent):
        """Create modern credentials form"""
        # Form container
        form_frame = ttk.LabelFrame(
            parent,
            text=" Authentication Details ",
            padding="20"
        )
        
        # Ensure bold title styling is applied
        try:
            style = ttk.Style()
            form_frame.configure(style='TLabelFrame')
        except:
            pass
        form_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 20))

        # Configure column weights for alignment
        form_frame.grid_columnconfigure(1, weight=1)

        # Domain field
        ttk.Label(form_frame, text="Domain:").grid(
            row=0, column=0, sticky=tk.W, pady=(0, 5)
        )

        self.domain_var = tk.StringVar()
        domain_frame = ttk.Frame(form_frame)
        domain_frame.grid(row=0, column=1, sticky=(
            tk.W, tk.E), pady=(0, 5), padx=(10, 0))

        domain_entry = ttk.Entry(
            domain_frame,
            textvariable=self.domain_var
        )
        domain_entry.pack(fill=tk.X)

        # Domain hint
        ttk.Label(
            form_frame,
            text="Example: dev-abc123.us.auth0.com (without https://)",
            font=('TkDefaultFont', 8),
            foreground='gray'
        ).grid(row=1, column=1, sticky=tk.W, padx=(10, 0), pady=(0, 10))

        # Client ID field
        ttk.Label(form_frame, text="Client ID:").grid(
            row=2, column=0, sticky=tk.W, pady=(0, 5)
        )

        self.client_id_var = tk.StringVar()
        client_id_entry = ttk.Entry(
            form_frame,
            textvariable=self.client_id_var
        )
        client_id_entry.grid(row=2, column=1, sticky=(
            tk.W, tk.E), pady=(0, 5), padx=(10, 0))

        # Client Secret field
        ttk.Label(form_frame, text="Client Secret:").grid(
            row=3, column=0, sticky=tk.W, pady=(0, 5)
        )

        self.client_secret_var = tk.StringVar()
        self.secret_entry = ttk.Entry(
            form_frame,
            textvariable=self.client_secret_var,
            show="*"
        )
        self.secret_entry.grid(row=3, column=1, sticky=(
            tk.W, tk.E), pady=(0, 5), padx=(10, 0))

        # Show/Hide checkbox below secret input
        self.show_secret_var = tk.BooleanVar()
        show_btn = ttk.Checkbutton(
            form_frame,
            text="Show client secret",
            variable=self.show_secret_var,
            command=self.toggle_secret_visibility
        )
        show_btn.grid(row=4, column=1, sticky=tk.W, padx=(10, 0), pady=(2, 0))

        # Options section
        options_frame = ttk.Frame(form_frame)
        options_frame.grid(row=5, column=0, columnspan=2, pady=(15, 0))

        # Remember credentials checkbox
        self.save_creds_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            options_frame,
            text="Remember domain and client ID for next time",
            variable=self.save_creds_var
        ).pack(anchor=tk.W)

    def create_action_buttons(self, parent):
        """Create action buttons with improved styling"""
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=3, column=0, pady=(0, 20))

        # Test connection button
        self.test_btn = ttk.Button(
            button_frame,
            text="Test Connection",
            command=self.test_connection,
            width=15
        )
        self.test_btn.pack(side=tk.LEFT, padx=5)

        # Connect button (primary action)
        self.connect_btn = ttk.Button(
            button_frame,
            text="Connect",
            command=self.connect,
            width=15
        )
        self.connect_btn.pack(side=tk.LEFT, padx=5)

        # Disconnect button (initially disabled)
        self.disconnect_btn = ttk.Button(
            button_frame,
            text="Disconnect",
            command=self.disconnect,
            state=tk.DISABLED,
            width=15
        )
        self.disconnect_btn.pack(side=tk.LEFT, padx=5)

        # Help link
        help_frame = ttk.Frame(parent)
        help_frame.grid(row=4, column=0)

        help_link = ttk.Label(
            help_frame,
            text="Need help setting up Auth0?",
            foreground='blue',
            cursor='hand2',
            font=('TkDefaultFont', 9, 'underline')
        )
        help_link.pack()
        help_link.bind("<Button-1>", lambda e: self.show_setup_help())

    def create_activity_log(self, parent):
        """Create collapsible activity log at bottom"""
        # Activity frame at bottom
        activity_container = ttk.Frame(parent)
        activity_container.grid(row=2, column=0, sticky=(
            tk.W, tk.E, tk.S), pady=(10, 0))
        activity_container.grid_columnconfigure(0, weight=1)

        # Header with toggle
        activity_header = ttk.Frame(activity_container)
        activity_header.grid(row=0, column=0, sticky=(tk.W, tk.E))

        # Toggle arrow and title
        self.activity_expanded = tk.BooleanVar(value=False)
        self.toggle_arrow = ttk.Label(
            activity_header,
            text="▶",
            cursor='hand2'
        )
        self.toggle_arrow.pack(side=tk.LEFT, padx=(0, 5))

        activity_title = ttk.Label(
            activity_header,
            text="Activity Log",
            font=('TkDefaultFont', 9, 'bold')
        )
        activity_title.pack(side=tk.LEFT)

        # Click handlers
        self.toggle_arrow.bind(
            "<Button-1>", lambda e: self.toggle_activity_log())
        activity_title.bind("<Button-1>", lambda e: self.toggle_activity_log())

        # Activity log frame (hidden initially)
        self.activity_frame = ttk.Frame(activity_container)

        # Activity text widget with scrollbar
        text_frame = ttk.Frame(self.activity_frame)
        text_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))

        self.activity_text = tk.Text(
            text_frame,
            height=6,
            state=tk.DISABLED,
            font=('TkFixedFont', 9),
            background='#ffffff',
            borderwidth=1,
            relief='solid'
        )
        self.activity_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Scrollbar
        scrollbar = ttk.Scrollbar(
            text_frame, orient=tk.VERTICAL, command=self.activity_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.activity_text.config(yscrollcommand=scrollbar.set)

    def toggle_activity_log(self):
        """Toggle activity log visibility"""
        if self.activity_expanded.get():
            # Collapse
            self.activity_frame.grid_forget()
            self.toggle_arrow.config(text="▶")
            self.activity_expanded.set(False)
        else:
            # Expand
            self.activity_frame.grid(
                row=1, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
            self.toggle_arrow.config(text="▼")
            self.activity_expanded.set(True)

    def toggle_secret_visibility(self):
        """Toggle password visibility"""
        self.secret_entry.config(
            show="" if self.show_secret_var.get() else "*")

    def show_setup_help(self):
        """Show Auth0 setup help dialog"""
        if hasattr(self.app, 'show_documentation'):
            self.app.show_documentation()

    def get_credentials(self) -> Optional[Tuple[str, str, str]]:
        """Get entered credentials

        Returns:
            Tuple of (domain, client_id, client_secret) or None
        """
        domain = self.domain_var.get().strip()
        client_id = self.client_id_var.get().strip()
        client_secret = self.client_secret_var.get().strip()

        if not all([domain, client_id, client_secret]):
            messagebox.showwarning("Missing Information",
                                   "Please fill in all credential fields")
            return None

        return domain, client_id, client_secret

    def set_credentials(self, domain: str, client_id: str):
        """Set credential fields

        Args:
            domain: Auth0 domain
            client_id: Client ID
        """
        self.domain_var.set(domain)
        self.client_id_var.set(client_id)

    def test_connection(self):
        """Test Auth0 connection"""
        creds = self.get_credentials()
        if not creds:
            return

        self.add_activity("Testing connection...")
        self.update_status("Testing...", "orange")

        # Create temporary client for testing
        from core.auth_manager import Auth0Client

        try:
            test_client = Auth0Client(*creds)
            if test_client.test_connection():
                self.add_activity("✓ Connection test successful!")
                self.update_status("Test Successful", "green")
                messagebox.showinfo(
                    "Success", "Successfully connected to Auth0!")
            else:
                self.add_activity("✗ Connection test failed")
                self.update_status("Test Failed", "red")
                self.handle_connection_error()
        except Exception as e:
            self.add_activity(f"✗ Connection test failed: {str(e)}")
            self.update_status("Not Connected", "orange")
            self.handle_connection_error(str(e))

    def connect(self):
        """Connect to Auth0"""
        creds = self.get_credentials()
        if not creds:
            return

        self.add_activity(f"Connecting to {creds[0]}...")
        self.update_status("Connecting...", "orange")

        # Use main app's connect method
        if self.app.connect_to_auth0(*creds):
            self.add_activity(f"✓ Connected successfully to {creds[0]}")

    def disconnect(self):
        """Disconnect from Auth0"""
        self.app.disconnect_auth0()
        self.add_activity("✓ Disconnected from Auth0")

    def update_status(self, text: str, color: str):
        """Update status display

        Args:
            text: Status text
            color: Status color (green, orange, red)
        """
        self.status_icon.config(foreground=color)
        self.status_label.config(text=text)

    def on_connection_success(self):
        """Handle successful connection"""
        self.update_status("Connected", "green")
        self.domain_label.config(text=f"Tenant: {self.domain_var.get()}")

        # Update buttons
        self.test_btn.config(state=tk.DISABLED)
        self.connect_btn.config(state=tk.DISABLED)
        self.disconnect_btn.config(state=tk.NORMAL)

        # Disable credential fields
        for widget in [self.domain_var, self.client_id_var, self.client_secret_var]:
            # Find the entry widget and disable it
            for child in self.frame.winfo_children():
                if isinstance(child, ttk.Frame):
                    for subchild in child.winfo_children():
                        if isinstance(subchild, ttk.Entry) and subchild.cget('textvariable') == str(widget):
                            subchild.config(state='readonly')

    def on_disconnection(self):
        """Handle disconnection"""
        self.update_status("Not Connected", "orange")
        self.domain_label.config(text="")

        # Update buttons
        self.test_btn.config(state=tk.NORMAL)
        self.connect_btn.config(state=tk.NORMAL)
        self.disconnect_btn.config(state=tk.DISABLED)

        # Enable credential fields
        for child in self.frame.winfo_children():
            if isinstance(child, ttk.Frame):
                for subchild in child.winfo_children():
                    if isinstance(subchild, ttk.Entry):
                        subchild.config(state='normal')

    def add_activity(self, message: str):
        """Add message to activity log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.activity_text.config(state=tk.NORMAL)
        self.activity_text.insert('end', f"[{timestamp}] {message}\n")
        self.activity_text.see('end')
        self.activity_text.config(state=tk.DISABLED)

        # Auto-expand activity log on first message
        if not self.activity_expanded.get():
            self.toggle_activity_log()

    def handle_connection_error(self, error_msg: str = None):
        """Handle connection errors and show appropriate help"""
        if error_msg and "insufficient_scope" in error_msg.lower():
            # Show scope configuration help
            result = messagebox.askyesno(
                "Insufficient Permissions",
                "Your Auth0 application doesn't have the required API scopes.\n\n"
                "Would you like to see instructions on how to add them?"
            )
            if result:
                ScopeHelpDialog(self.frame, self.domain_var.get())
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
