"""
Configuration manager implementation.
Following Single Responsibility Principle (SRP) - handles only configuration management.
"""

import json
import yaml
import os
from typing import Any, Dict
from src.core.interfaces import IConfigurationManager


class ConfigurationManager(IConfigurationManager):
    """Manages application configuration settings."""
    
    def __init__(self):
        self._config: Dict[str, Any] = {}
        self._load_default_config()
    
    def _load_default_config(self) -> None:
        """Load default configuration values."""
        self._config = {
            "browser": {
                "default": "chrome",
                "headless": False,
                "window_size": "1920,1080",
                "page_load_timeout": 30,
                "implicit_wait": 10
            },
            "test_execution": {
                "parallel_threads": 4,
                "retry_count": 2,
                "screenshot_on_failure": True
            },
            "urls": {
                "base_url": "https://www.saucedemo.com"
            },
            "timeouts": {
                "explicit_wait": 10,
                "element_wait": 5,
                "page_load": 30
            },
            "logging": {
                "level": "INFO",
                "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                "file_path": "logs/automation.log"
            }
        }
    
    def load_config(self, config_path: str) -> None:
        """Load configuration from file (JSON or YAML)."""
        if not os.path.exists(config_path):
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        file_extension = os.path.splitext(config_path)[1].lower()
        
        try:
            with open(config_path, 'r', encoding='utf-8') as file:
                if file_extension in ['.json']:
                    loaded_config = json.load(file)
                elif file_extension in ['.yaml', '.yml']:
                    loaded_config = yaml.safe_load(file)
                else:
                    raise ValueError(f"Unsupported configuration file format: {file_extension}")
                
                # Merge with existing config
                self._merge_config(loaded_config)
                
        except Exception as e:
            raise Exception(f"Error loading configuration: {str(e)}")
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """Get configuration value using dot notation (e.g., 'browser.default')."""
        keys = key.split('.')
        value = self._config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except KeyError:
            return default
    
    def set_config(self, key: str, value: Any) -> None:
        """Set configuration value using dot notation."""
        keys = key.split('.')
        config = self._config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def _merge_config(self, new_config: Dict[str, Any]) -> None:
        """Merge new configuration with existing configuration."""
        def merge_dict(base_dict: Dict[str, Any], new_dict: Dict[str, Any]) -> None:
            for key, value in new_dict.items():
                if key in base_dict and isinstance(base_dict[key], dict) and isinstance(value, dict):
                    merge_dict(base_dict[key], value)
                else:
                    base_dict[key] = value
        
        merge_dict(self._config, new_config)
    
    def get_all_config(self) -> Dict[str, Any]:
        """Get complete configuration dictionary."""
        return self._config.copy()
    
    def save_config(self, file_path: str, format_type: str = 'json') -> None:
        """Save current configuration to file."""
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as file:
            if format_type.lower() == 'json':
                json.dump(self._config, file, indent=2)
            elif format_type.lower() in ['yaml', 'yml']:
                yaml.dump(self._config, file, default_flow_style=False, indent=2)
            else:
                raise ValueError(f"Unsupported format: {format_type}")


# Singleton instance
config_manager = ConfigurationManager()
