"""
Configuration Management Module
Handles all configuration loading and management for the ETL system
"""

import yaml
import json
import os
from typing import Dict, Any, Optional
from pathlib import Path


class Config:
    """Configuration manager for the Intelligent ETL system"""
    
    def __init__(self, config_path: str = 'config/config.yaml'):
        """Initialize configuration from YAML file"""
        self.config_path = Path(config_path)
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        try:
            if self.config_path.exists():
                with open(self.config_path, 'r') as f:
                    return yaml.safe_load(f) or {}
            else:
                return self._get_default_config()
        except Exception as e:
            print(f"Error loading config: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Return default configuration"""
        return {
            'extraction': {
                'supported_formats': ['csv', 'xlsx', 'xls', 'json', 'sql'],
                'chunk_size': 10000,
            },
            'profiling': {
                'sample_size': 1000,
                'enable_correlation_analysis': True,
            },
            'missing_values': {
                'method': 'knn',
                'knn_neighbors': 5,
                'fill_threshold': 0.5,  # Fill if >50% missing
            },
            'outlier_detection': {
                'method': 'isolation_forest',
                'contamination': 0.05,
                'n_estimators': 100,
            },
            'data_cleaning': {
                'remove_duplicates': True,
                'normalize_text': True,
                'remove_special_chars': False,
            },
            'normalization': {
                'method': 'auto',  # auto, standard, robust, minmax
                'clip_outliers': True,
                'outlier_threshold': 3.0,  # 3 standard deviations
            },
            'warehouse': {
                'backend': 'sqlite',
                'database_path': 'warehouse/warehouse.db',
                'batch_size': 1000,
            },
            'logging': {
                'level': 'INFO',
                'file': 'logs/etl.log',
            },
            'performance': {
                'max_workers': 4,
                'timeout': 3600,
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key (supports nested keys with dot notation)"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, default)
            else:
                return default
        
        return value if value is not None else default
    
    def set(self, key: str, value: Any) -> None:
        """Set configuration value by key (supports nested keys with dot notation)"""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save(self, path: Optional[str] = None) -> None:
        """Save configuration to YAML file"""
        save_path = Path(path) if path else self.config_path
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(save_path, 'w') as f:
            yaml.dump(self.config, f, default_flow_style=False)
    
    def to_dict(self) -> Dict[str, Any]:
        """Return configuration as dictionary"""
        return self.config


# Global configuration instance
_config_instance = None


def get_config(config_path: str = 'config/config.yaml') -> Config:
    """Get or create global configuration instance"""
    global _config_instance
    if _config_instance is None:
        _config_instance = Config(config_path)
    return _config_instance


if __name__ == '__main__':
    # Test configuration loading
    config = get_config()
    print("Configuration loaded successfully!")
    print(f"Database backend: {config.get('warehouse.backend')}")
    print(f"Missing value method: {config.get('missing_values.method')}")
