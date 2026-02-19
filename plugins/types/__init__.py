"""
Plugin type interfaces for FastProxy
"""

from plugins.types.middleware import MiddlewarePlugin
from plugins.types.cache_backend import CacheBackendPlugin
from plugins.types.monitoring import MonitoringPlugin

__all__ = ['MiddlewarePlugin', 'CacheBackendPlugin', 'MonitoringPlugin']
