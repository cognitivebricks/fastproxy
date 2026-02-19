"""
FastProxy - FastAPI-based Reverse Proxy MVP
Main application entrypoint with async proxy forwarding and middleware
NOW WITH AUTOMATIC HTTPS!
"""
import logging
import os
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse

from proxy.router import Router
from proxy.forwarder import forward_request, initialize_client, close_client
from proxy.rate_limit import RateLimiter
from proxy.middleware import RequestLoggingMiddleware
from audit.middleware import AuditMiddleware
from audit.logger import AuditLogger
from audit.api import router as audit_router
from admin.api import router as admin_router
from auth.api import router as auth_router
from security.middleware import SecurityHeadersMiddleware, RequestBodySizeLimitMiddleware
from cache.backend import MemoryCache
from cache.middleware import CacheMiddleware
from cache.api import router as cache_router
from waf.middleware import WAFMiddleware
from waf.rules.sql_injection import create_sql_injection_rule
from waf.rules.xss import create_xss_rule
from waf.rules.path_traversal import create_path_traversal_rule
from waf.rules.command_injection import create_command_injection_rule
from waf.rules.ssrf import create_ssrf_rule
from waf.rules.file_inclusion import create_file_inclusion_rule
from waf.rules.xxe import create_xxe_rule
from waf.rules.nosql_injection import create_nosql_injection_rule
from waf.rules.ldap_injection import create_ldap_injection_rule
from waf.rules.template_injection import create_template_injection_rule
from waf.rules.header_injection import create_header_injection_rule
from waf.rules.open_redirect import create_open_redirect_rule
from waf.rules.file_upload import create_file_upload_rule
from waf.rules.sensitive_data import create_sensitive_data_rule
from waf.api import router as waf_router

# Import certificate manager
from cert_manager.manager import CertificateManager

# Import plugin system
from plugins.manager import PluginManager

# Configure basic logging (will be enhanced during startup from config)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


def configure_logging(config_loader: ConfigLoader):
    """
    Configure logging based on config.yaml settings.
    Supports console and file logging with rotation.
    """
    from logging.handlers import RotatingFileHandler
    
    log_config = config_loader.get("logging", {})
    
    # Get log level
    level_str = log_config.get("level", "INFO").upper()
    level = getattr(logging, level_str, logging.INFO)
    
    # Get log format
    log_format = log_config.get("format", "%(asctime)s - %(name)s - %(levelname)s - %(message)s")
    formatter = logging.Formatter(log_format)
    
    # Get root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    
    # Clear existing handlers to avoid duplicates
    root_logger.handlers.clear()
    
    # Add console handler if enabled
    console_enabled = log_config.get("console", True)  # Default: enabled
    if console_enabled:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        root_logger.addHandler(console_handler)
        logger.info("✅ Console logging enabled")
    else:
        logger.info("⚠️  Console logging disabled (file-only mode)")
    
    # Add file handler if configured
    log_file = log_config.get("file")
    if log_file:
        try:
            # Create log directory if it doesn't exist
            log_path = Path(log_file)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Configure rotating file handler
            max_bytes = log_config.get("max_size", 100) * 1024 * 1024  # Convert MB to bytes
            backup_count = log_config.get("backup_count", 5)
            
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=max_bytes,
                backupCount=backup_count
            )
            file_handler.setLevel(level)
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
            
            logger.info(f"✅ File logging enabled: {log_file} (max {max_bytes // 1024 // 1024}MB, {backup_count} backups)")
        except Exception as e:
            logger.error(f"❌ Failed to configure file logging: {e}")
    
    logger.info(f"✅ Logging configured at level: {level_str}")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler"""
    # Startup
    logger.info("Starting FastProxy server...")
    app.state.router = Router()
    
    # Load initial config
    try:
        config = app.state.router.load_config()
        logger.info("Configuration loaded successfully")
        
        # Configure logging from config.yaml (includes file logging if enabled)
        configure_logging(app.state.router.config_loader)
        
        # Initialize HTTP client with proxy settings
        initialize_client(config)
        
        # Initialize RateLimiter with config settings
        rate_limit_config = app.state.router.get_rate_limit_config()
        requests_per_minute = rate_limit_config.get('requests_per_minute', 100)
        app.state.rate_limiter = RateLimiter(requests_per_minute=requests_per_minute)
        logger.info(f"Rate limiter configured: {requests_per_minute} requests/minute")
        
        # Store config for middleware access
        app.state.config = config
        
        # Initialize audit logger
        app.state.audit_logger = AuditLogger()
        
        # Initialize cache
        cache_config = config.get('cache', {})
        if cache_config.get('enabled', False):
            max_size = cache_config.get('max_size', 1000)
            app.state.cache = MemoryCache(max_size=max_size)
            app.state.cache_enabled = True
            app.state.cache_config = cache_config
            logger.info(f"✅ Cache enabled: max_size={max_size}")
        else:
            app.state.cache = None
            app.state.cache_enabled = False
            app.state.cache_config = {}
            logger.info("ℹ️  Cache is DISABLED")
        
        # Initialize WAF
        waf_config = config.get('waf', {})
        if waf_config.get('enabled', False):
            # Create WAF rules
            rules = []
            rules_config = waf_config.get('rules', {})
            
            # SQL Injection rule
            if rules_config.get('sql_injection', {}).get('enabled', True):
                rules.append(create_sql_injection_rule(rules_config.get('sql_injection', {})))
            
            # XSS rule
            if rules_config.get('xss', {}).get('enabled', True):
                rules.append(create_xss_rule(rules_config.get('xss', {})))
            
            # Path Traversal rule
            if rules_config.get('path_traversal', {}).get('enabled', True):
                rules.append(create_path_traversal_rule(rules_config.get('path_traversal', {})))
            
            # Command Injection rule
            if rules_config.get('command_injection', {}).get('enabled', True):
                rules.append(create_command_injection_rule(rules_config.get('command_injection', {})))
            
            # SSRF rule
            if rules_config.get('ssrf', {}).get('enabled', True):
                rules.append(create_ssrf_rule(rules_config.get('ssrf', {})))
            
            # File Inclusion rule
            if rules_config.get('file_inclusion', {}).get('enabled', True):
                rules.append(create_file_inclusion_rule(rules_config.get('file_inclusion', {})))
            
            # XXE rule
            if rules_config.get('xxe', {}).get('enabled', True):
                rules.append(create_xxe_rule(rules_config.get('xxe', {})))
            
            # NoSQL Injection rule
            if rules_config.get('nosql_injection', {}).get('enabled', True):
                rules.append(create_nosql_injection_rule(rules_config.get('nosql_injection', {})))
            
            # LDAP Injection rule
            if rules_config.get('ldap_injection', {}).get('enabled', True):
                rules.append(create_ldap_injection_rule(rules_config.get('ldap_injection', {})))
            
            # Template Injection rule
            if rules_config.get('template_injection', {}).get('enabled', True):
                rules.append(create_template_injection_rule(rules_config.get('template_injection', {})))
            
            # Header Injection rule
            if rules_config.get('header_injection', {}).get('enabled', True):
                rules.append(create_header_injection_rule(rules_config.get('header_injection', {})))
            
            # Open Redirect rule
            if rules_config.get('open_redirect', {}).get('enabled', True):
                rules.append(create_open_redirect_rule(rules_config.get('open_redirect', {})))
            
            # File Upload rule
            if rules_config.get('file_upload', {}).get('enabled', True):
                rules.append(create_file_upload_rule(rules_config.get('file_upload', {})))
            
            # Sensitive Data rule
            if rules_config.get('sensitive_data', {}).get('enabled', True):
                rules.append(create_sensitive_data_rule(rules_config.get('sensitive_data', {})))
            
            # Store WAF config in app state
            mode = waf_config.get('mode', 'block')
            whitelist_ips = set(waf_config.get('whitelist_ips', []))
            
            app.state.waf_rules = rules
            app.state.waf_mode = mode
            app.state.waf_whitelist = whitelist_ips
            app.state.waf_enabled = True
            
            logger.info(f"✅ WAF enabled: mode={mode}, rules={len(rules)}, whitelist_ips={len(whitelist_ips)}")
        else:
            app.state.waf_rules = []
            app.state.waf_mode = "off"
            app.state.waf_whitelist = set()
            app.state.waf_enabled = False
            logger.info("ℹ️  WAF is DISABLED")
        
        # Initialize certificate manager for automatic HTTPS
        auto_https_config = config.get('auto_https', {})
        if auto_https_config.get('enabled', False):
            logger.info("🔒 Automatic HTTPS is ENABLED")
            
            domain = auto_https_config.get('domain')
            email = auto_https_config.get('email')
            staging = auto_https_config.get('staging', True)
            
            if not domain or not email:
                logger.error("❌ auto_https enabled but domain/email not configured!")
            else:
                app.state.cert_manager = CertificateManager(
                    domain=domain,
                    email=email,
                    staging=staging
                )
                
                # Check if certificate exists or request new one
                if not app.state.cert_manager.certificate_exists():
                    logger.info("📜 No existing certificate found, will request from Let's Encrypt")
                    logger.info(f"⚠️  Make sure port 80 is open and {domain} points to this server!")
                else:
                    logger.info("✅ Existing certificate found")
                
                # Start auto-renewal task if enabled
                if auto_https_config.get('auto_renew', True):
                    check_interval = auto_https_config.get('check_interval_hours', 24)
                    asyncio.create_task(
                        app.state.cert_manager.auto_renewal_task(check_interval)
                    )
                    logger.info(f"🔄 Auto-renewal task started (checking every {check_interval} hours)")
        else:
            logger.info("ℹ️  Automatic HTTPS is DISABLED (running in HTTP mode)")
            app.state.cert_manager = None
        
        # Initialize plugin system
        plugins_config = config.get('plugins', {})
        if plugins_config.get('enabled', False):
            logger.info("🔌 Plugin system is ENABLED")
            plugins_dir = plugins_config.get('directory', 'plugins')
            app.state.plugin_manager = PluginManager(plugins_dir=plugins_dir)
            
            # Discover plugins
            plugin_classes = app.state.plugin_manager.discover_plugins()
            
            # Load plugins
            if plugins_config.get('auto_discover', True):
                # Auto-load all discovered plugins
                for plugin_class in plugin_classes:
                    plugin_config = None
                    # Check if specific config exists for this plugin
                    for plugin_cfg in plugins_config.get('load', []):
                        if plugin_cfg.get('name') == plugin_class.__name__.lower().replace('plugin', ''):
                            plugin_config = plugin_cfg.get('config', {})
                            if not plugin_cfg.get('enabled', True):
                                continue
                            break
                    
                    await app.state.plugin_manager.load_plugin(plugin_class, plugin_config)
            else:
                # Load only specified plugins
                for plugin_cfg in plugins_config.get('load', []):
                    if not plugin_cfg.get('enabled', True):
                        continue
                    plugin_name = plugin_cfg.get('name')
                    plugin_class = app.state.plugin_manager.plugin_classes.get(plugin_name)
                    if plugin_class:
                        await app.state.plugin_manager.load_plugin(
                            plugin_class,
                            plugin_cfg.get('config', {})
                        )
            
            # Startup all loaded plugins
            await app.state.plugin_manager.startup_plugins(app)
            
            logger.info(f"✅ Loaded {len(app.state.plugin_manager.plugins)} plugins")
        else:
            logger.info("ℹ️  Plugin system is DISABLED")
            app.state.plugin_manager = None
        
    except Exception as e:
        logger.error(f"Failed to load config: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down FastProxy server...")
    
    # Shutdown plugins
    if hasattr(app.state, 'plugin_manager') and app.state.plugin_manager:
        await app.state.plugin_manager.shutdown_plugins(app)
    
    app.state.audit_logger.close()
    await close_client()


# Create FastAPI app
app = FastAPI(
    title="FastProxy",
    description="FastAPI-based Reverse Proxy with Automatic HTTPS",
    version="2.0.0",
    lifespan=lifespan
)

# CORS middleware will be added dynamically after config is loaded
# This is a workaround since middleware must be added before startup
# We'll read from config in a startup event
@app.on_event("startup")
async def configure_cors():
    """Configure CORS from config.yaml"""
    cors_config = app.state.router.get_cors_config()
    
    # Note: CORS middleware was already added in the middleware stack below
    # This logs the configuration being used
    logger.info(f"✅ CORS configured from config.yaml: {cors_config}")


# Add CORS middleware with config.yaml settings
# We need to create a temporary router to read config before app starts
_temp_router = Router()
_temp_config = _temp_router.load_config()
_cors_config = _temp_router.get_cors_config()

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_config.get('allow_origins', ['*']),
    allow_credentials=_cors_config.get('allow_credentials', True),
    allow_methods=_cors_config.get('allow_methods', ['*']),
    allow_headers=_cors_config.get('allow_headers', ['*']),
)
logger.info(f"✅ CORS middleware configured from config.yaml")

# Add WAF middleware first (must be BEFORE other middleware to protect them)
if _temp_config.get('waf', {}).get('enabled', False):
    waf_config = _temp_config.get('waf', {})
    waf_rules = []
    rules_config = waf_config.get('rules', {})
    
    # Create rules from config
    if rules_config.get('sql_injection', {}).get('enabled', True):
        waf_rules.append(create_sql_injection_rule(rules_config.get('sql_injection', {})))
    if rules_config.get('xss', {}).get('enabled', True):
        waf_rules.append(create_xss_rule(rules_config.get('xss', {})))
    if rules_config.get('path_traversal', {}).get('enabled', True):
        waf_rules.append(create_path_traversal_rule(rules_config.get('path_traversal', {})))
    if rules_config.get('command_injection', {}).get('enabled', True):
        waf_rules.append(create_command_injection_rule(rules_config.get('command_injection', {})))
    if rules_config.get('ssrf', {}).get('enabled', True):
        waf_rules.append(create_ssrf_rule(rules_config.get('ssrf', {})))
    if rules_config.get('file_inclusion', {}).get('enabled', True):
        waf_rules.append(create_file_inclusion_rule(rules_config.get('file_inclusion', {})))
    if rules_config.get('xxe', {}).get('enabled', True):
        waf_rules.append(create_xxe_rule(rules_config.get('xxe', {})))
    if rules_config.get('nosql_injection', {}).get('enabled', True):
        waf_rules.append(create_nosql_injection_rule(rules_config.get('nosql_injection', {})))
    if rules_config.get('ldap_injection', {}).get('enabled', True):
        waf_rules.append(create_ldap_injection_rule(rules_config.get('ldap_injection', {})))
    if rules_config.get('template_injection', {}).get('enabled', True):
        waf_rules.append(create_template_injection_rule(rules_config.get('template_injection', {})))
    if rules_config.get('header_injection', {}).get('enabled', True):
        waf_rules.append(create_header_injection_rule(rules_config.get('header_injection', {})))
    if rules_config.get('open_redirect', {}).get('enabled', True):
        waf_rules.append(create_open_redirect_rule(rules_config.get('open_redirect', {})))
    if rules_config.get('file_upload', {}).get('enabled', True):
        waf_rules.append(create_file_upload_rule(rules_config.get('file_upload', {})))
    if rules_config.get('sensitive_data', {}).get('enabled', True):
        waf_rules.append(create_sensitive_data_rule(rules_config.get('sensitive_data', {})))
    
    waf_middleware = WAFMiddleware(
        app=app,
        rules=waf_rules,
        mode=waf_config.get('mode', 'block'),
        whitelist_ips=set(waf_config.get('whitelist_ips', []))
    )
    app.add_middleware(WAFMiddleware, rules=waf_rules, mode=waf_config.get('mode', 'block'), whitelist_ips=set(waf_config.get('whitelist_ips', [])))
    # Store reference for API access
    app.state.waf_middleware = waf_middleware
    logger.info("✅ WAF middleware enabled")

# Add cache middleware if enabled (must be after WAF, before other middleware)
if _temp_config.get('cache', {}).get('enabled', False):
    cache_middleware_config = _temp_config.get('cache', {})
    _temp_cache = MemoryCache(max_size=cache_middleware_config.get('max_size', 1000))
    app.add_middleware(CacheMiddleware, cache=_temp_cache, config=cache_middleware_config)
    logger.info("✅ Cache middleware enabled")

# Add security middlewares (ORDER MATTERS!)
# app.add_middleware(SecurityHeadersMiddleware)  # Disabled - breaks frontend
app.add_middleware(RequestBodySizeLimitMiddleware) # Enforce body size limit (reads from config)
app.add_middleware(RequestLoggingMiddleware)        # Log requests

# Add audit middleware with file logging config
_audit_config = _temp_config.get('logging', {}).get('audit_to_file', {})
app.add_middleware(AuditMiddleware, audit_config=_audit_config)
if _audit_config.get('enabled', False):
    logger.info("✅ Audit file logging enabled (errors and slow requests)")

# Include routers
app.include_router(auth_router, tags=["authentication"])
app.include_router(admin_router, prefix="/admin", tags=["admin"])
app.include_router(audit_router, prefix="/audit", tags=["audit"])
app.include_router(cache_router, prefix="/cache", tags=["cache"])
app.include_router(waf_router, prefix="/waf", tags=["waf"])


# ==============================================================================
# PLUGIN MANAGEMENT INTERNAL API
# ==============================================================================

@app.get("/_internal/plugins")
async def list_plugins_internal():
    """Internal API: List all plugins"""
    if not hasattr(app.state, 'plugin_manager') or not app.state.plugin_manager:
        return {"plugins": [], "enabled": False}
    
    return {
        "plugins": app.state.plugin_manager.list_plugins(),
        "enabled": True
    }


@app.get("/_internal/plugins/{plugin_name}")
async def get_plugin_internal(plugin_name: str):
    """Internal API: Get plugin details"""
    if not hasattr(app.state, 'plugin_manager') or not app.state.plugin_manager:
        raise HTTPException(status_code=503, detail="Plugin system not available")
    
    plugin = app.state.plugin_manager.get_plugin(plugin_name)
    if not plugin:
        raise HTTPException(status_code=404, detail="Plugin not found")
    
    return plugin.get_status()


@app.post("/_internal/plugins/{plugin_name}/enable")
async def enable_plugin_internal(plugin_name: str):
    """Internal API: Enable a plugin"""
    if not hasattr(app.state, 'plugin_manager') or not app.state.plugin_manager:
        raise HTTPException(status_code=503, detail="Plugin system not available")
    
    success = app.state.plugin_manager.enable_plugin(plugin_name)
    if not success:
        raise HTTPException(status_code=404, detail="Plugin not found")
    
    return {"status": "success", "plugin": plugin_name, "action": "enabled"}


@app.post("/_internal/plugins/{plugin_name}/disable")
async def disable_plugin_internal(plugin_name: str):
    """Internal API: Disable a plugin"""
    if not hasattr(app.state, 'plugin_manager') or not app.state.plugin_manager:
        raise HTTPException(status_code=503, detail="Plugin system not available")
    
    success = app.state.plugin_manager.disable_plugin(plugin_name)
    if not success:
        raise HTTPException(status_code=404, detail="Plugin not found")
    
    return {"status": "success", "plugin": plugin_name, "action": "disabled"}


@app.post("/_internal/plugins/{plugin_name}/reload")
async def reload_plugin_internal(plugin_name: str):
    """Internal API: Hot-reload a plugin"""
    if not hasattr(app.state, 'plugin_manager') or not app.state.plugin_manager:
        raise HTTPException(status_code=503, detail="Plugin system not available")
    
    success = await app.state.plugin_manager.reload_plugin(plugin_name)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to reload plugin")
    
    return {"status": "success", "plugin": plugin_name, "action": "reloaded"}


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    cert_status = "disabled"
    if hasattr(app.state, 'cert_manager') and app.state.cert_manager:
        if app.state.cert_manager.certificate_exists():
            expiry = app.state.cert_manager.get_certificate_expiry()
            if expiry:
                days_left = (expiry - datetime.now()).days
                cert_status = f"valid ({days_left} days left)"
        else:
            cert_status = "no certificate"
    
    return {
        "status": "healthy",
        "service": "fastproxy",
        "version": "2.0.0",
        "features": {
            "automatic_https": cert_status,
            "rate_limiting": "enabled",
            "audit_logging": "enabled"
        }
    }


# ACME HTTP-01 Challenge Handler
@app.get("/.well-known/acme-challenge/{token}")
async def acme_challenge(token: str):
    """
    Handle Let's Encrypt HTTP-01 challenge
    This endpoint serves challenge responses for certificate verification
    """
    if not hasattr(app.state, 'cert_manager') or not app.state.cert_manager:
        logger.warning(f"ACME challenge requested but cert_manager not initialized")
        return JSONResponse(
            status_code=404,
            content={"error": "Automatic HTTPS not enabled"}
        )
    
    response = app.state.cert_manager.get_challenge_response(token)
    if response:
        logger.info(f"✅ Serving ACME challenge response for token: {token}")
        return PlainTextResponse(content=response)
    else:
        logger.warning(f"❌ No challenge response found for token: {token}")
        return JSONResponse(
            status_code=404,
            content={"error": "Challenge not found"}
        )


@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"])
async def proxy_handler(request: Request, path: str):
    """
    Main proxy handler - forwards requests to configured backends
    """
    # Rate limiting check
    client_ip = request.client.host if request.client else "unknown"
    if not app.state.rate_limiter.allow_request(client_ip):
        logger.warning(f"Rate limit exceeded for {client_ip}")
        return JSONResponse(
            status_code=429,
            content={"error": "Rate limit exceeded"}
        )
    
    # Find matching route
    route = app.state.router.match_route(f"/{path}")
    if not route:
        logger.warning(f"No route found for path: /{path}")
        return JSONResponse(
            status_code=404,
            content={"error": "No matching route found"}
        )
    
    # Forward request with route configuration (for path stripping support)
    try:
        response = await forward_request(request, route, path)
        return response
    except Exception as e:
        # Log detailed error internally (with stack trace)
        logger.error(f"Error forwarding request to {route['target']}: {e}", exc_info=True)
        
        # Return generic error to client (no details leaked)
        return JSONResponse(
            status_code=502,
            content={"error": "Bad Gateway"}
        )


if __name__ == "__main__":
    import uvicorn
    from datetime import datetime
    
    # Load config to check auto_https settings
    router = Router()
    config = router.load_config()
    auto_https_config = config.get('auto_https', {})
    
    if auto_https_config.get('enabled', False):
        # Run with HTTPS (automatic Let's Encrypt)
        domain = auto_https_config.get('domain')
        logger.info(f"🔒 Starting FastProxy with Automatic HTTPS for {domain}")
        logger.info(f"⚠️  Make sure DNS points to this server and port 80/443 are open!")
        
        # Initialize cert manager to get SSL context
        cert_manager = CertificateManager(
            domain=domain,
            email=auto_https_config.get('email'),
            staging=auto_https_config.get('staging', True)
        )
        
        # Request certificate if doesn't exist
        if not cert_manager.certificate_exists():
            logger.info("📜 Requesting certificate from Let's Encrypt...")
            logger.info("ℹ️  This requires port 80 to be accessible for HTTP-01 challenge")
            # Note: Certificate will be requested when the server receives the challenge
        
        ssl_context = cert_manager.get_ssl_context()
        if ssl_context:
            uvicorn.run(
                "main:app",
                host="0.0.0.0",
                port=443,
                ssl_context=ssl_context,
                reload=False,
                log_level="info"
            )
        else:
            logger.error("❌ Failed to get SSL context, falling back to HTTP")
            uvicorn.run(
                "main:app",
                host="0.0.0.0",
                port=8000,
                reload=True,
                log_level="info"
            )
    else:
        # Run with HTTP (development/testing mode)
        logger.warning("⚠️  Running in HTTP mode (automatic HTTPS disabled)")
        logger.info("ℹ️  Enable auto_https in config.yaml for production")
        uvicorn.run(
            "main:app",
            host="0.0.0.0",
            port=8000,
            reload=True,
            log_level="info"
        )
