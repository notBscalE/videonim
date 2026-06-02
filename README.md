# Videonim

A personal place to save links to **X (Twitter) videos** and tag them. Each
user has a private board: save a video link, Videonim extracts the **author**
from the URL, embeds the video, and lets you search your board by **author** or
**tag**, edit tags, copy the canonical post link, and delete.

> Runs locally with Docker Compose. The API server is also a publishable **npm
> package** (`@videonim/server`). No cloud/Terraform yet.

## Monorepo layout

npm workspaces:

```
.
├── package.json                # workspaces: packages/*
├── docker-compose.yml          # db + server + web
├── db/init.sql                 # schema bootstrap (+ isolated test DB)
└── packages/
    ├── server/                 # @videonim/server — Node + TypeScript API (Express, MySQL)
    │   ├── src/                 # config, db, schemas (zod), security, routes, app, index(bin)
    │   ├── config/              # per-env YAML (local/test/preprod/prod)
    │   └── test/                # Vitest + supertest
    └── web/                     # @videonim/web — React (Vite) SPA + nginx
        ├── src/                 # components, auth context, api wrapper
        └── test/                # Vitest + React Testing Library
```

## Architecture

Three containerized services:

| Service  | Tech                              | Role                                                          |
|----------|-----------------------------------|--------------------------------------------------------------|
| `web`    | React (Vite) + nginx              | SPA UI; nginx serves it and reverse-proxies `/api` to server |
| `server` | Node + TypeScript (Express)       | REST API, JWT auth, parses/validates X links                 |
| `db`     | MySQL 8                           | Stores users and links                                       |

```
browser ──▶ web (nginx :8080) ──/api──▶ server (:8000) ──▶ db (MySQL :3306)
```

## Data model (two tables)

- **users**: `id`, `username` (unique), `password_hash`, `created_at`
- **links**: `id`, `user_id` → **FK to users** (`ON DELETE CASCADE`), `url`,
  `author` (own indexed column, parsed from the URL), `tweet_id`, `tags` (JSON
  array), `created_at`. A `(user_id, tweet_id)` unique key prevents the same
  video being saved twice **on the same board**.

## Configuration & secrets

- Active environment from **`ENVIRONMENT`**: `local`|`test`|`preprod`|`prod`.
  **Empty/unset → `local`.**
- Non-secret settings live in `packages/server/config/<environment>.yaml`.
- **Secrets come only from environment variables**: `JWT_SECRET`, `DB_PASSWORD`,
  `DB_ROOT_PASSWORD` (local container), and optional `DB_HOST`/`DB_PORT`/`DB_NAME`/
  `DB_USER` overrides (e.g. to point a deployed env at MySQL on EC2). The server
  **fails fast** if a required secret is missing.

## Running locally

Prerequisites: Docker + Docker Compose.

```bash
cp .env.example .env          # then fill in secrets (openssl rand -hex 32 for JWT_SECRET)
docker compose up --build     # db → server → web
# open http://localhost:8080
```

Health check:

```bash
curl http://localhost:8080/api/healthz
# {"status":"ok","environment":"local"}
```

Stop / clean up:

```bash
docker compose down           # stop (keeps data)
docker compose down -v        # also wipe the MySQL volume
```

## Build & test

The repo uses npm workspaces. With Node 20+ installed:

```bash
npm install                   # installs both workspaces
npm run build                 # builds server (tsup) + web (vite)
npm test                      # runs server + web Vitest suites
```

- **server** tests (Vitest + supertest) need MySQL. They use an isolated
  `videonim_test` database (created by `db/init.sql`). Bring the DB up first
  (`docker compose up -d db`); the suite connects via `DB_HOST`/`DB_PASSWORD`
  from your environment.
- **web** tests (Vitest + React Testing Library) need no services.

No Node on your machine? Run everything in a container instead:

```bash
docker compose up -d db
docker run --rm --network "$(basename "$PWD")_default" \
  -e DB_HOST=db -e DB_USER=videonim \
  -e DB_PASSWORD="$(grep ^DB_PASSWORD .env | cut -d= -f2)" \
  -e JWT_SECRET=test-secret -e DB_NAME=videonim_test \
  -v "$PWD":/repo -w /repo node:20-slim \
  sh -c "npm install && npm test"
```

## API

All endpoints under `/api`; protected ones require `Authorization: Bearer <token>`.

| Method | Path              | Auth | Description                              |
|--------|-------------------|------|------------------------------------------|
| GET    | `/healthz`        | no   | Liveness probe                           |
| POST   | `/auth/register`  | no   | Create a user                            |
| POST   | `/auth/login`     | no   | Get a JWT access token                   |
| GET    | `/auth/me`        | yes  | Current user                             |
| GET    | `/links?q=<term>` | yes  | List your links; `q` filters author/tag  |
| POST   | `/links`          | yes  | Save a link (`{url, tags[]}`)            |
| PATCH  | `/links/{id}`     | yes  | Update a link's tags                     |
| DELETE | `/links/{id}`     | yes  | Delete one of your links                 |

## Using the server as an npm package

`@videonim/server` ships an ESM build with type declarations:

- **CLI**: `npx videonim-server` (reads `ENVIRONMENT` + env secrets, starts on `:8000`).
- **Library**: mount the Express app into your own server.

```ts
import { create_app, create_pool, ensure_schema } from '@videonim/server'

const pool = create_pool(settings)
await ensure_schema(pool)
const app = create_app(settings, pool)
app.listen(8000)
```

## Security notes

- Passwords hashed with **bcrypt** (bcryptjs); login errors are generic.
- **JWT** auth (HS256), configurable expiry, secret from env only.
- All DB access uses **parameterized** queries (mysql2) — no SQL injection.
- Strict **input validation** with **zod** (URL pattern, length caps, tag limits).
- Every link query is **scoped to the current user**; create/update/delete check
  ownership (no IDOR). The duplicate rule is **per user**.
- nginx sends security headers (CSP allows only the X embed widget's hosts).
- Containers run as **non-root**; `.env`/secrets stay out of images and git.

## Not in this iteration

- No Terraform / cloud infra yet.
- CI + publishing to the JFrog Fly registry, and E2E (Playwright), come next.
- Username + password auth now; linking to X/OAuth accounts is planned later.
