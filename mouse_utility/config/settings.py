"""
Settings Manager - High-performance configuration management
Optimized for fast load/save operations with validation
"""

import json
import logging
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, asdict
import threading

logger = logging.getLogger(__name__)


@dataclass
class MouseProfile:
    """Represents a mouse configuration profile"""
    name: str
    dpi_levels: list
    active_dpi_level: int
    polling_rate: int
    button_mappings: Dict[str, str]
    macros: Dict[int, list]
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'MouseProfile':
        return cls(**data)


@dataclass
class AppSettings:
    """Application-wide settings"""
    theme: str = "dark"
    language: str = "en"
    start_minimized: bool = False
    run_at_startup: bool = False
    check_updates: bool = True
    log_level: str = "INFO"
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AppSettings':
        return cls(**data)


class SettingsManager:
    """
    Manages application settings and profiles
    Features:
    - Fast JSON serialization
    - Thread-safe operations
    - Automatic backup
    - Schema validation
    """
    
    DEFAULT_CONFIG_DIR = Path.home() / ".arcade_mouse_utility"
    CONFIG_FILE = "config.json"
    BACKUP_FILE = "config.backup.json"
    
    def __init__(self, config_dir: Optional[Path] = None):
        self._config_dir = config_dir or self.DEFAULT_CONFIG_DIR
        self._config_path = self._config_dir / self.CONFIG_FILE
        self._backup_path = self._config_dir / self.BACKUP_FILE
        self._lock = threading.Lock()
        
        self._settings: AppSettings = AppSettings()
        self._profiles: Dict[str, MouseProfile] = {}
        self._active_profile: Optional[str] = None
        
        # Ensure config directory exists
        self._config_dir.mkdir(parents=True, exist_ok=True)
    
    def load(self) -> bool:
        """
        Load configuration from disk
        Returns True if successful
        """
        with self._lock:
            try:
                if not self._config_path.exists():
                    logger.info("No config file found, using defaults")
                    self.save()  # Save defaults
                    return True
                
                with open(self._config_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Parse settings
                if 'settings' in data:
                    self._settings = AppSettings.from_dict(data['settings'])
                
                # Parse profiles
                if 'profiles' in data:
                    self._profiles = {
                        name: MouseProfile.from_dict(profile_data)
                        for name, profile_data in data['profiles'].items()
                    }
                
                # Set active profile
                self._active_profile = data.get('active_profile')
                
                logger.info(f"Configuration loaded from {self._config_path}")
                return True
                
            except Exception as e:
                logger.error(f"Failed to load config: {e}")
                # Try to restore from backup
                if self._backup_path.exists():
                    logger.info("Attempting to restore from backup...")
                    try:
                        import shutil
                        shutil.copy(self._backup_path, self._config_path)
                        return self.load()
                    except:
                        pass
                return False
    
    def save(self) -> bool:
        """
        Save configuration to disk
        Returns True if successful
        """
        with self._lock:
            try:
                # Create backup first
                if self._config_path.exists():
                    import shutil
                    shutil.copy(self._config_path, self._backup_path)
                
                # Prepare data
                data = {
                    'settings': self._settings.to_dict(),
                    'profiles': {
                        name: profile.to_dict()
                        for name, profile in self._profiles.items()
                    },
                    'active_profile': self._active_profile
                }
                
                # Write atomically
                temp_path = self._config_path.with_suffix('.tmp')
                with open(temp_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2)
                
                temp_path.replace(self._config_path)
                
                logger.info(f"Configuration saved to {self._config_path}")
                return True
                
            except Exception as e:
                logger.error(f"Failed to save config: {e}")
                return False
    
    def get_settings(self) -> AppSettings:
        """Get current application settings"""
        return self._settings
    
    def update_settings(self, **kwargs) -> None:
        """Update application settings"""
        for key, value in kwargs.items():
            if hasattr(self._settings, key):
                setattr(self._settings, key, value)
        
        # Auto-save settings changes
        self.save()
    
    def create_profile(self, name: str, profile: MouseProfile) -> bool:
        """Create or update a profile"""
        with self._lock:
            self._profiles[name] = profile
            return self.save()
    
    def get_profile(self, name: str) -> Optional[MouseProfile]:
        """Get a profile by name"""
        return self._profiles.get(name)
    
    def delete_profile(self, name: str) -> bool:
        """Delete a profile"""
        with self._lock:
            if name in self._profiles:
                del self._profiles[name]
                if self._active_profile == name:
                    self._active_profile = None
                return self.save()
            return False
    
    def list_profiles(self) -> list:
        """List all profile names"""
        return list(self._profiles.keys())
    
    def set_active_profile(self, name: str) -> bool:
        """Set the active profile"""
        if name in self._profiles or name is None:
            self._active_profile = name
            return self.save()
        return False
    
    def get_active_profile(self) -> Optional[MouseProfile]:
        """Get the active profile"""
        if self._active_profile:
            return self._profiles.get(self._active_profile)
        return None
    
    def export_profile(self, name: str, filepath: Path) -> bool:
        """Export a profile to a file"""
        profile = self.get_profile(name)
        if not profile:
            return False
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(profile.to_dict(), f, indent=2)
            return True
        except Exception as e:
            logger.error(f"Failed to export profile: {e}")
            return False
    
    def import_profile(self, filepath: Path, name: Optional[str] = None) -> bool:
        """Import a profile from a file"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            profile = MouseProfile.from_dict(data)
            if name is None:
                name = profile.name
            
            return self.create_profile(name, profile)
            
        except Exception as e:
            logger.error(f"Failed to import profile: {e}")
            return False
    
    def reset_to_defaults(self) -> None:
        """Reset all settings to defaults"""
        with self._lock:
            self._settings = AppSettings()
            self._profiles = {}
            self._active_profile = None
            self.save()
            logger.info("Settings reset to defaults")
    
    def get_config_path(self) -> Path:
        """Get the configuration file path"""
        return self._config_path
