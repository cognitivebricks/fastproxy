"""
Cache models and data structures
"""
from dataclasses import dataclass
from typing import Dict, Optional
from datetime import datetime, timedelta


@dataclass
class CachedResponse:
    """Represents a cached HTTP response"""
    content: bytes
    status_code: int
    headers: Dict[str, str]
    media_type: Optional[str]
    cached_at: datetime
    ttl: int  # Time to live in seconds
    
    def is_expired(self) -> bool:
        """Check if cached response has expired"""
        expiry_time = self.cached_at + timedelta(seconds=self.ttl)
        return datetime.now() > expiry_time
    
    def age(self) -> int:
        """Get age of cached response in seconds"""
        return int((datetime.now() - self.cached_at).total_seconds())


@dataclass
class CacheStats:
    """Cache statistics"""
    hits: int = 0
    misses: int = 0
    bypasses: int = 0
    size: int = 0
    evictions: int = 0
    
    @property
    def total_requests(self) -> int:
        return self.hits + self.misses + self.bypasses
    
    @property
    def hit_rate(self) -> float:
        """Calculate cache hit rate as percentage"""
        total = self.hits + self.misses
        if total == 0:
            return 0.0
        return (self.hits / total) * 100
