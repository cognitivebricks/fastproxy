"""
Cache Admin API endpoints
"""
import logging
from fastapi import APIRouter, Request, Depends, HTTPException
from pydantic import BaseModel

from security.auth import require_admin

logger = logging.getLogger(__name__)

router = APIRouter()


class CacheStatsResponse(BaseModel):
    """Cache statistics response"""
    enabled: bool
    hits: int
    misses: int
    bypasses: int
    size: int
    evictions: int
    hit_rate: float
    total_requests: int


class ClearCacheResponse(BaseModel):
    """Clear cache response"""
    success: bool
    entries_cleared: int
    message: str


@router.get("/stats", response_model=CacheStatsResponse)
async def get_cache_stats(
    request: Request,
    username: str = Depends(require_admin)
):
    """
    Get cache statistics
    
    Returns hit/miss rates, cache size, and other metrics.
    Requires admin authentication.
    """
    if not hasattr(request.app.state, 'cache'):
        raise HTTPException(status_code=503, detail="Cache not initialized")
    
    cache = request.app.state.cache
    stats = await cache.stats()
    
    return CacheStatsResponse(
        enabled=request.app.state.cache_enabled,
        hits=stats.hits,
        misses=stats.misses,
        bypasses=stats.bypasses,
        size=stats.size,
        evictions=stats.evictions,
        hit_rate=stats.hit_rate,
        total_requests=stats.total_requests
    )


@router.post("/clear", response_model=ClearCacheResponse)
async def clear_cache(
    request: Request,
    username: str = Depends(require_admin)
):
    """
    Clear all cached entries
    
    Removes all entries from cache. Use with caution in production.
    Requires admin authentication.
    """
    if not hasattr(request.app.state, 'cache'):
        raise HTTPException(status_code=503, detail="Cache not initialized")
    
    cache = request.app.state.cache
    entries_cleared = await cache.clear()
    
    # Log admin action
    client_ip = request.client.host if request.client else "unknown"
    logger.warning(f"Cache cleared by {username} from {client_ip}: {entries_cleared} entries removed")
    
    return ClearCacheResponse(
        success=True,
        entries_cleared=entries_cleared,
        message=f"Successfully cleared {entries_cleared} cache entries"
    )
