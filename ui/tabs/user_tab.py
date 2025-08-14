"""User management tab for Auth0 Manager"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
from typing import List, Set
from pathlib import Path

from ui.tabs.base_tab import BaseTab
from core.models import User, QueryBuilder
from utils.export import ExportManager
from ui.dialogs import ProgressDialog, OperationType, SearchHelpDialog
from ui.components.loading_overlay import FetchingOverlay


class UserManagementTab(BaseTab):
    """Tab for managing Auth0 users"""
    
    def __init__(self, parent: ttk.Notebook, app):
        self.all_users: List[User] = []
        self.filtered_users: List[User] = []
        self.selected_users: Set[str] = set()
        self.initial_fetch_done = False
        super().__init__(parent, app)
        
        # Create loading overlay for the table area
        self.loading_overlay = None
    
    def setup_ui(self):
        """Setup the user management tab UI"""
        # Main container with padding matching Authentication tab
        container = ttk.Frame(self.frame, padding="20")
        container.pack(fill=tk.BOTH, expand=True)
        
        # Search frame
        self.create_search_frame(container)
        
        # Stats frame
        self.create_stats_frame(container)
        
        # Treeview
        self.create_treeview(container)
        
        # Action buttons
        self.create_action_buttons(container)
    
    def create_search_frame(self, parent):
        """Create search controls"""
        search_frame = ttk.LabelFrame(parent, text=" Search Users ", padding="20")
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Row 1: Search type and fields
        row1 = ttk.Frame(search_frame)
        row1.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(row1, text="Type:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_type_var = tk.StringVar(value="Wildcard")
        ttk.Combobox(
            row1,
            textvariable=self.search_type_var,
            values=["Wildcard", "Regex", "Lucene"],
            state="readonly",
            width=12
        ).pack(side=tk.LEFT, padx=(0, 20))
        
        ttk.Label(row1, text="Email:").pack(side=tk.LEFT, padx=(0, 5))
        self.email_var = tk.StringVar()
        ttk.Entry(row1, textvariable=self.email_var, width=25).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Label(row1, text="Name:").pack(side=tk.LEFT, padx=(0, 5))
        self.name_var = tk.StringVar()
        ttk.Entry(row1, textvariable=self.name_var, width=25).pack(side=tk.LEFT, padx=(0, 10))
        
        ttk.Button(row1, text="Search", command=self.search_users).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(row1, text="Clear", command=self.clear_search).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(row1, text="Help", command=self.show_search_help).pack(side=tk.LEFT)
        
        # Row 2: Custom query
        row2 = ttk.Frame(search_frame)
        row2.pack(fill=tk.X)
        
        ttk.Label(row2, text="Query:").pack(side=tk.LEFT, padx=(0, 5))
        self.query_var = tk.StringVar()
        ttk.Entry(row2, textvariable=self.query_var, width=60).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(row2, text="Run", command=self.run_query).pack(side=tk.LEFT)
    
    def create_stats_frame(self, parent):
        """Create statistics frame"""
        stats_frame = ttk.LabelFrame(parent, text=" Statistics ", padding="10")
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.total_label = ttk.Label(stats_frame, text="Total: 0")
        self.total_label.pack(side=tk.LEFT, padx=(0, 20))
        
        self.filtered_label = ttk.Label(stats_frame, text="Filtered: 0")
        self.filtered_label.pack(side=tk.LEFT, padx=(0, 20))
        
        self.selected_label = ttk.Label(stats_frame, text="Selected: 0")
        self.selected_label.pack(side=tk.LEFT, padx=(0, 20))
        
        self.blocked_label = ttk.Label(stats_frame, text="Blocked: 0")
        self.blocked_label.pack(side=tk.LEFT)
    
    def create_treeview(self, parent):
        """Create user treeview"""
        # Store reference to tree frame for overlay
        self.tree_frame = ttk.Frame(parent)
        self.tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        tree_frame = self.tree_frame  # Keep compatibility
        
        # Treeview
        columns = ('ID', 'Email', 'Name', 'Created', 'Last Login', 'Verified', 'Blocked')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='tree headings',
            selectmode='extended'
        )
        
        # Configure columns
        self.tree.column('#0', width=40, stretch=False)
        self.tree.heading('#0', text='✓')
        
        col_widths = [180, 250, 200, 100, 100, 80, 80]
        for col, width in zip(columns, col_widths):
            self.tree.column(col, width=width)
            self.tree.heading(col, text=col)
        
        # Scrollbars
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        # Grid
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Configure tags for styling
        self.tree.tag_configure('selected', background='#e8f4ff', foreground='black')
        self.tree.tag_configure('blocked', foreground='#cc0000')
        self.tree.tag_configure('unverified', foreground='#ff6600')
        
        # Bind events
        self.tree.bind('<Button-1>', self.on_tree_click)
    
    def create_action_buttons(self, parent):
        """Create action buttons"""
        button_frame = ttk.Frame(parent)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Left side
        left_frame = ttk.Frame(button_frame)
        left_frame.pack(side=tk.LEFT)
        
        ttk.Button(left_frame, text="Select Highlighted", command=self.select_highlighted).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_frame, text="Select All", command=self.select_all).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_frame, text="Deselect All", command=self.deselect_all).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_frame, text="Refresh", command=self.load_users).pack(side=tk.LEFT, padx=2)
        
        # Right side
        right_frame = ttk.Frame(button_frame)
        right_frame.pack(side=tk.RIGHT)
        
        ttk.Button(right_frame, text="Verify", command=lambda: self.verify_users(True)).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_frame, text="Unverify", command=lambda: self.verify_users(False)).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_frame, text="Block", command=lambda: self.block_users(True)).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_frame, text="Unblock", command=lambda: self.block_users(False)).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_frame, text="Export", command=self.export_selected).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_frame, text="Delete", command=self.delete_selected).pack(side=tk.LEFT, padx=2)
    
    def load_users(self):
        """Load users from Auth0"""
        self.update_status("Loading users...")
        self.show_progress(True)
        
        def load():
            try:
                self.all_users = self.auth_client.search_users()
                self.filtered_users = self.all_users
                self.frame.after(0, self.refresh_display)
                self.frame.after(0, lambda: self.update_status(f"Loaded {len(self.all_users)} users"))
            except Exception as e:
                self.frame.after(0, lambda: messagebox.showerror("Error", f"Failed to load users: {str(e)}"))
            finally:
                self.frame.after(0, lambda: self.show_progress(False))
        
        thread = threading.Thread(target=load, daemon=True)
        thread.start()
    
    def search_users(self):
        """Search users based on criteria"""
        email = self.email_var.get().strip()
        name = self.name_var.get().strip()
        search_type = self.search_type_var.get()
        
        if not email and not name:
            self.filtered_users = self.all_users
            self.refresh_display()
            return
        
        # Build query
        queries = []
        if search_type == "Wildcard":
            if email:
                queries.append(QueryBuilder.email_wildcard(email))
            if name:
                queries.append(QueryBuilder.name_wildcard(name))
        elif search_type == "Regex":
            if email:
                queries.append(QueryBuilder.email_regex(email))
            if name:
                queries.append(QueryBuilder.name_regex(name))
        else:  # Lucene
            if email:
                queries.append(f'email:{email}')
            if name:
                queries.append(f'name:{name}')
        
        query = QueryBuilder.combine_queries(queries, "OR")
        self.execute_search(query)
    
    def run_query(self):
        """Run custom query"""
        query = self.query_var.get().strip()
        if query:
            self.execute_search(query)
    
    def execute_search(self, query: str):
        """Execute search query"""
        # Create and show overlay
        if not self.loading_overlay:
            self.loading_overlay = FetchingOverlay(self.tree_frame)
        
        self.loading_overlay.show_fetching("search results")
        self.loading_overlay.update_message("Searching users...", f"Query: {query[:50]}...")
        
        def search():
            try:
                results = self.auth_client.search_users(query)
                self.filtered_users = results
                
                # Update overlay with results
                self.frame.after(0, lambda: self.loading_overlay.update_message(
                    "Search complete",
                    f"Found {len(results)} matching users"
                ))
                
                self.frame.after(0, self.refresh_display)
                self.frame.after(0, lambda: self.update_status(f"Found {len(results)} users"))
            except Exception as e:
                self.frame.after(0, lambda: self.loading_overlay.hide())
                self.frame.after(0, lambda: messagebox.showerror("Error", f"Search failed: {str(e)}"))
            finally:
                # Hide overlay after showing results briefly
                self.frame.after(500, lambda: self.loading_overlay.hide() if self.loading_overlay else None)
        
        thread = threading.Thread(target=search, daemon=True)
        thread.start()
    
    def clear_search(self):
        """Clear search fields"""
        self.email_var.set("")
        self.name_var.set("")
        self.query_var.set("")
        self.filtered_users = self.all_users
        self.refresh_display()
    
    def initial_fetch(self):
        """Perform initial fetch of all users when first connected"""
        if not self.initial_fetch_done:
            self.initial_fetch_done = True
            self.update_status("Fetching all users for the first time...")
            self.fetch_all_users()
    
    def fetch_all_users(self):
        """Fetch all users from Auth0"""
        # Create and show overlay
        if not self.loading_overlay:
            self.loading_overlay = FetchingOverlay(self.tree_frame)
        
        self.loading_overlay.show_fetching("users")
        
        def fetch():
            try:
                # Check rate limit before fetching
                can_proceed, message = self.auth_client.can_make_requests(50)  # Estimate
                
                if not can_proceed:
                    self.frame.after(0, lambda: self.loading_overlay.hide())
                    self.frame.after(0, lambda: messagebox.showwarning(
                        "Rate Limit Warning",
                        f"Cannot fetch users: {message}"
                    ))
                    return
                
                # Update overlay message
                self.frame.after(0, lambda: self.loading_overlay.update_message(
                    "Connecting to Auth0...",
                    "Requesting user data"
                ))
                
                # Fetch all users (no query = all users)
                users = self.auth_client.search_users()
                self.all_users = users
                self.filtered_users = users
                
                # Update overlay with result
                self.frame.after(0, lambda: self.loading_overlay.update_message(
                    "Processing user data...",
                    f"Loaded {len(users)} users"
                ))
                
                self.frame.after(0, self.refresh_display)
                self.frame.after(0, lambda: self.update_status(
                    f"Loaded {len(users)} users successfully"
                ))
                
                # Update stats
                blocked = sum(1 for u in users if u.blocked)
                unverified = sum(1 for u in users if not u.email_verified)
                self.frame.after(0, lambda: self.update_user_stats(blocked, unverified))
                
            except Exception as e:
                self.frame.after(0, lambda: self.loading_overlay.hide())
                self.frame.after(0, lambda: messagebox.showerror(
                    "Error", 
                    f"Failed to fetch users: {str(e)}"
                ))
            finally:
                # Hide overlay after a short delay to show completion
                self.frame.after(500, lambda: self.loading_overlay.hide() if self.loading_overlay else None)
        
        thread = threading.Thread(target=fetch, daemon=True)
        thread.start()
    
    def update_user_stats(self, blocked_count: int, unverified_count: int):
        """Update user statistics labels"""
        self.total_label.config(text=f"Total: {len(self.all_users)}")
        self.filtered_label.config(text=f"Filtered: {len(self.filtered_users)}")
        self.selected_label.config(text=f"Selected: {len(self.selected_users)}")
        self.blocked_label.config(text=f"Blocked: {blocked_count}")
        # Add unverified label if needed
    
    def refresh_display(self):
        """Refresh treeview display"""
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Count blocked
        blocked_count = sum(1 for u in self.filtered_users if u.blocked)
        
        # Add users
        for user in self.filtered_users:
            check = '✓' if user.user_id in self.selected_users else ''
            verified = '✓' if user.email_verified else '✗'
            blocked = '✓' if user.blocked else ''
            
            # Determine tags for styling
            tags = []
            if user.user_id in self.selected_users:
                tags.append('selected')
            if user.blocked:
                tags.append('blocked')
            elif not user.email_verified:
                tags.append('unverified')
            
            self.tree.insert(
                '', 'end',
                iid=user.user_id,
                text=check,
                values=(
                    user.user_id,
                    user.email,
                    user.name,
                    user.created_date,
                    user.last_login_date,
                    verified,
                    blocked
                ),
                tags=tags
            )
        
        # Update stats
        self.total_label.config(text=f"Total: {len(self.all_users)}")
        self.filtered_label.config(text=f"Filtered: {len(self.filtered_users)}")
        self.selected_label.config(text=f"Selected: {len(self.selected_users)}")
        self.blocked_label.config(text=f"Blocked: {blocked_count}")
    
    def on_tree_click(self, event):
        """Handle tree click"""
        region = self.tree.identify_region(event.x, event.y)
        if region == "tree":
            item = self.tree.identify_row(event.y)
            if item:
                current_tags = list(self.tree.item(item, 'tags'))
                
                if item in self.selected_users:
                    # Deselect
                    self.selected_users.remove(item)
                    self.tree.item(item, text='')
                    # Remove selected tag
                    if 'selected' in current_tags:
                        current_tags.remove('selected')
                else:
                    # Select
                    self.selected_users.add(item)
                    self.tree.item(item, text='✓')
                    # Add selected tag
                    if 'selected' not in current_tags:
                        current_tags.append('selected')
                
                # Update tags
                self.tree.item(item, tags=current_tags)
                self.selected_label.config(text=f"Selected: {len(self.selected_users)}")
    
    def select_highlighted(self):
        """Select all currently highlighted/cursor-selected items in the treeview"""
        # Get all items currently selected with cursor (Ctrl+Click or Shift+Click)
        highlighted_items = self.tree.selection()
        
        if not highlighted_items:
            messagebox.showinfo("No Selection", "Please highlight users using Ctrl+Click or Shift+Click first")
            return
        
        count = 0
        for item_id in highlighted_items:
            if item_id not in self.selected_users:
                self.selected_users.add(item_id)
                self.tree.item(item_id, text='✓')
                
                # Update tags to include selected
                current_tags = list(self.tree.item(item_id, 'tags'))
                if 'selected' not in current_tags:
                    current_tags.append('selected')
                self.tree.item(item_id, tags=current_tags)
                count += 1
        
        self.selected_label.config(text=f"Selected: {len(self.selected_users)}")
        
        if count > 0:
            self.update_status(f"Added {count} highlighted users to selection")
    
    def select_all(self):
        """Select all users"""
        for user in self.filtered_users:
            self.selected_users.add(user.user_id)
            self.tree.item(user.user_id, text='✓')
            # Update tags to include selected
            current_tags = list(self.tree.item(user.user_id, 'tags'))
            if 'selected' not in current_tags:
                current_tags.append('selected')
            self.tree.item(user.user_id, tags=current_tags)
        self.selected_label.config(text=f"Selected: {len(self.selected_users)}")
    
    def deselect_all(self):
        """Deselect all users"""
        self.selected_users.clear()
        for item in self.tree.get_children():
            self.tree.item(item, text='')
            # Remove selected tag
            current_tags = list(self.tree.item(item, 'tags'))
            if 'selected' in current_tags:
                current_tags.remove('selected')
            self.tree.item(item, tags=current_tags)
        self.selected_label.config(text="Selected: 0")
    
    def block_users(self, block: bool):
        """Block or unblock selected users"""
        if not self.selected_users:
            messagebox.showwarning("No Selection", "Please select users")
            return
        
        action = "block" if block else "unblock"
        if messagebox.askyesno("Confirm", f"{action.title()} {len(self.selected_users)} user(s)?"):
            # Get selected user objects
            selected_user_objs = [u for u in self.filtered_users if u.user_id in self.selected_users]
            
            # Process function for each user
            def process_user(user):
                try:
                    success = self.auth_client.block_user(user.user_id, block)
                    return success, None if success else f"Failed to {action} user"
                except Exception as e:
                    return False, str(e)
            
            # Get display name for user
            def get_display_name(user):
                return f"{user.email} ({user.name})" if user.name else user.email
            
            # Create progress dialog
            operation_type = OperationType.BLOCK_USERS if block else OperationType.UNBLOCK_USERS
            dialog = ProgressDialog(
                self.frame,
                operation_type,
                selected_user_objs,
                process_user,
                get_display_name
            )
            
            # Wait for dialog and refresh
            self.frame.wait_window(dialog.dialog)
            self.load_users()
    
    def delete_selected(self):
        """Delete selected users"""
        if not self.selected_users:
            messagebox.showwarning("No Selection", "Please select users")
            return
        
        if messagebox.askyesno("Confirm Deletion",
                              f"DELETE {len(self.selected_users)} user(s)?\n\nThis cannot be undone!"):
            # Get selected user objects
            selected_user_objs = [u for u in self.filtered_users if u.user_id in self.selected_users]
            
            # Process function for each user
            def process_user(user):
                try:
                    # Use delete_users for single user
                    results = self.auth_client.delete_users([user.user_id])
                    success = results.get(user.user_id, False)
                    return success, None if success else "Failed to delete user"
                except Exception as e:
                    return False, str(e)
            
            # Get display name for user
            def get_display_name(user):
                return f"{user.email} ({user.name})" if user.name else user.email
            
            # Create progress dialog
            dialog = ProgressDialog(
                self.frame,
                OperationType.DELETE_USERS,
                selected_user_objs,
                process_user,
                get_display_name
            )
            
            # Wait for dialog, clear selection and refresh
            self.frame.wait_window(dialog.dialog)
            self.selected_users.clear()
            self.load_users()
    
    def export_selected(self):
        """Export selected users"""
        if not self.selected_users:
            messagebox.showwarning("No Selection", "Please select users to export")
            return
        
        users = [u for u in self.filtered_users if u.user_id in self.selected_users]
        self.export_users(users)
    
    def export_all_users(self):
        """Export all users"""
        if not self.all_users:
            messagebox.showwarning("No Data", "No users to export")
            return
        
        self.export_users(self.all_users)
    
    def export_users(self, users: List[User]):
        """Export users to file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("CSV files", "*.csv")]
        )
        
        if filename:
            path = Path(filename)
            format_type = "csv" if path.suffix == ".csv" else "json"
            
            if ExportManager.export_users(users, path, format_type):
                messagebox.showinfo("Success", f"Exported {len(users)} users to {filename}")
            else:
                messagebox.showerror("Error", "Export failed")
    
    def clear_data(self):
        """Clear all data"""
        self.all_users = []
        self.filtered_users = []
        self.selected_users.clear()
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        self.refresh_display()
    
    def has_data(self) -> bool:
        """Check if data is loaded"""
        return len(self.all_users) > 0
    
    def show_search_help(self):
        """Show search help dialog"""
        SearchHelpDialog(self.frame)
    
    def verify_users(self, verify: bool):
        """Verify or unverify selected users"""
        if not self.selected_users:
            messagebox.showwarning("No Selection", "Please select users")
            return
        
        action = "verify" if verify else "unverify"
        if messagebox.askyesno("Confirm", f"{action.title()} {len(self.selected_users)} user(s)?"):
            # Get selected user objects
            selected_user_objs = [u for u in self.filtered_users if u.user_id in self.selected_users]
            
            # Process function for each user
            def process_user(user):
                try:
                    # Update user's email_verified status
                    success = self.auth_client.update_user(user.user_id, {'email_verified': verify})
                    return success, None if success else f"Failed to {action} user"
                except Exception as e:
                    return False, str(e)
            
            # Get display name for user
            def get_display_name(user):
                return f"{user.email} ({user.name})" if user.name else user.email
            
            # Create custom operation type name
            operation_name = f"{action.title()}ing Users"
            
            # Create progress dialog with custom operation
            from enum import Enum
            
            # Create temporary operation type
            class TempOperation(Enum):
                VERIFY_USERS = operation_name
            
            dialog = ProgressDialog(
                self.frame,
                TempOperation.VERIFY_USERS,
                selected_user_objs,
                process_user,
                get_display_name
            )
            
            # Wait for dialog and refresh
            self.frame.wait_window(dialog.dialog)
            self.load_users()