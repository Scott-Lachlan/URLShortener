# 🔗 URL Shortener

A production-ready URL shortener REST API built with **FastAPI**, **SQLAlchemy**, and **SQLite**. Includes analytics tracking, rate limiting, token-based admin auth, CORS, and security headers.

---

## Features

| Feature | Detail |
|---|---|
| Shorten URLs | `POST /shorten` with optional custom alias |
| Redirect | `GET /{short_id}` → 302 to original URL |
| Metadata | `GET /api/links/{short_id}` |
| Admin list | `GET /api/links?page=1&per_page=20` (auth required) |
| Delete | `DELETE /api/links/{short_id}` (auth required) |
| Analytics | Tracks `created_at`, `last_accessed_at`, `access_count`, `last_access_ip` |
| Rate limiting | 10 shortens per hour per IP (configurable) |
| Auth | Bearer token for admin endpoints |
| Security | CORS middleware + security response headers |
| Migrations | Alembic-managed schema migrations |

---

## Project Structure

```
urlshortener/
├── app/
│   ├── api/
│   │   ├── links.py        # Admin list/get/delete endpoints
│   │   ├── redirect.py     # Redirect endpoint
│   │   ├── schemas.py      # Pydantic request/response models
│   │   └── shorten.py      # POST /shorten endpoint
│   ├── core/
│   │   ├── config.py       # Settings (pydantic-settings)
│   │   ├── rate_limit.py   # Sliding-window rate limiter
│   │   ├── security.py     # Bearer token auth dependency
│   │   └── utils.py        # ID generation, URL/alias validation
│   ├── db/
│   │   ├── crud.py         # Database operations
│   │   ├── models.py       # SQLAlchemy ORM model
│   │   └── session.py      # Engine, session, init_db
│   ├── middleware/
│   │   └── security.py     # Security headers middleware
│   └── main.py             # App factory
├── migrations/
│   ├── versions/
│   │   └── 0001_initial.py
│   ├── env.py
│   └── script.py.mako
├── tests/
│   ├── conftest.py         # Fixtures (in-memory DB, test client)
│   ├── test_api.py         # Integration tests for all endpoints
│   └── test_utils.py       # Unit tests for core utilities
├── .env.example
├── .github/workflows/ci.yml
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml
└── requirements.txt
```

---

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/you/urlshortener.git
cd urlshortener

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env — at minimum, set a strong AUTH_TOKEN
```

### 3. Run migrations

```bash
alembic upgrade head
```

### 4. Start the server

```bash
uvicorn app.main:app --reload
```

API is now live at **http://localhost:8000**. Interactive docs at `/docs`.

---

## Running with Docker

```bash
cp .env.example .env
# Set AUTH_TOKEN in .env

docker-compose up --build
```

---

## Running Tests

```bash
pytest
```

With coverage report:

```bash
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

---

## API Reference

### `POST /shorten` — Create a short URL

```bash
# Basic
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'

# With custom alias
curl -X POST http://localhost:8000/shorten \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com", "alias": "my-link"}'
```

**Response `201 Created`:**
```json
{
  "short_id": "aB3xYz",
  "original_url": "https://example.com",
  "short_url": "http://localhost:8000/aB3xYz",
  "created_at": "2024-01-15T10:30:00",
  "last_accessed_at": null,
  "access_count": 0,
  "last_access_ip": null
}
```

---

### `GET /{short_id}` — Redirect

```bash
curl -L http://localhost:8000/aB3xYz
```

Returns **302 Found** → redirects to original URL.

---

### `GET /api/links/{short_id}` — Get metadata

```bash
curl http://localhost:8000/api/links/aB3xYz
```

---

### `GET /api/links` — List all links *(admin)*

```bash
curl http://localhost:8000/api/links \
  -H "Authorization: Bearer your-auth-token"

# With pagination
curl "http://localhost:8000/api/links?page=2&per_page=10" \
  -H "Authorization: Bearer your-auth-token"
```

**Response:**
```json
{
  "items": [...],
  "total": 42,
  "page": 1,
  "per_page": 20,
  "pages": 3
}
```

---

### `DELETE /api/links/{short_id}` — Delete *(admin)*

```bash
curl -X DELETE http://localhost:8000/api/links/aB3xYz \
  -H "Authorization: Bearer your-auth-token"
```

Returns **204 No Content**.

---

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./urlshortener.db` | SQLAlchemy DB URL |
| `AUTH_TOKEN` | `change-me-in-production` | Bearer token for admin endpoints |
| `BASE_URL` | `http://localhost:8000` | Used to build `short_url` in responses |
| `RATE_LIMIT_REQUESTS` | `10` | Max shortens per window per IP |
| `RATE_LIMIT_WINDOW_SECONDS` | `3600` | Rate limit window size in seconds |
| `CORS_ORIGINS` | `["*"]` | JSON array of allowed CORS origins |

---

## Migrations

Generate a new migration after changing models:

```bash
alembic revision --autogenerate -m "describe your change"
alembic upgrade head
```

Rollback:

```bash
alembic downgrade -1
```

---

## License

MIT
