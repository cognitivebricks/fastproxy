# Authentication Quick Start Guide

## 🚀 Get Started in 5 Minutes

### Prerequisites

✅ Python 3.8+ installed
✅ Node.js 18+ installed
✅ FastProxy configured

### Step 1: Configure Credentials

Edit `.env` file in the FastProxy root:

```bash
# Set your admin password
FASTPROXY_ADMIN_USER=admin
FASTPROXY_ADMIN_PASSWORD=your_secure_password_here

# Optional: Configure backend host (default: 127.0.0.1)
BACKEND_HOST=127.0.0.1
BACKEND_PORT=8001
```

⚠️ **Important**: Replace `your_secure_password_here` with a strong password!

### Step 2: Start Backend API

```bash
cd webapp/backend
python main.py
```

Expected output:
```
INFO:     Started server process
INFO:     Uvicorn running on http://127.0.0.1:8001
```

### Step 3: Start Frontend

In a new terminal:

```bash
cd webapp/frontend
npm run dev
```

Expected output:
```
✓ Ready on http://localhost:3000
```

### Step 4: Login

1. Open browser: `http://localhost:3000`
2. You'll be redirected to login page
3. Enter credentials:
   - **Username**: `admin` (or your configured username)
   - **Password**: (from `.env` file)
4. Click "Sign In"

✅ **Success!** You'll be redirected to the dashboard.

## 🧪 Testing Authentication

### Test 1: Unauthenticated Access (Should Fail)

```bash
curl http://localhost:8001/api/config
```

Expected response:
```json
{"detail":"Authentication required"}
```

✅ **Pass**: Endpoint is protected

### Test 2: Login API

```bash
curl -X POST http://localhost:8001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"your_password"}'
```

Expected response:
```json
{
  "access_token": "eyJ0eXAi...",
  "refresh_token": "eyJ0eXAi...",
  "token_type": "bearer",
  "username": "admin"
}
```

✅ **Pass**: Login works, tokens returned

### Test 3: Authenticated Access (Should Succeed)

```bash
# Use the access_token from previous step
TOKEN="your_access_token_here"

curl http://localhost:8001/api/config \
  -H "Authorization: Bearer $TOKEN"
```

Expected response:
```json
{"config": {"server": {...}, "routes": [...]}}
```

✅ **Pass**: Authenticated request succeeds

### Test 4: UI Login Flow

1. Visit `http://localhost:3000/routes`
   - ✅ Should redirect to `/login`

2. Enter wrong credentials
   - ✅ Should show error: "Invalid username or password"

3. Enter correct credentials
   - ✅ Should redirect to dashboard

4. Navigate to any page
   - ✅ Should work (authenticated)

5. Click user menu → "Sign Out"
   - ✅ Should redirect to login

6. Try to access `http://localhost:3000/routes`
   - ✅ Should redirect to login again

## 🎯 Common Tasks

### Change Admin Password

1. Edit `.env`:
```bash
FASTPROXY_ADMIN_PASSWORD=new_secure_password
```

2. Restart backend:
```bash
cd webapp/backend
# Stop with Ctrl+C, then restart
python main.py
```

3. Re-login with new password

### Add New Admin User

Currently, FastProxy uses a single admin user. To add multiple users:

1. Extend `security/auth.py` to support multiple users
2. Create user management endpoints
3. Update login validation logic

(Future enhancement)

### Enable Network Access (Not Recommended)

If you need to access the backend from other machines:

1. Edit `.env`:
```bash
BACKEND_HOST=0.0.0.0  # Allows network access
```

2. Restart backend

⚠️ **Security Warning**: This exposes the backend to your network. Only do this if:
- You're behind a firewall
- You trust your network
- You're using HTTPS

### Check Login Logs

Backend logs all authentication attempts:

```bash
tail -f logs/fastproxy.log | grep -i "login\|auth"
```

Example output:
```
2026-02-18 10:30:45 - INFO - Login successful: admin
2026-02-18 10:35:12 - WARNING - Failed login attempt: admin
```

## 🐛 Troubleshooting

### Problem: "Connection refused" on port 8001

**Cause**: Backend not running

**Solution**:
```bash
cd webapp/backend
python main.py
```

### Problem: Login fails with correct password

**Cause**: Password in `.env` doesn't match

**Solution**:
1. Check `.env` file for correct password
2. Restart backend to reload env vars
3. Try again

### Problem: "Authentication required" even after login

**Cause**: Tokens not being sent or invalid

**Solution**:
1. Open browser DevTools (F12)
2. Go to Application → Local Storage
3. Check for `fastproxy_access_token`
4. If missing, clear storage and re-login
5. If present but failing, check token expiry (1 hour)

### Problem: Infinite redirect loop

**Cause**: Auth state not syncing

**Solution**:
1. Open DevTools (F12)
2. Application → Clear Site Data
3. Hard refresh (Cmd+Shift+R / Ctrl+Shift+R)
4. Re-login

### Problem: Can't access backend from another machine

**Cause**: Backend bound to `127.0.0.1`

**Solution** (if needed):
1. Set `BACKEND_HOST=0.0.0.0` in `.env`
2. Restart backend
3. Access via: `http://<server-ip>:8001`

⚠️ **Warning**: This removes network isolation

## 📊 Verification Checklist

Run through this checklist to verify everything works:

### Backend

- [ ] Backend starts without errors
- [ ] Listens on `127.0.0.1:8001` (or configured host)
- [ ] `/api/health` returns 200 (no auth required)
- [ ] `/api/config` returns 401 without token
- [ ] `/api/auth/login` accepts credentials
- [ ] Protected endpoints work with valid token

### Frontend

- [ ] Frontend starts without errors
- [ ] Root URL redirects to `/login`
- [ ] Login page loads correctly
- [ ] Wrong credentials show error
- [ ] Correct credentials redirect to dashboard
- [ ] All pages accessible when authenticated
- [ ] User menu shows username
- [ ] Logout button works
- [ ] After logout, pages redirect to login

### Integration

- [ ] Login flow end-to-end works
- [ ] API calls include auth token
- [ ] 401 responses trigger re-login
- [ ] Token stored in localStorage
- [ ] Token refresh works (if implemented)

## 🎓 Next Steps

Once authentication is working:

1. **Enable HTTPS** - Critical for production
2. **Configure Rate Limiting** - Prevent brute force
3. **Enable Audit Logging** - Track auth events
4. **Set Password Policy** - Enforce strong passwords
5. **Test Token Refresh** - Long session handling
6. **Document Access Procedures** - For your team

## 📚 Related Docs

- [AUTHENTICATION_IMPLEMENTATION.md](./AUTHENTICATION_IMPLEMENTATION.md) - Full technical details
- [SECURITY_FIXES.md](./SECURITY_FIXES.md) - What changed and why
- [ENDPOINT_SECURITY_AUDIT.md](./ENDPOINT_SECURITY_AUDIT.md) - Security audit report

## 🆘 Getting Help

If you encounter issues:

1. Check the logs: `logs/fastproxy.log`
2. Review troubleshooting section above
3. Check browser DevTools console
4. Verify `.env` configuration
5. Try with a fresh browser session

---

**Ready to go!** 🎉

Start the services and login at `http://localhost:3000`
