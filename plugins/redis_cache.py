"""
Redis Cache Backend Plugin

Provides Redis as an alternative cache storage backend for FastProxy.
"""

from plugins.types.cache_backend import CacheBackendPlugin
from plugins.base import PluginMetadata
from typing import Optional, Dict, Any
import json
import logging

logger = logging.getLogger(__name__)

# Redis is optional - gracefully degrade if not installed
try:
    import redis.asyncio as redis
    REDIS_AVAILABLE = True
except ImportError:
    REDIS_AVAILABLE = False
    logger.warning("redis package not installed. Install with: pip install redis")


class RedisCachePlugin(CacheBackendPlugin):
    """
    Redis cache backend plugin for FastProxy.
    
    Provides distributed, high-performance caching using Redis.
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.redis_client: Optional[redis.Redis] = None
        self._stats = {
            'hits': 0,
            'misses': 0,
            'sets': 0,
            'deletes': 0
        }
    
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="redis_cache",
            version="1.0.0",
            description="Redis cache backend for distributed caching",
            author="FastProxy Team",
            license="MIT",
            homepage="https://github.com/fastproxy/plugins",
            dependencies=[],
            min_fastproxy_version="1.0.0"
        )
    
    async def on_startup(self, app):
        """Initialize Redis connection"""
        if not REDIS_AVAILABLE:
            self.logger.error("Redis package not available. Please install: pip install redis")
            self.disable()
            return
        
        try:
            host = self.config.get('host', 'localhost')
            port = self.config.get('port', 6379)
            db = self.config.get('db', 0)
            password = self.config.get('password')
            
            self.redis_client = redis.Redis(
                host=host,
                port=port,
                db=db,
                password=password,
                decode_responses=False
            )
            
            # Test connection
            await self.redis_client.ping()
            
            self.logger.info(f"✅ Connected to Redis at {host}:{port} db={db}")
            await super().on_startup(app)
            
        except Exception as e:
            self.logger.error(f"Failed to connect to Redis: {e}", exc_info=True)
            self.disable()
    
    async def on_shutdown(self, app):
        """Close Redis connection"""
        if self.redis_client:
            try:
                await self.redis_client.close()
                self.logger.info("Redis connection closed")
            except Exception as e:
                self.logger.error(f"Error closing Redis connection: {e}")
        
        await super().on_shutdown(app)
    
    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached item from Redis.
        
        Args:
            key: Cache key
            
        Returns:
            Cached data dict or None if not found
        """
        if not self.redis_client or not self.is_enabled:
            return None
        
        try:
            data = await self.redis_client.get(key)
            if data:
                self._stats['hits'] += 1
                return json.loads(data)
            else:
                self._stats['misses'] += 1
                return None
        except Exception as e:
            self.logger.error(f"Redis GET error for key '{key}': {e}")
            self._stats['misses'] += 1
            return None
    
    async def set(self, key: str, value: Dict[str, Any], ttl: int = 300):
        """
        Store item in Redis cache.
        
        Args:
            key: Cache key
            value: Data to cache
            ttl: Time to live in seconds
        """
        if not self.redis_client or not self.is_enabled:
            return
        
        try:
            await self.redis_client.setex(
                key,
                ttl,
                json.dumps(value)
            )
            self._stats['sets'] += 1
        except Exception as e:
            self.logger.error(f"Redis SET error for key '{key}': {e}")
    
    async def delete(self, key: str):
        """
        Delete cached item from Redis.
        
        Args:
            key: Cache key
        """
        if not self.redis_client or not self.is_enabled:
            return
        
        try:
            await self.redis_client.delete(key)
            self._stats['deletes'] += 1
        except Exception as e:
            self.logger.error(f"Redis DELETE error for key '{key}': {e}")
    
    async def clear(self):
        """Clear entire Redis cache database"""
        if not self.redis_client or not self.is_enabled:
            return
        
        try:
            await self.redis_client.flushdb()
            self.logger.info("Redis cache cleared")
        except Exception as e:
            self.logger.error(f"Redis CLEAR error: {e}")
    
    async def stats(self) -> Dict[str, Any]:
        """
        Return Redis cache statistics.
        
        Returns:
            {"hits": 100, "misses": 20, "size": 50, ...}
        """
        if not self.redis_client or not self.is_enabled:
            return {
                'backend': 'redis',
                'status': 'disabled',
                'hits': 0,
                'misses': 0
            }
        
        try:
            info = await self.redis_client.info()
            dbsize = await self.redis_client.dbsize()
            
            return {
                'backend': 'redis',
                'status': 'connected',
                'keys': dbsize,
                'memory_used': info.get('used_memory_human', 'N/A'),
                'hits': self._stats['hits'],
                'misses': self._stats['misses'],
                'sets': self._stats['sets'],
                'deletes': self._stats['deletes'],
                'keyspace_hits': info.get('keyspace_hits', 0),
                'keyspace_misses': info.get('keyspace_misses', 0),
                'connected_clients': info.get('connected_clients', 0),
                'uptime_seconds': info.get('uptime_in_seconds', 0)
            }
        except Exception as e:
            self.logger.error(f"Error getting Redis stats: {e}")
            return {
                'backend': 'redis',
                'status': 'error',
                'error': str(e)
            }
