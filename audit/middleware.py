"""
Audit Middleware - Intercepts requests for audit logging
"""
import time
import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger(__name__)


class AuditMiddleware(BaseHTTPMiddleware):
    """
    Middleware to audit log all requests
    
    Logs all requests to audit database.
    Optionally logs errors and slow requests to log file for real-time monitoring.
    """
    
    def __init__(self, app, audit_config: dict = None):
        """
        Initialize audit middleware with optional file logging config
        
        Args:
            app: FastAPI application
            audit_config: Configuration for audit file logging
        """
        super().__init__(app)
        self.audit_config = audit_config or {}
        self.file_logging_enabled = self.audit_config.get('enabled', False)
        self.log_errors = self.audit_config.get('log_errors', True)
        self.log_slow = self.audit_config.get('log_slow_requests', True)
        self.slow_threshold = self.audit_config.get('slow_threshold_ms', 2000)
    
    def _should_log_to_file(self, status_code: int, duration_ms: float) -> tuple[bool, str]:
        """
        Determine if request should be logged to file
        
        Returns:
            (should_log, log_level) tuple
        """
        if not self.file_logging_enabled:
            return False, None
        
        # Log server errors (5xx)
        if self.log_errors and status_code >= 500:
            return True, "ERROR"
        
        # Log client errors (4xx)
        if self.log_errors and status_code >= 400:
            return True, "WARNING"
        
        # Log slow requests (even if successful)
        if self.log_slow and duration_ms >= self.slow_threshold:
            return True, "WARNING"
        
        return False, None
    
    async def dispatch(self, request: Request, call_next) -> Response:
        """
        Log all requests to audit database.
        Log errors and slow requests to file for real-time visibility.
        """
        # Skip audit logging for health checks
        if request.url.path == "/health":
            return await call_next(request)
        
        start_time = time.time()
        
        # Get client info
        client_ip = request.client.host if request.client else "unknown"
        user_agent = request.headers.get("user-agent", "unknown")
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate duration
            duration = (time.time() - start_time) * 1000  # ms
            
            # Log to audit database (always)
            if hasattr(request.app.state, 'audit_logger'):
                request.app.state.audit_logger.log_request(
                    client_ip=client_ip,
                    method=request.method,
                    path=request.url.path,
                    status_code=response.status_code,
                    duration_ms=duration,
                    user_agent=user_agent
                )
            
            # Optionally log errors/slow requests to file for real-time monitoring
            should_log, log_level = self._should_log_to_file(response.status_code, duration)
            if should_log:
                log_msg = (
                    f"HTTP {response.status_code}: {client_ip} {request.method} {request.url.path} "
                    f"({duration:.0f}ms)"
                )
                if log_level == "ERROR":
                    logger.error(log_msg)
                elif log_level == "WARNING":
                    if duration >= self.slow_threshold:
                        logger.warning(f"Slow request: {log_msg}")
                    else:
                        logger.warning(log_msg)
            
            return response
            
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            
            # Log error to audit database
            if hasattr(request.app.state, 'audit_logger'):
                request.app.state.audit_logger.log_request(
                    client_ip=client_ip,
                    method=request.method,
                    path=request.url.path,
                    status_code=500,
                    duration_ms=duration,
                    user_agent=user_agent
                )
            
            # Always log exceptions to file
            logger.error(
                f"Request exception: {client_ip} {request.method} {request.url.path} - {str(e)} "
                f"({duration:.0f}ms)",
                exc_info=True
            )
            
            raise

