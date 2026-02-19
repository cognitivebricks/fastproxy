"""
Router - Path-based routing logic
"""
import logging
from typing import Dict, List, Optional

from config.loader import ConfigLoader
from security.ssrf_protection import validate_route_targets, SSRFValidationError

logger = logging.getLogger(__name__)


class Router:
    """
    Manages route matching and path resolution
    
    Note: Configuration loading is now handled by config.ConfigLoader
    """
    
    def __init__(self, config_loader: Optional[ConfigLoader] = None):
        """
        Initialize router
        
        Args:
            config_loader: ConfigLoader instance (creates new one if not provided)
        """
        self.config_loader = config_loader or ConfigLoader()
        self.routes: List[Dict[str, str]] = []
        
    def load_config(self) -> Dict:
        """
        Load configuration and initialize routes
        
        Returns:
            Full configuration dictionary
        """
        config = self.config_loader.load()
        self.routes = config.get('routes', [])
        
        # Validate routes for SSRF
        self._validate_ssrf()
        
        logger.info(f"Router initialized with {len(self.routes)} routes")
        return config
    
    def _validate_ssrf(self):
        """
        Validate route targets against SSRF attacks
        
        Raises:
            ValueError: If SSRF validation fails
        """
        try:
            validate_route_targets(self.routes)
        except SSRFValidationError as e:
            logger.error(f"SSRF validation failed: {e}")
            raise ValueError(f"Security validation failed: {e}")
    
    def match_route(self, path: str) -> Optional[Dict[str, str]]:
        """
        Find matching route for given path
        Uses prefix matching - longest match wins
        Route must be followed by '/' or be an exact match
        """
        best_match = None
        best_match_length = 0
        
        for route in self.routes:
            route_path = route['path']
            # Check if path matches: exact match OR starts with route_path followed by /
            if path == route_path or path.startswith(route_path + '/') or (route_path == '/' and path.startswith('/')):
                if len(route_path) > best_match_length:
                    best_match = route
                    best_match_length = len(route_path)
        
        return best_match
    
    def get_routes(self) -> List[Dict[str, str]]:
        """Get all configured routes"""
        return self.routes
    
    def get_config(self) -> Dict:
        """Get full configuration (delegates to ConfigLoader)"""
        return self.config_loader.get_all()
    
    def get_rate_limit_config(self) -> Dict:
        """Get rate limiting configuration (delegates to ConfigLoader)"""
        return self.config_loader.get_rate_limit()
    
    def get_cors_config(self) -> Dict:
        """Get CORS configuration (delegates to ConfigLoader)"""
        return self.config_loader.get_cors()

