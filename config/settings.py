"""Application settings and configuration management"""

import os
import json
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
from pathlib import Path


@dataclass
class Settings:
    """Application settings"""
    
    # Connection settings
    domain: str = ""
    client_id: str = ""
    save_credentials: bool = True
    
    # UI settings
    auto_refresh: bool = False
    confirm_delete: bool = True
    theme: str = "light"
    
    # Export settings
    default_export_format: str = "JSON"
    export_directory: str = ""
    
    # Cleanup settings
    default_exclusions: str = "test, demo, sandbox, staging, dev"
    inactive_days_threshold: int = 90
    
    # Logging settings
    log_actions: bool = True
    log_level: str = "INFO"
    log_directory: str = "logs"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert settings to dictionary"""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Settings':
        """Create settings from dictionary"""
        return cls(**{k: v for k, v in data.items() if hasattr(cls, k)})


class ConfigManager:
    """Manages application configuration"""
    
    def __init__(self, config_dir: Optional[str] = None):
        """Initialize config manager
        
        Args:
            config_dir: Directory for config files (defaults to ~/.auth0_manager)
        """
        if config_dir:
            self.config_dir = Path(config_dir)
        else:
            self.config_dir = Path.home() / ".auth0_manager"
        
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        self.settings_file = self.config_dir / "settings.json"
        self.credentials_file = self.config_dir / "credentials.json"
        
        self.settings = self.load_settings()
    
    def load_settings(self) -> Settings:
        """Load settings from file"""
        if self.settings_file.exists():
            try:
                with open(self.settings_file, 'r') as f:
                    data = json.load(f)
                    return Settings.from_dict(data)
            except Exception:
                pass
        
        return Settings()
    
    def save_settings(self, settings: Settings) -> bool:
        """Save settings to file"""
        try:
            with open(self.settings_file, 'w') as f:
                json.dump(settings.to_dict(), f, indent=2)
            self.settings = settings
            return True
        except Exception:
            return False
    
    def load_credentials(self) -> Dict[str, str]:
        """Load saved credentials (domain and client_id only)"""
        if self.credentials_file.exists():
            try:
                with open(self.credentials_file, 'r') as f:
                    return json.load(f)
            except Exception:
                pass
        
        return {}
    
    def save_credentials(self, domain: str, client_id: str) -> bool:
        """Save credentials (never saves secret)"""
        try:
            data = {
                'domain': domain,
                'client_id': client_id
            }
            with open(self.credentials_file, 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except Exception:
            return False
    
    def clear_credentials(self) -> bool:
        """Clear saved credentials"""
        try:
            if self.credentials_file.exists():
                self.credentials_file.unlink()
            return True
        except Exception:
            return False
    
    def get_log_directory(self) -> Path:
        """Get log directory path"""
        if os.path.isabs(self.settings.log_directory):
            log_dir = Path(self.settings.log_directory)
        else:
            log_dir = self.config_dir / self.settings.log_directory
        
        log_dir.mkdir(parents=True, exist_ok=True)
        return log_dir
    
    def get_export_directory(self) -> Path:
        """Get export directory path"""
        if self.settings.export_directory:
            if os.path.isabs(self.settings.export_directory):
                export_dir = Path(self.settings.export_directory)
            else:
                export_dir = Path.home() / self.settings.export_directory
        else:
            export_dir = Path.home() / "Downloads"
        
        export_dir.mkdir(parents=True, exist_ok=True)
        return export_dir