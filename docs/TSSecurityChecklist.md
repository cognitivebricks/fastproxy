# Node.js + npm + React + Next.js Security Checklist

---

# ✅ 1. Node.js Security Checklist

## Runtime & Environment
- [ ] Use Active LTS version of Node.js
- [ ] Set `NODE_ENV=production`
- [ ] Do not commit `.env` files
- [ ] Disable directory listing (if applicable)
- [ ] Do not expose stack traces in production

---

## Dependency Security
- [ ] Run `npm audit`
- [ ] Run `npm audit fix`
- [ ] Enable Dependabot or Snyk
- [ ] Remove unused dependencies
- [ ] Review third-party packages before installation

---

## Input Validation
- [ ] Validate `req.body`
- [ ] Validate `req.params`
- [ ] Validate `req.query`
- [ ] Use schema validation (Zod/Joi/express-validator)

---

## Rate Limiting & Abuse Protection
- [ ] Implement request rate limiting
- [ ] Enable brute-force protection
- [ ] Add IP throttling

---

## Security Headers
- [ ] Use Helmet middleware
- [ ] Enable:
  - [ ] XSS protection
  - [ ] Content Security Policy
  - [ ] X-Frame-Options
  - [ ] X-Content-Type-Options

---

## Authentication Security
- [ ] Hash passwords using bcrypt/argon2
- [ ] Set JWT expiry
- [ ] Use refresh tokens securely
- [ ] Enforce strong password policy
- [ ] Enable account lockout after failed attempts

---

## CORS Configuration
- [ ] Do NOT use `origin: "*"`
- [ ] Allow only trusted domains
- [ ] Restrict methods and headers

---

## Logging & Monitoring
- [ ] Use structured logging (winston/pino)
- [ ] Do not log secrets
- [ ] Monitor suspicious activity

---

# ✅ 2. npm Security Checklist

## Lock File & Installation
- [ ] Commit `package-lock.json`
- [ ] Use `npm ci` in production
- [ ] Avoid global installs in production

---

## Dependency Integrity
- [ ] Run `npm ls` to inspect dependency tree
- [ ] Check package weekly downloads
- [ ] Verify maintainer credibility
- [ ] Avoid abandoned packages

---

## Prototype Pollution Prevention
- [ ] Avoid unsafe object merging
- [ ] Validate nested input structures

---

# ✅ 3. React Security Checklist

## XSS Protection
- [ ] Avoid `dangerouslySetInnerHTML`
- [ ] Sanitize HTML with DOMPurify if needed
- [ ] Escape user input properly

---

## Secrets Management
- [ ] Do NOT store API keys in frontend
- [ ] Avoid storing sensitive JWT in localStorage
- [ ] Use HttpOnly cookies when possible

---

## CSRF Protection
- [ ] Enable SameSite cookies
- [ ] Implement CSRF tokens (if session-based auth)

---

## Secure API Communication
- [ ] Use HTTPS only
- [ ] Send credentials securely (`credentials: include`)
- [ ] Avoid exposing internal APIs publicly

---

# ✅ 4. Next.js Security Checklist

## API Route Hardening
- [ ] Validate all inputs server-side
- [ ] Authenticate API routes
- [ ] Implement RBAC if needed
- [ ] Add rate limiting to APIs

---

## SSR & Data Exposure
- [ ] Never expose secrets in `getServerSideProps`
- [ ] Return only necessary data
- [ ] Filter sensitive DB fields

---

## Environment Variables
- [ ] Use `NEXT_PUBLIC_*` only for public values
- [ ] Keep private keys server-side only
- [ ] Avoid leaking environment variables to browser

---

## Image & Asset Security
- [ ] Whitelist allowed image domains
- [ ] Disable remote patterns unless required

---

## Middleware Protection
- [ ] Add authentication middleware
- [ ] Add role-based access control
- [ ] Restrict internal routes

---

# ✅ 5. Production Infrastructure Security

## Transport Security
- [ ] Force HTTPS
- [ ] Redirect HTTP → HTTPS
- [ ] Enable TLS 1.2+

---

## Reverse Proxy & Firewall
- [ ] Use Nginx / Cloudflare / ALB
- [ ] Enable Web Application Firewall (WAF)
- [ ] Enable DDoS protection

---

## Error Handling
- [ ] Hide stack traces in production
- [ ] Use generic error messages
- [ ] Log detailed errors internally only

---

# ✅ 6. CI/CD Security Checklist

## Automated Checks
- [ ] Run `npm audit --production`
- [ ] Run ESLint
- [ ] Run SAST scanner
- [ ] Scan for secrets
- [ ] Verify build artifacts

---

## Dependency Monitoring
- [ ] Enable automated security alerts
- [ ] Review vulnerabilities regularly
- [ ] Patch critical CVEs immediately

---

# ✅ 7. Enterprise-Level Controls (For SaaS)

- [ ] Implement RBAC
- [ ] Implement tenant isolation
- [ ] Enable API gateway throttling
- [ ] Perform OWASP ZAP scans
- [ ] Conduct penetration testing
- [ ] Enable audit logging
- [ ] Monitor anomaly detection
- [ ] Backup and disaster recovery plan

---

# ✅ 8. OWASP Top 10 Coverage

Ensure protection against:

- [ ] Injection attacks
- [ ] Broken authentication
- [ ] Sensitive data exposure
- [ ] Cross-Site Scripting (XSS)
- [ ] Cross-Site Request Forgery (CSRF)
- [ ] Security misconfiguration
- [ ] Insecure dependencies
- [ ] Logging & monitoring failures

---

# 🚀 Final Production Readiness Check

Before deployment:

- [ ] No high/critical vulnerabilities
- [ ] HTTPS enabled
- [ ] Secrets secured
- [ ] Logs enabled
- [ ] Monitoring enabled
- [ ] Rate limiting active
- [ ] Security headers verified
- [ ] CI pipeline passing

---

**Status:**  
☐ Development  
☐ Staging  
☑ Production Ready