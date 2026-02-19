"""
Cache backend implementations
"""
import hashlib
import logging
from abc import ABC, abstractmethod
from collections import OrderedDict
from typing import Optional, Dict
from datetime import datetime

from cache.models import CachedResponse, CacheStats

logger = logging.getLogger(__name__)


class CacheBackend(ABC):
    """Abstract base class for cache backends"""
    
    @abstractmethod
    async def get(self, key: str) -> Optional[CachedResponse]:
        """Get cached response by key"""
        pass
    
    @abstractmethod
    async def set(self, key: str, response: CachedResponse) -> None:
        """Store response in cache"""
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Delete cached response by key"""
        pass
    
    @abstractmethod
    async def clear(self) -> int:
        """Clear all cached responses"""
        pass
    
    @abstractmethod
    async def stats(self) -> CacheStats:
        """Get cache statistics"""
        pass


class MemoryCache(CacheBackend):
    """In-memory cache with LRU eviction"""
    
    def __init__(self, max_size: int = 1000):
        """
        Initialize memory cache
        
        Args:
            max_size: Maximum number of entries to store
        """
        self.max_size = max_size
        self._cache: OrderedDict[str, CachedResponse] = OrderedDict()
        self._stats = CacheStats()
        logger.info(f"MemoryCache initialized with max_size={max_size}")
    
    async def get(self, key: str) -> Optional[CachedResponse]:
        """Get cached response, removing expired entries"""
        try:
            if key not in self._cache:
                self._stats.misses += 1
                return None
            
            response = self._cache[key]
            
            # Check if expired
            if response.is_expired():
                logger.debug(f"Cache expired for key: {key}")
                await self.delete(key)
                self._stats.misses += 1
                return None
            
            # Move to end (LRU)
            self._cache.move_to_end(key)
            self._stats.hits += 1
            logger.debug(f"Cache HIT for key: {key} (age={response.age()}s)")
            return response
        
        except KeyError as e:
            logger.error(f"Cache key error for key {key}: {e}")
            self._stats.misses += 1
            return None
        except AttributeError as e:
            logger.error(f"Cache data corruption for key {key}: {e}")
            # Remove corrupted entry
            if key in self._cache:
                del self._cache[key]
            self._stats.misses += 1
            return None
        except Exception as e:
            logger.error(f"Unexpected cache get error for key {key}: {e}")
            self._stats.misses += 1
            return None
    
    async def set(self, key: str, response: CachedResponse) -> None:
        """Store response in cache with LRU eviction"""
        try:
            # Evict oldest entry if cache is full
            if len(self._cache) >= self.max_size and key not in self._cache:
                oldest_key = next(iter(self._cache))
                del self._cache[oldest_key]
                self._stats.evictions += 1
                logger.debug(f"Evicted oldest entry: {oldest_key}")
            
            self._cache[key] = response
            self._cache.move_to_end(key)
            self._stats.size = len(self._cache)
            logger.debug(f"Cache SET for key: {key} (ttl={response.ttl}s)")
        
        except MemoryError as e:
            logger.error(f"Out of memory while caching key {key}: {e}")
            # Try to free space by clearing cache
            try:
                await self.clear()
            except Exception:
                pass
            raise
        except Exception as e:
            logger.error(f"Unexpected cache set error for key {key}: {e}")
            # Don't raise - cache failures shouldn't break the app
    
    async def delete(self, key: str) -> bool:
        """Delete cached response"""
        try:
            if key in self._cache:
                del self._cache[key]
                self._stats.size = len(self._cache)
                logger.debug(f"Cache DELETE for key: {key}")
                return True
            return False
        except Exception as e:
            logger.error(f"Error deleting cache key {key}: {e}")
            return False
    
    async def clear(self) -> int:
        """Clear all cached responses"""
        try:
            count = len(self._cache)
            self._cache.clear()
            self._stats.size = 0
            logger.info(f"Cache cleared: {count} entries removed")
            return count
        except Exception as e:
            logger.error(f"Error clearing cache: {e}")
            return 0
    
    async def stats(self) -> CacheStats:
        """Get cache statistics"""
        try:
            self._stats.size = len(self._cache)
            return self._stats
        except Exception as e:
            logger.error(f"Error getting cache stats: {e}")
            # Return empty stats instead of crashing
            return CacheStats()
    
    def generate_key(self, method: str, url: str, vary_headers: Dict[str, str] = None) -> str:
        """
        Generate cache key from request components
        
        Args:
            method: HTTP method
            url: Full URL including query string
            vary_headers: Headers that affect caching (e.g., Accept-Encoding)
        
        Returns:
            Cache key (hex string)
        """
        key_parts = [method.upper(), url]
        
        if vary_headers:
            for header_name in sorted(vary_headers.keys()):
                key_parts.append(f"{header_name}:{vary_headers[header_name]}")
        
        key_string = "|".join(key_parts)
        return hashlib.sha256(key_string.encode()).hexdigest()
