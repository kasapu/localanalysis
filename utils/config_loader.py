"""Configuration loader for the Local Search Intelligence Agent"""
import yaml
import os
from typing import Dict, Any
from pathlib import Path


class ConfigLoader:
    """Loads and manages configuration from config.yaml"""

    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Configuration file not found: {self.config_path}")

        with open(self.config_path, 'r') as f:
            config = yaml.safe_load(f)

        return config

    def get(self, key_path: str, default: Any = None) -> Any:
        """
        Get configuration value using dot notation
        Example: config.get('sources.google_trends.enabled')
        """
        keys = key_path.split('.')
        value = self.config

        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default

        return value

    def is_source_enabled(self, source_name: str) -> bool:
        """Check if a data source is enabled"""
        return self.get(f'sources.{source_name}.enabled', False)

    def get_tier(self) -> str:
        """Get current tier (free/budget/premium)"""
        return self.get('tier', 'free')

    def get_enabled_sources(self) -> list:
        """Get list of all enabled data sources"""
        sources = self.get('sources', {})
        return [name for name, config in sources.items() if config.get('enabled', False)]

    def get_budget_limit(self) -> float:
        """Get monthly budget limit"""
        return self.get('budget_limit', 0)

    def get_location(self) -> Dict[str, str]:
        """Get default location configuration"""
        return self.get('default_location', {})

    def create_directories(self):
        """Create necessary directories if they don't exist"""
        dirs = [
            self.get('output.export_dir', 'exports'),
            self.get('output.report_dir', 'reports'),
            Path(self.get('cache.database', 'cache/search_intelligence.db')).parent,
            Path(self.get('logging.file', 'logs/agent.log')).parent,
        ]

        for dir_path in dirs:
            Path(dir_path).mkdir(parents=True, exist_ok=True)


# Global config instance
_config = None

def get_config(config_path: str = "config.yaml") -> ConfigLoader:
    """Get or create global configuration instance"""
    global _config
    if _config is None:
        _config = ConfigLoader(config_path)
    return _config
