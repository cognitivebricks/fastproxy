"""
Monitoring plugin interface for metrics collection.
"""

from plugins.base import BasePlugin
from typing import Dict, Any
from starlette.requests import Request
from starlette.responses import Response


class MonitoringPlugin(BasePlugin):
    """
    Plugin for monitoring and metrics collection.
    
    Example use cases:
    - Prometheus metrics exporter
    - DataDog APM integration
    - New Relic integration
    - Custom metrics collection
    - Performance profiling
    """
    
    async def on_request_start(self, request: Request):
        """
        Called when request processing starts.
        
        Args:
            request: HTTP request
        """
        pass
    
    async def on_request_end(self, request: Request, response: Response, duration_ms: float):
        """
        Called when request processing completes.
        
        Args:
            request: HTTP request
            response: HTTP response
            duration_ms: Request duration in milliseconds
        """
        pass
    
    async def on_cache_hit(self, key: str):
        """
        Called when cache hit occurs.
        
        Args:
            key: Cache key
        """
        pass
    
    async def on_cache_miss(self, key: str):
        """
        Called when cache miss occurs.
        
        Args:
            key: Cache key
        """
        pass
    
    async def on_waf_block(self, request: Request, rule_name: str):
        """
        Called when WAF blocks a request.
        
        Args:
            request: HTTP request
            rule_name: WAF rule that triggered
        """
        pass
    
    async def get_metrics(self) -> Dict[str, Any]:
        """
        Return current metrics.
        
        Returns:
            {"requests_total": 1000, "errors_total": 10, ...}
        """
        return {}
