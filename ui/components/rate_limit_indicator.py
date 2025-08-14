"""Rate limit indicator component for Auth0 Manager"""

import tkinter as tk
from tkinter import ttk
from typing import Optional


class RateLimitIndicator(ttk.Frame):
    """Visual indicator for API rate limit status"""
    
    def __init__(self, parent, auth_client=None):
        super().__init__(parent)
        self.auth_client = auth_client
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the rate limit indicator UI"""
        # Main container
        container = ttk.Frame(self)
        container.pack(fill='x', padx=5, pady=2)
        
        # Label
        self.label = ttk.Label(container, text="API Quota:")
        self.label.pack(side='left', padx=(0, 5))
        
        # Progress bar
        self.progress = ttk.Progressbar(
            container,
            length=150,
            mode='determinate',
            maximum=100
        )
        self.progress.pack(side='left', padx=(0, 5))
        
        # Status text
        self.status_text = ttk.Label(container, text="--/--")
        self.status_text.pack(side='left')
        
        # Warning icon (hidden by default)
        self.warning_label = ttk.Label(
            container,
            text="⚠️",
            font=('TkDefaultFont', 12),
            foreground='orange'
        )
        
        # Critical icon (hidden by default)
        self.critical_label = ttk.Label(
            container,
            text="🚨",
            font=('TkDefaultFont', 12),
            foreground='red'
        )
        
        # Update button
        self.update_btn = ttk.Button(
            container,
            text="↻",
            width=3,
            command=self.update_status
        )
        self.update_btn.pack(side='right', padx=5)
        
        # Initial update
        self.update_status()
        
        # Auto-update every 5 seconds
        self.schedule_update()
    
    def update_status(self):
        """Update the rate limit status"""
        if not self.auth_client:
            return
            
        try:
            status = self.auth_client.get_rate_limit_status()
            remaining = status.get('remaining')
            limit = getattr(self.auth_client, 'rate_limit_limit', None)
            
            if remaining is not None and limit:
                # Calculate percentage
                percentage = (remaining / limit) * 100
                
                # Update progress bar
                self.progress['value'] = percentage
                
                # Update text
                self.status_text.config(text=f"{remaining}/{limit}")
                
                # Update color and warnings based on percentage
                if percentage <= 10:
                    # Critical - red
                    self.progress['style'] = 'Critical.Horizontal.TProgressbar'
                    self.status_text.config(foreground='red')
                    self.critical_label.pack(side='left', padx=5)
                    self.warning_label.pack_forget()
                    
                    # Show tooltip
                    self.create_tooltip(
                        f"⚠️ CRITICAL: Only {remaining} requests remaining!\n"
                        f"Reset in {status.get('reset_in_seconds', 0):.0f} seconds"
                    )
                    
                elif percentage <= 20:
                    # Warning - orange
                    self.progress['style'] = 'Warning.Horizontal.TProgressbar'
                    self.status_text.config(foreground='orange')
                    self.warning_label.pack(side='left', padx=5)
                    self.critical_label.pack_forget()
                    
                    self.create_tooltip(
                        f"⚠️ Low quota: {remaining} requests remaining\n"
                        f"Reset in {status.get('reset_in_seconds', 0):.0f} seconds"
                    )
                    
                elif percentage <= 50:
                    # Caution - yellow
                    self.progress['style'] = 'Caution.Horizontal.TProgressbar'
                    self.status_text.config(foreground='#CC9900')
                    self.warning_label.pack_forget()
                    self.critical_label.pack_forget()
                    
                else:
                    # Good - green
                    self.progress['style'] = 'Good.Horizontal.TProgressbar'
                    self.status_text.config(foreground='green')
                    self.warning_label.pack_forget()
                    self.critical_label.pack_forget()
                
            else:
                # No rate limit info available
                self.progress['value'] = 0
                self.status_text.config(text="--/--", foreground='gray')
                self.warning_label.pack_forget()
                self.critical_label.pack_forget()
                
        except Exception as e:
            print(f"Error updating rate limit status: {e}")
    
    def schedule_update(self):
        """Schedule automatic updates"""
        self.update_status()
        # Schedule next update in 5 seconds
        self.after(5000, self.schedule_update)
    
    def create_tooltip(self, text: str):
        """Create a tooltip for the indicator"""
        # Simple tooltip implementation
        tooltip = self.status_text.bind('<Enter>', 
            lambda e: self.show_tooltip(e, text))
        self.status_text.bind('<Leave>', self.hide_tooltip)
    
    def show_tooltip(self, event, text):
        """Show tooltip"""
        self.tooltip = tk.Toplevel()
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
        
        label = tk.Label(
            self.tooltip,
            text=text,
            background='#FFFFDD',
            relief='solid',
            borderwidth=1,
            padx=5,
            pady=3
        )
        label.pack()
    
    def hide_tooltip(self, event=None):
        """Hide tooltip"""
        if hasattr(self, 'tooltip'):
            self.tooltip.destroy()
            del self.tooltip


def configure_progress_styles():
    """Configure custom progress bar styles"""
    style = ttk.Style()
    
    # Critical - red
    style.configure(
        'Critical.Horizontal.TProgressbar',
        troughcolor='#FFE6E6',
        background='#FF0000',
        lightcolor='#FF6666',
        darkcolor='#CC0000'
    )
    
    # Warning - orange
    style.configure(
        'Warning.Horizontal.TProgressbar',
        troughcolor='#FFF0E6',
        background='#FF8800',
        lightcolor='#FFAA44',
        darkcolor='#CC6600'
    )
    
    # Caution - yellow
    style.configure(
        'Caution.Horizontal.TProgressbar',
        troughcolor='#FFFFEE',
        background='#FFCC00',
        lightcolor='#FFDD44',
        darkcolor='#CC9900'
    )
    
    # Good - green
    style.configure(
        'Good.Horizontal.TProgressbar',
        troughcolor='#E6FFE6',
        background='#00CC00',
        lightcolor='#44FF44',
        darkcolor='#009900'
    )