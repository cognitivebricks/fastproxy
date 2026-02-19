"""
Base plugin classes and interfaces for FastProxy plugin system.
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class PluginMetadata(BaseModel):
    """Plugin metadata"""
    name: str
    version: str
    description: str
    author: str
    license: str = "MIT"
    homepage: Optional[str] = None
    dependencies: List[str] = []
    min_fastproxy_version: Optional[str] = None


class PluginConfig(BaseModel):
    """Plugin-specific configuration"""
    enabled: bool = True
    config: Dict[str, Any] = {}


class BasePlugin(ABC):
    """
    Base class for all FastProxy plugins.
    
    Plugins extend FastProxy functionality without modifying core code.
    Subclass this to create custom plugins.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize plugin with configuration.
        
        Args:
            config: Plugin-specific configuration from config.yaml
        """
        self.config = config or {}
        self.logger = logging.getLogger(f"plugin.{self.metadata.name}")
        self._initialized = False
        self._enabled = True
    
    @property
    @abstractmethod
    def metadata(self) -> PluginMetadata:
        """Return plugin metadata"""
        pass
    
    async def on_load(self):
        """
        Called when plugin is loaded (before startup).
        Use this for initialization that doesn't require async operations.
        """
        pass
    
    async def on_startup(self, app):
        """
        Called when FastProxy starts up.
        Use this for async initialization (database connections, etc.)
        
        Args:
            app: FastAPI application instance
        """
        self._initialized = True
        self.logger.info(f"Plugin '{self.metadata.name}' started")
    
    async def on_shutdown(self, app):
        """
        Called when FastProxy shuts down.
        Use this for cleanup (close connections, etc.)
        
        Args:
            app: FastAPI application instance
        """
        self._initialized = False
        self.logger.info(f"Plugin '{self.metadata.name}' shut down")
    
    def enable(self):
        """Enable this plugin"""
        self._enabled = True
        self.logger.info(f"Plugin '{self.metadata.name}' enabled")
    
    def disable(self):
        """Disable this plugin"""
        self._enabled = False
        self.logger.info(f"Plugin '{self.metadata.name}' disabled")
    
    @property
    def is_enabled(self) -> bool:
        """Check if plugin is enabled"""
        return self._enabled
    
    @property
    def is_initialized(self) -> bool:
        """Check if plugin is initialized"""
        return self._initialized
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get plugin status information.
        
        Returns:
            Status dictionary with plugin state
        """
        return {
            'name': self.metadata.name,
            'version': self.metadata.version,
            'enabled': self._enabled,
            'initialized': self._initialized,
            'config': self.config
        }
