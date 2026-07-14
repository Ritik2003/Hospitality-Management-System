# Hospital Management System — API

A production-style backend for managing patients, doctors, and appointments,
built with an industry-standard layered architecture.

## Tech Stack
- **FastAPI** — async REST API framework
- **PostgreSQL** + **SQLAlchemy 2.0** (typed ORM, `Mapped[...]` style)
- **Alembic** — versioned DB migrations
- **Redis** — response caching + cache invalidation on writes
- **Pydantic v2** — request/response validation, computed fields (BMI, BMI category)
- **Docker + docker-compose** — one-command local orchestration (app + db + redis)
- **Pytest** — schema-level unit tests

## Architecture

```
Client
  │
  ▼
API Routes (app/api)        ← HTTP layer: request/response, status codes
  │
  ▼
Service Layer (app/services) ← business logic, Redis caching, cache invalidation
  │
  ▼
Repository Layer (app/repositories) ← raw SQLAlchemy queries, DB transactions
  │
  ▼
PostgreSQL
```

This separation (routes → services → repositories) is the same pattern used
in production backend codebases: each layer can be tested and swapped
independently, and business rules never leak into route handlers or raw SQL.

## Features
- Full CRUD for patients (create, get, list with pagination, partial update, delete)
- Computed fields: BMI and BMI category derived automatically from height/weight
- Field-level validation: name normalization, email format, allergy list cleanup,
  age/weight/height bounds
- Sorting patients by height / weight / bmi / age, ascending or descending
- Redis-backed caching on reads, with automatic invalidation on writes
- Centralized exception handling (404 / 409) via FastAPI exception handlers
- Environment-based configuration via `pydantic-settings`
- Alembic migrations wired to the ORM models

## Running locally

```bash
cp .env.example .env      # fill in real secrets before deploying
docker-compose up --build
```

API will be live at `http://localhost:8000`, interactive docs at
`http://localhost:8000/docs`.

## Running migrations

```bash
docker-compose exec app alembic revision --autogenerate -m "init"
docker-compose exec app alembic upgrade head
```

## Running tests

```bash
pip install -r requirements.txt
pytest -v
```

## Project structure

```
app/
  api/v1/endpoints/   # route handlers
  core/                # config, security, redis client, exceptions
  db/                  # SQLAlchemy session/engine
  models/              # ORM models
  repositories/        # DB access layer
  schemas/             # Pydantic request/response models
  services/            # business logic + caching
alembic/               # DB migration scripts
tests/                 # pytest suite
Dockerfile
docker-compose.yml
```
