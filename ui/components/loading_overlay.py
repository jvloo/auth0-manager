"""Loading overlay component for table views"""

import tkinter as tk
from tkinter import ttk
from typing import Optional


class LoadingOverlay:
    """Overlay widget to show loading status over tables"""
    
    def __init__(self, parent_widget):
        """Initialize loading overlay
        
        Args:
            parent_widget: The widget to overlay (usually a Frame containing the treeview)
        """
        self.parent = parent_widget
        self.overlay_frame = None
        self.is_showing = False
        
    def show(self, message: str = "Loading...", show_progress: bool = True, 
             progress_value: Optional[int] = None, can_cancel: bool = False,
             on_cancel=None):
        """Show the loading overlay
        
        Args:
            message: Loading message to display
            show_progress: Whether to show progress bar
            progress_value: If set, shows determinate progress (0-100)
            can_cancel: Whether to show cancel button
            on_cancel: Callback for cancel button
        """
        if self.is_showing:
            self.update_message(message)
            if progress_value is not None:
                self.update_progress(progress_value)
            return
            
        self.is_showing = True
        
        # Create overlay frame that covers the parent
        self.overlay_frame = tk.Frame(
            self.parent,
            bg='white',
            highlightthickness=1,
            highlightbackground='#e0e0e0'
        )
        
        # Use place to overlay on top of parent content
        self.overlay_frame.place(x=0, y=0, relwidth=1, relheight=1)
        
        # Create semi-transparent effect by setting a light background
        self.overlay_frame.configure(bg='#f8f9fa')
        
        # Center container for content
        container = tk.Frame(self.overlay_frame, bg='white', relief='raised', bd=2)
        container.place(relx=0.5, rely=0.5, anchor='center')
        
        # Add padding
        inner = tk.Frame(container, bg='white', padx=40, pady=30)
        inner.pack()
        
        # Loading icon or spinner (using text for simplicity)
        self.icon_label = tk.Label(
            inner,
            text="⏳",
            font=('Segoe UI', 24),
            bg='white'
        )
        self.icon_label.pack(pady=(0, 10))
        
        # Message label
        self.message_label = tk.Label(
            inner,
            text=message,
            font=('Segoe UI', 11),
            bg='white',
            fg='#333333'
        )
        self.message_label.pack(pady=(0, 10))
        
        # Progress bar
        if show_progress:
            self.progress = ttk.Progressbar(
                inner,
                length=250,
                mode='determinate' if progress_value is not None else 'indeterminate'
            )
            self.progress.pack(pady=(0, 10))
            
            if progress_value is not None:
                self.progress['value'] = progress_value
            else:
                self.progress.start(10)
        
        # Sub-message for details
        self.detail_label = tk.Label(
            inner,
            text="",
            font=('Segoe UI', 9),
            bg='white',
            fg='#666666'
        )
        self.detail_label.pack()
        
        # Cancel button
        if can_cancel and on_cancel:
            self.cancel_btn = ttk.Button(
                inner,
                text="Cancel",
                command=lambda: self._handle_cancel(on_cancel)
            )
            self.cancel_btn.pack(pady=(10, 0))
        
        # Ensure overlay is on top
        self.overlay_frame.lift()
        
        # Update display
        self.parent.update_idletasks()
    
    def update_message(self, message: str, detail: str = ""):
        """Update the loading message"""
        if self.overlay_frame and hasattr(self, 'message_label'):
            self.message_label.config(text=message)
            if hasattr(self, 'detail_label'):
                self.detail_label.config(text=detail)
            self.parent.update_idletasks()
    
    def update_progress(self, value: int, max_value: int = 100):
        """Update progress bar value
        
        Args:
            value: Current progress value
            max_value: Maximum value (default 100)
        """
        if self.overlay_frame and hasattr(self, 'progress'):
            if hasattr(self.progress, 'stop'):
                self.progress.stop()
            self.progress.configure(mode='determinate', maximum=max_value)
            self.progress['value'] = value
            self.parent.update_idletasks()
    
    def update_icon(self, icon: str):
        """Update the loading icon"""
        if self.overlay_frame and hasattr(self, 'icon_label'):
            self.icon_label.config(text=icon)
            self.parent.update_idletasks()
    
    def hide(self):
        """Hide the loading overlay"""
        if self.overlay_frame:
            if hasattr(self, 'progress'):
                if hasattr(self.progress, 'stop'):
                    self.progress.stop()
            self.overlay_frame.destroy()
            self.overlay_frame = None
            self.is_showing = False
    
    def _handle_cancel(self, on_cancel):
        """Handle cancel button click"""
        self.hide()
        if on_cancel:
            on_cancel()


class FetchingOverlay(LoadingOverlay):
    """Specialized overlay for fetching operations"""
    
    def show_fetching(self, item_type: str = "items", total: Optional[int] = None):
        """Show fetching overlay with appropriate message
        
        Args:
            item_type: Type of items being fetched (users, organizations, etc.)
            total: Total number of items if known
        """
        if total:
            message = f"Fetching {total} {item_type}..."
        else:
            message = f"Fetching {item_type}..."
        
        self.show(message=message, show_progress=True)
        self.update_icon("🔄")
    
    def update_fetch_progress(self, current: int, total: int, item_type: str = "items"):
        """Update fetching progress
        
        Args:
            current: Current number fetched
            total: Total to fetch
            item_type: Type of items
        """
        percentage = (current / total * 100) if total > 0 else 0
        self.update_progress(percentage)
        self.update_message(
            f"Fetching {item_type}...",
            f"{current} of {total} ({percentage:.0f}%)"
        )


class ProcessingOverlay(LoadingOverlay):
    """Specialized overlay for processing operations"""
    
    def show_processing(self, operation: str = "Processing", 
                       items_count: Optional[int] = None,
                       can_cancel: bool = True, on_cancel=None):
        """Show processing overlay
        
        Args:
            operation: Description of operation
            items_count: Number of items to process
            can_cancel: Whether operation can be cancelled
            on_cancel: Cancel callback
        """
        if items_count:
            message = f"{operation} {items_count} items..."
        else:
            message = f"{operation}..."
        
        self.show(message=message, show_progress=True, 
                 can_cancel=can_cancel, on_cancel=on_cancel)
        self.update_icon("⚙️")
    
    def update_processing(self, current: int, total: int, 
                         current_item: str = "", status: str = ""):
        """Update processing progress
        
        Args:
            current: Current item number
            total: Total items
            current_item: Description of current item
            status: Additional status info
        """
        percentage = (current / total * 100) if total > 0 else 0
        self.update_progress(percentage)
        
        message = f"Processing... ({current}/{total})"
        detail = current_item if current_item else f"{percentage:.0f}% complete"
        if status:
            detail += f" - {status}"
        
        self.update_message(message, detail)


class RateLimitOverlay(LoadingOverlay):
    """Specialized overlay for rate limit warnings"""
    
    def show_rate_limit_warning(self, remaining: int, reset_in: int):
        """Show rate limit warning overlay
        
        Args:
            remaining: Remaining API calls
            reset_in: Seconds until reset
        """
        message = f"⚠️ API Rate Limit Warning"
        detail = f"Only {remaining} requests remaining. Reset in {reset_in} seconds."
        
        self.show(message=message, show_progress=False)
        self.update_icon("⚠️")
        self.update_message(message, detail)
    
    def show_rate_limit_pause(self, wait_time: int):
        """Show rate limit pause overlay
        
        Args:
            wait_time: Seconds to wait
        """
        self.show(message="Rate limit reached - waiting...", show_progress=True)
        self.update_icon("⏸️")
        self.countdown_wait(wait_time)
    
    def countdown_wait(self, seconds: int):
        """Show countdown while waiting
        
        Args:
            seconds: Seconds to count down
        """
        if seconds > 0 and self.is_showing:
            self.update_message(
                "Rate limit pause",
                f"Resuming in {seconds} seconds..."
            )
            self.update_progress(100 - (seconds * 100 / 60), 100)  # Assume max 60s wait
            self.parent.after(1000, lambda: self.countdown_wait(seconds - 1))
        elif self.is_showing:
            self.update_message("Resuming...", "")
            self.parent.after(500, self.hide)