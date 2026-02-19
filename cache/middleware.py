"""
Cache middleware for FastAPI
"""
import logging
from datetime import datetime
from typing import Dict, Set
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response as StarletteResponse

from cache.backend import CacheBackend
from cache.models import CachedResponse

logger = logging.getLogger(__name__)


class CacheMiddleware(BaseHTTPMiddleware):
    """Middleware to cache HTTP responses"""
    
    # Methods that can be cached
    CACHEABLE_METHODS: Set[str] = {"GET", "HEAD"}
    
    # Status codes that can be cached
    CACHEABLE_STATUS_CODES: Set[int] = {200, 203, 204, 206, 300, 301, 404, 405, 410, 414, 501}
    
    def __init__(self, app, cache: CacheBackend, config: Dict):
        """
        Initialize cache middleware
        
        Args:
            app: FastAPI application
            cache: Cache backend instance
            config: Cache configuration from config.yaml
        """
        super().__init__(app)
        self.cache = cache
        self.enabled = config.get('enabled', True)
        self.default_ttl = config.get('default_ttl', 300)  # 5 minutes default
        self.cache_methods = set(config.get('cache_methods', ['GET', 'HEAD']))
        self.bypass_paths = set(config.get('bypass_paths', ['/admin', '/auth']))
        logger.info(
            f"CacheMiddleware initialized: enabled={self.enabled}, "
            f"default_ttl={self.default_ttl}s"
        )
    
    async def dispatch(self, request: Request, call_next):
        """Process request through cache"""
        # Skip if caching is disabled
        if not self.enabled:
            return await call_next(request)
        
        # Check if request should bypass cache
        if not self._is_cacheable_request(request):
            try:
                stats = await self.cache.stats()
                stats.bypasses += 1
            except Exception as e:
                logger.debug(f"Error updating bypass stats: {e}")
            
            response = await call_next(request)
            response.headers["X-Cache-Status"] = "BYPASS"
            return response
        
        try:
            # Generate cache key
            cache_key = self.cache.generate_key(
                method=request.method,
                url=str(request.url)
            )
            
            # Try to get from cache
            cached_response = await self.cache.get(cache_key)
            if cached_response:
                # Cache HIT
                response = Response(
                    content=cached_response.content,
                    status_code=cached_response.status_code,
                    headers=dict(cached_response.headers),
                    media_type=cached_response.media_type
                )
                response.headers["X-Cache-Status"] = "HIT"
                response.headers["Age"] = str(cached_response.age())
                logger.debug(f"Cache HIT: {request.method} {request.url.path}")
                return response
        
        except Exception as e:
            logger.error(f"Cache lookup error: {e}. Bypassing cache for this request.")
            # Fall through to forward request normally
        
        # Cache MISS or error - forward request
        logger.debug(f"Cache MISS: {request.method} {request.url.path}")
        response = await call_next(request)
        
        # Try to cache response (don't fail request if caching fails)
        try:
            if self._is_cacheable_response(response):
                await self._cache_response(cache_key, response)
                response.headers["X-Cache-Status"] = "MISS"
            else:
                response.headers["X-Cache-Status"] = "UNCACHEABLE"
        except Exception as e:
            logger.error(f"Error caching response: {e}")
            response.headers["X-Cache-Status"] = "ERROR"
        
        return response
    
    def _is_cacheable_request(self, request: Request) -> bool:
        """Check if request can be cached"""
        # Check HTTP method
        if request.method not in self.cache_methods:
            return False
        
        # Check if path should bypass cache
        path = request.url.path
        for bypass_path in self.bypass_paths:
            if path.startswith(bypass_path):
                return False
        
        # Don't cache authenticated requests (for security)
        if "Authorization" in request.headers:
            return False
        
        # Don't cache requests with cookies (might be session-specific)
        if request.headers.get("Cookie"):
            return False
        
        return True
    
    def _is_cacheable_response(self, response: StarletteResponse) -> bool:
        """Check if response can be cached"""
        # Check status code
        if response.status_code not in self.CACHEABLE_STATUS_CODES:
            return False
        
        # Check Cache-Control header
        cache_control = response.headers.get("Cache-Control", "")
        if "no-store" in cache_control or "private" in cache_control:
            return False
        
        return True
    
    async def _cache_response(self, key: str, response: StarletteResponse) -> None:
        """Store response in cache"""
        try:
            # Read response body
            body = b""
            async for chunk in response.body_iterator:
                body += chunk
            
            # Check body size (don't cache huge responses)
            if len(body) > 5 * 1024 * 1024:  # 5MB limit
                logger.debug(f"Response too large to cache: {len(body)} bytes")
                return
            
            # Get TTL from Cache-Control max-age or use default
            ttl = self._get_ttl_from_response(response)
            
            # Create cached response
            cached = CachedResponse(
                content=body,
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.media_type,
                cached_at=datetime.now(),
                ttl=ttl
            )
            
            # Store in cache
            await self.cache.set(key, cached)
            
            # Create new response with body
            # (original response body was consumed)
            new_response = Response(
                content=body,
                status_code=response.status_code,
                headers=dict(response.headers),
                media_type=response.media_type
            )
            
            # Copy attributes
            response.body = new_response.body
            response.headers.update(new_response.headers)
        
        except MemoryError as e:
            logger.error(f"Out of memory while caching response: {e}")
            raise
        except Exception as e:
            logger.error(f"Error caching response for key {key}: {e}")
            # Don't raise - cache failures shouldn't break requests
    
    def _get_ttl_from_response(self, response: StarletteResponse) -> int:
        """Extract TTL from Cache-Control header or use default"""
        cache_control = response.headers.get("Cache-Control", "")
        
        # Look for max-age directive
        for directive in cache_control.split(","):
            directive = directive.strip()
            if directive.startswith("max-age="):
                try:
                    return int(directive.split("=")[1])
                except (ValueError, IndexError):
                    pass
        
        return self.default_ttl
