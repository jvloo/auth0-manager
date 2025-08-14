"""Progress dialog for long-running operations"""

import tkinter as tk
from tkinter import ttk
import threading
from typing import List, Dict, Any, Callable, Optional
from dataclasses import dataclass
from enum import Enum


class OperationType(Enum):
    """Types of operations"""
    DELETE_USERS = "Deleting Users"
    BLOCK_USERS = "Blocking Users"
    UNBLOCK_USERS = "Unblocking Users"
    EXPORT_USERS = "Exporting Users"
    DELETE_ORGS = "Deleting Organizations"
    EXPORT_ORGS = "Exporting Organizations"


@dataclass
class OperationResult:
    """Result of an operation on an item"""
    item_id: str
    item_name: str
    success: bool
    error: Optional[str] = None


class ProgressDialog:
    """Dialog showing progress of operations"""
    
    def __init__(self, parent, operation_type: OperationType, items: List[Any], 
                 process_func: Callable, get_display_name: Callable = None):
        """Initialize progress dialog
        
        Args:
            parent: Parent window
            operation_type: Type of operation being performed
            items: List of items to process
            process_func: Function to process each item, should return (success, error_msg)
            get_display_name: Function to get display name for an item
        """
        self.parent = parent
        self.operation_type = operation_type
        self.items = items
        self.process_func = process_func
        self.get_display_name = get_display_name or str
        
        self.results: List[OperationResult] = []
        self.cancelled = False
        self.processing_thread = None
        self.current_index = 0
        
        self.setup_dialog()
        self.start_processing()
    
    def setup_dialog(self):
        """Setup the dialog UI"""
        self.dialog = tk.Toplevel(self.parent)
        self.dialog.title(self.operation_type.value)
        self.dialog.geometry("600x400")
        self.dialog.resizable(False, False)
        
        # Make dialog modal
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Prevent closing while processing
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close_attempt)
        
        # Center the dialog
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (self.dialog.winfo_width() // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (self.dialog.winfo_height() // 2)
        self.dialog.geometry(f"+{x}+{y}")
        
        # Main container
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_label = ttk.Label(
            main_frame,
            text=self.operation_type.value,
            font=('TkDefaultFont', 14, 'bold')
        )
        title_label.pack(pady=(0, 20))
        
        # Progress frame
        progress_frame = ttk.LabelFrame(main_frame, text="Progress", padding="15")
        progress_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Overall progress
        self.progress_label = ttk.Label(
            progress_frame,
            text=f"Processing 0 of {len(self.items)} items..."
        )
        self.progress_label.pack(anchor=tk.W)
        
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            mode='determinate',
            maximum=len(self.items)
        )
        self.progress_bar.pack(fill=tk.X, pady=(10, 10))
        
        # Current item
        self.current_item_label = ttk.Label(
            progress_frame,
            text="Initializing...",
            font=('TkDefaultFont', 9)
        )
        self.current_item_label.pack(anchor=tk.W)
        
        # Details frame with scrollable text
        details_frame = ttk.LabelFrame(main_frame, text="Details", padding="10")
        details_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # Create scrollable text widget
        self.details_text = tk.Text(
            details_frame,
            height=10,
            width=60,
            state='disabled',
            font=('TkFixedFont', 9)
        )
        scrollbar = ttk.Scrollbar(details_frame, orient="vertical", command=self.details_text.yview)
        self.details_text.configure(yscrollcommand=scrollbar.set)
        
        self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configure text tags for styling
        self.details_text.tag_configure('success', foreground='green')
        self.details_text.tag_configure('error', foreground='red')
        self.details_text.tag_configure('info', foreground='blue')
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X)
        
        self.cancel_button = ttk.Button(
            button_frame,
            text="Cancel",
            command=self.cancel_operation
        )
        self.cancel_button.pack(side=tk.RIGHT)
        
        # Status
        self.status_label = ttk.Label(
            button_frame,
            text="Processing...",
            foreground='blue'
        )
        self.status_label.pack(side=tk.LEFT)
    
    def start_processing(self):
        """Start processing items in a separate thread"""
        self.processing_thread = threading.Thread(target=self.process_items, daemon=True)
        self.processing_thread.start()
    
    def process_items(self):
        """Process all items"""
        total = len(self.items)
        
        for index, item in enumerate(self.items):
            if self.cancelled:
                break
            
            self.current_index = index
            
            # Get display name
            display_name = self.get_display_name(item)
            
            # Update UI
            self.dialog.after(0, lambda i=index, n=display_name: self.update_progress(i, n))
            
            # Process item
            try:
                success, error_msg = self.process_func(item)
                result = OperationResult(
                    item_id=getattr(item, 'id', str(item)),
                    item_name=display_name,
                    success=success,
                    error=error_msg
                )
            except Exception as e:
                result = OperationResult(
                    item_id=getattr(item, 'id', str(item)),
                    item_name=display_name,
                    success=False,
                    error=str(e)
                )
            
            self.results.append(result)
            
            # Add to details
            self.dialog.after(0, lambda r=result: self.add_result_to_details(r))
        
        # Completed
        self.dialog.after(0, self.on_completion)
    
    def update_progress(self, index: int, current_item: str):
        """Update progress display"""
        self.progress_label.config(
            text=f"Processing {index + 1} of {len(self.items)} items..."
        )
        self.progress_bar['value'] = index + 1
        self.current_item_label.config(
            text=f"Current: {current_item}"
        )
    
    def add_result_to_details(self, result: OperationResult):
        """Add result to details text"""
        self.details_text.config(state='normal')
        
        if result.success:
            status = "✓"
            tag = 'success'
        else:
            status = "✗"
            tag = 'error'
        
        line = f"{status} {result.item_name}"
        if result.error:
            line += f" - {result.error}"
        line += "\n"
        
        self.details_text.insert('end', line, tag)
        self.details_text.see('end')
        self.details_text.config(state='disabled')
    
    def cancel_operation(self):
        """Cancel the operation"""
        if not self.cancelled:
            self.cancelled = True
            self.cancel_button.config(state='disabled')
            self.status_label.config(text="Cancelling...", foreground='orange')
    
    def on_completion(self):
        """Handle operation completion"""
        # Calculate statistics
        successful = sum(1 for r in self.results if r.success)
        failed = sum(1 for r in self.results if not r.success)
        
        if self.cancelled:
            # Show cancelled status
            status_text = f"Cancelled - Processed {len(self.results)} of {len(self.items)} items"
            status_color = 'orange'
            self.dialog.title(f"{self.operation_type.value} - Cancelled")
        else:
            # Show completion status
            status_text = f"Completed - {successful} successful, {failed} failed"
            status_color = 'green' if failed == 0 else 'orange'
            self.dialog.title(f"{self.operation_type.value} - Completed")
        
        self.status_label.config(text=status_text, foreground=status_color)
        
        # Update progress bar
        self.progress_bar['value'] = len(self.results)
        self.progress_label.config(
            text=f"Processed {len(self.results)} of {len(self.items)} items"
        )
        self.current_item_label.config(text="Operation complete")
        
        # Change cancel button to close
        self.cancel_button.config(text="Close", command=self.close_dialog, state='normal')
        
        # Add summary to details
        self.add_summary()
        
        # Allow closing
        self.dialog.protocol("WM_DELETE_WINDOW", self.close_dialog)
    
    def add_summary(self):
        """Add summary to details"""
        self.details_text.config(state='normal')
        
        successful = [r for r in self.results if r.success]
        failed = [r for r in self.results if not r.success]
        
        self.details_text.insert('end', "\n" + "="*50 + "\n", 'info')
        self.details_text.insert('end', "SUMMARY\n", 'info')
        self.details_text.insert('end', "="*50 + "\n", 'info')
        
        if self.cancelled:
            unprocessed = len(self.items) - len(self.results)
            self.details_text.insert('end', f"Status: CANCELLED\n", 'error')
            self.details_text.insert('end', f"Processed: {len(self.results)}\n")
            self.details_text.insert('end', f"Unprocessed: {unprocessed}\n")
        else:
            self.details_text.insert('end', f"Status: COMPLETED\n", 'success')
        
        self.details_text.insert('end', f"Successful: {len(successful)}\n", 'success')
        self.details_text.insert('end', f"Failed: {len(failed)}\n", 'error' if failed else 'info')
        
        if failed:
            self.details_text.insert('end', "\nFailed items:\n", 'error')
            for r in failed:
                self.details_text.insert('end', f"  • {r.item_name}: {r.error}\n", 'error')
        
        self.details_text.see('end')
        self.details_text.config(state='disabled')
    
    def on_close_attempt(self):
        """Handle close attempt while processing"""
        if not self.cancelled and self.processing_thread and self.processing_thread.is_alive():
            if tk.messagebox.askyesno("Cancel Operation", 
                                      "Operation is in progress. Do you want to cancel?"):
                self.cancel_operation()
        else:
            self.close_dialog()
    
    def close_dialog(self):
        """Close the dialog"""
        self.cancelled = True
        self.dialog.destroy()
    
    def get_results(self) -> List[OperationResult]:
        """Get operation results"""
        return self.results