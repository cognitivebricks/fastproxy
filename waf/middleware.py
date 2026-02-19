"""
WAF Middleware for FastAPI
"""
import logging
from typing import List, Set
from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from waf.engine import WAFRule
from waf.models import WAFStats, Action

logger = logging.getLogger(__name__)


class WAFMiddleware(BaseHTTPMiddleware):
    """Middleware to protect against web attacks"""
    
    def __init__(
        self,
        app,
        rules: List[WAFRule],
        mode: str = "block",
        whitelist_ips: Set[str] = None
    ):
        """
        Initialize WAF middleware
        
        Args:
            app: FastAPI application
            rules: List of WAF rules to apply
            mode: Operating mode (block, log, off)
            whitelist_ips: Set of IPs to bypass WAF
        """
        super().__init__(app)
        self.rules = rules
        self.mode = mode.lower()
        self.whitelist_ips = whitelist_ips or set()
        self.stats = WAFStats()
        
        enabled_rules = [r.name for r in rules if r.enabled]
        logger.info(
            f"WAFMiddleware initialized: mode={self.mode}, "
            f"rules={len(enabled_rules)}, whitelist_ips={len(self.whitelist_ips)}"
        )
        if enabled_rules:
            logger.info(f"Enabled WAF rules: {', '.join(enabled_rules)}")
    
    async def dispatch(self, request: Request, call_next):
        """Process request through WAF"""
        # Skip if WAF is off
        if self.mode == "off":
            return await call_next(request)
        
        # Check IP whitelist
        client_ip = request.client.host if request.client else "unknown"
        if client_ip in self.whitelist_ips:
            logger.debug(f"WAF bypassed for whitelisted IP: {client_ip}")
            response = await call_next(request)
            response.headers["X-WAF-Status"] = "WHITELISTED"
            return response
        
        self.stats.requests_checked += 1
        
        # Run all enabled rules
        violations = []
        for rule in self.rules:
            if not rule.enabled:
                continue
            
            try:
                result = await rule.check(request)
                if result and result.blocked:
                    violations.append(result)
                    
                    # Update stats based on rule type
                    if "SQL" in rule.name.upper():
                        self.stats.sql_injection_attempts += 1
                    elif "XSS" in rule.name.upper():
                        self.stats.xss_attempts += 1
                    
                    # Log violation
                    logger.warning(
                        f"WAF violation detected: {result.rule_name} | "
                        f"Severity: {result.severity.value} | "
                        f"IP: {client_ip} | "
                        f"URL: {request.url} | "
                        f"Location: {result.location} | "
                        f"Pattern: {result.matched_pattern}"
                    )
                    
                    # Block immediately in block mode
                    if self.mode == "block":
                        self.stats.attacks_blocked += 1
                        return self._block_response(client_ip, violations)
                    else:
                        # Log mode - just log and continue
                        self.stats.attacks_logged += 1
            
            except Exception as e:
                logger.error(f"Error in WAF rule {rule.name}: {e}")
        
        # No violations or in log mode - allow request
        response = await call_next(request)
        
        if violations:
            response.headers["X-WAF-Status"] = "LOGGED"
        else:
            response.headers["X-WAF-Status"] = "PASS"
        
        return response
    
    def _block_response(self, client_ip: str, violations: list) -> JSONResponse:
        """Return block response"""
        violation_details = [v.to_dict() for v in violations]
        
        return JSONResponse(
            status_code=403,
            content={
                "error": "Forbidden",
                "message": "Request blocked by Web Application Firewall",
                "violations": violation_details,
                "support": "If you believe this is a mistake, contact support"
            },
            headers={
                "X-WAF-Status": "BLOCKED",
                "X-Content-Type-Options": "nosniff"
            }
        )
