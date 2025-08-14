"""Help dialog for Auth0 scope configuration"""

import tkinter as tk
from tkinter import ttk
import webbrowser


class ScopeHelpDialog:
    """Dialog to help users configure Auth0 scopes"""
    
    def __init__(self, parent, domain: str = None):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Auth0 Scope Configuration Help")
        self.dialog.geometry("700x600")
        self.dialog.resizable(False, False)
        
        self.domain = domain
        
        # Make dialog modal
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_ui()
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
    
    def setup_ui(self):
        """Setup the dialog UI"""
        # Main container
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title = ttk.Label(
            main_frame,
            text="⚠️ Insufficient API Permissions",
            font=('TkDefaultFont', 14, 'bold'),
            foreground='orange'
        )
        title.pack(pady=(0, 10))
        
        # Explanation
        explanation = ttk.Label(
            main_frame,
            text="Your Auth0 application doesn't have the required scopes.\n"
                 "Follow these steps to add the necessary permissions:",
            font=('TkDefaultFont', 10)
        )
        explanation.pack(pady=(0, 20))
        
        # Steps frame
        steps_frame = ttk.LabelFrame(main_frame, text="Steps to Add Scopes", padding="15")
        steps_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 20))
        
        # Create scrollable text widget
        text_widget = tk.Text(steps_frame, wrap=tk.WORD, height=15, width=70)
        scrollbar = ttk.Scrollbar(steps_frame, orient="vertical", command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        # Add steps
        steps_text = """1. Open your Auth0 Dashboard
   
2. Navigate to: Applications > APIs

3. Click on "Auth0 Management API"

4. Go to the "Machine to Machine Applications" tab

5. Find your application and click the dropdown arrow (▼)

6. Select these required scopes:

   USER MANAGEMENT:
   ✓ read:users - View users
   ✓ update:users - Block/unblock users  
   ✓ delete:users - Delete users
   
   ORGANIZATION MANAGEMENT:
   ✓ read:organizations - View organizations
   ✓ delete:organizations - Delete organizations
   ✓ read:organization_members - View organization members

7. Click "Update" to save the changes

8. Return to this application and try connecting again

IMPORTANT: The changes take effect immediately, no need to regenerate credentials."""
        
        text_widget.insert('1.0', steps_text)
        text_widget.config(state='disabled')
        
        # Pack text and scrollbar
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        # Open Dashboard button
        if self.domain:
            ttk.Button(
                button_frame,
                text="Open Auth0 Dashboard",
                command=self.open_dashboard
            ).pack(side=tk.LEFT, padx=5)
        
        # Copy scopes button
        ttk.Button(
            button_frame,
            text="Copy Required Scopes",
            command=self.copy_scopes
        ).pack(side=tk.LEFT, padx=5)
        
        # Close button
        ttk.Button(
            button_frame,
            text="Close",
            command=self.dialog.destroy
        ).pack(side=tk.RIGHT, padx=5)
        
        # Note
        note = ttk.Label(
            main_frame,
            text="Note: You don't need to regenerate your Client ID or Secret after adding scopes.",
            font=('TkDefaultFont', 9),
            foreground='blue'
        )
        note.pack(pady=(10, 0))
    
    def open_dashboard(self):
        """Open Auth0 dashboard in browser"""
        if self.domain:
            # Construct management dashboard URL
            url = f"https://manage.auth0.com/dashboard/{self.domain.split('.')[0]}/applications"
            webbrowser.open(url)
    
    def copy_scopes(self):
        """Copy required scopes to clipboard"""
        scopes = """read:users
update:users
delete:users
read:organizations
delete:organizations
read:organization_members"""
        
        self.dialog.clipboard_clear()
        self.dialog.clipboard_append(scopes)
        
        # Show confirmation
        confirm_label = ttk.Label(
            self.dialog,
            text="✓ Scopes copied to clipboard!",
            foreground='green'
        )
        confirm_label.place(relx=0.5, rely=0.95, anchor=tk.CENTER)
        
        # Remove after 2 seconds
        self.dialog.after(2000, confirm_label.destroy)