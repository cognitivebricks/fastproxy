"""
FastProxy Plugin System

Extensible plugin architecture for adding custom functionality.
"""

from plugins.base import BasePlugin, PluginMetadata, PluginConfig
from plugins.manager import PluginManager

__all__ = ['BasePlugin', 'PluginMetadata', 'PluginConfig', 'PluginManager']
