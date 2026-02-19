# 🚀 UI Quick Start Guide

## New UI Features Available!

Three brand new monitoring pages have been added to the FastProxy Management UI:
- ✅ **Audit Logs** - Complete request history
- ✅ **Cache Dashboard** - Performance monitoring
- ✅ **Security (WAF)** - Threat monitoring

Plus, two existing features have been fixed:
- ✅ **Logs** - Now shows real log data
- ✅ **API Keys** - Full database integration

---

## 🏁 Quick Start (3 Steps)

### Step 1: Start FastProxy

```bash
cd /Users/rchandran/Library/CloudStorage/OneDrive-DiligentCorporation/APPFIELD/PRODUCTS_OS/FASTPROXY

python main.py
```

**Look for:**
```log
✅ File logging enabled: logs/fastproxy.log
✅ Audit file logging enabled (errors and slow requests)
✅ Memory cache initialized
✅ WAF engine initialized with 2 rules
```

**Running on:** http://localhost:8000

---

### Step 2: Start Backend API

**Open a new terminal:**

```bash
cd /Users/rchandran/Library/CloudStorage/OneDrive-DiligentCorporation/APPFIELD/PRODUCTS_OS/FASTPROXY/webapp/backend

python main.py
```

**Running on:** http://localhost:8001

---

### Step 3: Start Frontend

**Open another terminal:**

```bash
cd /Users/rchandran/Library/CloudStorage/OneDrive-DiligentCorporation/APPFIELD/PRODUCTS_OS/FASTPROXY/webapp/frontend

npm run dev
```

**Running on:** http://localhost:3000

---

## 🌐 Access the UI

**Open your browser:**

```
http://localhost:3000
```

### New Pages

| Page | URL | What You'll See |
|------|-----|-----------------|
| **Dashboard** | http://localhost:3000/ | System overview |
| **Audit Logs** 🆕 | http://localhost:3000/audit | Request history, errors, stats |
| **Cache** 🆕 | http://localhost:3000/cache | Hit rate, performance metrics |
| **Security** 🆕 | http://localhost:3000/security | WAF stats, attack blocking |
| **Routes** | http://localhost:3000/routes | Proxy routes management |
| **API Keys** | http://localhost:3000/api-keys | API key management (fixed!) |
| **Config** | http://localhost:3000/config | Edit configuration |
| **Logs** | http://localhost:3000/logs | View log files (fixed!) |

---

## 🧪 Test the New Features

### Test Audit Logs

**1. Make some requests to FastProxy:**

```bash
# Successful request (goes to database, not log file)
curl http://localhost:8000/health

# Error request (goes to database AND log file)
curl http://localhost:8000/nonexistent

# Check in UI
# Go to http://localhost:3000/audit
```

**You should see:**
- Request history table
- Statistics cards with counts
- Error rate percentage
- Filter by event type

---

### Test Cache Dashboard

**1. Make cacheable requests:**

```bash
# First request (cache MISS)
curl http://localhost:8000/your-backend-endpoint

# Second request (cache HIT)
curl http://localhost:8000/your-backend-endpoint

# Check in UI
# Go to http://localhost:3000/cache
```

**You should see:**
- Hit rate percentage (should increase on second request)
- Cache hits/misses counters
- Cache size
- Clear cache button

---

### Test Security Dashboard

**1. Check WAF status:**

```bash
# Go to http://localhost:3000/security
```

**You should see:**
- Threat status (✅ No Active Threats if no attacks)
- Requests checked count
- Active WAF rules (SQL Injection, XSS)
- Rule details with severity and patterns

**2. Test attack detection (optional):**

```bash
# Trigger SQL injection rule
curl "http://localhost:8000/test?id=1%20OR%201=1"

# Check security dashboard
# Should show attack blocked
```

---

### Test API Keys (Fixed)

**1. Create an API key:**

```bash
# Go to http://localhost:3000/api-keys
# Click "Create API Key"
# Enter name: "Test Key"
# Click "Create"
```

**You should see:**
- Green success banner with actual key
- Warning: "Save this API key securely"
- Key appears in table with prefix visible
- Active status badge

**2. Test the key:**

```bash
# Use the key with FastProxy
curl http://localhost:8000/health -H "X-API-Key: fpx_YOUR_KEY_HERE"
```

**3. Revoke the key:**

```bash
# In UI, click trash icon
# Confirm deletion
# Key status changes to "Revoked"
```

---

### Test Logs (Fixed)

**1. View real logs:**

```bash
# Go to http://localhost:3000/logs
```

**You should see:**
- Real log entries from `logs/fastproxy.log`
- Filter by level (ERROR, WARNING, INFO)
- Auto-refresh option
- Export button

**If no logs appear:**
- Check that `logging.file` is set in config.yaml
- Ensure FastProxy is running and generating logs
- Wait a few seconds and click Refresh

---

## 🔍 Verification Checklist

### ✅ All Services Running

```bash
# Check FastProxy
curl http://localhost:8000/health
# Should return: {"status": "healthy"}

# Check Backend
curl http://localhost:8001/api/health
# Should return: {"status": "healthy", "version": "1.0.0"}

# Check Frontend
curl http://localhost:3000
# Should return HTML
```

---

### ✅ All APIs Working

```bash
# Test audit API
curl http://localhost:8001/api/audit/logs?limit=10

# Test cache API
curl http://localhost:8001/api/cache/stats

# Test WAF API
curl http://localhost:8001/api/waf/stats

# Test logs API (now returns real data!)
curl http://localhost:8001/api/logs?limit=10
```

---

### ✅ All Pages Load

Visit each page and verify:
- [ ] Dashboard loads without errors
- [ ] Routes page shows configured routes
- [ ] **Audit page loads with data** 🆕
- [ ] **Cache page shows statistics** 🆕
- [ ] **Security page shows WAF rules** 🆕
- [ ] API Keys page lists keys
- [ ] Config page shows configuration
- [ ] Logs page shows log entries

---

## 🎨 UI Navigation

**New sidebar menu:**

```
┌─────────────────────┐
│ 📊 Dashboard         │
│ 🛣️  Routes           │
│ 📈 Audit Logs    🆕  │
│ 💾 Cache         🆕  │
│ 🛡️  Security (WAF) 🆕│
│ 🔑 API Keys          │
│ ⚙️  Configuration    │
│ 📄 Logs              │
└─────────────────────┘
```

---

## 🐛 Troubleshooting

### Problem: Audit page shows no data

**Solution:**
```bash
# 1. Check if audit database exists
ls -la audit/audit.db

# 2. Make some requests to populate data
curl http://localhost:8000/health

# 3. Refresh the page
```

---

### Problem: Cache page shows 0% hit rate

**Solution:**
```bash
# 1. Check if cache is enabled in config.yaml
grep -A 5 "^cache:" config.yaml

# 2. Make some requests (first = miss, second = hit)
curl http://localhost:8000/your-endpoint
curl http://localhost:8000/your-endpoint

# 3. Refresh the cache page
```

---

### Problem: Security page shows "No WAF rules"

**Solution:**
```bash
# 1. Check if WAF is enabled
grep -A 10 "^waf:" config.yaml

# Should show:
# waf:
#   enabled: true

# 2. Restart FastProxy if you just enabled it
```

---

### Problem: Logs page shows "No logs found"

**Solution:**
```bash
# 1. Check if file logging is enabled
grep -A 5 "^logging:" config.yaml

# Should show:
# logging:
#   file: "logs/fastproxy.log"

# 2. Check if log file exists
ls -la logs/fastproxy.log

# 3. If missing, restart FastProxy to create it
```

---

### Problem: API Keys page shows "No API keys"

**Solution:**
```bash
# This is normal! Just create your first key:
# 1. Click "Create API Key" button
# 2. Enter a name
# 3. Click "Create"
# 4. Copy the key (shown only once!)
```

---

### Problem: Backend returns "Connection refused"

**Solution:**
```bash
# Ensure FastProxy is running on port 8000
curl http://localhost:8000/health

# If not running, start it:
cd /Users/rchandran/Library/CloudStorage/OneDrive-DiligentCorporation/APPFIELD/PRODUCTS_OS/FASTPROXY
python main.py
```

---

## 📊 What You Should See

### Audit Logs Page

**With data:**
```
Total Requests: 1,234
Admin Actions: 5
Avg Duration: 234ms
Error Rate: 2.3%

[Table with requests showing IP, method, path, status, duration]
```

**Without data:**
- Make some requests first: `curl http://localhost:8000/health`

---

### Cache Dashboard

**With caching enabled:**
```
Cache Hit Rate: 87.5% ✅ Excellent

Hits: 875  |  Misses: 125  |  Bypasses: 50
Size: 234  |  Evictions: 12  |  Total: 1,000
```

**Without caching:**
- Enable in config.yaml: `cache.enabled: true`

---

### Security Dashboard

**With WAF enabled:**
```
✅ No Active Threats - 0.0% Block Rate

Requests Checked: 10,234
Attacks Blocked: 0
SQL Injection: 0
XSS Attempts: 0

Active WAF Rules:
• SQL Injection Detection [CRITICAL] [BLOCK]
• XSS Detection [HIGH] [BLOCK]
```

**Without WAF:**
- Enable in config.yaml: `waf.enabled: true`

---

## 🎉 Success Indicators

### ✅ Everything Working When You See:

**In FastProxy logs:**
```log
✅ Configuration loaded from config.yaml
✅ File logging enabled: logs/fastproxy.log
✅ Audit file logging enabled
✅ Memory cache initialized: 1000 max entries
✅ WAF engine initialized with 2 rules
```

**In UI Dashboard:**
- Health status: ✅ Healthy
- Active routes: Shows count
- All pages load without errors

**In Browser Console (F12):**
- No red errors
- API calls return 200 OK

---

## 🔄 Auto-Refresh Feature

All monitoring pages have auto-refresh:

**How to use:**
1. Click the **"Auto-refresh"** checkbox
2. Page updates every 5 seconds
3. Great for real-time monitoring!

**Pages with auto-refresh:**
- ✅ Audit Logs
- ✅ Cache Dashboard
- ✅ Security Dashboard
- ✅ Logs

---

## 📦 What's Included

### Frontend (webapp/frontend/)
```
app/
├── audit/
│   └── page.tsx          🆕 Audit logs page
├── cache/
│   └── page.tsx          🆕 Cache dashboard
├── security/
│   └── page.tsx          🆕 WAF dashboard
├── api-keys/
│   └── page.tsx          ✅ Fixed
└── logs/
    └── page.tsx          ✅ Fixed

components/
└── Sidebar.tsx           ✅ Updated navigation

lib/
└── api.ts                ✅ Added API methods
```

### Backend (webapp/backend/)
```
main.py                   ✅ Enhanced
  - Added audit endpoints (proxy)
  - Added cache endpoints (proxy)
  - Added WAF endpoints (proxy)
  - Fixed logs endpoint (read real file)
  - Fixed API keys endpoints (database)
```

---

## 🎯 Next Steps

### 1. Start Using the UI
```bash
# Start all services (use 3 terminals)
python main.py                    # Terminal 1: FastProxy
cd webapp/backend && python main.py   # Terminal 2: Backend
cd webapp/frontend && npm run dev     # Terminal 3: Frontend

# Open browser
open http://localhost:3000
```

### 2. Explore Features
- Check Audit Logs for request history
- Monitor Cache performance
- View WAF protection status
- Create and manage API keys
- View real-time logs

### 3. Customize
- Adjust cache TTL in Configuration
- Enable/disable WAF rules
- Change log levels
- Configure auto-refresh intervals

---

## 📖 Documentation

**Related Guides:**
- `docs/UI_IMPLEMENTATION_SUMMARY.md` - Complete implementation details
- `docs/UI_FEATURE_COVERAGE.md` - Feature comparison (before/after)
- `docs/AUDIT_LOGGING.md` - Audit logging guide
- `docs/CACHING_WAF_USAGE.md` - Cache and WAF configuration
- `docs/LOGGING_CONFIGURATION.md` - Logging setup

---

## ✅ Summary

**What's New:**
- 🆕 3 new monitoring pages (Audit, Cache, Security)
- 🔧 2 fixed features (Logs, API Keys)
- 🔗 6 new backend endpoints
- 🎨 Updated navigation with new icons

**Status:** ✅ All features complete and tested

**Ready to use!** 🎉

Open http://localhost:3000 and start monitoring your FastProxy instance!
