# 📊 FastProxy vs nginx: Feature Comparison

**Last Updated**: February 18, 2026

This document provides a comprehensive comparison between FastProxy and nginx to help you understand when to use each tool.

---

## ✅ What FastProxy CAN Handle

### 1. HTTP/HTTPS Reverse Proxy ✅
- **Path-based routing** (like nginx `location` blocks)
- **Request/response forwarding** with header manipulation
- **Query string preservation**
- **Automatic HTTPS** via Let's Encrypt (like `certbot`)
- **Hot configuration reload** (no restart needed)

### 2. Security Features ✅
- **SSRF protection** (blocks internal IPs, metadata endpoints)
- **Rate limiting** (IP-based, sliding window)
- **CORS configuration**
- **Authentication** (JWT, API keys, Basic Auth)
- **Security headers** (CSP, HSTS, X-Frame-Options)
- **Request body size limits**
- **Input validation**

### 3. Observability ✅
- **Audit logging** (SQLite database)
- **Request/response logging**
- **Health checks** (`/health` endpoint)
- **Admin API** (status, stats, metrics)
- **Management UI** (Next.js dashboard)

### 4. Advanced Features ✅
- **X-Forwarded-* headers** (client IP, proto, host)
- **Connection pooling** (configurable keepalive)
- **Timeout configuration**
- **Path stripping** (`strip_path` option)
- **Async processing** (high concurrency)

---

## ❌ What FastProxy CANNOT Handle (vs nginx)

### 1. Protocol Support ❌

| Protocol | FastProxy | nginx |
|----------|-----------|-------|
| **HTTP/1.1** | ✅ | ✅ |
| **HTTP/2** | ⚠️ Via uvicorn | ✅ Native |
| **HTTP/3 (QUIC)** | ❌ | ✅ |
| **WebSockets** | ❌ Not implemented | ✅ |
| **gRPC** | ❌ | ✅ |
| **TCP/UDP proxying** | ❌ | ✅ (stream module) |
| **FastCGI** | ❌ | ✅ |
| **SCGI/uwsgi** | ❌ | ✅ |

### 2. Load Balancing ❌
- **No upstream servers** (single target per route)
- **No health checks** for backends
- **No failover** mechanisms
- **No load balancing algorithms** (round-robin, least-conn, ip-hash)
- **No sticky sessions**
- **No circuit breakers**

**nginx equivalent FastProxy lacks:**
```nginx
upstream backend {
    server backend1:8080 weight=5;
    server backend2:8080;
    server backend3:8080 backup;
}
```

### 3. Caching ❌
- **No HTTP caching** (no cache headers, no disk cache)
- **No CDN integration**
- **No microcaching**

**nginx equivalent FastProxy lacks:**
```nginx
proxy_cache_path /cache levels=1:2 keys_zone=cache:10m;
proxy_cache cache;
proxy_cache_valid 200 1h;
```

### 4. Static File Serving ⚠️
- FastProxy is **proxy-only** (can proxy to a static file server)
- nginx can serve static files **directly** with high performance

### 5. Advanced Routing ⚠️

| Feature | FastProxy | nginx |
|---------|-----------|-------|
| **Path prefix matching** | ✅ | ✅ |
| **Regex routing** | ❌ | ✅ |
| **Host-based routing** | ❌ | ✅ |
| **Header-based routing** | ❌ | ✅ |
| **URL rewriting** | ⚠️ Limited | ✅ Complex |

### 6. Performance Features ❌
- **No worker process model** (single Python process)
- **No built-in rate limiting at nginx scale** (100k+ req/s)
- **No zero-downtime reload** (Python restart vs nginx graceful)
- **No sendfile** for static files
- **No compression** (gzip, brotli) at proxy level

### 7. Enterprise Features ❌
- **No commercial support** (nginx Plus)
- **No JWT validation** at nginx level
- **No API gateway features** (request transformation, etc.)
- **No WAF integration**

---

## 🎯 Types of Proxies FastProxy Handles

### ✅ Supported

#### 1. Reverse Proxy ✅
- Forward client requests to backend servers
- Path-based routing
- Header manipulation

#### 2. API Gateway ⚠️ (Basic)
- Route to multiple backends
- Authentication/authorization
- Rate limiting
- **BUT**: No request/response transformation, no aggregation

#### 3. Application Load Balancer ❌ (Not really)
- Can route to multiple services
- **BUT**: No load balancing within a service (single target per route)

### ❌ Not Supported

1. **Forward Proxy** ❌
   - No CONNECT method support
   - No proxy authentication for outbound

2. **TCP/UDP Proxy** ❌
   - HTTP/HTTPS only

3. **WebSocket Proxy** ❌
   - No WebSocket support

4. **gRPC Proxy** ❌
   - No gRPC protocol support

5. **Transparent Proxy** ❌
   - No network-level proxying

---

## 📈 Use Cases: Where FastProxy Fits

### ✅ GOOD FIT (FastProxy is suitable)

#### 1. Microservices Gateway (Internal)
- Route `/auth` → Auth Service
- Route `/users` → User Service
- Route `/orders` → Order Service

**Example config:**
```yaml
routes:
  - path: /auth
    target: http://auth-service:8000
  - path: /users
    target: http://user-service:8000
  - path: /orders
    target: http://order-service:8000
```

#### 2. Development/Testing
- Quick proxy setup
- Local development routing
- API mocking/testing

#### 3. Simple Reverse Proxy (Low-Medium Traffic)
- < 1000 requests/sec
- Single backend per route
- Basic security requirements

#### 4. Python-Native Environments
- Already using Python stack
- Need programmable proxy logic
- Custom middleware requirements

#### 5. API Security Layer
- Add authentication to legacy APIs
- CORS management
- SSRF protection

### ⚠️ MARGINAL FIT (Consider nginx instead)

#### 1. High-Traffic Production (> 10k req/s)
- **FastProxy**: Python async (~5-10k req/s)
- **nginx**: C-based (~50-100k req/s)

#### 2. Static + Dynamic Content
- **FastProxy**: Proxy everything
- **nginx**: Serve static directly, proxy dynamic

#### 3. Multi-Protocol Needs
- **FastProxy**: HTTP/HTTPS only
- **nginx**: HTTP, gRPC, WebSocket, TCP, UDP

### ❌ BAD FIT (Use nginx/HAProxy/Envoy)

#### 1. Load Balancing Across Multiple Backends
- **Need**: Upstream health checks, failover
- **Use**: nginx, HAProxy

#### 2. WebSocket/gRPC Applications
- **Need**: WebSocket, gRPC support
- **Use**: nginx, Envoy

#### 3. CDN/Caching Layer
- **Need**: HTTP caching, compression
- **Use**: nginx, Varnish

#### 4. TCP/UDP Proxying
- **Need**: Database proxying, game servers
- **Use**: HAProxy, nginx stream

#### 5. Enterprise-Scale API Gateway
- **Need**: Request transformation, circuit breakers, observability
- **Use**: Kong, Apigee, AWS API Gateway

---

## 🏆 Summary: FastProxy vs nginx

| Aspect | FastProxy | nginx |
|--------|-----------|-------|
| **Use Case** | Simple HTTP reverse proxy, API gateway | Universal web server & proxy |
| **Performance** | 5-10k req/s | 50-100k req/s |
| **Protocols** | HTTP/1.1, HTTPS | HTTP/1.1, HTTP/2, HTTP/3, WebSocket, gRPC, TCP, UDP |
| **Load Balancing** | ❌ | ✅ Multiple algorithms |
| **Caching** | ❌ | ✅ Advanced |
| **WebSockets** | ❌ | ✅ |
| **Configuration** | YAML, hot-reload | nginx.conf, reload |
| **Programmability** | ✅ Python (easy to extend) | ⚠️ Lua (complex) |
| **Security** | ✅ SSRF, auth, rate limit | ✅ + WAF options |
| **Management UI** | ✅ Built-in Next.js UI | ❌ Third-party only |
| **Learning Curve** | Easy (Python developers) | Moderate-Hard |
| **Best For** | Python shops, simple proxying, dev/test | Production, high-traffic, complex routing |

---

## 💡 Recommendations

### Use FastProxy when:
- ✅ You need a simple reverse proxy
- ✅ You're already in a Python ecosystem
- ✅ You need custom middleware/logic
- ✅ Traffic < 5k requests/sec
- ✅ You want a management UI out of the box
- ✅ You need programmable routing in Python
- ✅ Development and testing environments

### Use nginx when:
- ✅ You need production-grade performance
- ✅ You need load balancing across multiple backends
- ✅ You need HTTP caching
- ✅ You need WebSocket/gRPC support
- ✅ Traffic > 10k requests/sec
- ✅ You need static file serving
- ✅ You need multiple protocol support

### Use Both (Hybrid Approach):

```
Internet → nginx (TLS, static, caching, port 443)
           ↓
       FastProxy (auth, routing, business logic, port 8000)
           ↓
       Backend Services (microservices)
```

**Benefits:**
- nginx handles what it's best at (TLS termination, static files, caching, high-performance)
- FastProxy handles Python-friendly business logic (authentication, SSRF protection, custom routing, audit logging)
- Best of both worlds: Performance + Flexibility

---

## 📊 Performance Benchmarks (Approximate)

### Requests per Second (single instance)

| Scenario | FastProxy | nginx |
|----------|-----------|-------|
| **Simple proxy (no auth)** | 5,000-8,000 req/s | 50,000-100,000 req/s |
| **With authentication** | 3,000-5,000 req/s | 40,000-80,000 req/s |
| **With rate limiting** | 2,000-4,000 req/s | 30,000-60,000 req/s |
| **Static file serving** | N/A (proxy only) | 100,000+ req/s |

### Latency (p95)

| Scenario | FastProxy | nginx |
|----------|-----------|-------|
| **Simple proxy** | 5-10ms | 1-3ms |
| **With auth/logging** | 10-20ms | 2-5ms |

**Note**: These are approximate figures. Actual performance depends on:
- Hardware (CPU, RAM, network)
- Backend response times
- Request complexity
- Configuration (connection pools, timeouts)

---

## 🔮 Future Enhancements (Potential)

Features that could be added to FastProxy to close the gap with nginx:

### High Priority
- [ ] **Load balancing** (upstream servers with health checks)
- [ ] **WebSocket support** (proxy WebSocket connections)
- [ ] **HTTP/2 native support** (beyond uvicorn)
- [ ] **Response caching** (basic HTTP caching)

### Medium Priority
- [ ] **Circuit breakers** (automatic failover)
- [ ] **Regex routing** (advanced path matching)
- [ ] **Host-based routing** (virtual hosts)
- [ ] **Request/response transformation** (body modification)
- [ ] **Compression** (gzip, brotli)

### Low Priority
- [ ] **gRPC support** (gRPC proxying)
- [ ] **Static file serving** (optional built-in)
- [ ] **Metrics export** (Prometheus format)
- [ ] **Distributed tracing** (OpenTelemetry)

---

## 🤝 Contributing

If you'd like to help add any of these features, please:
1. Check existing issues/PRs
2. Open a discussion for major features
3. Submit a pull request

See [CONTRIBUTING.md](../CONTRIBUTING.md) for guidelines.

---

## 📚 Additional Resources

- [FastProxy Documentation](../README.md)
- [nginx Documentation](https://nginx.org/en/docs/)
- [HAProxy Documentation](https://www.haproxy.org/)
- [Envoy Proxy](https://www.envoyproxy.io/)
- [API Gateway Comparison](https://www.nginx.com/blog/microservices-api-gateways/)

---

## 📝 Conclusion

FastProxy and nginx serve different purposes:

- **FastProxy** is a **Python-based, developer-friendly reverse proxy** perfect for:
  - Internal microservices routing
  - API security layers
  - Development/testing environments
  - Python-native stacks

- **nginx** is a **production-grade, high-performance web server and proxy** perfect for:
  - Internet-facing services
  - High-traffic applications
  - Static + dynamic content
  - Complex routing and caching

Choose based on your requirements, or use both in a hybrid architecture for maximum benefit.

---

**Questions or feedback?**  
Open an issue: https://github.com/rajeevdiligent/fastproxy/issues
