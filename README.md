# Arynstal Demo — Corporate Website & Lead Management System

[![Python 3.12](https://img.shields.io/badge/python-3.12-blue.svg)](https://www.python.org/downloads/)
[![Django 6.0](https://img.shields.io/badge/django-6.0-092E20.svg)](https://www.djangoproject.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791.svg)](https://www.postgresql.org/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-3.x-06B6D4.svg)](https://tailwindcss.com/)

> **This is a sanitized demo repository.** The original production codebase is maintained in a private repository. This public version showcases the architecture, code quality, and development practices used in the real project, with all sensitive information replaced by placeholders.

**Status:** Pre-launch. Production system deployed and operating; public release at `arynstal.es` pending final client deliverables (project gallery: photography and content).

---

## What's Different From Production

| Aspect | Demo (this repo) | Production (private) |
|--------|-------------------|----------------------|
| Admin panel URLs | Generic (`/panel_admin/`, `/panel_office/`) | Custom obfuscated paths |
| Server paths | Placeholder (`/var/www/myproject/`) | Real production paths |
| Infrastructure docs | Excluded or sanitized | Full deployment guides |
| Third-party providers | Generic references | Actual service configs |
| CI/CD deploy | Sanitized paths | Real server targets |
| Seed data | Placeholder emails | N/A (real data in DB) |

The codebase, architecture, tests, and patterns are identical to production.

---

## Key Metrics

| Metric | Result |
|--------|--------|
| Lighthouse Performance | **92** |
| Lighthouse Accessibility | **95** |
| Lighthouse SEO | **100** |
| Automated Tests | **178** (pytest) |
| CI/CD | Fully automated (GitHub Actions) |
| Uptime Monitoring | Sentry (EU region) |

---

## Features

**Public Website**
- Responsive corporate site with service catalog, project gallery, and contact form
- SEO-optimized with semantic HTML5 and structured metadata
- Multi-layer contact form security: CSRF, honeypot, rate limiting (5 req/min per IP), and server-side validation

**Lead Management (CRM)**
- Full lead lifecycle: capture, qualification, budgeting, and follow-up
- Role-based access control (Admin, Office, Field Technician)
- Complete audit trail — every status change and action is logged
- Automated email notifications for both admin and clients (DKIM/DMARC authenticated)

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Django 6.0, Python 3.12 |
| Frontend | HTML5, Tailwind CSS, JavaScript ES6+, Vite |
| Database | PostgreSQL (production), SQLite (development) |
| Server | Nginx (reverse proxy), Gunicorn (WSGI) |
| SSL | Let's Encrypt + Cloudflare Full (Strict) |
| CI/CD | GitHub Actions — automated testing and deployment |
| Monitoring | Sentry (error tracking), custom disk alerts |
| Security | Cloudflare WAF, rate limiting, HSTS, CSP headers |

---

## Architecture

```
Client (Browser)
    |
Cloudflare (DNS, WAF, SSL, Caching)
    |
Nginx (reverse proxy, rate limiting, static files)
    |
Gunicorn (3 workers, WSGI)
    |
Django 6.0 (application layer)
    |
PostgreSQL (data persistence)
```

### Project Structure

```
arynstal/
├── apps/
│   ├── core/        # Custom CSP middleware
│   ├── leads/       # Lead model, Budget, LeadLog, signals, notifications
│   ├── projects/    # Project gallery with dynamic filtering
│   ├── services/    # Service catalog
│   ├── users/       # UserProfile with role-based permissions
│   └── web/         # Public views, contact form
├── arynstal/
│   └── settings/    # Split config: base / development / production
├── templates/       # Django templates (pages, components, emails, legal)
├── static/          # Compiled CSS/JS, images (WebP optimized)
├── docs/            # Technical documentation
└── requirements/    # Dependencies per environment
```

---

## Security

- CSRF protection on all forms
- Rate limiting per IP on public endpoints
- Honeypot fields for bot detection
- Custom CSP middleware with differentiated policies (public vs admin)
- Security headers: HSTS, X-Frame-Options, X-Content-Type-Options
- File upload validation (magic bytes verification)
- SQL injection prevention (Django ORM)
- XSS prevention (template auto-escaping)
- GDPR/RGPD compliant (privacy policy, cookie consent, data handling)
- Cloudflare WAF with custom rules (SQL injection, XSS, path traversal, geofencing)
- Cloudflare Access (Zero Trust) protecting admin panels
- Failed login tracking with alert system
- Role-based session expiry

---

## Testing

178 automated tests covering models, views, forms, signals, and security:

```bash
pytest                              # Run all tests
pytest --cov=apps --cov-report=html # With coverage report
```

---

## Local Development

```bash
git clone https://github.com/cgvrzon/arynstal-demo.git
cd arynstal-demo
python -m venv venv && source venv/bin/activate
pip install -r requirements/development.txt
cp .env.example .env          # Configure your environment variables
python manage.py migrate
python manage.py seed_database # Populate with sample data
python manage.py runserver
```

---

## License

MIT — See [LICENSE](LICENSE) for details.

## Author

**Carlos Garzon Lopez** — [@cgvrzon](https://github.com/cgvrzon)
