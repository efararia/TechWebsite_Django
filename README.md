# Tech Blog

A Django-based blog platform with a REST API, nested comments, background tasks,
and a custom admin dashboard. Built with Django 5, PostgreSQL, Redis, and Celery,
and packaged for Docker.

## Features

- Custom user model with profiles, avatars (Gravatar fallback) and social login
  (Google, GitHub) via django-allauth
- Posts with draft/published/scheduled status, hierarchical categories, tags,
  reading-time estimation, view tracking and bookmarks
- Nested comments (django-mptt) with moderation, likes/dislikes, editing and
  abuse reports
- REST API (Django REST Framework) for posts and categories, with filtering,
  search and ordering
- Background tasks with Celery + Redis: scheduled post publishing and a weekly
  newsletter
- SEO basics: sitemap, meta fields, server-side rendering
- Redis caching and cache-backed sessions

## Tech Stack

- Django 5.0, Django REST Framework
- PostgreSQL 15
- Redis 7 (cache, sessions, Celery broker)
- Celery (worker + beat)
- Gunicorn + WhiteNoise
- Docker / Docker Compose

## Requirements

- Docker and Docker Compose, or
- Python 3.12+, PostgreSQL 15+ and Redis 7+ for a local setup

## Running with Docker

Copy the example environment file and adjust it if needed:

```bash
cp .env.example .env
```

Start the full stack (web, database, redis, celery worker and beat). The web
container runs database migrations and `collectstatic` automatically on startup:

```bash
docker compose up -d --build
```

Create an admin user once the stack is up:

```bash
docker compose exec web python manage.py createsuperuser
```

The site is then available at http://localhost:8000 and the admin at
http://localhost:8000/admin.

For a development stack with auto-reload (runserver instead of gunicorn):

```bash
docker compose -f docker-compose.dev.yml up -d --build
```

To stop:

```bash
docker compose down       # keep the database volume
docker compose down -v    # also remove volumes (wipes data)
```

## Local Setup (without Docker)

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements/development.txt

cp .env.example .env              # set DB_HOST=localhost, REDIS_URL=redis://localhost:6379/0
createdb tech_blog

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The development server uses `config.settings.development` (set in `manage.py`).

## Running Tests

Tests live in `tests/` and run against PostgreSQL and Redis. With the
development requirements installed and both services running locally:

```bash
pip install -r requirements/development.txt
pytest
```

The Docker image is built with production dependencies only, so to run the
suite in a container, install the development requirements in a throwaway run:

```bash
docker compose up -d db redis
docker compose run --rm -u root web sh -c "pip install -r requirements/development.txt && pytest"
```

Coverage settings are configured in `pytest.ini`. The same checks
(`makemigrations --check`, `manage.py check`, `pytest`) run in CI on every push
and pull request via GitHub Actions (`.github/workflows/ci.yml`).

## Environment Variables

See `.env.example` for the full list. The important ones:

| Variable | Description |
| --- | --- |
| `SECRET_KEY` | Django secret key. Use a long random value in production. |
| `DEBUG` | `True` for development, `False` in production. |
| `ALLOWED_HOSTS` | Comma-separated hostnames. |
| `DB_*` | PostgreSQL connection settings. |
| `REDIS_URL` | Redis connection URL (cache, sessions, Celery). |
| `EMAIL_*` | SMTP settings for outgoing mail. |
| `SECURE_SSL_REDIRECT` | Set `True` behind HTTPS in production. |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated origins (with scheme) for production. |

The production settings (`config.settings.production`) read the security toggles
from the environment, so HTTPS redirect and secure cookies can be turned off for
local HTTP testing and on for a real deployment.

## Project Structure

```
apps/
  core/        shared models and utilities
  accounts/    custom user model and profiles
  blog/        posts, categories, bookmarks, API, tasks
  comments/    nested comments and moderation
  dashboard/   admin dashboard
config/
  settings/    base / development / production
  urls.py, wsgi.py, asgi.py, celery.py
templates/     server-rendered templates
tests/         pytest test suite
requirements/  base / development / production dependencies
```

## API

The REST API is available under `/api/`:

- `GET /api/posts/` — published posts (supports `?search=`, `?category=`, ordering)
- `GET /api/posts/{id}/` — post detail
- `GET /api/posts/featured/` — featured posts
- `GET /api/posts/popular/` — most viewed posts
- `GET /api/categories/` — categories

## Background Tasks

Celery handles scheduled work:

- Publishing scheduled posts (every 5 minutes)
- Sending the weekly newsletter (Mondays at 09:00)

The worker and beat scheduler run as separate services in `docker-compose.yml`.

## License

MIT
