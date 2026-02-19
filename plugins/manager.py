"""
Plugin Manager for FastProxy

Manages plugin discovery, loading, and lifecycle.
"""

import importlib
import inspect
import sys
from pathlib import Path
from typing import Dict, List, Type, Optional
import logging

from plugins.base import BasePlugin, PluginMetadata

logger = logging.getLogger(__name__)


class PluginManager:
    """
    Manages plugin discovery, loading, and lifecycle.
    """
    
    def __init__(self, plugins_dir: str = "plugins"):
        """
        Initialize plugin manager.
        
        Args:
            plugins_dir: Directory containing plugins
        """
        self.plugins_dir = Path(plugins_dir)
        self.plugins: Dict[str, BasePlugin] = {}
        self.plugin_types: Dict[str, List[BasePlugin]] = {}
        self.plugin_classes: Dict[str, Type[BasePlugin]] = {}
        
        logger.info(f"Plugin manager initialized: {self.plugins_dir}")
    
    def discover_plugins(self) -> List[Type[BasePlugin]]:
        """
        Discover all plugins in plugins directory.
        
        Returns:
            List of plugin classes
        """
        discovered = []
        
        if not self.plugins_dir.exists():
            logger.warning(f"Plugins directory not found: {self.plugins_dir}")
            self.plugins_dir.mkdir(parents=True, exist_ok=True)
            return discovered
        
        # Add plugins dir to sys.path
        if str(self.plugins_dir.parent) not in sys.path:
            sys.path.insert(0, str(self.plugins_dir.parent))
        
        # Search for plugin files
        for plugin_file in self.plugins_dir.rglob("*.py"):
            if plugin_file.name.startswith("_"):
                continue
            if plugin_file.name in ["base.py", "manager.py"]:
                continue
            if "types" in str(plugin_file):
                continue
            
            try:
                # Import module
                module_path = plugin_file.relative_to(self.plugins_dir.parent)
                module_name = str(module_path.with_suffix("")).replace("/", ".").replace("\\", ".")
                
                module = importlib.import_module(module_name)
                
                # Find plugin classes
                for name, obj in inspect.getmembers(module, inspect.isclass):
                    if (issubclass(obj, BasePlugin) and 
                        obj is not BasePlugin and 
                        not inspect.isabstract(obj) and
                        obj.__module__ == module_name):
                        discovered.append(obj)
                        self.plugin_classes[name] = obj
                        logger.info(f"Discovered plugin: {name} from {module_name}")
            
            except Exception as e:
                logger.error(f"Error loading plugin from {plugin_file}: {e}", exc_info=True)
        
        logger.info(f"Discovered {len(discovered)} plugins")
        return discovered
    
    async def load_plugin(self, plugin_class: Type[BasePlugin], config: Dict = None) -> Optional[BasePlugin]:
        """
        Load and initialize a plugin.
        
        Args:
            plugin_class: Plugin class to instantiate
            config: Plugin configuration
            
        Returns:
            Initialized plugin instance or None on error
        """
        try:
            plugin = plugin_class(config=config)
            plugin_name = plugin.metadata.name
            
            # Check if already loaded
            if plugin_name in self.plugins:
                logger.warning(f"Plugin '{plugin_name}' already loaded, skipping")
                return self.plugins[plugin_name]
            
            # Call on_load hook
            await plugin.on_load()
            
            # Register plugin
            self.plugins[plugin_name] = plugin
            
            # Track by type
            plugin_type = plugin.__class__.__bases__[0].__name__ if plugin.__class__.__bases__ else "BasePlugin"
            if plugin_type not in self.plugin_types:
                self.plugin_types[plugin_type] = []
            self.plugin_types[plugin_type].append(plugin)
            
            logger.info(f"✅ Loaded plugin: {plugin_name} v{plugin.metadata.version}")
            return plugin
        
        except Exception as e:
            logger.error(f"Failed to load plugin {plugin_class.__name__}: {e}", exc_info=True)
            return None
    
    def get_plugin(self, name: str) -> Optional[BasePlugin]:
        """
        Get plugin by name.
        
        Args:
            name: Plugin name
            
        Returns:
            Plugin instance or None if not found
        """
        return self.plugins.get(name)
    
    def get_plugins_by_type(self, plugin_type: str) -> List[BasePlugin]:
        """
        Get all plugins of a specific type.
        
        Args:
            plugin_type: Plugin type name (e.g., "MiddlewarePlugin")
            
        Returns:
            List of plugin instances
        """
        return self.plugin_types.get(plugin_type, [])
    
    def list_plugins(self) -> List[Dict[str, Any]]:
        """
        List all loaded plugins.
        
        Returns:
            List of plugin metadata and status
        """
        return [
            {
                **plugin.metadata.dict(),
                'enabled': plugin.is_enabled,
                'initialized': plugin.is_initialized
            }
            for plugin in self.plugins.values()
        ]
    
    async def startup_plugins(self, app):
        """
        Call on_startup for all enabled plugins.
        
        Args:
            app: FastAPI application instance
        """
        for plugin in self.plugins.values():
            if plugin.is_enabled:
                try:
                    await plugin.on_startup(app)
                    logger.info(f"Started plugin: {plugin.metadata.name}")
                except Exception as e:
                    logger.error(f"Error starting plugin {plugin.metadata.name}: {e}", exc_info=True)
    
    async def shutdown_plugins(self, app):
        """
        Call on_shutdown for all plugins.
        
        Args:
            app: FastAPI application instance
        """
        for plugin in self.plugins.values():
            try:
                await plugin.on_shutdown(app)
                logger.info(f"Shutdown plugin: {plugin.metadata.name}")
            except Exception as e:
                logger.error(f"Error shutting down plugin {plugin.metadata.name}: {e}", exc_info=True)
    
    async def reload_plugin(self, name: str) -> bool:
        """
        Reload a plugin (hot-reload).
        
        Args:
            name: Plugin name
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if name not in self.plugins:
                logger.error(f"Plugin '{name}' not found")
                return False
            
            plugin = self.plugins[name]
            config = plugin.config
            plugin_class = plugin.__class__
            
            # Shutdown old plugin
            await plugin.on_shutdown(None)
            
            # Reload module
            module = inspect.getmodule(plugin_class)
            if module:
                importlib.reload(module)
            
            # Remove old plugin
            del self.plugins[name]
            
            # Load new version
            new_plugin = await self.load_plugin(plugin_class, config)
            
            if new_plugin:
                logger.info(f"✅ Reloaded plugin: {name}")
                return True
            else:
                logger.error(f"Failed to reload plugin: {name}")
                return False
        
        except Exception as e:
            logger.error(f"Error reloading plugin {name}: {e}", exc_info=True)
            return False
    
    def enable_plugin(self, name: str) -> bool:
        """
        Enable a plugin.
        
        Args:
            name: Plugin name
            
        Returns:
            True if successful, False otherwise
        """
        plugin = self.get_plugin(name)
        if plugin:
            plugin.enable()
            return True
        return False
    
    def disable_plugin(self, name: str) -> bool:
        """
        Disable a plugin.
        
        Args:
            name: Plugin name
            
        Returns:
            True if successful, False otherwise
        """
        plugin = self.get_plugin(name)
        if plugin:
            plugin.disable()
            return True
        return False
