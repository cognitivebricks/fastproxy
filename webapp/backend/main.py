"""
FastProxy Management API Backend
Provides REST API endpoints for managing the FastProxy service
"""
from fastapi import FastAPI, HTTPException, Depends, status, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
import uvicorn
import os
import sys
import yaml
import json
from pathlib import Path

# Rate limiting
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Add parent directory to path to import FastProxy modules
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Import authentication modules
from security.api_keys import APIKeyManager, APIKeyCreate as APIKeyCreateModel
from security.jwt_auth import generate_token, verify_token as jwt_verify_token
from security.auth import verify_admin_credentials
from fastapi.security import HTTPBasic
from fastapi.security.http import HTTPBasicCredentials

# Import login tracker for account lockout
from auth_tracker import login_tracker

# Import password policy
from password_policy import PasswordPolicy

# Import certificate manager
from certificate_manager import cert_manager

# Import plugin manager (will be available from FastProxy main app state)
import httpx

# Initialize rate limiter
limiter = Limiter(key_func=get_remote_address, default_limits=["100/minute"])

app = FastAPI(
    title="FastProxy Management API",
    description="API for managing FastProxy configuration and monitoring",
    version="1.0.0"
)

# Add rate limiter to app state
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS middleware configuration (SECURITY: Specific methods and headers only)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",      # Frontend dev server (direct)
        "http://localhost:5173",      # Alternative dev port
        "http://localhost:8000",      # FastProxy reverse proxy
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],  # ✅ Specific methods only
    allow_headers=["Authorization", "Content-Type", "Accept"],   # ✅ Specific headers only
)

# Security headers middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    """Add security headers to all responses"""
    response = await call_next(request)
    
    # Prevent MIME type sniffing
    response.headers["X-Content-Type-Options"] = "nosniff"
    
    # Prevent clickjacking
    response.headers["X-Frame-Options"] = "DENY"
    
    # XSS protection
    response.headers["X-XSS-Protection"] = "1; mode=block"
    
    # HSTS (HTTP Strict Transport Security) - only in production
    if os.getenv("NODE_ENV") == "production":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    
    # Content Security Policy
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data: https:; "
        "font-src 'self' data:;"
    )
    
    # Referrer Policy
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    
    # Permissions Policy (formerly Feature-Policy)
    response.headers["Permissions-Policy"] = (
        "geolocation=(), "
        "microphone=(), "
        "camera=()"
    )
    
    return response

# Security
security = HTTPBearer(auto_error=False)

# Configuration paths
CONFIG_PATH = Path(__file__).parent.parent.parent / "config.yaml"
API_KEYS_DB = Path(__file__).parent.parent.parent / "security" / "api_keys.db"

# Initialize API Key Manager
api_key_manager = APIKeyManager(db_path=str(API_KEYS_DB))

# Pydantic Models
class RouteConfig(BaseModel):
    """Proxy route configuration"""
    path: str = Field(..., description="Route path pattern")
    target: str = Field(..., description="Target backend URL")
    methods: Optional[List[str]] = Field(default=["GET", "POST", "PUT", "DELETE"], description="Allowed HTTP methods")
    auth_required: bool = Field(default=False, description="Whether authentication is required")
    rate_limit: Optional[int] = Field(default=None, description="Rate limit per minute")

class ProxyStats(BaseModel):
    """Proxy statistics"""
    total_requests: int
    active_routes: int
    uptime: str
    last_updated: datetime

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    timestamp: datetime
    version: str

class ConfigUpdateRequest(BaseModel):
    """Configuration update request"""
    config: Dict[str, Any]

class ApiKeyCreate(BaseModel):
    """API key creation request"""
    name: str = Field(..., description="Name/description for the API key")
    permissions: List[str] = Field(default=["read"], description="List of permissions")
    expires_in_days: Optional[int] = Field(default=None, description="Number of days until expiration")

class ApiKeyResponse(BaseModel):
    """API key response"""
    key: str
    name: str
    created_at: datetime
    expires_at: Optional[datetime]

# Helper Functions
def load_config() -> dict:
    """Load FastProxy configuration"""
    try:
        with open(CONFIG_PATH, 'r') as f:
            return yaml.safe_load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to load configuration: {str(e)}")

def save_config(config: dict) -> None:
    """Save FastProxy configuration"""
    try:
        with open(CONFIG_PATH, 'w') as f:
            yaml.dump(config, f, default_flow_style=False, sort_keys=False)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save configuration: {str(e)}")

async def require_auth(credentials: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    """
    Verify JWT token for authentication.
    Raises 401 if token is invalid or missing.
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        # Verify JWT token
        username = jwt_verify_token(credentials.credentials, token_type="access")
        return username
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid authentication token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )

# API Endpoints

# ==============================================================================
# Authentication Endpoints
# ==============================================================================
class LoginRequest(BaseModel):
    """Login request"""
    username: str
    password: str

class LoginResponse(BaseModel):
    """Login response"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    username: str

@app.post("/api/auth/login", response_model=LoginResponse)
@limiter.limit("5/minute")  # ✅ Rate limit: 5 attempts per minute per IP
async def login(request: Request, login_req: LoginRequest):
    """
    Authenticate user and return JWT tokens.
    Uses same credentials as FastProxy admin.
    
    Security Features:
    - Rate limiting: 5 attempts per minute per IP
    - Account lockout: 10 failed attempts in 10 minutes = 30 minute lockout
    - Failed attempt tracking and logging
    """
    # Check if account is locked
    if login_tracker.is_locked(login_req.username):
        time_remaining = login_tracker.get_lockout_time_remaining(login_req.username)
        minutes_remaining = time_remaining // 60
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Account temporarily locked due to multiple failed login attempts. "
                   f"Try again in {minutes_remaining} minutes ({time_remaining} seconds).",
            headers={"Retry-After": str(time_remaining)},
        )
    
    # Verify credentials using FastProxy's admin auth
    basic_creds = HTTPBasicCredentials(username=login_req.username, password=login_req.password)
    
    if not verify_admin_credentials(basic_creds):
        # Record failed attempt
        login_tracker.record_failure(login_req.username)
        
        # Get remaining attempts before lockout
        attempt_count = login_tracker.get_attempt_count(login_req.username)
        remaining = 10 - attempt_count
        
        # Build error message
        detail = "Invalid username or password"
        if remaining <= 3 and remaining > 0:
            detail += f". {remaining} attempts remaining before account lockout."
        elif remaining == 0:
            detail += ". Account has been locked for 30 minutes."
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=detail,
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Successful login - clear failed attempts
    login_tracker.clear_attempts(login_req.username)
    
    # Generate JWT tokens
    access_token = generate_token(login_req.username, token_type="access", expires_delta=timedelta(hours=1))
    refresh_token = generate_token(login_req.username, token_type="refresh", expires_delta=timedelta(days=7))
    
    return LoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        username=login_req.username
    )

@app.post("/api/auth/refresh", response_model=LoginResponse)
async def refresh_token(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Refresh access token using refresh token"""
    try:
        # Verify refresh token
        username = jwt_verify_token(credentials.credentials, token_type="refresh")
        
        # Generate new tokens
        access_token = generate_token(username, token_type="access", expires_delta=timedelta(hours=1))
        refresh_token = generate_token(username, token_type="refresh", expires_delta=timedelta(days=7))
        
        return LoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            username=username
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid refresh token: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )

# ==============================================================================
# Password Policy Endpoints
# ==============================================================================
class PasswordCheckRequest(BaseModel):
    """Password strength check request"""
    password: str
    username: Optional[str] = None

class PasswordCheckResponse(BaseModel):
    """Password strength check response"""
    is_valid: bool
    strength: str
    errors: List[str]
    requirements: dict

@app.post("/api/auth/check-password", response_model=PasswordCheckResponse)
async def check_password_strength(request: PasswordCheckRequest):
    """
    Check password strength without authentication (for registration/password reset).
    Returns validation status, strength level, and detailed requirements.
    """
    # Validate password
    is_valid, error_msg = PasswordPolicy.validate(request.password, request.username)
    
    # Get strength
    strength = PasswordPolicy.get_strength(request.password)
    
    # Get requirements
    requirements = PasswordPolicy.get_requirements()
    
    # Build errors list
    errors = [error_msg] if not is_valid else []
    
    return PasswordCheckResponse(
        is_valid=is_valid,
        strength=strength,
        errors=errors,
        requirements=requirements
    )

class ChangePasswordRequest(BaseModel):
    """Change password request"""
    current_password: str
    new_password: str

@app.post("/api/auth/change-password")
async def change_password(
    request: ChangePasswordRequest,
    username: str = Depends(require_auth)
):
    """
    Change user password (future implementation).
    Currently returns not implemented - requires password storage system.
    """
    # Validate new password
    is_valid, error_msg = PasswordPolicy.validate(request.new_password, username)
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )
    
    # TODO: Implement actual password change
    # This requires integrating with FastProxy's user management system
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Password change not yet implemented. Currently using environment-based credentials."
    )

# ==============================================================================
# Health Check Endpoints (Public)
# ==============================================================================
@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "version": "1.0.0"
    }

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "version": "1.0.0"
    }

@app.get("/api/config")
async def get_config(username: str = Depends(require_auth)):
    """Get current FastProxy configuration"""
    config = load_config()
    return {"config": config}

@app.put("/api/config")
async def update_config(
    request: ConfigUpdateRequest,
    username: str = Depends(require_auth)
):
    """Update FastProxy configuration"""
    try:
        save_config(request.config)
        return {
            "status": "success",
            "message": "Configuration updated successfully",
            "timestamp": datetime.now()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/routes")
async def get_routes(username: str = Depends(require_auth)):
    """Get all configured proxy routes"""
    config = load_config()
    routes = config.get('routes', [])
    return {"routes": routes}

@app.post("/api/routes")
async def add_route(
    route: RouteConfig,
    username: str = Depends(require_auth)
):
    """Add a new proxy route"""
    config = load_config()
    if 'routes' not in config:
        config['routes'] = []
    
    # Check for duplicate path
    if any(r.get('path') == route.path for r in config['routes']):
        raise HTTPException(status_code=400, detail="Route path already exists")
    
    config['routes'].append(route.dict())
    save_config(config)
    
    return {
        "status": "success",
        "message": "Route added successfully",
        "route": route
    }

@app.delete("/api/routes/{path:path}")
async def delete_route(
    path: str,
    username: str = Depends(require_auth)
):
    """Delete a proxy route"""
    config = load_config()
    routes = config.get('routes', [])
    
    # Find and remove the route
    updated_routes = [r for r in routes if r.get('path') != f"/{path}"]
    
    if len(updated_routes) == len(routes):
        raise HTTPException(status_code=404, detail="Route not found")
    
    config['routes'] = updated_routes
    save_config(config)
    
    return {
        "status": "success",
        "message": "Route deleted successfully"
    }

@app.get("/api/stats")
async def get_stats(username: str = Depends(require_auth)):
    """Get proxy statistics"""
    config = load_config()
    routes = config.get('routes', [])
    
    # TODO: Implement actual statistics collection
    return {
        "total_requests": 0,
        "active_routes": len(routes),
        "uptime": "N/A",
        "last_updated": datetime.now()
    }

@app.post("/api/keys")
async def create_api_key(
    request: ApiKeyCreate,
    username: str = Depends(require_auth)
):
    """Create a new API key"""
    try:
        # Use APIKeyManager to create key
        key_response = api_key_manager.generate_key(
            name=request.name,
            description=getattr(request, 'permissions', None)
        )
        
        return {
            "key": key_response.api_key,
            "key_id": key_response.key_id,
            "name": key_response.name,
            "key_prefix": key_response.key_prefix,
            "created_at": key_response.created_at,
            "warning": key_response.warning
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create API key: {str(e)}")

@app.get("/api/keys")
async def list_api_keys(username: str = Depends(require_auth)):
    """List all API keys (without revealing the actual keys)"""
    try:
        keys = api_key_manager.list_keys()
        return {
            "keys": [
                {
                    "key_id": key.key_id,
                    "name": key.name,
                    "key_prefix": key.key_prefix,
                    "created_at": key.created_at.isoformat(),
                    "last_used": key.last_used.isoformat() if key.last_used else None,
                    "is_active": key.is_active
                }
                for key in keys
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list API keys: {str(e)}")

@app.delete("/api/keys/{key_id}")
async def revoke_api_key(
    key_id: str,
    username: str = Depends(require_auth)
):
    """Revoke an API key"""
    try:
        success = api_key_manager.revoke_key(key_id)
        if not success:
            raise HTTPException(status_code=404, detail="API key not found")
        
        return {
            "status": "success",
            "message": "API key revoked successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to revoke API key: {str(e)}")

# Admin endpoints
@app.post("/api/proxy/restart")
async def restart_proxy(username: str = Depends(require_auth)):
    """Restart the FastProxy service"""
    # TODO: Implement proxy restart logic
    return {
        "status": "success",
        "message": "Proxy restart initiated"
    }

@app.get("/api/logs")
async def get_logs(
    limit: int = 100,
    level: Optional[str] = None,
    username: str = Depends(require_auth)
):
    """Get recent proxy logs from log file"""
    import re
    
    log_file = Path(__file__).parent.parent.parent / "logs" / "fastproxy.log"
    
    if not log_file.exists():
        return {"logs": [], "message": "Log file not found. File logging may be disabled."}
    
    try:
        logs = []
        
        # Read log file (last N lines for efficiency)
        with open(log_file, 'r') as f:
            # Read last 1000 lines to ensure we have enough after filtering
            lines = f.readlines()[-1000:]
        
        # Parse log lines
        log_pattern = re.compile(
            r'^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2},\d{3})\s+-\s+(\S+)\s+-\s+(\w+)\s+-\s+(.+)$'
        )
        
        for line in reversed(lines):  # Reverse to show newest first
            match = log_pattern.match(line.strip())
            if match:
                timestamp, module, log_level, message = match.groups()
                
                # Filter by level if specified
                if level and log_level.lower() != level.lower():
                    continue
                
                logs.append({
                    "timestamp": timestamp.replace(',', '.'),  # ISO format
                    "level": log_level.lower(),
                    "message": message,
                    "details": {"module": module}
                })
                
                if len(logs) >= limit:
                    break
        
        return {"logs": logs}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read log file: {str(e)}")

# ==============================================================================
# AUDIT API - Proxy to FastProxy
# ==============================================================================
@app.get("/api/audit/logs")
async def get_audit_logs(
    limit: int = 100,
    event_type: Optional[str] = None,
    offset: int = 0,
    username: str = Depends(require_auth)
):
    """Get audit logs from FastProxy"""
    import httpx
    try:
        fastproxy_url = os.getenv("FASTPROXY_URL", "http://localhost:8000")
        async with httpx.AsyncClient() as client:
            params = {"limit": limit, "offset": offset}
            if event_type:
                params["event_type"] = event_type
            
            response = await client.get(f"{fastproxy_url}/audit/logs", params=params)
            response.raise_for_status()
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch audit logs: {str(e)}")

@app.get("/api/audit/stats")
async def get_audit_stats(username: str = Depends(require_auth)):
    """Get audit statistics from FastProxy"""
    import httpx
    try:
        fastproxy_url = os.getenv("FASTPROXY_URL", "http://localhost:8000")
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{fastproxy_url}/audit/stats")
            response.raise_for_status()
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch audit stats: {str(e)}")

# ==============================================================================
# CACHE API - Proxy to FastProxy
# ==============================================================================
@app.get("/api/cache/stats")
async def get_cache_stats(username: str = Depends(require_auth)):
    """Get cache statistics from FastProxy"""
    import httpx
    try:
        fastproxy_url = os.getenv("FASTPROXY_URL", "http://localhost:8000")
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{fastproxy_url}/cache/stats")
            response.raise_for_status()
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch cache stats: {str(e)}")

@app.post("/api/cache/clear")
async def clear_cache(username: str = Depends(require_auth)):
    """Clear cache in FastProxy"""
    import httpx
    try:
        fastproxy_url = os.getenv("FASTPROXY_URL", "http://localhost:8000")
        async with httpx.AsyncClient() as client:
            response = await client.post(f"{fastproxy_url}/cache/clear")
            response.raise_for_status()
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to clear cache: {str(e)}")

# ==============================================================================
# WAF API - Proxy to FastProxy
# ==============================================================================
@app.get("/api/waf/stats")
async def get_waf_stats(username: str = Depends(require_auth)):
    """Get WAF statistics from FastProxy"""
    import httpx
    try:
        fastproxy_url = os.getenv("FASTPROXY_URL", "http://localhost:8000")
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{fastproxy_url}/waf/stats")
            response.raise_for_status()
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch WAF stats: {str(e)}")

@app.get("/api/waf/rules")
async def get_waf_rules(username: str = Depends(require_auth)):
    """Get WAF rules from FastProxy"""
    import httpx
    try:
        fastproxy_url = os.getenv("FASTPROXY_URL", "http://localhost:8000")
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{fastproxy_url}/waf/rules")
            response.raise_for_status()
            return response.json()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch WAF rules: {str(e)}")

# ==============================================================================
# CERTIFICATE MANAGEMENT API
# ==============================================================================
class GenerateSelfSignedRequest(BaseModel):
    """Request to generate self-signed certificate"""
    common_name: str
    days_valid: int = 365
    key_size: int = 4096
    country: str = "US"
    state: str = "State"
    locality: str = "City"
    organization: str = "FastProxy"

class GenerateLetsEncryptRequest(BaseModel):
    """Request to generate Let's Encrypt certificate"""
    domain: str
    email: str
    standalone: bool = True
    webroot_path: Optional[str] = None
    test_cert: bool = False

class UploadCertificateRequest(BaseModel):
    """Request to upload certificate"""
    cert_content: str
    key_content: str
    cert_filename: str = "uploaded_cert.pem"
    key_filename: str = "uploaded_key.pem"

@app.get("/api/certificates/current")
async def get_current_certificate(username: str = Depends(require_auth)):
    """Get information about currently configured certificate"""
    try:
        cert_info = cert_manager.get_current_certificate_info()
        return cert_info
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get certificate info: {str(e)}")

@app.post("/api/certificates/generate-self-signed")
async def generate_self_signed_certificate(
    request: GenerateSelfSignedRequest,
    username: str = Depends(require_auth)
):
    """Generate a self-signed certificate"""
    try:
        success, message, cert_info = cert_manager.generate_self_signed_certificate(
            common_name=request.common_name,
            days_valid=request.days_valid,
            key_size=request.key_size,
            country=request.country,
            state=request.state,
            locality=request.locality,
            organization=request.organization
        )
        
        if not success:
            raise HTTPException(status_code=500, detail=message)
        
        return {
            "success": True,
            "message": message,
            "certificate": cert_info
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate certificate: {str(e)}")

@app.get("/api/certificates/certbot-status")
async def check_certbot_status(username: str = Depends(require_auth)):
    """Check if certbot is installed"""
    try:
        is_installed = cert_manager.check_certbot_installed()
        return {
            "installed": is_installed,
            "message": "Certbot is installed and available" if is_installed else "Certbot is not installed"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to check certbot status: {str(e)}")

@app.post("/api/certificates/generate-letsencrypt")
async def generate_letsencrypt_certificate(
    request: GenerateLetsEncryptRequest,
    username: str = Depends(require_auth)
):
    """Generate Let's Encrypt certificate using certbot"""
    try:
        success, message, cert_info = cert_manager.generate_letsencrypt_certificate(
            domain=request.domain,
            email=request.email,
            webroot_path=request.webroot_path,
            standalone=request.standalone,
            test_cert=request.test_cert
        )
        
        if not success:
            raise HTTPException(status_code=500, detail=message)
        
        return {
            "success": True,
            "message": message,
            "certificate": cert_info
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to generate Let's Encrypt certificate: {str(e)}")

@app.post("/api/certificates/renew")
async def renew_certificate(
    domain: Optional[str] = None,
    username: str = Depends(require_auth)
):
    """Renew Let's Encrypt certificate"""
    try:
        success, message = cert_manager.renew_certificate(domain)
        
        if not success:
            raise HTTPException(status_code=500, detail=message)
        
        return {
            "success": True,
            "message": message
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to renew certificate: {str(e)}")

@app.post("/api/certificates/upload")
async def upload_certificate(
    request: UploadCertificateRequest,
    username: str = Depends(require_auth)
):
    """Upload and save certificate and private key"""
    try:
        success, message, cert_info = cert_manager.upload_certificate(
            cert_content=request.cert_content,
            key_content=request.key_content,
            cert_filename=request.cert_filename,
            key_filename=request.key_filename
        )
        
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {
            "success": True,
            "message": message,
            "certificate": cert_info
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload certificate: {str(e)}")

# ==============================================================================
# PLUGIN MANAGEMENT API
# ==============================================================================

@app.get("/api/plugins")
@limiter.limit("30/minute")
async def list_plugins(request: Request, username: str = Depends(require_auth)):
    """
    Get list of all plugins.
    Returns plugin metadata, status, and configuration.
    """
    try:
        # Get plugin info from FastProxy via internal API
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get("http://localhost:8000/_internal/plugins", timeout=5.0)
                if response.status_code == 200:
                    return response.json()
                else:
                    return {"plugins": [], "error": "FastProxy plugin API unavailable"}
            except Exception as e:
                # FastProxy might not have internal API yet, return empty
                return {"plugins": [], "message": "Plugin API not available"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list plugins: {str(e)}")


@app.get("/api/plugins/{plugin_name}")
@limiter.limit("30/minute")
async def get_plugin(request: Request, plugin_name: str, username: str = Depends(require_auth)):
    """Get details of a specific plugin"""
    try:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"http://localhost:8000/_internal/plugins/{plugin_name}",
                    timeout=5.0
                )
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 404:
                    raise HTTPException(status_code=404, detail="Plugin not found")
                else:
                    raise HTTPException(status_code=500, detail="Failed to get plugin info")
            except httpx.RequestError:
                raise HTTPException(status_code=503, detail="Plugin API unavailable")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get plugin: {str(e)}")


@app.post("/api/plugins/{plugin_name}/enable")
@limiter.limit("10/minute")
async def enable_plugin(request: Request, plugin_name: str, username: str = Depends(require_auth)):
    """Enable a plugin"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"http://localhost:8000/_internal/plugins/{plugin_name}/enable",
                timeout=5.0
            )
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                raise HTTPException(status_code=404, detail="Plugin not found")
            else:
                raise HTTPException(status_code=500, detail="Failed to enable plugin")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to enable plugin: {str(e)}")


@app.post("/api/plugins/{plugin_name}/disable")
@limiter.limit("10/minute")
async def disable_plugin(request: Request, plugin_name: str, username: str = Depends(require_auth)):
    """Disable a plugin"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"http://localhost:8000/_internal/plugins/{plugin_name}/disable",
                timeout=5.0
            )
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                raise HTTPException(status_code=404, detail="Plugin not found")
            else:
                raise HTTPException(status_code=500, detail="Failed to disable plugin")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to disable plugin: {str(e)}")


@app.post("/api/plugins/{plugin_name}/reload")
@limiter.limit("5/minute")
async def reload_plugin(request: Request, plugin_name: str, username: str = Depends(require_auth)):
    """Hot-reload a plugin"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"http://localhost:8000/_internal/plugins/{plugin_name}/reload",
                timeout=10.0
            )
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                raise HTTPException(status_code=404, detail="Plugin not found")
            else:
                raise HTTPException(status_code=500, detail="Failed to reload plugin")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to reload plugin: {str(e)}")


# ==============================================================================
# MAIN APPLICATION
# ==============================================================================

if __name__ == "__main__":
    port = int(os.getenv("BACKEND_PORT", 8001))
    # SECURITY: Bind to localhost only to prevent network access
    # Frontend should be served through FastProxy reverse proxy
    host = os.getenv("BACKEND_HOST", "127.0.0.1")
    
    # Check if running in production mode
    is_production = os.getenv("NODE_ENV") == "production"
    
    if is_production:
        # Production mode with HTTPS support
        ssl_keyfile = os.getenv("SSL_KEYFILE")
        ssl_certfile = os.getenv("SSL_CERTFILE")
        
        if ssl_keyfile and ssl_certfile:
            # Run with SSL
            import logging
            logger = logging.getLogger(__name__)
            logger.info(f"🔒 Starting in PRODUCTION mode with HTTPS on {host}:{port}")
            logger.info(f"   SSL Certificate: {ssl_certfile}")
            logger.info(f"   SSL Key: {ssl_keyfile}")
            
            uvicorn.run(
                "main:app",
                host=host,
                port=port,
                ssl_keyfile=ssl_keyfile,
                ssl_certfile=ssl_certfile,
                reload=False,  # No reload in production
                access_log=True
            )
        else:
            # Production mode but no SSL configured - warn user
            import logging
            logger = logging.getLogger(__name__)
            logger.warning("⚠️  PRODUCTION mode but SSL not configured!")
            logger.warning("   Set SSL_KEYFILE and SSL_CERTFILE environment variables")
            logger.warning("   Running without HTTPS (NOT RECOMMENDED for production)")
            
            uvicorn.run(
                "main:app",
                host=host,
                port=port,
                reload=False,
                access_log=True
            )
    else:
        # Development mode
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"🔧 Starting in DEVELOPMENT mode on {host}:{port}")
        logger.info("   Hot reload enabled")
        logger.info("   HTTPS disabled (use NODE_ENV=production for HTTPS)")
        
        uvicorn.run(
            "main:app",
            host=host,
            port=port,
            reload=True
        )

