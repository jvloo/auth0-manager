"""Base tab class for Auth0 Manager"""

import tkinter as tk
from tkinter import ttk
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from ui.main_window import Auth0ManagerApp


class BaseTab:
    """Base class for application tabs"""
    
    def __init__(self, parent: ttk.Notebook, app: 'Auth0ManagerApp'):
        """Initialize base tab
        
        Args:
            parent: Parent notebook widget
            app: Main application instance
        """
        self.parent = parent
        self.app = app
        self.frame = ttk.Frame(parent)
        
        # Setup the tab UI
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the tab UI - to be implemented by subclasses"""
        raise NotImplementedError
    
    def clear_data(self):
        """Clear tab data - to be implemented by subclasses"""
        pass
    
    def has_data(self) -> bool:
        """Check if tab has data loaded"""
        return False
    
    def refresh(self):
        """Refresh tab data - to be implemented by subclasses"""
        pass
    
    def update_status(self, message: str):
        """Update application status bar"""
        self.app.update_status(message)
    
    def show_progress(self, show: bool):
        """Show or hide progress bar"""
        self.app.show_progress(show)
    
    @property
    def auth_client(self):
        """Get Auth0 client instance"""
        return self.app.auth_client
    
    @property
    def config_manager(self):
        """Get config manager instance"""
        return self.app.config_manager
    
    @property
    def logger(self):
        """Get logger instance"""
        return self.app.logger