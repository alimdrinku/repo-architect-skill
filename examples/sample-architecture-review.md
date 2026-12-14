# Senior Software Architect Review: `acme/taskflow-api`

> **Repository:** `https://github.com/acme/taskflow-api`  
> **Primary Stack:** Python 3.11, FastAPI, SQLAlchemy 2.0, PostgreSQL, Redis  
> **Architecture Style:** Layered Modular Monolith  

---

## 1. System Architecture & Data Flow
- **High-Level Overview:** `taskflow-api` is a RESTful task-scheduling backend exposing authenticated JSON endpoints, backed by PostgreSQL for persistent storage and Redis for rate-limiting and background job queues.
- **Core Entry Points:** `app/main.py` initializes the FastAPI application, mounts versioned routers from `app/api/v1/`, and configures lifecycle hooks.
- **Key External Integrations:** PostgreSQL (`asyncpg`), Redis (`redis-py`), and Stripe webhooks (`app/api/v1/billing.py`).

```mermaid
flowchart TD
    Client[Web / Mobile Client] --> Main[app/main.py - FastAPI Gateway]
    Main --> Auth[app/core/security.py - JWT Middleware]
    Auth --> Routers[app/api/v1/* - Route Handlers]
    Routers --> Services[app/services/* - Domain Logic]
    Services --> DB[(PostgreSQL)]
    Services --> Cache[(Redis Queue & Cache)]
```

---

## 2. Folder Structure Analysis
| Path | Responsibility | Architectural Assessment |
|---|---|---|
| `app/api/v1/` | HTTP route definitions & Pydantic request/response schemas | Clean separation; thin controllers delegating to services |
| `app/services/` | Core business rules and transaction orchestration | Well-structured, though `billing_service.py` mixes Stripe SDK calls with DB writes |
| `app/models/` | SQLAlchemy ORM table definitions | Clean; uses declarative base and typed columns |
| `tests/` | Pytest unit and integration test suites | Good coverage on auth (`test_auth.py`), missing webhook tests |

---

## 3. Security & Risk Review
| Severity | Category | File / Location | Finding & Remediation |
|---|---|---|---|
| **HIGH** | Auth / Webhooks | `app/api/v1/billing.py:38` | Webhook endpoint parses raw JSON without verifying `Stripe-Signature` header. Validate signatures with `stripe.Webhook.construct_event()`. |
| **MEDIUM** | Configuration | `app/main.py:22` | `allow_origins=["*"]` combined with `allow_credentials=True`. Restrict CORS origins via environment variable `ALLOWED_ORIGINS`. |
| **LOW** | Container | `Dockerfile:14` | Container runs as default `root` user. Add a non-root `appuser` before `CMD`. |

---

## 4. Missing Documentation & Developer Experience (DX)
| Artifact | Status | Notes / Action Needed |
|---|---|---|
| `README.md` | Present | Covers basic overview, but omits Redis requirement |
| `.env.example` | Incomplete | Missing `STRIPE_WEBHOOK_SECRET` referenced in `app/core/config.py:19` |
| `CONTRIBUTING.md` | Missing | Add PR guidelines and `pytest` instructions |
| `LICENSE` | Present | MIT License |

---

## 5. Verified Setup & Quickstart Instructions
```bash
git clone https://github.com/acme/taskflow-api.git
cd taskflow-api
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
pytest
```

---

## 6. Contributor Onboarding Guide
- **Recommended Reading Order (First 30 Minutes):**
  1. `app/main.py` — Application bootstrap, middleware, and router registration.
  2. `app/core/config.py` — Required environment variables and service settings.
  3. `app/api/v1/tasks.py` — Canonical example of auth dependency injection and service usage.
- **Safe Extension Points:** Add new domain endpoints by creating a router in `app/api/v1/`, a service module in `app/services/`, and registering the router in `app/main.py`.
- **High-Impact "Good First Issues":**
  1. Add `STRIPE_WEBHOOK_SECRET` to `.env.example` and enforce signature verification in `app/api/v1/billing.py`.
  2. Add a non-root user to `Dockerfile`.
  3. Add integration tests for webhook payloads under `tests/api/test_billing.py`.
