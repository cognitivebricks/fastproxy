# 🔌 FastProxy Plugin System

## Overview

The FastProxy plugin system provides a powerful, extensible architecture for adding custom functionality without modifying core code. Plugins can be developed independently, loaded dynamically, and managed through both API and UI.

### Key Features

- ✅ **Hot-Reloadable**: Update plugins without restarting FastProxy
- ✅ **Type-Safe**: Strong typing with Python type hints and Pydantic models
- ✅ **Isolated Error Handling**: Plugin errors don't crash FastProxy
- ✅ **Configuration-Driven**: Configure plugins via `config.yaml`
- ✅ **Easy Development**: Simple plugin interfaces with minimal boilerplate
- ✅ **Web UI Management**: Enable, disable, and reload plugins from the UI
- ✅ **Dependency Management**: Declare plugin dependencies

---

## Quick Start

### 1. Enable the Plugin System

Edit your `config.yaml`:

```yaml
plugins:
  enabled: true
  directory: "plugins"
  auto_discover: true
```

Restart FastProxy:

```bash
python main.py
```

### 2. Create Your First Plugin

Create `plugins/my_plugin.py`:

```python
from plugins.types.middleware import MiddlewarePlugin
from plugins.base import PluginMetadata
from starlette.requests import Request
from starlette.responses import Response

class MyPlugin(MiddlewarePlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="my_plugin",
            version="1.0.0",
            description="My custom plugin",
            author="Your Name",
            license="MIT"
        )
    
    async def before_request(self, request: Request):
        # Add custom header to all requests
        request.state.custom_data = "Hello from plugin!"
        return None  # Continue processing
```

### 3. Restart and Verify

Restart FastProxy to auto-discover your plugin:

```bash
python main.py
```

Check the logs:

```
✅ Loaded plugin: my_plugin v1.0.0
```

---

## Plugin Types

FastProxy supports multiple plugin types for different use cases.

### 1. Middleware Plugin

Process HTTP requests and responses.

```python
from plugins.types.middleware import MiddlewarePlugin
from plugins.base import PluginMetadata
from starlette.requests import Request
from starlette.responses import Response
from typing import Optional

class CustomMiddleware(MiddlewarePlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="custom_middleware",
            version="1.0.0",
            description="Custom request/response processing",
            author="You",
            license="MIT"
        )
    
    @property
    def priority(self) -> int:
        return 50  # Lower = earlier execution
    
    async def before_request(self, request: Request) -> Optional[Response]:
        """
        Called before request is forwarded to backend.
        Return None to continue, or Response to short-circuit.
        """
        # Example: Add custom authentication
        if not request.headers.get("X-API-Key"):
            return Response("Unauthorized", status_code=401)
        return None
    
    async def after_request(self, request: Request, response: Response) -> Response:
        """
        Called after response is received from backend.
        Return modified or original response.
        """
        # Example: Add custom header
        response.headers["X-Processed-By"] = "my-plugin"
        return response
    
    async def on_error(self, request: Request, error: Exception) -> Optional[Response]:
        """
        Called when an error occurs.
        Return None for default handling, or Response to override.
        """
        self.logger.error(f"Error processing request: {error}")
        return None
```

**Use Cases:**
- Custom authentication/authorization
- Request/response transformation
- Custom logging
- Rate limiting per client
- Request filtering

---

### 2. Cache Backend Plugin

Provide alternative cache storage backends.

```python
from plugins.types.cache_backend import CacheBackendPlugin
from plugins.base import PluginMetadata
from typing import Optional, Dict, Any
import aioredis

class RedisCachePlugin(CacheBackendPlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="redis_cache",
            version="1.0.0",
            description="Redis cache backend",
            author="You",
            license="MIT"
        )
    
    async def on_startup(self, app):
        """Initialize Redis connection"""
        host = self.config.get('host', 'localhost')
        port = self.config.get('port', 6379)
        self.redis = await aioredis.create_redis_pool(f"redis://{host}:{port}")
    
    async def on_shutdown(self, app):
        """Close Redis connection"""
        self.redis.close()
        await self.redis.wait_closed()
    
    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached item"""
        data = await self.redis.get(key)
        if data:
            return json.loads(data)
        return None
    
    async def set(self, key: str, value: Dict[str, Any], ttl: int = 300):
        """Store item in cache"""
        await self.redis.setex(key, ttl, json.dumps(value))
    
    async def delete(self, key: str):
        """Delete cached item"""
        await self.redis.delete(key)
    
    async def clear(self):
        """Clear entire cache"""
        await self.redis.flushdb()
    
    async def stats(self) -> Dict[str, Any]:
        """Return cache statistics"""
        info = await self.redis.info()
        return {
            "keys": await self.redis.dbsize(),
            "memory": info.get("used_memory_human")
        }
```

**Use Cases:**
- Redis cache backend
- Memcached backend
- DynamoDB cache
- Distributed caching

---

### 3. Monitoring Plugin

Collect metrics and monitor FastProxy performance.

```python
from plugins.types.monitoring import MonitoringPlugin
from plugins.base import PluginMetadata
from starlette.requests import Request
from starlette.responses import Response
from typing import Dict, Any

class PrometheusExporter(MonitoringPlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="prometheus_exporter",
            version="1.0.0",
            description="Export metrics to Prometheus",
            author="You",
            license="MIT"
        )
    
    async def on_startup(self, app):
        """Initialize metrics collectors"""
        from prometheus_client import Counter, Histogram
        
        self.requests_total = Counter(
            'fastproxy_requests_total',
            'Total requests',
            ['method', 'status']
        )
        
        self.request_duration = Histogram(
            'fastproxy_request_duration_seconds',
            'Request duration'
        )
    
    async def on_request_end(self, request: Request, response: Response, duration_ms: float):
        """Record request metrics"""
        self.requests_total.labels(
            method=request.method,
            status=response.status_code
        ).inc()
        
        self.request_duration.observe(duration_ms / 1000)
```

**Use Cases:**
- Prometheus metrics export
- DataDog APM integration
- New Relic monitoring
- Custom analytics

---

## Plugin Configuration

### Global Configuration

Configure the plugin system in `config.yaml`:

```yaml
plugins:
  enabled: true  # Enable/disable plugin system
  directory: "plugins"  # Directory containing plugins
  auto_discover: true  # Auto-discover all plugins
  
  # Specific plugin configurations
  load:
    - name: "redis_cache"
      enabled: true
      config:
        host: "localhost"
        port: 6379
        db: 0
        password: "secret"
    
    - name: "request_logger"
      enabled: false  # Disabled
      config:
        log_headers: true
        log_body: false
```

### Per-Plugin Configuration

Access plugin configuration in your plugin:

```python
class MyPlugin(BasePlugin):
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        # Access config values
        self.api_key = self.config.get('api_key')
        self.timeout = self.config.get('timeout', 30)
```

---

## Plugin Lifecycle

Plugins have a well-defined lifecycle with hooks for initialization and cleanup.

```python
class MyPlugin(BasePlugin):
    async def on_load(self):
        """
        Called when plugin is loaded (before startup).
        Use for non-async initialization.
        """
        self.logger.info("Plugin loading...")
    
    async def on_startup(self, app):
        """
        Called when FastProxy starts.
        Use for async initialization (connections, etc.)
        """
        self.db = await connect_to_database()
        self.logger.info("Plugin started")
    
    async def on_shutdown(self, app):
        """
        Called when FastProxy shuts down.
        Use for cleanup (close connections, etc.)
        """
        await self.db.close()
        self.logger.info("Plugin shut down")
```

---

## Plugin Management

### Via Web UI

1. Navigate to **Plugins** in the sidebar
2. View all installed plugins
3. Enable/disable plugins with one click
4. Hot-reload plugins after updates
5. View plugin status, version, and configuration

### Via API

```bash
# List all plugins
curl http://localhost:8001/api/plugins

# Enable a plugin
curl -X POST http://localhost:8001/api/plugins/my_plugin/enable

# Disable a plugin
curl -X POST http://localhost:8001/api/plugins/my_plugin/disable

# Reload a plugin (hot-reload)
curl -X POST http://localhost:8001/api/plugins/my_plugin/reload
```

### Via CLI (coming soon)

```bash
# List plugins
fastproxy plugins list

# Enable plugin
fastproxy plugins enable my_plugin

# Reload plugin
fastproxy plugins reload my_plugin
```

---

## Example Plugins

### 1. Request Logger Plugin

Logs detailed request information:

```python
from plugins.types.middleware import MiddlewarePlugin
from plugins.base import PluginMetadata
from starlette.requests import Request
from starlette.responses import Response
import time

class RequestLoggerPlugin(MiddlewarePlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="request_logger",
            version="1.0.0",
            description="Detailed request logging",
            author="FastProxy Team",
            license="MIT"
        )
    
    @property
    def priority(self) -> int:
        return 95  # Run late
    
    async def before_request(self, request: Request):
        request.state.start_time = time.time()
        self.logger.info(f"→ {request.method} {request.url.path}")
    
    async def after_request(self, request: Request, response: Response) -> Response:
        duration = (time.time() - request.state.start_time) * 1000
        self.logger.info(
            f"← {request.method} {request.url.path} "
            f"→ {response.status_code} ({duration:.2f}ms)"
        )
        return response
```

### 2. Redis Cache Plugin

See `plugins/redis_cache.py` for a complete implementation.

### 3. Custom Auth Plugin

```python
from plugins.types.middleware import MiddlewarePlugin
from plugins.base import PluginMetadata
from starlette.requests import Request
from starlette.responses import JSONResponse

class APIKeyAuthPlugin(MiddlewarePlugin):
    @property
    def metadata(self) -> PluginMetadata:
        return PluginMetadata(
            name="api_key_auth",
            version="1.0.0",
            description="API key authentication",
            author="You",
            license="MIT"
        )
    
    @property
    def priority(self) -> int:
        return 30  # Run early (after WAF)
    
    async def before_request(self, request: Request):
        # Skip auth for public paths
        if request.url.path in ['/health', '/metrics']:
            return None
        
        # Validate API key
        api_key = request.headers.get('X-API-Key')
        if not api_key or not self._validate_key(api_key):
            return JSONResponse(
                {"error": "Unauthorized"},
                status_code=401
            )
        
        return None
    
    def _validate_key(self, key: str) -> bool:
        # Your validation logic
        valid_keys = self.config.get('valid_keys', [])
        return key in valid_keys
```

---

## Best Practices

### 1. Error Handling

Always handle errors gracefully:

```python
async def before_request(self, request: Request):
    try:
        # Your logic here
        pass
    except Exception as e:
        self.logger.error(f"Error in plugin: {e}")
        return None  # Don't crash the proxy
```

### 2. Logging

Use the built-in logger:

```python
self.logger.info("Informational message")
self.logger.warning("Warning message")
self.logger.error("Error message", exc_info=True)
self.logger.debug("Debug message")
```

### 3. Configuration

Provide sensible defaults:

```python
def __init__(self, config: Dict[str, Any] = None):
    super().__init__(config)
    self.timeout = self.config.get('timeout', 30)  # Default 30s
    self.retry_count = self.config.get('retry_count', 3)  # Default 3
```

### 4. Metadata

Provide complete metadata:

```python
@property
def metadata(self) -> PluginMetadata:
    return PluginMetadata(
        name="my_plugin",
        version="1.0.0",
        description="Clear, concise description",
        author="Your Name",
        license="MIT",
        homepage="https://github.com/you/my-plugin",
        dependencies=["other_plugin"],  # If any
        min_fastproxy_version="1.0.0"
    )
```

### 5. Testing

Test your plugin in isolation:

```python
import pytest
from my_plugin import MyPlugin

@pytest.mark.asyncio
async def test_plugin():
    plugin = MyPlugin(config={'key': 'value'})
    await plugin.on_load()
    
    # Test plugin functionality
    request = MockRequest()
    response = await plugin.before_request(request)
    
    assert response is None
```

---

## Troubleshooting

### Plugin Not Loading

1. Check plugin file is in `plugins/` directory
2. Ensure plugin class inherits from `BasePlugin`
3. Verify `metadata` property returns `PluginMetadata`
4. Check logs for import errors

### Plugin Disabled

1. Check `config.yaml` - is plugin enabled?
2. Check plugin dependencies are satisfied
3. Verify plugin didn't crash during startup

### Hot-Reload Not Working

1. Ensure plugin is loaded (check logs)
2. Verify plugin code is saved
3. Try manual reload via API or UI

---

## FAQ

**Q: Can plugins modify core FastProxy behavior?**
A: Yes, plugins can intercept requests/responses and modify behavior without changing core code.

**Q: Are plugins sandboxed?**
A: No, plugins run in the same process as FastProxy. They have full access to the system.

**Q: Can I distribute plugins?**
A: Yes! Plugins are just Python files. You can distribute them via GitHub, PyPI, or any file sharing.

**Q: What's the performance impact?**
A: Minimal. Plugins are called in the request path, so efficient plugins add negligible overhead.

**Q: Can plugins add new API endpoints?**
A: Yes, plugins can add FastAPI routes during `on_startup`.

**Q: How do I debug plugins?**
A: Use the built-in `self.logger` for logging. Set log level to DEBUG in config.yaml.

---

## Next Steps

1. **Create Your First Plugin**: Start with a simple middleware plugin
2. **Explore Examples**: Check `plugins/redis_cache.py` and `plugins/request_logger.py`
3. **Join the Community**: Share your plugins and get help
4. **Contribute**: Submit your plugins to the official plugin repository

Happy plugin development! 🚀
