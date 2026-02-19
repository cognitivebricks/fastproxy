"""
Cache backend plugin interface for alternative cache storage.
"""

from plugins.base import BasePlugin
from typing import Optional, Dict, Any


class CacheBackendPlugin(BasePlugin):
    """
    Plugin that provides alternative cache storage backends.
    
    Example use cases:
    - Redis cache backend
    - Memcached backend
    - DynamoDB cache
    - Distributed cache
    """
    
    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached item.
        
        Args:
            key: Cache key
            
        Returns:
            Cached data dict or None if not found
        """
        pass
    
    async def set(self, key: str, value: Dict[str, Any], ttl: int = 300):
        """
        Store item in cache.
        
        Args:
            key: Cache key
            value: Data to cache
            ttl: Time to live in seconds
        """
        pass
    
    async def delete(self, key: str):
        """
        Delete cached item.
        
        Args:
            key: Cache key
        """
        pass
    
    async def clear(self):
        """Clear entire cache"""
        pass
    
    async def stats(self) -> Dict[str, Any]:
        """
        Return cache statistics.
        
        Returns:
            {"hits": 100, "misses": 20, "size": 50, ...}
        """
        return {
            'hits': 0,
            'misses': 0,
            'size': 0,
            'backend': self.metadata.name
        }
