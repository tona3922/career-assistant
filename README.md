# Career Assistant

A career-focused personal assistant. Modular monolith: FastAPI + PostgreSQL, with a Next.js UI.

## Set up

### 1. Database

Create `docker-compose.yml` in this folder:

```yaml
services:
  db:
    image: postgres:18
    environment:
      POSTGRES_USER: career
      POSTGRES_PASSWORD: career_dev # local development only
      POSTGRES_DB: career
    ports:
      - "127.0.0.1:5434:5432" # this machine only; 5434 avoids other local Postgres servers
    volumes:
      - db-data:/var/lib/postgresql

volumes:
  db-data:
```

```bash
docker compose up -d
```

```bash
docker compose exec db createdb -U career career_test
```

### 2. Backend

Create `backend/.env`:

```
DATABASE_URL=postgresql+psycopg://career:career_dev@127.0.0.1:5434/career
```

Optional: `ENVIRONMENT` (`local`, `test`, `production`) and `LOG_LEVEL`.

From `backend/`:

```bash
uv sync
```

```bash
uv run alembic upgrade head
```

```bash
uv run uvicorn app.main:create_app --factory --reload --no-access-log
```

API docs: http://localhost:8000/api/docs

Create your account. It asks for a password of at least 12 characters:

```bash
uv run python -m app.modules.identity.cli create-user you@example.com
```

Use `set-password` instead of `create-user` to change the password later. That
also signs out every browser.

### 3. Frontend

From `frontend/`:

```bash
npm init -y && npm pkg delete type main
```

(`npm init` may set `"type": "commonjs"`, but this code uses ES modules.)

```bash
npm install next@latest react@latest react-dom@latest @tanstack/react-query
```

```bash
npm install --save-dev typescript@5 @types/node@24 @types/react @types/react-dom tailwindcss @tailwindcss/postcss eslint@9 eslint-config-next openapi-typescript
```

```bash
npm pkg set scripts.dev="next dev" scripts.build="next build" scripts.start="next start" scripts.lint="eslint ." scripts.typecheck="next typegen && tsc --noEmit" scripts.gen:api="openapi-typescript ../backend/openapi.json -o src/lib/api/schema.d.ts"
```

```bash
npm run gen:api
```

```bash
npm run dev
```

Open http://localhost:3000 and log in. With the backend and database running, the
home page says "Backend and database are connected."

The proxy targets http://127.0.0.1:8000. Set `BACKEND_URL` to change it; for
production builds it is read when you run `npm run build`.

### After changing the API

1. From `backend/`: `uv run python -m app.export_openapi`
2. From `frontend/`: `npm run gen:api`
3. Commit both generated files. TypeScript then flags any code the change broke.

## Checks

From `backend/`:

```bash
TEST_DATABASE_URL=postgresql+psycopg://career:career_dev@127.0.0.1:5434/career_test uv run python -m pytest
```

```bash
uv run mypy --strict app tests migrations
```

```bash
uv run ruff check . && uv run ruff format --check .
```

From `frontend/`:

```bash
npm run typecheck && npm run lint
```

Without `TEST_DATABASE_URL`, database tests are skipped.

## Conventions

- A module may call another module's `service.py`, but never query its tables.
- Services raise `AppError` subclasses; only `core/errors.py` turns them into HTTP responses.
- An endpoint that needs a signed-in user declares a `CurrentUser` parameter.
- Before hosting this anywhere, add login rate limiting and set `ENVIRONMENT=production`.
- Services commit. Work that isn't committed is rolled back when the request ends.
