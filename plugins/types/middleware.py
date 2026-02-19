"""
Middleware plugin interface for request/response processing.
"""

from plugins.base import BasePlugin
from starlette.requests import Request
from starlette.responses import Response
from typing import Optional


class MiddlewarePlugin(BasePlugin):
    """
    Plugin that processes HTTP requests/responses.
    
    Example use cases:
    - Custom authentication
    - Request/response transformation
    - Custom logging
    - Rate limiting
    - Request filtering
    """
    
    @property
    def priority(self) -> int:
        """
        Middleware execution priority (lower = earlier).
        Default: 100
        
        Built-in middleware priorities:
        - WAF: 10 (earliest)
        - Cache: 20
        - Auth: 30
        - Audit: 90
        - Custom plugins: 100 (default)
        """
        return 100
    
    async def before_request(self, request: Request) -> Optional[Response]:
        """
        Called before request is forwarded to backend.
        
        Args:
            request: Incoming HTTP request
            
        Returns:
            None to continue processing
            Response to short-circuit and return immediately
        """
        pass
    
    async def after_request(self, request: Request, response: Response) -> Response:
        """
        Called after response is received from backend.
        
        Args:
            request: Original HTTP request
            response: Response from backend
            
        Returns:
            Modified or original response
        """
        return response
    
    async def on_error(self, request: Request, error: Exception) -> Optional[Response]:
        """
        Called when an error occurs during request processing.
        
        Args:
            request: Original HTTP request
            error: Exception that occurred
            
        Returns:
            None to use default error handling
            Response to override default error response
        """
        return None
