# 📝 Logging Configuration Guide

## Overview

FastProxy uses Python's built-in `logging` module with support for:
- ✅ **Console output** (always enabled)
- ✅ **File output** with automatic rotation (optional)
- ✅ **Configurable log levels**
- ✅ **Custom format strings**
- ✅ **Size-based log rotation** with backup retention

---

## Log File Locations

### Default Paths

| Component | Log Type | Path | Created By |
|-----------|----------|------|------------|
| **FastProxy** | Application logs | Console (STDOUT) | Default |
| **FastProxy** | Application logs | `logs/fastproxy.log` | If configured in `config.yaml` |
| **Audit** | Database logs | `audit/audit.db` | SQLite database |
| **API Keys** | Database logs | `security/api_keys.db` | SQLite database |

### When Using `start-demo.sh`

The demo script redirects console output to files:

```bash
./start-demo.sh

# Creates:
# - fastproxy.log           (FastProxy main app)
# - webapp/backend/backend.log    (Backend API)
# - webapp/frontend/frontend.log  (Frontend)
```

---

## Configuration

### In `config.yaml`

```yaml
logging:
  level: INFO              # DEBUG | INFO | WARNING | ERROR | CRITICAL
  file: logs/fastproxy.log # Path to log file (set to null to disable)
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  max_size: 100            # Max file size in MB before rotation
  backup_count: 5          # Number of backup files to keep
```

### Configuration Options

#### **1. Log Level**
Controls verbosity of logging output.

| Level | Description | Use Case |
|-------|-------------|----------|
| `DEBUG` | Very detailed information | Development, troubleshooting |
| `INFO` | General informational messages | Production (recommended) |
| `WARNING` | Warning messages | Production (less verbose) |
| `ERROR` | Error messages only | Production (minimal) |
| `CRITICAL` | Critical errors only | Production (very minimal) |

**Example:**
```yaml
logging:
  level: DEBUG  # Show all debug information
```

#### **2. Log File Path**
Path where log files are written. Set to `null` to disable file logging.

**Examples:**
```yaml
# Enable file logging
logging:
  file: logs/fastproxy.log

# Absolute path
logging:
  file: /var/log/fastproxy/app.log

# Disable file logging (console only)
logging:
  file: null
```

#### **3. Log Format**
Python logging format string for log messages.

**Default format:**
```yaml
logging:
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
```

**Output example:**
```
2026-02-18 10:30:45,123 - proxy.router - INFO - Route matched: /api/users -> http://backend:8001
```

**Available format variables:**
- `%(asctime)s` - Timestamp
- `%(name)s` - Logger name (module)
- `%(levelname)s` - Log level (INFO, ERROR, etc.)
- `%(message)s` - Log message
- `%(pathname)s` - Full file path
- `%(filename)s` - Filename only
- `%(funcName)s` - Function name
- `%(lineno)d` - Line number
- `%(process)d` - Process ID
- `%(thread)d` - Thread ID

**Custom format examples:**
```yaml
# Detailed format with file and line number
logging:
  format: "%(asctime)s [%(process)d] %(levelname)-8s %(name)s:%(lineno)d - %(message)s"

# JSON-like format
logging:
  format: '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "module": "%(name)s", "message": "%(message)s"}'

# Minimal format
logging:
  format: "%(levelname)s: %(message)s"
```

#### **4. Log Rotation**

Automatic log file rotation prevents files from growing indefinitely.

**Configuration:**
```yaml
logging:
  max_size: 100       # Max size in MB (default: 100)
  backup_count: 5     # Number of backup files (default: 5)
```

**How it works:**
1. When `logs/fastproxy.log` reaches `max_size`, it's renamed to `logs/fastproxy.log.1`
2. A new `logs/fastproxy.log` file is created
3. Previous backups are renamed (`.1` → `.2`, `.2` → `.3`, etc.)
4. After `backup_count` rotations, oldest file is deleted

**Example: 10MB files with 3 backups**
```yaml
logging:
  max_size: 10
  backup_count: 3
```

Results in:
```
logs/
├── fastproxy.log      ← Current (up to 10MB)
├── fastproxy.log.1    ← Previous (10MB)
├── fastproxy.log.2    ← Older (10MB)
└── fastproxy.log.3    ← Oldest (10MB)
```

**Total disk usage:** `max_size * (backup_count + 1)` = `10MB * 4 = 40MB max`

---

## Usage Examples

### Example 1: Development Mode (Verbose)

**config.yaml:**
```yaml
logging:
  level: DEBUG
  file: logs/fastproxy-debug.log
  format: "%(asctime)s [%(process)d] %(levelname)-8s %(name)s:%(lineno)d - %(message)s"
  max_size: 50
  backup_count: 3
```

**Output:**
```
2026-02-18 10:30:45,123 [12345] DEBUG    proxy.router:42 - Received request: GET /api/users
2026-02-18 10:30:45,124 [12345] DEBUG    cache.middleware:78 - Cache lookup for: /api/users
2026-02-18 10:30:45,125 [12345] DEBUG    cache.middleware:91 - Cache MISS: GET /api/users
```

### Example 2: Production Mode (Standard)

**config.yaml:**
```yaml
logging:
  level: INFO
  file: logs/fastproxy.log
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  max_size: 100
  backup_count: 5
```

**Output:**
```
2026-02-18 10:30:45,123 - proxy.router - INFO - Configuration loaded successfully
2026-02-18 10:30:45,456 - cache.backend - INFO - Memory cache initialized: 1000 max entries
2026-02-18 10:30:45,789 - waf.middleware - INFO - WAF engine initialized with 2 rules
```

### Example 3: Production Mode (Errors Only)

**config.yaml:**
```yaml
logging:
  level: ERROR
  file: logs/fastproxy-errors.log
  format: "%(asctime)s - %(levelname)s - %(name)s - %(message)s"
  max_size: 20
  backup_count: 10
```

**Output (only errors):**
```
2026-02-18 10:35:12,456 - ERROR - proxy.forwarder - Backend connection failed: Connection refused
2026-02-18 10:35:13,123 - ERROR - database.sqlite - Database connection error: unable to open database file
```

### Example 4: Console Only (No File)

**config.yaml:**
```yaml
logging:
  level: INFO
  file: null  # Disable file logging
```

**Result:** All logs go to console/terminal only.

### Example 5: Large Production Setup

**config.yaml:**
```yaml
logging:
  level: INFO
  file: /var/log/fastproxy/app.log
  format: "%(asctime)s [%(process)d] %(levelname)-8s %(name)s - %(message)s"
  max_size: 500    # 500MB per file
  backup_count: 10 # Keep 10 backups
```

**Total disk usage:** `500MB * 11 = 5.5GB max`

---

## Viewing Logs

### Real-time Monitoring

```bash
# View live logs (if file logging enabled)
tail -f logs/fastproxy.log

# View live logs with color highlighting
tail -f logs/fastproxy.log | grep --color=auto 'ERROR\|WARNING\|INFO'

# View only errors
tail -f logs/fastproxy.log | grep ERROR

# View with automatic pagination
less +F logs/fastproxy.log
```

### Searching Logs

```bash
# Search for specific pattern
grep "Cache HIT" logs/fastproxy.log

# Count error occurrences
grep -c "ERROR" logs/fastproxy.log

# Show errors with context (5 lines before/after)
grep -C 5 "ERROR" logs/fastproxy.log

# Search across all backup files
grep "Connection refused" logs/fastproxy.log*

# Find logs from specific time range
grep "2026-02-18 10:" logs/fastproxy.log
```

### Log Analysis

```bash
# Count log levels
grep -o '\(DEBUG\|INFO\|WARNING\|ERROR\|CRITICAL\)' logs/fastproxy.log | sort | uniq -c

# Find most common errors
grep ERROR logs/fastproxy.log | sort | uniq -c | sort -rn | head -10

# Show last 100 lines
tail -n 100 logs/fastproxy.log

# Show first 50 lines
head -n 50 logs/fastproxy.log
```

### Using Log Rotation

```bash
# View current log
cat logs/fastproxy.log

# View previous rotation
cat logs/fastproxy.log.1

# View all rotated logs
cat logs/fastproxy.log{,.1,.2,.3,.4,.5}

# Search across all rotations
grep "pattern" logs/fastproxy.log*
```

---

## Programmatic Access

### Python Logging API

```python
import logging

# Get logger for your module
logger = logging.getLogger(__name__)

# Log at different levels
logger.debug("Detailed debug information")
logger.info("General information")
logger.warning("Warning message")
logger.error("Error occurred")
logger.critical("Critical failure")

# Log with variables
user_id = 123
logger.info(f"User {user_id} logged in")

# Log exceptions with traceback
try:
    risky_operation()
except Exception as e:
    logger.error(f"Operation failed: {e}", exc_info=True)
```

### Module-specific Log Levels

```python
# Set custom level for specific module
import logging
logging.getLogger('httpx').setLevel(logging.WARNING)  # Reduce httpx verbosity
logging.getLogger('uvicorn').setLevel(logging.INFO)   # Standard uvicorn logs
```

---

## Audit Logs (Database)

Separate from application logs, FastProxy stores audit logs in SQLite:

### Location
```
audit/audit.db
```

### Contents
- HTTP request details (IP, method, path, status, duration)
- Admin actions (config reloads, cache clears, etc.)
- Authentication events

### Accessing Audit Logs

**API Endpoints:**
```bash
# Get recent audit logs
curl http://localhost:8000/audit/logs?limit=50

# Filter by event type
curl http://localhost:8000/audit/logs?event_type=request

# Get audit statistics
curl http://localhost:8000/audit/stats
```

**Direct Database Access:**
```bash
sqlite3 audit/audit.db "SELECT * FROM audit_log ORDER BY timestamp DESC LIMIT 10;"
```

---

## Troubleshooting

### Problem: No log file created

**Possible causes:**
1. `file` is set to `null` in config.yaml
2. Directory doesn't exist and can't be created
3. Permission denied for log directory

**Solution:**
```yaml
# 1. Enable file logging
logging:
  file: logs/fastproxy.log

# 2. Ensure directory exists
mkdir -p logs

# 3. Check permissions
ls -ld logs/
chmod 755 logs/
```

### Problem: Logs not rotating

**Possible causes:**
- `max_size` is too large
- Application hasn't written enough data

**Check current size:**
```bash
ls -lh logs/fastproxy.log
```

**Force rotation for testing:**
```bash
# Fill log with dummy data
for i in {1..100000}; do echo "Test log entry $i" >> logs/fastproxy.log; done
```

### Problem: Too many log files

**Solution: Reduce backup_count:**
```yaml
logging:
  backup_count: 2  # Only keep 2 backups
```

### Problem: Logs filling disk

**Quick fixes:**
```bash
# Check disk usage
du -sh logs/

# Reduce log file size
logging:
  max_size: 10        # Smaller files
  backup_count: 2     # Fewer backups

# Or clear old logs
rm logs/fastproxy.log.{3,4,5}

# Archive and compress
tar -czf logs-$(date +%Y%m%d).tar.gz logs/*.log.*
rm logs/*.log.*
```

### Problem: Can't find specific log message

**Solution: Increase log level temporarily:**
```yaml
logging:
  level: DEBUG  # More verbose
```

**Then restart FastProxy:**
```bash
# Stop and start to reload config
kill -9 $(pgrep -f "python main.py")
python main.py
```

---

## Best Practices

### Development
```yaml
logging:
  level: DEBUG
  file: logs/fastproxy-dev.log
  max_size: 50
  backup_count: 2
```

### Production
```yaml
logging:
  level: INFO
  file: /var/log/fastproxy/app.log
  max_size: 100
  backup_count: 5
```

### High-Volume Production
```yaml
logging:
  level: WARNING  # Less verbose
  file: /var/log/fastproxy/app.log
  max_size: 500
  backup_count: 10
```

### Container/Cloud
```yaml
logging:
  level: INFO
  file: null  # Log to STDOUT for container log aggregation
```

---

## Log Monitoring & Alerts

### Using `logrotate` (Linux)

Create `/etc/logrotate.d/fastproxy`:

```bash
/var/log/fastproxy/*.log {
    daily
    rotate 7
    compress
    delaycompress
    notifempty
    create 0640 fastproxy fastproxy
    sharedscripts
    postrotate
        killall -SIGUSR1 python || true
    endscript
}
```

### Monitoring Tools

**ELK Stack (Elasticsearch, Logstash, Kibana):**
```yaml
# Ship logs to Logstash
logging:
  level: INFO
  file: /var/log/fastproxy/app.log
  format: '{"timestamp": "%(asctime)s", "level": "%(levelname)s", "module": "%(name)s", "message": "%(message)s"}'
```

**Sentry (Error Tracking):**
```python
# Add to main.py
import sentry_sdk
sentry_sdk.init(dsn="YOUR_SENTRY_DSN")
```

**Prometheus + Grafana:**
```python
# Export log metrics
from prometheus_client import Counter
error_counter = Counter('fastproxy_errors_total', 'Total errors')
```

---

## Summary

| Aspect | Details |
|--------|---------|
| **Default Location** | Console (STDOUT) |
| **File Logging** | Optional via `logging.file` in config.yaml |
| **Audit Logs** | `audit/audit.db` (SQLite) |
| **Rotation** | Automatic size-based rotation |
| **Formats** | Customizable Python logging format |
| **Levels** | DEBUG, INFO, WARNING, ERROR, CRITICAL |

**Quick Start:**
```yaml
# Add to config.yaml
logging:
  level: INFO
  file: logs/fastproxy.log
  max_size: 100
  backup_count: 5
```

Then restart FastProxy:
```bash
python main.py
# Logs written to: logs/fastproxy.log
```

**View logs:**
```bash
tail -f logs/fastproxy.log
```
