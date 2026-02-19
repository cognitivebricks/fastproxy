# Implementation Plan: HTTP Caching & WAF

**Date**: February 18, 2026  
**Estimated Total Time**: 3-4 weeks (for production-ready implementation)

---

## 📋 Overview

This document outlines the implementation plan for adding two major features to FastProxy:
1. **HTTP Caching** - Response caching to improve performance
2. **WAF (Web Application Firewall)** - Security protection against common attacks

---

## 🗂️ Feature 1: HTTP Caching

### Goals
- Cache backend responses to reduce latency and backend load
- Support multiple cache backends (in-memory, Redis)
- Respect HTTP cache headers (Cache-Control, ETag, Vary)
- Provide cache invalidation mechanisms
- Add cache statistics and monitoring

### Components to Build

#### 1.1 Cache Backend Interface (2-3 days)

**File**: `cache/backend.py`

**Tasks**:
- [ ] Create abstract `CacheBackend` base class
- [ ] Implement `MemoryCache` backend (dict-based, LRU eviction)
- [ ] Implement `RedisCache` backend (using `redis-py`)
- [ ] Add cache key generation (hash of URL + headers)
- [ ] Add TTL support
- [ ] Add cache size limits

**Complexity**: Medium  
**Time**: 2-3 days

```python
# Pseudocode structure
class CacheBackend(ABC):
    async def get(self, key: str) -> Optional[CachedResponse]
    async def set(self, key: str, value: CachedResponse, ttl: int)
    async def delete(self, key: str)
    async def clear(self, pattern: str = "*")
    async def stats() -> CacheStats

class MemoryCache(CacheBackend):
    # LRU cache with size limit
    
class RedisCache(CacheBackend):
    # Redis-backed cache
```

#### 1.2 Cache Middleware (3-4 days)

**File**: `cache/middleware.py`

**Tasks**:
- [ ] Create `CacheMiddleware` class
- [ ] Implement cache key generation (consider Vary headers)
- [ ] Check cache before forwarding request
- [ ] Store response in cache after receiving from backend
- [ ] Handle cache headers (Cache-Control, ETag, Expires)
- [ ] Support conditional requests (If-None-Match, If-Modified-Since)
- [ ] Add cache bypass rules (POST, authenticated requests, etc.)
- [ ] Add X-Cache header (HIT/MISS/BYPASS)

**Complexity**: High  
**Time**: 3-4 days

```python
# Pseudocode
class CacheMiddleware:
    async def __call__(self, request, call_next):
        # 1. Check if request is cacheable
        if not self.is_cacheable(request):
            return await call_next(request)
        
        # 2. Generate cache key
        key = self.generate_key(request)
        
        # 3. Check cache
        cached = await self.cache.get(key)
        if cached and not cached.is_expired():
            return self.build_response(cached, hit=True)
        
        # 4. Forward request
        response = await call_next(request)
        
        # 5. Store in cache if response is cacheable
        if self.is_response_cacheable(response):
            await self.cache.set(key, response, ttl=self.get_ttl(response))
        
        return response
```

#### 1.3 Cache Configuration (1 day)

**File**: Update `config.yaml`

**Tasks**:
- [ ] Add cache configuration section
- [ ] Add per-route cache settings
- [ ] Add cache invalidation rules

**Complexity**: Low  
**Time**: 1 day

```yaml
# Example config
cache:
  enabled: true
  backend: redis  # or 'memory'
  default_ttl: 300  # 5 minutes
  max_size: 1000  # Max entries (memory backend)
  
  redis:
    host: localhost
    port: 6379
    db: 0
  
  rules:
    - path: /api/users
      ttl: 60
      cache_methods: ["GET"]
    - path: /static
      ttl: 3600
    - path: /admin
      enabled: false  # Don't cache admin routes
```

#### 1.4 Cache Admin API (2 days)

**File**: `cache/api.py`

**Tasks**:
- [ ] Add cache statistics endpoint
- [ ] Add cache clear endpoint
- [ ] Add cache invalidation endpoint (by pattern)
- [ ] Add cache warmup endpoint

**Complexity**: Low  
**Time**: 2 days

```python
# Endpoints
GET /cache/stats        # Cache hit/miss rates, size, etc.
POST /cache/clear       # Clear all cache
DELETE /cache/keys      # Delete by pattern
POST /cache/warmup      # Preload cache
```

#### 1.5 Tests & Documentation (2-3 days)

**Tasks**:
- [ ] Unit tests for cache backends
- [ ] Integration tests for cache middleware
- [ ] Load tests to verify performance improvement
- [ ] Documentation (usage, configuration)

**Complexity**: Medium  
**Time**: 2-3 days

### Caching Subtotal: **10-13 days** (2-2.5 weeks)

---

## 🛡️ Feature 2: WAF (Web Application Firewall)

### Goals
- Protect against common web attacks (OWASP Top 10)
- SQL injection detection
- XSS (Cross-Site Scripting) detection
- Path traversal detection
- Command injection detection
- Request validation and sanitization
- IP blocking and rate limiting (advanced)
- Logging and alerting

### Components to Build

#### 2.1 WAF Rule Engine (3-4 days)

**File**: `waf/engine.py`

**Tasks**:
- [ ] Create `WAFRule` base class
- [ ] Implement rule matching (regex, string, custom)
- [ ] Add rule priority system
- [ ] Add rule actions (block, log, allow)
- [ ] Add rule chaining (multiple rules)

**Complexity**: High  
**Time**: 3-4 days

```python
# Pseudocode
class WAFRule(ABC):
    def __init__(self, name: str, severity: str, action: str):
        self.name = name
        self.severity = severity  # low, medium, high, critical
        self.action = action  # block, log, allow
    
    @abstractmethod
    async def check(self, request: Request) -> WAFRuleResult:
        pass

class RegexRule(WAFRule):
    def __init__(self, pattern: str, **kwargs):
        self.pattern = re.compile(pattern)
    
    async def check(self, request):
        # Check URL, headers, body against pattern
        pass
```

#### 2.2 Attack Detection Rules (4-5 days)

**Files**: `waf/rules/*.py`

**Tasks**:
- [ ] SQL Injection detection (`rules/sql_injection.py`)
  - Pattern matching for SQL keywords (UNION, SELECT, DROP)
  - Encoded variations detection
- [ ] XSS detection (`rules/xss.py`)
  - Script tag detection
  - Event handler detection (onclick, onerror)
  - Encoded XSS payloads
- [ ] Path traversal (`rules/path_traversal.py`)
  - `../`, `..%2F` detection
  - Absolute path detection
- [ ] Command injection (`rules/command_injection.py`)
  - Shell metacharacters (`;`, `|`, `&&`)
  - Common commands (cat, wget, curl)
- [ ] Protocol attacks (`rules/protocol.py`)
  - HTTP smuggling detection
  - Request splitting
  - Invalid HTTP methods
- [ ] Anomaly detection (`rules/anomaly.py`)
  - Unusual request sizes
  - Suspicious headers
  - Abnormal parameter counts

**Complexity**: High  
**Time**: 4-5 days

```python
# Example: SQL Injection Rule
class SQLInjectionRule(WAFRule):
    SQL_PATTERNS = [
        r"(\b(union|select|insert|update|delete|drop|create|alter)\b)",
        r"(--|\#|\/\*)",  # SQL comments
        r"(\b(or|and)\b\s+[\d\w]+=[\d\w]+)",  # OR 1=1
        r"(;.*\b(drop|delete|update|insert)\b)",
    ]
    
    async def check(self, request):
        # Check URL params, headers, body
        for pattern in self.SQL_PATTERNS:
            if re.search(pattern, request.url.query, re.IGNORECASE):
                return WAFRuleResult(
                    blocked=True,
                    rule=self.name,
                    message="SQL injection detected in query string"
                )
        return WAFRuleResult(blocked=False)
```

#### 2.3 WAF Middleware (3-4 days)

**File**: `waf/middleware.py`

**Tasks**:
- [ ] Create `WAFMiddleware` class
- [ ] Run all enabled rules against request
- [ ] Handle blocking (return 403 with custom page)
- [ ] Log all violations
- [ ] Add X-WAF-Status header
- [ ] Add whitelisting/bypassing for trusted IPs
- [ ] Add learning mode (log only, no blocking)

**Complexity**: Medium  
**Time**: 3-4 days

```python
# Pseudocode
class WAFMiddleware:
    def __init__(self, rules: List[WAFRule], mode: str = "block"):
        self.rules = rules
        self.mode = mode  # block, log, off
    
    async def __call__(self, request, call_next):
        # Check IP whitelist
        if self.is_whitelisted(request.client.host):
            return await call_next(request)
        
        # Run all rules
        violations = []
        for rule in self.rules:
            result = await rule.check(request)
            if result.blocked:
                violations.append(result)
                
                # Log violation
                await self.log_violation(request, result)
                
                # Block if in block mode
                if self.mode == "block":
                    return self.block_response(result)
        
        # Add WAF header
        response = await call_next(request)
        response.headers["X-WAF-Status"] = "pass"
        return response
```

#### 2.4 IP Reputation & Blocking (2 days)

**File**: `waf/ip_reputation.py`

**Tasks**:
- [ ] IP blacklist management
- [ ] IP whitelist management
- [ ] Automatic IP blocking (threshold-based)
- [ ] Integration with threat intelligence feeds (optional)

**Complexity**: Medium  
**Time**: 2 days

```python
# Pseudocode
class IPReputation:
    def __init__(self):
        self.blacklist = set()
        self.whitelist = set()
        self.violation_count = {}  # Track violations per IP
    
    def is_blocked(self, ip: str) -> bool:
        if ip in self.whitelist:
            return False
        if ip in self.blacklist:
            return True
        # Check violation count
        if self.violation_count.get(ip, 0) > threshold:
            self.blacklist.add(ip)
            return True
        return False
    
    def record_violation(self, ip: str):
        self.violation_count[ip] = self.violation_count.get(ip, 0) + 1
```

#### 2.5 WAF Configuration (1-2 days)

**File**: Update `config.yaml`

**Tasks**:
- [ ] Add WAF configuration section
- [ ] Per-rule configuration (enable/disable)
- [ ] Whitelist/blacklist configuration
- [ ] Custom error pages

**Complexity**: Low  
**Time**: 1-2 days

```yaml
# Example config
waf:
  enabled: true
  mode: block  # block, log, off
  
  rules:
    sql_injection:
      enabled: true
      severity: critical
      action: block
    
    xss:
      enabled: true
      severity: high
      action: block
    
    path_traversal:
      enabled: true
      severity: high
      action: block
  
  ip_reputation:
    blacklist:
      - "192.168.1.100"
    whitelist:
      - "10.0.0.0/8"  # Internal network
    auto_block_threshold: 10  # violations
  
  custom_error_page: "/etc/fastproxy/waf_blocked.html"
```

#### 2.6 WAF Admin API & Dashboard (2-3 days)

**File**: `waf/api.py`

**Tasks**:
- [ ] WAF statistics endpoint (violations, blocked IPs)
- [ ] Rule management endpoints (enable/disable)
- [ ] IP management endpoints (add/remove from lists)
- [ ] View recent violations
- [ ] Dashboard UI updates (optional)

**Complexity**: Medium  
**Time**: 2-3 days

```python
# Endpoints
GET /waf/stats           # Violation stats, top attackers
GET /waf/rules           # List all rules and status
PUT /waf/rules/{rule}    # Enable/disable rule
GET /waf/violations      # Recent violations
POST /waf/ip/block       # Block IP
DELETE /waf/ip/block     # Unblock IP
```

#### 2.7 Tests & Documentation (2-3 days)

**Tasks**:
- [ ] Unit tests for each rule
- [ ] Integration tests for WAF middleware
- [ ] Penetration testing (test actual attacks)
- [ ] Documentation (rules, configuration, tuning)

**Complexity**: Medium  
**Time**: 2-3 days

### WAF Subtotal: **17-24 days** (3.5-5 weeks)

---

## 📅 Implementation Timeline

### Option 1: Sequential Implementation (Recommended for Quality)

| Phase | Feature | Duration | Cumulative |
|-------|---------|----------|------------|
| **Phase 1** | HTTP Caching | 2-2.5 weeks | 2-2.5 weeks |
| **Phase 2** | WAF | 3.5-5 weeks | 5.5-7.5 weeks |
| **Total** | Both Features | **5.5-7.5 weeks** | **~1.5-2 months** |

### Option 2: Parallel Implementation (Faster, Needs 2 Developers)

| Phase | Dev 1 | Dev 2 | Duration |
|-------|-------|-------|----------|
| **Week 1-2** | Caching Backend + Middleware | WAF Engine + Rules (SQL, XSS) | 2 weeks |
| **Week 3-4** | Cache Admin API + Tests | WAF Rules (Path, Cmd) + Middleware | 2 weeks |
| **Total** | | | **3-4 weeks** |

### Option 3: MVP (Minimum Viable Product)

Focus on core features only, skip advanced functionality:

| Feature | Scope | Duration |
|---------|-------|----------|
| **Caching MVP** | In-memory only, basic TTL, no invalidation | 1 week |
| **WAF MVP** | SQL injection + XSS detection only, block mode only | 1.5 weeks |
| **Total** | | **2.5 weeks** |

---

## 🎯 Recommended Approach

### For Best Results: **3-4 Weeks (Parallel with 1 Developer)**

**Week 1: Caching Foundation**
- Days 1-2: Cache backend (memory + Redis)
- Days 3-5: Cache middleware (basic)

**Week 2: Caching Complete + WAF Start**
- Days 1-2: Cache admin API
- Days 3-5: WAF engine + SQL injection rule

**Week 3: WAF Core Rules**
- Days 1-2: XSS detection
- Days 3-5: Path traversal + command injection

**Week 4: Integration & Polish**
- Days 1-2: WAF middleware + IP reputation
- Days 3-4: Tests + documentation
- Day 5: Bug fixes + refinement

---

## 📦 Dependencies to Add

### Caching Dependencies
```txt
redis>=5.0.0           # Redis client
hiredis>=2.0.0         # Fast Redis parser
cachetools>=5.3.0      # LRU cache utilities
```

### WAF Dependencies
```txt
# No additional dependencies required
# (uses Python stdlib: re, ipaddress, etc.)
```

---

## 🧪 Testing Strategy

### Caching Tests
1. **Unit Tests**: Cache backends (memory, Redis)
2. **Integration Tests**: Cache middleware with actual requests
3. **Load Tests**: Verify performance improvement (JMeter, Locust)
4. **Cache Invalidation Tests**: Ensure stale data is removed

### WAF Tests
1. **Unit Tests**: Each WAF rule individually
2. **Attack Tests**: Actual SQL injection, XSS payloads
3. **False Positive Tests**: Ensure legitimate requests pass
4. **Performance Tests**: Ensure WAF doesn't add significant latency

---

## 📈 Expected Performance Impact

### Caching
- **Cache Hit**: ~1-2ms latency (vs 10-100ms backend)
- **Cache Miss**: Same as before + ~2-5ms cache check overhead
- **Backend Load Reduction**: 50-90% (depends on cache hit rate)

### WAF
- **Per-Request Overhead**: ~2-5ms (for all rules)
- **False Positive Rate**: Target < 0.1%
- **Attack Detection Rate**: Target > 95%

---

## 🔄 Maintenance & Ongoing Work

### Caching
- Monitor cache hit rates
- Tune TTL values based on usage
- Add cache warming for popular routes
- Monitor Redis memory usage

### WAF
- Update rules based on new attack patterns
- Review false positives and tune rules
- Monitor blocked IPs and violations
- Update threat intelligence feeds

---

## 💰 Cost Estimate (If Hiring)

### Developer Rates (Approximate)
- **Junior**: $50-75/hr × 160 hrs = $8,000-12,000
- **Mid-level**: $75-100/hr × 140 hrs = $10,500-14,000
- **Senior**: $100-150/hr × 120 hrs = $12,000-18,000

### Infrastructure (Ongoing)
- **Redis**: ~$20-50/month (managed service)
- **Monitoring**: ~$10-30/month (if using external)

---

## 🚀 Next Steps

1. **Review this plan** and decide on scope (MVP vs Full)
2. **Choose implementation approach** (sequential, parallel, or MVP)
3. **Set up development environment** (Redis, testing tools)
4. **Create feature branch** (`git checkout -b feature/caching-waf`)
5. **Start with caching** (lower complexity, immediate value)
6. **Implement WAF** (higher complexity, critical security)
7. **Test thoroughly** (security is critical)
8. **Deploy gradually** (canary deployment, monitor errors)

---

## 📞 Questions?

- Technical questions: Open an issue
- Implementation help: Create a discussion
- Security concerns: Email security@fastproxy.com

---

**Ready to start? Let me know and I can begin implementation immediately!**
