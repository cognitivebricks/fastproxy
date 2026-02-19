"""
Configuration Loader - Centralized configuration management
"""
import yaml
import logging
from typing import Dict, List, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class ConfigLoader:
    """
    Centralized configuration loader and manager
    
    Responsibilities:
    - Load YAML configuration files
    - Validate configuration structure
    - Provide typed access to config sections
    - Support hot-reloading
    """
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        Initialize configuration loader
        
        Args:
            config_path: Path to YAML configuration file
        """
        self.config_path = Path(config_path)
        self.config: Dict[str, Any] = {}
        self._loaded = False
    
    def load(self) -> Dict[str, Any]:
        """
        Load and parse configuration from YAML file
        
        Returns:
            Full configuration dictionary
        
        Raises:
            FileNotFoundError: If config file doesn't exist
            yaml.YAMLError: If YAML is invalid
            ValueError: If config validation fails
        """
        try:
            with open(self.config_path, 'r') as f:
                self.config = yaml.safe_load(f)
            
            if not isinstance(self.config, dict):
                raise ValueError("Configuration must be a dictionary")
            
            self._validate_config()
            self._loaded = True
            
            logger.info(f"✅ Configuration loaded from {self.config_path}")
            return self.config
            
        except FileNotFoundError:
            logger.error(f"Config file not found: {self.config_path}")
            raise
        except yaml.YAMLError as e:
            logger.error(f"Invalid YAML in config file: {e}")
            raise
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            raise
    
    def reload(self) -> Dict[str, Any]:
        """
        Reload configuration from file
        
        Returns:
            Updated configuration dictionary
        """
        logger.info(f"Reloading configuration from {self.config_path}")
        return self.load()
    
    def _validate_config(self):
        """
        Validate configuration structure
        
        Raises:
            ValueError: If required fields are missing or invalid
        """
        # Validate routes section
        routes = self.config.get('routes', [])
        if not isinstance(routes, list):
            raise ValueError("'routes' must be a list")
        
        if len(routes) == 0:
            raise ValueError("At least one route must be defined")
        
        for idx, route in enumerate(routes):
            if not isinstance(route, dict):
                raise ValueError(f"Route {idx} must be a dictionary")
            
            if 'path' not in route or 'target' not in route:
                raise ValueError(f"Route {idx} missing 'path' or 'target'")
            
            if not route['path'].startswith('/'):
                raise ValueError(f"Route {idx} path must start with '/': {route['path']}")
            
            if not route['target'].startswith('http'):
                raise ValueError(f"Route {idx} target must be HTTP URL: {route['target']}")
    
    def get_all(self) -> Dict[str, Any]:
        """Get entire configuration"""
        if not self._loaded:
            self.load()
        return self.config
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key
        
        Args:
            key: Configuration key (supports dot notation: 'cache.enabled')
            default: Default value if key not found
        
        Returns:
            Configuration value or default
        """
        if not self._loaded:
            self.load()
        
        # Support dot notation
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def get_routes(self) -> List[Dict[str, str]]:
        """Get routes configuration"""
        return self.get('routes', [])
    
    def get_rate_limit(self) -> Dict[str, Any]:
        """Get rate limiting configuration"""
        return self.get('rate_limit', {'requests_per_minute': 100})
    
    def get_cors(self) -> Dict[str, Any]:
        """Get CORS configuration"""
        return self.get('cors', {
            'allow_origins': ['*'],
            'allow_credentials': True,
            'allow_methods': ['*'],
            'allow_headers': ['*']
        })
    
    def get_cache(self) -> Dict[str, Any]:
        """Get cache configuration"""
        return self.get('cache', {'enabled': False})
    
    def get_waf(self) -> Dict[str, Any]:
        """Get WAF configuration"""
        return self.get('waf', {'enabled': False})
    
    def get_security(self) -> Dict[str, Any]:
        """Get security configuration"""
        return self.get('security', {'allow_private_ips': False})
    
    def get_logging(self) -> Dict[str, Any]:
        """Get logging configuration"""
        return self.get('logging', {'level': 'INFO'})
    
    def get_auto_https(self) -> Dict[str, Any]:
        """Get auto HTTPS configuration"""
        return self.get('auto_https', {'enabled': False})
    
    def get_proxy_settings(self) -> Dict[str, Any]:
        """Get proxy settings configuration"""
        return self.get('proxy_settings', {
            'timeout': 30.0,
            'max_keepalive_connections': 100,
            'max_connections': 200
        })
    
    def get_max_body_size(self) -> int:
        """Get maximum request body size"""
        return self.get('max_body_size', 10485760)  # 10MB default
    
    def is_loaded(self) -> bool:
        """Check if configuration is loaded"""
        return self._loaded
