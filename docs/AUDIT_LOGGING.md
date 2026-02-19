# 📊 Audit Logging Guide

## Overview

FastProxy uses a **hybrid audit logging approach** that combines:
- ✅ **Complete audit trail** in SQLite database (all requests)
- ✅ **Real-time visibility** in log files (errors and important events)

This gives you the best of both worlds: comprehensive audit data for compliance and analysis, plus immediate visibility into problems for troubleshooting.

---

## Architecture

### Dual Logging System

```
┌─────────────────┐
│  HTTP Request   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────┐
│   AuditMiddleware       │
└────────┬────────────────┘
         │
         ├──────────────────────┐
         │                      │
         ▼                      ▼
┌──────────────────┐   ┌──────────────────┐
│  audit/audit.db  │   │ logs/fastproxy.  │
│                  │   │      log         │
│ ✅ ALL requests  │   │ ✅ Errors only   │
│ ✅ Queryable     │   │ ✅ Slow requests │
│ ✅ Structured    │   │ ✅ Real-time     │
└──────────────────┘   └──────────────────┘
```

### What Goes Where

| Event Type | Database | Log File | Why |
|------------|----------|----------|-----|
| **Successful requests (200, 304)** | ✅ | ❌ | Keeps logs clean |
| **Client errors (4xx)** | ✅ | ✅ | Need visibility |
| **Server errors (5xx)** | ✅ | ✅ | Critical issues |
| **Slow requests (>2s)** | ✅ | ✅ | Performance monitoring |
| **Admin actions** | ✅ | ✅ | Security audit |
| **Exceptions** | ✅ | ✅ (with traceback) | Debugging |

---

## Configuration

### In `config.yaml`

```yaml
logging:
  level: INFO
  file: "logs/fastproxy.log"
  
  # Audit logging to file (in addition to database)
  audit_to_file:
    enabled: true              # Enable hybrid logging
    log_errors: true           # Log 4xx and 5xx responses
    log_slow_requests: true    # Log slow requests
    slow_threshold_ms: 2000    # Slow = >2 seconds
    log_admin_actions: true    # Log admin actions (always logged)
```

### Configuration Options

#### **1. Enable/Disable File Logging**

```yaml
audit_to_file:
  enabled: false  # Database only (clean logs)
```

#### **2. Error Logging**

```yaml
audit_to_file:
  enabled: true
  log_errors: true  # Log 4xx and 5xx to file
```

**What it logs:**
- `4xx` responses → `WARNING` level
- `5xx` responses → `ERROR` level
- Exceptions → `ERROR` with traceback

#### **3. Slow Request Logging**

```yaml
audit_to_file:
  enabled: true
  log_slow_requests: true
  slow_threshold_ms: 2000  # Adjust threshold (milliseconds)
```

**Examples:**
- `1000` = Log requests >1 second
- `5000` = Log requests >5 seconds
- `500` = Log requests >500ms (more verbose)

**Logged at:** `WARNING` level

#### **4. Admin Action Logging**

```yaml
audit_to_file:
  enabled: true
  log_admin_actions: true  # Always logged (cannot disable)
```

**Admin actions are always logged to file** for security auditing, regardless of this setting.

---

## Log Output Examples

### Successful Request (Database Only)

**Request:**
```bash
curl http://localhost:8000/api/users
# 200 OK, 45ms
```

**Database:** ✅ Logged
```sql
SELECT * FROM audit_log WHERE path = '/api/users';
-- timestamp: 2026-02-18T10:30:45
-- status_code: 200
-- duration_ms: 45
```

**Log File:** ❌ Not logged (keeps logs clean)

---

### Client Error (4xx)

**Request:**
```bash
curl http://localhost:8000/api/nonexistent
# 404 Not Found, 12ms
```

**Database:** ✅ Logged

**Log File:** ✅ Logged
```log
2026-02-18 10:30:45,123 - audit.middleware - WARNING - HTTP 404: 192.168.1.100 GET /api/nonexistent (12ms)
```

---

### Server Error (5xx)

**Request:**
```bash
curl http://localhost:8000/api/broken
# 500 Internal Server Error, 234ms
```

**Database:** ✅ Logged

**Log File:** ✅ Logged
```log
2026-02-18 10:31:12,456 - audit.middleware - ERROR - HTTP 500: 192.168.1.100 GET /api/broken (234ms)
```

---

### Slow Request

**Request:**
```bash
curl http://localhost:8000/api/reports
# 200 OK, 3456ms (>2 seconds)
```

**Database:** ✅ Logged

**Log File:** ✅ Logged
```log
2026-02-18 10:32:05,789 - audit.middleware - WARNING - Slow request: HTTP 200: 192.168.1.50 GET /api/reports (3456ms)
```

---

### Exception During Request

**Request:**
```bash
curl http://localhost:8000/api/crash
# Exception: database connection failed
```

**Database:** ✅ Logged (status_code: 500)

**Log File:** ✅ Logged with full traceback
```log
2026-02-18 10:33:22,123 - audit.middleware - ERROR - Request exception: 192.168.1.100 GET /api/crash - Connection refused (123ms)
Traceback (most recent call last):
  File "audit/middleware.py", line 89, in dispatch
    response = await call_next(request)
  ...
ConnectionError: Connection refused
```

---

### Admin Action

**Action:**
```bash
curl -X POST http://localhost:8000/admin/reload \
  -H "Authorization: Bearer admin-token"
```

**Database:** ✅ Logged

**Log File:** ✅ Logged
```log
2026-02-18 10:34:15,456 - audit.logger - INFO - Admin action logged: config_reload from 192.168.1.200
```

---

## Real-Time Monitoring

### Watch Logs Live

```bash
# See all important events
tail -f logs/fastproxy.log

# Only errors
tail -f logs/fastproxy.log | grep ERROR

# Only warnings (errors + slow requests)
tail -f logs/fastproxy.log | grep WARNING

# Only audit events
tail -f logs/fastproxy.log | grep audit
```

### Filter by Type

```bash
# Client errors (4xx)
tail -f logs/fastproxy.log | grep "HTTP 4"

# Server errors (5xx)
tail -f logs/fastproxy.log | grep "HTTP 5"

# Slow requests
tail -f logs/fastproxy.log | grep "Slow request"

# Admin actions
tail -f logs/fastproxy.log | grep "Admin action"
```

### Count Events

```bash
# Count errors in last hour
grep ERROR logs/fastproxy.log | grep "$(date '+%Y-%m-%d %H:')" | wc -l

# Count slow requests today
grep "Slow request" logs/fastproxy.log | grep "$(date '+%Y-%m-%d')" | wc -l

# Most common 4xx errors
grep "HTTP 4" logs/fastproxy.log | grep -oP 'HTTP \d+' | sort | uniq -c | sort -rn
```

---

## Database Queries

### Access Audit Database

```bash
# Open database
sqlite3 audit/audit.db

# View recent requests
sqlite3 audit/audit.db "SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 10;"

# Count by status code
sqlite3 audit/audit.db "SELECT status_code, COUNT(*) as count FROM audit_log WHERE event_type = 'request' GROUP BY status_code;"

# Find slow requests
sqlite3 audit/audit.db "SELECT * FROM audit_log WHERE duration_ms > 2000 ORDER BY duration_ms DESC LIMIT 20;"
```

### Via API

```bash
# Get recent audit logs
curl http://localhost:8000/audit/logs?limit=50

# Filter by event type
curl http://localhost:8000/audit/logs?event_type=request

# Get audit statistics
curl http://localhost:8000/audit/stats

# Get slow requests (requires custom query)
curl http://localhost:8000/audit/logs?limit=100 | jq '.[] | select(.duration_ms > 2000)'
```

---

## Use Cases

### Use Case 1: Troubleshooting Errors

**Scenario:** Users reporting errors

**Steps:**
```bash
# 1. Check recent errors in log file (fast)
tail -100 logs/fastproxy.log | grep ERROR

# Example output:
# 2026-02-18 10:30:45 - audit.middleware - ERROR - HTTP 500: 192.168.1.100 GET /api/users (234ms)

# 2. Get full details from database
sqlite3 audit/audit.db "SELECT * FROM audit_log WHERE path = '/api/users' AND status_code >= 500 ORDER BY timestamp DESC LIMIT 10;"
```

---

### Use Case 2: Performance Monitoring

**Scenario:** Identify slow endpoints

**Steps:**
```bash
# 1. Check log file for slow requests
grep "Slow request" logs/fastproxy.log | tail -20

# 2. Analyze in database
sqlite3 audit/audit.db "
  SELECT path, AVG(duration_ms) as avg_ms, COUNT(*) as requests 
  FROM audit_log 
  WHERE event_type = 'request' 
    AND timestamp > datetime('now', '-1 hour')
  GROUP BY path 
  ORDER BY avg_ms DESC 
  LIMIT 10;
"
```

---

### Use Case 3: Security Audit

**Scenario:** Investigate suspicious activity

**Steps:**
```bash
# 1. Check admin actions in log
grep "Admin action" logs/fastproxy.log

# 2. Query database for specific IP
sqlite3 audit/audit.db "
  SELECT * FROM audit_log 
  WHERE client_ip = '192.168.1.100' 
  ORDER BY timestamp DESC;
"

# 3. Check for repeated 4xx errors (potential attack)
sqlite3 audit/audit.db "
  SELECT client_ip, path, COUNT(*) as attempts 
  FROM audit_log 
  WHERE status_code = 401 
    AND timestamp > datetime('now', '-1 hour')
  GROUP BY client_ip, path 
  ORDER BY attempts DESC;
"
```

---

### Use Case 4: Traffic Analysis

**Scenario:** Understand request patterns

**Steps:**
```bash
# Request volume by hour
sqlite3 audit/audit.db "
  SELECT strftime('%H', timestamp) as hour, COUNT(*) as requests 
  FROM audit_log 
  WHERE event_type = 'request' 
    AND timestamp > datetime('now', '-1 day')
  GROUP BY hour 
  ORDER BY hour;
"

# Top endpoints
sqlite3 audit/audit.db "
  SELECT path, COUNT(*) as requests 
  FROM audit_log 
  WHERE event_type = 'request' 
    AND timestamp > datetime('now', '-1 day')
  GROUP BY path 
  ORDER BY requests DESC 
  LIMIT 10;
"

# Response time percentiles
sqlite3 audit/audit.db "
  SELECT 
    MIN(duration_ms) as min,
    AVG(duration_ms) as avg,
    MAX(duration_ms) as max
  FROM audit_log 
  WHERE event_type = 'request' 
    AND timestamp > datetime('now', '-1 hour');
"
```

---

## Best Practices

### Development

```yaml
# More verbose logging
logging:
  level: DEBUG
  audit_to_file:
    enabled: true
    log_errors: true
    log_slow_requests: true
    slow_threshold_ms: 500  # Lower threshold
```

**Benefit:** See more details for debugging

---

### Production (Low Traffic)

```yaml
# Standard configuration
logging:
  level: INFO
  audit_to_file:
    enabled: true
    log_errors: true
    log_slow_requests: true
    slow_threshold_ms: 2000
```

**Benefit:** Good balance of visibility and log size

---

### Production (High Traffic)

```yaml
# Minimal file logging
logging:
  level: WARNING  # Less verbose
  audit_to_file:
    enabled: true
    log_errors: true
    log_slow_requests: false  # Disable (use database queries instead)
    slow_threshold_ms: 5000   # Higher threshold
```

**Benefit:** Smaller log files, focus on errors only

---

### Database-Only Mode

```yaml
# No audit events in log file
logging:
  level: INFO
  audit_to_file:
    enabled: false  # Database only
```

**Benefit:** Cleanest logs, query database for audit data

**Use when:** 
- Very high traffic (>10,000 req/min)
- Log aggregation system in place
- Prefer structured queries over log parsing

---

## Performance Impact

### Database Writes

- ✅ **Negligible** - SQLite with WAL mode is very efficient
- ✅ Each request: ~0.1ms overhead
- ✅ 10,000 req/min = ~1MB/min database growth

### File Logging (When Enabled)

- ✅ **Minimal** - Only errors/slow requests logged
- ✅ ~1-5% of total requests (typical)
- ✅ 10,000 req/min, 2% errors = 200 log lines/min

### Recommendations

| Traffic Level | Database | File Logging | Expected Overhead |
|---------------|----------|--------------|-------------------|
| Low (<100 req/min) | ✅ | ✅ All events | <1ms per request |
| Medium (<1K req/min) | ✅ | ✅ Errors + slow | <0.5ms per request |
| High (<10K req/min) | ✅ | ✅ Errors only | <0.2ms per request |
| Very High (>10K req/min) | ✅ | ⚠️ Consider disabling | <0.1ms per request |

---

## Troubleshooting

### Problem: Too many log entries

**Symptom:** Log file growing too fast

**Solution 1: Disable slow request logging**
```yaml
audit_to_file:
  log_slow_requests: false
```

**Solution 2: Increase slow threshold**
```yaml
audit_to_file:
  slow_threshold_ms: 5000  # Only >5 seconds
```

**Solution 3: Disable file logging completely**
```yaml
audit_to_file:
  enabled: false
```

---

### Problem: Can't find specific request

**Solution: Query database directly**
```bash
# Find request by path
sqlite3 audit/audit.db "SELECT * FROM audit_log WHERE path LIKE '%/api/users%' ORDER BY timestamp DESC LIMIT 10;"

# Find request by IP
sqlite3 audit/audit.db "SELECT * FROM audit_log WHERE client_ip = '192.168.1.100' ORDER BY timestamp DESC;"

# Find request by timestamp
sqlite3 audit/audit.db "SELECT * FROM audit_log WHERE timestamp LIKE '2026-02-18T10:30:%';"
```

---

### Problem: Database getting too large

**Check size:**
```bash
ls -lh audit/audit.db
```

**Solution 1: Archive old data**
```bash
# Export to CSV
sqlite3 audit/audit.db "SELECT * FROM audit_log WHERE timestamp < datetime('now', '-30 days');" -csv > audit_archive_$(date +%Y%m%d).csv

# Delete old records
sqlite3 audit/audit.db "DELETE FROM audit_log WHERE timestamp < datetime('now', '-30 days');"

# Vacuum to reclaim space
sqlite3 audit/audit.db "VACUUM;"
```

**Solution 2: Create retention policy**
```bash
# Add to cron (daily cleanup)
0 2 * * * sqlite3 /path/to/audit/audit.db "DELETE FROM audit_log WHERE timestamp < datetime('now', '-90 days'); VACUUM;"
```

---

## Migration from File-Only Logging

If you were previously logging all requests to file:

### Old Approach (File Only)
```python
# Every request in log file
logger.info(f"{client_ip} {method} {path} {status_code}")
```

**Problems:**
- ❌ Huge log files
- ❌ Hard to query
- ❌ Fast rotation
- ❌ Expensive to parse

### New Approach (Hybrid)
```python
# All requests → database (queryable)
# Errors only → log file (visible)
```

**Benefits:**
- ✅ Clean log files
- ✅ Structured queries
- ✅ Real-time visibility for errors
- ✅ Best of both worlds

---

## Summary

| Feature | Database | Log File |
|---------|----------|----------|
| **Purpose** | Complete audit trail | Real-time error visibility |
| **Contains** | All requests | Errors + slow requests |
| **Size** | ~1MB per 10K requests | ~10KB per 200 errors |
| **Querying** | SQL (structured) | grep/awk (text) |
| **Retention** | Long-term (90+ days) | Short-term (7 days) |
| **Use For** | Analysis, compliance, reporting | Troubleshooting, monitoring, alerts |

**Recommendation:**
- ✅ Keep both enabled for production
- ✅ Use log file for real-time monitoring (`tail -f`)
- ✅ Use database for analysis and reporting
- ✅ Adjust `slow_threshold_ms` based on your performance targets
- ✅ Disable file logging only for very high traffic (>10K req/min)

---

## Quick Reference

### Enable Hybrid Logging
```yaml
# config.yaml
logging:
  audit_to_file:
    enabled: true
```

### Watch Errors Live
```bash
tail -f logs/fastproxy.log | grep ERROR
```

### Query Database
```bash
sqlite3 audit/audit.db "SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 10;"
```

### Check Performance
```bash
# Slow requests today
grep "Slow request" logs/fastproxy.log | grep "$(date '+%Y-%m-%d')" | wc -l
```

### Count Errors
```bash
# Errors in last hour
grep ERROR logs/fastproxy.log | grep "$(date '+%Y-%m-%d %H:')" | wc -l
```
