# Career Assistant

A personal assistant for one software engineer, covering both their current job
and their career growth. It will show which work tasks matter most, check on
progress at the end of each day, and recommend what to do next for their career
goals, with a reason for each recommendation.

It is not a general chatbot or a note-taking app. Something that doesn't serve
your job or a career goal shouldn't take your attention.

## How it works

Green is built, yellow is next, and grey comes later.

```mermaid
flowchart TB
    you(["You, logged in"])

    subgraph foundation["Foundation: what you want and where you are"]
        direction TB
        profile["Career profile<br/>direction, weekly time"]
        skills["Skills<br/>level and evidence"]
        roadmap["Roadmap<br/>goals and activities"]
        dashboard["Dashboard<br/>progress and skill gaps"]
        profile --> dashboard
        skills --> dashboard
        roadmap --> dashboard
    end

    subgraph work["Daily work: your current job"]
        direction TB
        jira["Jira tasks<br/>highest priority first"]
        checkin["End-of-day check-in<br/>checklist and summary"]
        jira --> checkin
    end

    subgraph knowledge["Knowledge: what is happening"]
        direction TB
        sources["Career news, notes,<br/>email, calendar"]
        inbox["Knowledge inbox<br/>summary and source link"]
        sources --> inbox
    end

    subgraph guidance["Guidance: what to do next"]
        direction LR
        assistant["AI assistant<br/>chat, based on your goals"]
        recommendations["Recommendations<br/>each with a reason"]
        decision["Your decision<br/>accept, complete,<br/>postpone, reject"]
        assistant --> recommendations --> decision
        decision -->|"learns from it"| assistant
    end

    you --> foundation
    you --> work
    you --> knowledge
    foundation <-->|"goals in, approved roadmap changes back"| guidance
    foundation -->|"planned activities"| work
    work --> guidance
    knowledge --> guidance

    classDef built fill:#d1fae5,stroke:#047857,color:#064e3b
    classDef current fill:#fef3c7,stroke:#b45309,color:#78350f
    classDef later fill:#f3f4f6,stroke:#6b7280,color:#374151
    classDef group fill:none,stroke:#9ca3af
    class you,profile,skills,roadmap,jira built
    class dashboard,checkin current
    class sources,inbox,assistant,recommendations,decision later
    class foundation,work,knowledge,guidance group
```

The assistant never sends an email, changes a calendar, or takes any other
outside action without your approval.

For the technical design, see [docs/architecture.md](docs/architecture.md).

## Status

| Milestone | Feature | What it does | Status |
|---|---|---|---|
| Foundation | Login | One account, created from the terminal | Built |
| Foundation | Career profile | Direction, availability, and work experience | Built |
| Foundation | Skills | Levels from 0 to 5, with evidence and history | Built |
| Foundation | Roadmap | Goals with skill targets, milestones, and weekly activities | Built |
| Foundation | Dashboard | Goals, this week's plan, and skill gaps | Planned |
| Daily work | Jira tasks | Your open Jira Cloud tasks, highest priority first, read-only | Built |
| Daily work | End-of-day check-in | Asks about each of today's tasks, then saves a summary | Next |
| Later | Daily career feed | Fetches news and learning relevant to your goals each day | Planned |
| Later | Knowledge inbox | Collects, summarizes, and links to original sources | Planned |
| Later | Daily briefing | Priorities and deadlines, with reasons | Planned |
| Later | Learning tracker | Topics, DSA exercises, and practical work | Planned |
| Later | AI assistant | Chat that answers questions and writes reviews from your data | Planned |
| Later | Feedback | Learns from what you accept, complete, postpone, or reject | Planned |

Before connecting Jira or work email, check that your employer allows this app to
read it, and whether its content may be sent to an AI provider.

## Technology

- **Frontend:** Next.js, TypeScript, Tailwind CSS, shadcn/ui, TanStack Query
- **Backend:** Python, FastAPI, SQLAlchemy, Alembic
- **Database:** PostgreSQL 18

## Set up

### 1. Database

With Docker running, from this folder:

```bash
docker compose up -d
```

```bash
docker compose exec db createdb -U career career_test
```

It listens on port 5434 of this machine only. The password in
`docker-compose.yml` is for local development.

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
npm install
```

```bash
npm run dev
```

Open http://localhost:3000 and log in. With the backend and database running, the
home page says "Backend and database are connected."

The proxy targets http://127.0.0.1:8000. Set `BACKEND_URL` to change it; for
production builds it is read when you run `npm run build`.

### 4. Jira (optional)

Check first that your employer allows this app to read your tasks. It works with
Jira Cloud only, never changes anything in Jira, and doesn't store your tasks.

1. In your Atlassian account settings, create an API token with the scopes
   `read:jira-work` and `read:jira-user` only. It expires after a year at most.
2. Add these to `backend/.env`, then restart the backend:

```
JIRA_SITE_URL=https://your-site.atlassian.net
JIRA_CLOUD_ID=11111111-2222-3333-4444-555555555555
JIRA_EMAIL=you@example.com
JIRA_API_TOKEN=your-token
```

To find the cloud ID, open `https://your-site.atlassian.net/_edge/tenant_info`.

Every account in this app sees the tasks of this one Jira user.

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
