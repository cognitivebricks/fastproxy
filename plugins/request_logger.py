"""
Request Logger Plugin

Logs detailed request information for debugging and monitoring.
"""

from plugins.types.middleware import MiddlewarePlugin
from plugins.base import PluginMetadata
from starlette.requests import Request
from starlette.responses import Response
from typing import Optional, Dict, Any
import time


class RequestLoggerPlugin(MiddlewarePlugin):
    """
    Log detailed request information.
    
    Logs:
    - Request method, path, client IP
    - Response status code, duration
    - Request/response headers (if configured)
    """
    
    def __init__(self, config: Dict = None):
        super().__init__(config)
        self.log_headers = self.config.get('log_headers', False)
        self.log_body = self.config.get('log_body', False)
        self._request_count = 0
    
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="request_logger",
            version="1.0.0",
            description="Detailed request logging for debugging",
            author="FastProxy Team",
            license="MIT",
            dependencies=[]
        )
    
    @property
    def priority(self) -> int:
        return 95  # Run late (before audit)
    
    async def before_request(self, request: Request) -> Optional[Response]:
        """Log incoming request details"""
        request.state.plugin_start_time = time.time()
        self._request_count += 1
        
        client_ip = request.client.host if request.client else 'unknown'
        
        self.logger.info(
            f"→ Request #{self._request_count}: {request.method} {request.url.path} from {client_ip}"
        )
        
        if self.log_headers:
            self.logger.debug(f"   Headers: {dict(request.headers)}")
        
        return None
    
    async def after_request(self, request: Request, response: Response) -> Response:
        """Log response details"""
        duration = (time.time() - request.state.plugin_start_time) * 1000
        
        self.logger.info(
            f"← Response: {request.method} {request.url.path} "
            f"→ {response.status_code} ({duration:.2f}ms)"
        )
        
        if self.log_headers:
            self.logger.debug(f"   Headers: {dict(response.headers)}")
        
        return response
    
    async def on_error(self, request: Request, error: Exception) -> Optional[Response]:
        """Log error details"""
        self.logger.error(
            f"✗ Error: {request.method} {request.url.path} → {type(error).__name__}: {error}"
        )
        return None
    
    def get_stats(self) -> Dict:
        """Get plugin statistics"""
        return {
            'total_requests': self._request_count
        }
