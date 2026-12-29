# Architecture

How Career Assistant is built, and why. For what the product does and its status,
see the [README](../README.md).

## System

```mermaid
flowchart LR
    browser["Browser"]

    subgraph next["Next.js, port 3000"]
        pages["Pages and components"]
        proxy["/api/* proxy"]
    end

    subgraph api["FastAPI, port 8000"]
        core["core<br/>config, errors, logging, health"]
        identity["identity<br/>accounts, sessions"]
        career["career_profile<br/>profile, work experience"]
        skills["skills<br/>skills, assessments"]
        roadmap["roadmap<br/>goals, milestones, activities"]
        jira["jira<br/>open tasks, nothing stored"]
        planned["dashboard<br/>(planned)"]
    end

    db[("PostgreSQL 18")]
    jiracloud["Jira Cloud"]

    browser --> pages
    browser -->|"JSON and session cookie"| proxy
    proxy --> api
    career -->|"CurrentUser"| identity
    skills -->|"CurrentUser"| identity
    roadmap -->|"CurrentUser"| identity
    roadmap -->|"skills and levels"| skills
    jira -->|"CurrentUser"| identity
    jira -->|"read-only, API token"| jiracloud
    planned -.->|"CurrentUser"| identity
    api --> db

    classDef later fill:#f3f4f6,stroke:#6b7280,color:#374151,stroke-dasharray:4
    class planned later
```

The backend is a modular monolith: one application and one database, split into
modules with clear boundaries.

Each module in `backend/app/modules/` has the same layout:

| File | Responsibility |
|---|---|
| `router.py` | HTTP only: routes, status codes, cookies |
| `schemas.py` | Validates input and shapes output |
| `service.py` | Business rules, ownership checks, transactions |
| `models.py` | Database tables |

`jira` has no tables. Instead of `models.py` it has `client.py`, the only code that
talks to Jira.

## A request, end to end

Every request for your data follows this path. Saving the profile is the example.

```mermaid
sequenceDiagram
    actor You
    participant Web as Browser
    participant Next as Next.js proxy
    participant API as FastAPI
    participant DB as PostgreSQL

    You->>Web: Save profile
    Web->>Next: PUT /api/profile with session cookie
    Next->>API: Forward the request
    API->>DB: Find the user by session token hash
    alt No valid session
        API-->>Web: 401 not_authenticated
        Web-->>You: Login page
    else Signed in, but the input is invalid
        API-->>Web: 422 with a message per field
        Web-->>You: Error on that field
    else Signed in, and the input is valid
        API->>DB: Save for this user and commit
        API-->>Web: 200 with the saved profile
        Web-->>You: Saved
    end
```

## Login

```mermaid
sequenceDiagram
    actor You
    participant Web as Browser
    participant API as FastAPI
    participant DB as PostgreSQL

    You->>Web: Email and password
    Web->>API: POST /api/auth/login
    API->>DB: Find the account
    API->>API: Check the password against its Argon2id hash
    alt Wrong email or password
        API-->>Web: 401 invalid_credentials
    else Correct
        API->>DB: Store the hash of a new random token
        API-->>Web: Set the token as an HttpOnly cookie for 30 days
    end
```

Logging out deletes the session row, so a copied cookie stops working. Changing
the password deletes all of the user's sessions.

## Data model

### Built

```mermaid
erDiagram
    users ||--o{ sessions : "signs in with"
    users ||--o| career_profiles : has
    users ||--o{ work_experiences : has
    users ||--o{ skills : tracks
    skills ||--o{ skill_assessments : "is assessed by"
    users ||--o{ goals : sets
    goals ||--o{ goal_skills : needs
    skills ||--o{ goal_skills : "is needed by"
    goals ||--o{ milestones : "is split into"
    milestones ||--o{ activities : contains
    skills |o--o{ activities : "is practised in"

    users {
        uuid id PK
        text email "unique, ignoring case"
        text password_hash
    }
    sessions {
        uuid id PK
        uuid user_id FK
        bytea token_hash "unique"
        timestamptz expires_at
    }
    career_profiles {
        uuid user_id PK, FK
        text career_direction
        text summary "optional"
        text learning_style "optional"
        smallint planning_horizon_months "1 to 60"
        integer weekly_minutes
        text timezone
    }
    work_experiences {
        uuid id PK
        uuid user_id FK
        text title
        text company "optional"
        date started_on
        date ended_on "empty means current"
        text description "optional"
    }
    skills {
        uuid id PK
        uuid user_id FK
        text name "unique per user, ignoring case"
        text kind "technical or soft"
        text category "optional"
        timestamptz archived_at "empty means active"
    }
    skill_assessments {
        uuid id PK
        uuid skill_id FK
        smallint level "0 to 5"
        smallint confidence "1 to 5"
        text evidence "optional"
        timestamptz assessed_at
    }
    goals {
        uuid id PK
        uuid user_id FK
        text title
        text description "optional"
        date target_date "optional"
        text status "active, paused, or completed"
    }
    goal_skills {
        uuid goal_id PK, FK
        uuid skill_id PK, FK
        smallint target_level "1 to 5"
    }
    milestones {
        uuid id PK
        uuid goal_id FK
        text title
        date due_on
    }
    activities {
        uuid id PK
        uuid milestone_id FK
        uuid skill_id FK "optional"
        text title
        date week_of "a Monday, optional"
        integer estimated_minutes "optional"
        text status "todo, done, or skipped"
        timestamptz completed_at "set only when done"
    }
```

All tables except `skill_assessments` and `goal_skills` also have `created_at`,
and all except those two and `sessions` have `updated_at`.

- **A skill's level is its latest assessment.** Assessments are added, never
  edited, so the history is kept.
- **Archiving hides a skill and keeps its history.** Deleting removes both, but is
  refused while a goal needs the skill.
- **A skill gap** is the target level in `goal_skills` minus the current level,
  and never below 0. It is unknown until the skill is assessed.
- **Progress is calculated, not stored**, so it can't become out of date. It
  counts a goal's or milestone's activities, except skipped ones.
- **You decide when a goal is completed.** Finishing its activities doesn't.

Later milestones keep raw data, processed knowledge, and AI recommendations in
separate tables.

## Decisions

| Decision | Why | Cost |
|---|---|---|
| Modular monolith | Simple to run and change for one user | Boundaries rely on discipline |
| All business rules in FastAPI | One place for rules and access checks | One extra network hop |
| Browser talks only to Next.js | No CORS, and the cookie stays same-origin | The proxy must be running |
| Sessions in PostgreSQL, not JWT | Can be ended immediately | One lookup per request |
| Synchronous SQLAlchemy | Easier to write and debug | Fewer simultaneous requests |
| No repository layer | It would only wrap SQLAlchemy | Service tests need a real database |
| Frontend types generated from the API | Mismatches fail the type check | One extra step after API changes |
| Jira tasks fetched live, not stored | Always current, and no copy of company data | No list while Jira is down |
| Jira login in backend settings | The token never reaches the browser or database | One Jira user per installation |
| Validation in the API and the database | Clear errors, plus a safety net | Limits are written twice |

### Not used yet, on purpose

| Technology | Add it when |
|---|---|
| Scheduled jobs | Something must run without you, such as the daily career feed |
| pgvector | Keyword search no longer finds the right knowledge |
| S3 | The app stores files |
| RabbitMQ | A job table in PostgreSQL can't keep up |

## Before hosting this anywhere

- Add login rate limiting.
- Set `ENVIRONMENT=production`, which makes the session cookie HTTPS-only.
- Replace the development database password.
