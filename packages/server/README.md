# @videonim/server

The Videonim API server — save & tag **X (Twitter)** videos. Node + TypeScript,
Express + MySQL. Ships an ESM build with type declarations, and works either as a
**CLI** or as a **library** you mount into your own Express app.

Part of the [Videonim](https://github.com/notBscalE/videonim) monorepo — see the repo
README for the full app, local setup, and CI.

## Install

```bash
npm install @videonim/server
```

## Use as a CLI

```bash
videonim-server        # or: npx videonim-server
```

Reads `ENVIRONMENT` and its secrets from the environment, connects to MySQL, ensures
the schema exists, and listens on `:8000`.

## Use as a library

```ts
import { create_app, create_pool, ensure_schema, type Settings } from '@videonim/server'

const pool = create_pool(settings)        // settings: Settings
await ensure_schema(pool)                  // idempotent — creates the two tables
const app = create_app(settings, pool)     // Express app serving the API under /api
app.listen(8000)
```

Exports: `create_app`, `create_pool`, `ensure_schema`, and the `Settings` type.

## Configuration & secrets

Non-secret settings come from the bundled `config/<environment>.yaml`. **Secrets come
only from environment variables** — the server fails fast if a required one is missing.

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `JWT_SECRET` | **yes** 🔒 | — | Signs / verifies JWT auth tokens |
| `DB_PASSWORD` | **yes** 🔒 | — | Database password |
| `ENVIRONMENT` | no | `local` | Selects `config/<env>.yaml` (`local`/`test`/`preprod`/`prod`) |
| `DB_HOST` | no | per-env yaml / `localhost` | Database host |
| `DB_PORT` | no | `3306` | Database port |
| `DB_NAME` | no | `videonim` | Database name |
| `DB_USER` | no | `videonim` | Database user |

🔒 = secret.

## API

All endpoints are under `/api`; protected ones require `Authorization: Bearer <token>`:
`GET /healthz`, `POST /auth/register`, `POST /auth/login`, `GET /auth/me`, and
`GET/POST /links`, `PATCH/DELETE /links/{id}` (list supports `?q=` search by author or
tag). See the repo README for the full table.

## License

MIT
