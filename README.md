# AppSec Lab — Vulnerable & Fixed Flask App

> **Educational purposes only. Never deploy the vulnerable app in any real environment.**

Demonstrates three core OWASP Top 10 vulnerabilities with working exploits and patched counterparts.

## Vulnerabilities Covered

| # | Vulnerability | OWASP | Route |
|---|---|---|---|
| 1 | SQL Injection | A03: Injection | `/login` |
| 2 | IDOR | A01: Broken Access Control | `/user?id=` |
| 3 | Reflected XSS | A03: Injection | `/search?q=` |

## Setup

```bash
pip install -r requirements.txt
python app_vulnerable.py   # port 5000 — vulnerable
python exploits.py         # run PoC exploits
python app_fixed.py        # port 5001 — patched
```

## Fixes Summary

| Vulnerability | Root Cause | Fix |
|---|---|---|
| SQLi | String interpolation into query | Parameterised queries |
| IDOR | No auth/ownership check | Session validation + 403 enforcement |
| XSS | Unencoded output | `markupsafe.escape()` |

## References
- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [PortSwigger Web Security Academy](https://portswigger.net/web-security)
