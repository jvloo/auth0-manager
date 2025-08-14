"""Organization management tab for Auth0 Manager"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
from typing import List, Dict, Set
from pathlib import Path

from ui.tabs.base_tab import BaseTab
from core.models import Organization
from utils.export import ExportManager
from ui.dialogs import ProgressDialog, OperationType
from ui.components.loading_overlay import ProcessingOverlay


class OrganizationTab(BaseTab):
    """Tab for managing Auth0 organizations"""
    
    def __init__(self, parent: ttk.Notebook, app):
        self.organizations: List[Organization] = []
        self.org_members: Dict[str, int] = {}
        self.selected_orgs: Set[str] = set()
        self.empty_orgs: List[Organization] = []
        self.initial_fetch_done = False
        super().__init__(parent, app)
        
        # Create loading overlay for the table area
        self.loading_overlay = None
        self.cancel_scan = False
    
    def setup_ui(self):
        """Setup the organization management tab UI"""
        # Main container with padding matching Authentication tab
        container = ttk.Frame(self.frame, padding="20")
        container.pack(fill=tk.BOTH, expand=True)
        
        # Filter frame
        self.create_filter_frame(container)
        
        # Stats frame
        self.create_stats_frame(container)
        
        # Treeview
        self.create_treeview(container)
        
        # Action buttons
        self.create_action_buttons(container)
    
    def create_filter_frame(self, parent):
        """Create filter controls"""
        filter_frame = ttk.LabelFrame(parent, text=" Filters & Options ", padding="20")
        filter_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Row 1: Show options
        row1 = ttk.Frame(filter_frame)
        row1.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(row1, text="Show:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.show_all_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            row1, text="All",
            variable=self.show_all_var,
            command=self.apply_filters
        ).pack(side=tk.LEFT, padx=5)
        
        self.show_empty_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            row1, text="Empty Only",
            variable=self.show_empty_var,
            command=self.apply_filters
        ).pack(side=tk.LEFT, padx=5)
        
        self.show_with_members_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            row1, text="With Members",
            variable=self.show_with_members_var,
            command=self.apply_filters
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(row1, text="Name:").pack(side=tk.LEFT, padx=(20, 5))
        self.name_filter_var = tk.StringVar()
        self.name_filter_var.trace('w', lambda *args: self.apply_filters())
        ttk.Entry(row1, textvariable=self.name_filter_var, width=30).pack(side=tk.LEFT)
        
        # Row 2: Exclusions
        row2 = ttk.Frame(filter_frame)
        row2.pack(fill=tk.X)
        
        ttk.Label(row2, text="Exclude:").pack(side=tk.LEFT, padx=(0, 5))
        self.exclude_var = tk.StringVar(value="test, demo, sandbox, staging")
        ttk.Entry(row2, textvariable=self.exclude_var, width=50).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(
            row2, text="(comma-separated)",
            font=('TkDefaultFont', 8),
            foreground='gray'
        ).pack(side=tk.LEFT)
    
    def create_stats_frame(self, parent):
        """Create statistics frame"""
        stats_frame = ttk.LabelFrame(parent, text=" Statistics ", padding="10")
        stats_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.total_label = ttk.Label(stats_frame, text="Total: 0")
        self.total_label.pack(side=tk.LEFT, padx=(0, 20))
        
        self.empty_label = ttk.Label(stats_frame, text="Empty: 0")
        self.empty_label.pack(side=tk.LEFT, padx=(0, 20))
        
        self.selected_label = ttk.Label(stats_frame, text="Selected: 0")
        self.selected_label.pack(side=tk.LEFT, padx=(0, 20))
        
        self.members_label = ttk.Label(stats_frame, text="Total Members: 0")
        self.members_label.pack(side=tk.LEFT)
    
    def create_treeview(self, parent):
        """Create organization treeview"""
        # Store reference to tree frame for overlay
        self.tree_frame = ttk.Frame(parent)
        self.tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        tree_frame = self.tree_frame  # Keep compatibility
        
        # Treeview
        columns = ('ID', 'Name', 'Display Name', 'Members', 'Status', 'Action')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='tree headings',
            selectmode='extended'
        )
        
        # Configure columns
        self.tree.column('#0', width=40, stretch=False)
        self.tree.heading('#0', text='✓')
        
        col_widths = [150, 200, 250, 100, 100, 200]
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
        
        # Tags for styling
        self.tree.tag_configure('empty', background='#ffe6e6')
        self.tree.tag_configure('excluded', foreground='gray')
        self.tree.tag_configure('selected', background='#e8f4ff')
        self.tree.tag_configure('selected_empty', background='#d4e8ff')
        self.tree.tag_configure('selected_excluded', background='#e0e0e0', foreground='gray')
        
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
        ttk.Button(left_frame, text="Select Empty", command=self.select_empty).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_frame, text="Deselect All", command=self.deselect_all).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_frame, text="Scan", command=self.scan_organizations).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_frame, text="Clear Cache", command=self.clear_cache).pack(side=tk.LEFT, padx=2)
        ttk.Button(left_frame, text="Find Empty", command=self.find_empty).pack(side=tk.LEFT, padx=2)
        
        # Right side
        right_frame = ttk.Frame(button_frame)
        right_frame.pack(side=tk.RIGHT)
        
        self.dry_run_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            right_frame,
            text="Dry Run",
            variable=self.dry_run_var
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(right_frame, text="Preview", command=lambda: self.cleanup(True)).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_frame, text="Delete", command=lambda: self.cleanup(False)).pack(side=tk.LEFT, padx=2)
        ttk.Button(right_frame, text="Export", command=self.export_organizations).pack(side=tk.LEFT, padx=2)
    
    def scan_organizations(self):
        """Scan all organizations with improved rate limiting"""
        # Create and show overlay
        if not self.loading_overlay:
            self.loading_overlay = ProcessingOverlay(self.tree_frame)
        
        self.cancel_scan = False
        self.loading_overlay.show_processing(
            "Scanning organizations",
            can_cancel=True,
            on_cancel=self.cancel_scanning
        )
        
        def scan():
            try:
                import time
                
                # Pre-flight check: estimate API calls needed
                estimated_calls = 1 + len(self.organizations) if hasattr(self, 'organizations') else 50
                can_proceed, message = self.auth_client.can_make_requests(estimated_calls)
                
                if not can_proceed:
                    self.frame.after(0, lambda: messagebox.showerror(
                        "Rate Limit Exceeded",
                        f"❌ Cannot proceed with scan:\n{message}\n\n"
                        f"Try again later or use cached data."
                    ))
                    return
                elif "⚠️" in message:
                    # Show warning but continue
                    result = messagebox.askyesno(
                        "Rate Limit Warning",
                        f"{message}\n\nContinue anyway?"
                    )
                    if not result:
                        return
                
                # Update overlay
                self.frame.after(0, lambda: self.loading_overlay.update_message(
                    "Fetching organizations...",
                    "Connecting to Auth0"
                ))
                
                # Get organizations
                self.organizations = self.auth_client.get_organizations()
                
                # Update overlay with count
                self.frame.after(0, lambda: self.loading_overlay.update_message(
                    f"Found {len(self.organizations)} organizations",
                    "Preparing to fetch member counts..."
                ))
                
                # Get member counts with better rate limiting
                self.org_members = {}
                total_members = 0
                batch_size = 5  # Process in small batches
                
                for i in range(0, len(self.organizations), batch_size):
                    # Check if cancelled
                    if self.cancel_scan:
                        break
                        
                    batch = self.organizations[i:i+batch_size]
                    
                    # Update overlay progress
                    progress = ((i + batch_size) / len(self.organizations)) * 100
                    progress = min(progress, 100)
                    
                    self.frame.after(0, lambda i=i, p=progress: self.loading_overlay.update_processing(
                        i + 1,
                        len(self.organizations),
                        f"Organizations {i+1} to {min(i+batch_size, len(self.organizations))}",
                        "Fetching member counts..."
                    ))
                    
                    # Get rate limit info for status
                    rate_status = self.auth_client.get_rate_limit_status()
                    remaining = rate_status.get('remaining', 'Unknown')
                    status_msg = f"Fetching member counts: Organizations {i+1} to {min(i+batch_size, len(self.organizations))} of {len(self.organizations)}... "
                    
                    if isinstance(remaining, int):
                        if remaining < 20:
                            status_msg += f"⚠️ CRITICAL: {remaining} API calls left!"
                        elif remaining < 50:
                            status_msg += f"⚠️ Warning: {remaining} API calls remaining"
                        else:
                            status_msg += f"(API quota: {remaining} remaining)"
                    
                    self.frame.after(0, lambda msg=status_msg: self.update_status(msg))
                    
                    for org in batch:
                        try:
                            # Check if we should emergency stop
                            rate_status = self.auth_client.get_rate_limit_status()
                            remaining = rate_status.get('remaining', 100)
                            
                            if isinstance(remaining, int) and remaining < 10:
                                self.frame.after(0, lambda: messagebox.showwarning(
                                    "Emergency Stop",
                                    f"🚨 CRITICAL: Only {remaining} API calls remaining!\n"
                                    f"Stopping scan to preserve quota.\n\n"
                                    f"Processed {len(self.org_members)} of {len(self.organizations)} organizations."
                                ))
                                break  # Stop processing this batch
                            
                            # Use caching - subsequent refreshes will use cached data
                            members = self.auth_client.get_organization_members(org.id, use_cache=True)
                            count = len(members)
                            self.org_members[org.id] = count
                            total_members += count
                        except Exception as e:
                            # Log error but continue with next org
                            if hasattr(self.auth_client, 'logger'):
                                self.auth_client.logger.warning(f"Failed to get members for org {org.id}: {e}")
                            self.org_members[org.id] = 0  # Assume 0 if we can't fetch
                    
                    # Check if we hit the emergency stop
                    if remaining and isinstance(remaining, int) and remaining < 10:
                        break  # Stop all batches
                    
                    # Small delay between batches to avoid rate limiting
                    if i + batch_size < len(self.organizations):
                        time.sleep(0.5)  # 500ms between batches
                
                # Find empty orgs
                self.empty_orgs = [
                    org for org in self.organizations
                    if self.org_members.get(org.id, 0) == 0
                ]
                
                self.frame.after(0, self.refresh_display)
                self.frame.after(0, lambda: self.update_stats(total_members))
                self.frame.after(0, lambda: self.update_status(
                    f"Scanned {len(self.organizations)} organizations (using cache for subsequent refreshes)"
                ))
                
            except Exception as e:
                self.frame.after(0, lambda: self.loading_overlay.hide() if self.loading_overlay else None)
                self.frame.after(0, lambda: messagebox.showerror("Error", f"Scan failed: {str(e)}"))
            finally:
                # Hide overlay
                self.frame.after(500, lambda: self.loading_overlay.hide() if self.loading_overlay else None)
        
        thread = threading.Thread(target=scan, daemon=True)
        thread.start()
    
    def cancel_scanning(self):
        """Cancel the current scan operation"""
        self.cancel_scan = True
        self.update_status("Scan cancelled by user")
    
    def clear_cache(self):
        """Clear the API cache and rescan"""
        if hasattr(self.auth_client, 'clear_cache'):
            self.auth_client.clear_cache()
            self.update_status("Cache cleared. Click Scan to refresh data.")
            messagebox.showinfo("Cache Cleared", 
                              "API cache has been cleared.\nNext scan will fetch fresh data from Auth0.")
    
    def initial_fetch(self):
        """Perform initial fetch when tab is first opened"""
        if not self.initial_fetch_done:
            self.initial_fetch_done = True
            self.scan_organizations()
    
    def refresh_display(self):
        """Refresh treeview display"""
        # Clear tree
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add organizations
        for org in self.organizations:
            if self.should_display(org):
                self.add_org_to_tree(org)
    
    def should_display(self, org: Organization) -> bool:
        """Check if org should be displayed"""
        member_count = self.org_members.get(org.id, 0)
        
        # Check filters
        if not self.show_all_var.get():
            if self.show_empty_var.get() and member_count > 0:
                return False
            if self.show_with_members_var.get() and member_count == 0:
                return False
        
        # Check name filter
        name_filter = self.name_filter_var.get().lower()
        if name_filter:
            if (name_filter not in org.name.lower() and 
                name_filter not in org.display_name.lower()):
                return False
        
        return True
    
    def add_org_to_tree(self, org: Organization):
        """Add organization to tree"""
        member_count = self.org_members.get(org.id, 0)
        status = "Empty" if member_count == 0 else "Active"
        
        # Check exclusions
        exclude_patterns = [
            p.strip().lower()
            for p in self.exclude_var.get().split(',')
        ]
        is_excluded = any(
            pattern in org.name.lower() or pattern in org.display_name.lower()
            for pattern in exclude_patterns if pattern
        )
        
        action = ""
        tags = []
        
        # Determine base tags
        if member_count == 0:
            if is_excluded:
                action = "Excluded from cleanup"
                tags.append('excluded')
            else:
                action = "Recommended for deletion"
                tags.append('empty')
        
        # Add selected tag if selected
        if org.id in self.selected_orgs:
            if is_excluded:
                tags.append('selected_excluded')
            elif member_count == 0:
                tags.append('selected_empty')
            else:
                tags.append('selected')
        elif member_count == 0 and not is_excluded:
            # Keep empty tag for non-selected empty orgs
            if 'empty' not in tags:
                tags.append('empty')
        
        check = '✓' if org.id in self.selected_orgs else ''
        
        self.tree.insert(
            '', 'end',
            iid=org.id,
            text=check,
            values=(org.id, org.name, org.display_name,
                   member_count, status, action),
            tags=tuple(tags)
        )
    
    def apply_filters(self):
        """Apply current filters"""
        if self.organizations:
            self.refresh_display()
    
    def update_stats(self, total_members: int = 0):
        """Update statistics"""
        self.total_label.config(text=f"Total: {len(self.organizations)}")
        self.empty_label.config(text=f"Empty: {len(self.empty_orgs)}")
        self.selected_label.config(text=f"Selected: {len(self.selected_orgs)}")
        self.members_label.config(text=f"Total Members: {total_members}")
    
    def on_tree_click(self, event):
        """Handle tree click"""
        region = self.tree.identify_region(event.x, event.y)
        if region == "tree":
            item = self.tree.identify_row(event.y)
            if item:
                current_tags = list(self.tree.item(item, 'tags'))
                values = self.tree.item(item, 'values')
                member_count = values[3] if len(values) > 3 else 0
                
                # Check if excluded
                is_excluded = 'excluded' in current_tags
                is_empty = member_count == 0 or member_count == '0'
                
                if item in self.selected_orgs:
                    # Deselect
                    self.selected_orgs.remove(item)
                    self.tree.item(item, text='')
                    
                    # Remove selected tags
                    tags_to_remove = ['selected', 'selected_empty', 'selected_excluded']
                    for tag in tags_to_remove:
                        if tag in current_tags:
                            current_tags.remove(tag)
                    
                    # Re-add base tags if needed
                    if is_empty and not is_excluded and 'empty' not in current_tags:
                        current_tags.append('empty')
                else:
                    # Select
                    self.selected_orgs.add(item)
                    self.tree.item(item, text='✓')
                    
                    # Remove base empty tag if present
                    if 'empty' in current_tags:
                        current_tags.remove('empty')
                    
                    # Add appropriate selected tag
                    if is_excluded:
                        current_tags.append('selected_excluded')
                    elif is_empty:
                        current_tags.append('selected_empty')
                    else:
                        current_tags.append('selected')
                
                # Update tags
                self.tree.item(item, tags=current_tags)
                self.selected_label.config(text=f"Selected: {len(self.selected_orgs)}")
    
    def select_highlighted(self):
        """Select all currently highlighted/cursor-selected items in the treeview"""
        # Get all items currently selected with cursor (Ctrl+Click or Shift+Click)
        highlighted_items = self.tree.selection()
        
        if not highlighted_items:
            messagebox.showinfo("No Selection", "Please highlight organizations using Ctrl+Click or Shift+Click first")
            return
        
        count = 0
        for item_id in highlighted_items:
            if item_id not in self.selected_orgs:
                self.selected_orgs.add(item_id)
                self.tree.item(item_id, text='✓')
                
                # Update tags to include selected
                current_tags = list(self.tree.item(item_id, 'tags'))
                values = self.tree.item(item_id, 'values')
                member_count = values[3] if len(values) > 3 else 0
                is_empty = member_count == 0 or member_count == '0'
                
                if is_empty and 'selected_empty' not in current_tags:
                    current_tags.append('selected_empty')
                elif 'selected' not in current_tags:
                    current_tags.append('selected')
                
                self.tree.item(item_id, tags=current_tags)
                count += 1
        
        self.selected_label.config(text=f"Selected: {len(self.selected_orgs)}")
        
        if count > 0:
            self.update_status(f"Added {count} highlighted organizations to selection")
    
    def select_empty(self):
        """Select all empty organizations"""
        exclude_patterns = [
            p.strip().lower()
            for p in self.exclude_var.get().split(',')
        ]
        
        for org in self.empty_orgs:
            is_excluded = any(
                pattern in org.name.lower() or pattern in org.display_name.lower()
                for pattern in exclude_patterns if pattern
            )
            
            if not is_excluded:
                self.selected_orgs.add(org.id)
                if self.tree.exists(org.id):
                    self.tree.item(org.id, text='✓')
                    # Update tags
                    current_tags = list(self.tree.item(org.id, 'tags'))
                    if 'empty' in current_tags:
                        current_tags.remove('empty')
                    if 'selected_empty' not in current_tags:
                        current_tags.append('selected_empty')
                    self.tree.item(org.id, tags=current_tags)
        
        self.update_stats()
    
    def deselect_all(self):
        """Deselect all organizations"""
        self.selected_orgs.clear()
        for item in self.tree.get_children():
            self.tree.item(item, text='')
            # Update tags
            current_tags = list(self.tree.item(item, 'tags'))
            tags_to_remove = ['selected', 'selected_empty', 'selected_excluded']
            for tag in tags_to_remove:
                if tag in current_tags:
                    current_tags.remove(tag)
            
            # Re-add base empty tag if needed
            values = self.tree.item(item, 'values')
            member_count = values[3] if len(values) > 3 else 0
            is_empty = member_count == 0 or member_count == '0'
            is_excluded = 'excluded' in current_tags
            
            if is_empty and not is_excluded and 'empty' not in current_tags:
                current_tags.append('empty')
            
            self.tree.item(item, tags=current_tags)
        self.selected_label.config(text="Selected: 0")
    
    def find_empty(self):
        """Find and highlight empty organizations"""
        if not self.organizations:
            messagebox.showinfo("No Data", "Please scan organizations first")
            return
        
        if not self.empty_orgs:
            messagebox.showinfo("Results", "No empty organizations found")
        else:
            for org in self.empty_orgs:
                if self.tree.exists(org.id):
                    self.tree.item(org.id, tags=('empty',))
            
            messagebox.showinfo("Results", f"Found {len(self.empty_orgs)} empty organization(s)")
    
    def cleanup(self, dry_run: bool):
        """Clean up selected organizations"""
        if not self.selected_orgs:
            messagebox.showwarning("No Selection", "Please select organizations")
            return
        
        if not dry_run:
            if not messagebox.askyesno(
                "Confirm Deletion",
                f"DELETE {len(self.selected_orgs)} organization(s)?\n\nThis cannot be undone!"
            ):
                return
        
        if dry_run:
            # Dry run - show preview in simple dialog
            self.update_status("Processing organizations...")
            self.show_progress(True)
            
            results = {'processed': [], 'failed': [], 'skipped': []}
            
            def process():
                try:
                    exclude_patterns = [
                        p.strip().lower()
                        for p in self.exclude_var.get().split(',')
                    ]
                    
                    for org_id in self.selected_orgs:
                        org = next((o for o in self.organizations if o.id == org_id), None)
                        if not org:
                            continue
                        
                        # Check exclusions
                        is_excluded = any(
                            pattern in org.name.lower() or pattern in org.display_name.lower()
                            for pattern in exclude_patterns if pattern
                        )
                        
                        if is_excluded:
                            results['skipped'].append(f"{org.name} (excluded)")
                        else:
                            results['processed'].append(f"{org.name} (would delete)")
                    
                    # Show results
                    self.frame.after(0, lambda: self.show_results(results, dry_run))
                    
                except Exception as e:
                    self.frame.after(0, lambda: messagebox.showerror("Error", f"Cleanup failed: {str(e)}"))
                finally:
                    self.frame.after(0, lambda: self.show_progress(False))
            
            thread = threading.Thread(target=process, daemon=True)
            thread.start()
        else:
            # Actual deletion - use progress dialog
            # Get selected org objects
            selected_org_objs = [o for o in self.organizations if o.id in self.selected_orgs]
            
            # Get exclusion patterns
            exclude_patterns = [
                p.strip().lower()
                for p in self.exclude_var.get().split(',')
            ]
            
            # Filter out excluded orgs
            orgs_to_delete = []
            for org in selected_org_objs:
                is_excluded = any(
                    pattern in org.name.lower() or pattern in org.display_name.lower()
                    for pattern in exclude_patterns if pattern
                )
                if not is_excluded:
                    orgs_to_delete.append(org)
            
            if not orgs_to_delete:
                messagebox.showinfo("No Organizations", "All selected organizations are excluded")
                return
            
            # Process function for each org
            def process_org(org):
                try:
                    success = self.auth_client.delete_organization(org.id)
                    return success, None if success else "Failed to delete organization"
                except Exception as e:
                    return False, str(e)
            
            # Get display name for org
            def get_display_name(org):
                member_count = self.org_members.get(org.id, 0)
                return f"{org.name} ({member_count} members)"
            
            # Create progress dialog
            dialog = ProgressDialog(
                self.frame,
                OperationType.DELETE_ORGS,
                orgs_to_delete,
                process_org,
                get_display_name
            )
            
            # Wait for dialog and refresh
            self.frame.wait_window(dialog.dialog)
            self.scan_organizations()
    
    def show_results(self, results: Dict, dry_run: bool):
        """Show cleanup results"""
        title = "Preview" if dry_run else "Results"
        
        msg = f"Processed: {len(results['processed'])}\n"
        msg += f"Failed: {len(results['failed'])}\n"
        msg += f"Skipped: {len(results['skipped'])}\n\n"
        
        if results['processed']:
            msg += "Processed:\n"
            for item in results['processed'][:10]:
                msg += f"  • {item}\n"
            if len(results['processed']) > 10:
                msg += f"  ... and {len(results['processed']) - 10} more\n"
        
        if dry_run:
            msg += "\n⚠ This was a DRY RUN"
        
        messagebox.showinfo(title, msg)
    
    def export_organizations(self):
        """Export organizations"""
        if not self.organizations:
            messagebox.showwarning("No Data", "No organizations to export")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("CSV files", "*.csv")]
        )
        
        if filename:
            path = Path(filename)
            format_type = "csv" if path.suffix == ".csv" else "json"
            
            if ExportManager.export_organizations(
                self.organizations,
                self.org_members,
                path,
                format_type
            ):
                messagebox.showinfo("Success", f"Exported to {filename}")
            else:
                messagebox.showerror("Error", "Export failed")
    
    def clear_data(self):
        """Clear all data"""
        self.organizations = []
        self.org_members = {}
        self.selected_orgs.clear()
        self.empty_orgs = []
        
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        self.update_stats()
    
    def has_data(self) -> bool:
        """Check if data is loaded"""
        return len(self.organizations) > 0