# HTTP Caching & WAF Usage Guide

**Version**: MVP 1.0  
**Date**: February 18, 2026

This guide covers the MVP implementation of HTTP Caching and Web Application Firewall (WAF) features in FastProxy.

---

## 🎯 Features Included (MVP)

### ✅ HTTP Caching
- **In-memory caching** with LRU eviction
- **Configurable TTL** (Time To Live)
- **Cache-Control header** support
- **Cache statistics** (hit/miss rates)
- **Admin API** for cache management

### ✅ WAF (Web Application Firewall)
- **SQL Injection detection** with 25+ patterns
- **XSS detection** with 40+ patterns
- **Configurable modes** (block, log, off)
- **IP whitelisting**
- **Attack statistics**

---

## 📖 Configuration

### Enable Caching

Edit `config.yaml`:

```yaml
cache:
  enabled: true           # Enable caching
  default_ttl: 300       # Default 5 minutes
  max_size: 1000         # Max cache entries
  cache_methods: ["GET", "HEAD"]
  bypass_paths: ["/admin", "/auth", "/audit", "/cache"]
```

**Configuration Options:**
- `enabled`: Turn caching on/off
- `default_ttl`: Default cache duration in seconds (can be overridden by Cache-Control headers)
- `max_size`: Maximum number of cached responses (LRU eviction)
- `cache_methods`: HTTP methods to cache (typically GET and HEAD)
- `bypass_paths`: Paths that should never be cached

### Enable WAF

Edit `config.yaml`:

```yaml
waf:
  enabled: true
  mode: block  # block, log, or off
  
  whitelist_ips: []
    # - "10.0.0.0/8"
  
  rules:
    sql_injection:
      enabled: true
      severity: critical
      action: block
    
    xss:
      enabled: true
      severity: high
      action: block
```

**Configuration Options:**
- `enabled`: Turn WAF on/off
- `mode`: 
  - `block`: Block malicious requests (production)
  - `log`: Log attacks but allow requests (testing/tuning)
  - `off`: Disable WAF
- `whitelist_ips`: List of trusted IPs/CIDR ranges to bypass WAF
- `rules`: Individual rule configuration

---

## 🚀 Usage

### Start FastProxy

```bash
# Make sure cache and WAF are enabled in config.yaml
python main.py
```

You should see:
```
✅ Cache enabled: max_size=1000
✅ WAF enabled: mode=block, rules=2, whitelist_ips=0
```

### Test Caching

```bash
# First request (cache MISS)
curl -v http://localhost:8000/api/health

# Look for these headers:
# X-Cache-Status: MISS

# Second request (cache HIT)
curl -v http://localhost:8000/api/health

# Look for these headers:
# X-Cache-Status: HIT
# Age: 5  (seconds since cached)
```

### Test WAF (SQL Injection)

```bash
# This should be BLOCKED
curl "http://localhost:8000/api/test?id=1' OR '1'='1"

# Response:
{
  "error": "Forbidden",
  "message": "Request blocked by Web Application Firewall",
  "violations": [{
    "blocked": true,
    "rule": "SQL Injection",
    "severity": "critical",
    "message": "SQL Injection detected in URL"
  }]
}
```

### Test WAF (XSS)

```bash
# This should be BLOCKED
curl "http://localhost:8000/api/test?name=<script>alert('xss')</script>"

# Response:
{
  "error": "Forbidden",
  "message": "Request blocked by Web Application Firewall",
  "violations": [{
    "blocked": true,
    "rule": "Cross-Site Scripting (XSS)",
    "severity": "high",
    "message": "Cross-Site Scripting (XSS) detected in URL"
  }]
}
```

---

## 📊 Admin API

### Cache Statistics

```bash
# Get cache stats (requires admin auth)
curl -u admin:yourpassword http://localhost:8000/cache/stats

# Response:
{
  "enabled": true,
  "hits": 45,
  "misses": 12,
  "bypasses": 8,
  "size": 35,
  "evictions": 0,
  "hit_rate": 78.95,
  "total_requests": 65
}
```

### Clear Cache

```bash
# Clear all cache entries (requires admin auth)
curl -X POST -u admin:yourpassword http://localhost:8000/cache/clear

# Response:
{
  "success": true,
  "entries_cleared": 35,
  "message": "Successfully cleared 35 cache entries"
}
```

### WAF Statistics

```bash
# Get WAF stats (requires admin auth)
curl -u admin:yourpassword http://localhost:8000/waf/stats

# Response:
{
  "enabled": true,
  "mode": "block",
  "requests_checked": 1250,
  "attacks_blocked": 15,
  "attacks_logged": 0,
  "sql_injection_attempts": 8,
  "xss_attempts": 7,
  "block_rate": 1.2
}
```

### WAF Rules

```bash
# List all WAF rules (requires admin auth)
curl -u admin:yourpassword http://localhost:8000/waf/rules

# Response:
{
  "mode": "block",
  "total_rules": 2,
  "enabled_rules": 2,
  "rules": [
    {
      "name": "SQL Injection",
      "enabled": true,
      "severity": "critical",
      "action": "block",
      "matches": 8
    },
    {
      "name": "Cross-Site Scripting (XSS)",
      "enabled": true,
      "severity": "high",
      "action": "block",
      "matches": 7
    }
  ]
}
```

---

## 🔧 Tuning & Optimization

### Caching

**Increase Cache Size** (if you have memory):
```yaml
cache:
  max_size: 5000  # Store more entries
```

**Adjust TTL** based on content update frequency:
```yaml
cache:
  default_ttl: 3600  # 1 hour for mostly static content
  default_ttl: 60    # 1 minute for frequently changing content
```

**Bypass Paths** - Don't cache dynamic content:
```yaml
cache:
  bypass_paths:
    - "/admin"
    - "/auth"
    - "/api/user"  # User-specific data
    - "/api/cart"  # Shopping cart
```

### WAF

**Testing Mode** - Log attacks without blocking:
```yaml
waf:
  mode: log  # Test mode
```

**Whitelist Trusted IPs**:
```yaml
waf:
  whitelist_ips:
    - "10.0.0.0/8"      # Internal network
    - "192.168.1.100"   # Your admin IP
```

**Disable Specific Rules** (if false positives):
```yaml
waf:
  rules:
    sql_injection:
      enabled: true
    xss:
      enabled: false  # Disable if causing issues
```

---

## 🐛 Troubleshooting

### Caching Issues

**Problem**: Cache not working

**Check**:
1. Is cache enabled in config? `cache.enabled: true`
2. Check logs for "Cache enabled" message
3. Look for `X-Cache-Status` header in responses

**Problem**: Too many cache misses

**Check**:
1. Are requests authenticated? (Authenticated requests bypass cache)
2. Are requests using GET/HEAD methods?
3. Check if paths are in `bypass_paths`

### WAF Issues

**Problem**: Legitimate requests blocked

**Solution**:
1. Switch to log mode: `waf.mode: log`
2. Review logs to see which patterns matched
3. Whitelist your IP if testing
4. Disable problematic rule if necessary

**Problem**: WAF not blocking attacks

**Check**:
1. Is WAF enabled? `waf.enabled: true`
2. Is mode set to `block`?
3. Check logs for "WAF enabled" message
4. Verify rules are enabled

---

## 📈 Performance Impact

### Caching
- **Cache HIT**: ~1-2ms (vs 10-100ms backend)
- **Cache MISS**: +2-5ms overhead
- **Memory**: ~1-5MB per 1000 entries (depends on response size)

### WAF
- **Per-Request Overhead**: ~2-5ms
- **CPU**: Minimal (regex matching)
- **False Positive Rate**: < 0.1% (in testing)

---

## 🎯 Next Steps (Future Enhancements)

Not included in MVP, but possible future additions:

### Caching
- [ ] Redis backend support
- [ ] Cache invalidation by pattern
- [ ] Cache warming
- [ ] Per-route TTL configuration
- [ ] Vary header support

### WAF
- [ ] Path traversal detection
- [ ] Command injection detection
- [ ] IP reputation system
- [ ] Custom rules via config
- [ ] Request rate limiting per IP
- [ ] GeoIP blocking

---

## 📚 References

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [HTTP Caching](https://developer.mozilla.org/en-US/docs/Web/HTTP/Caching)
- [SQL Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
- [XSS Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html)

---

## 🤝 Support

- **Issues**: https://github.com/rajeevdiligent/fastproxy/issues
- **Discussions**: https://github.com/rajeevdiligent/fastproxy/discussions
- **Documentation**: `/docs`

---

**Happy Proxying! 🚀**
