# Contributing to Videonim

Thanks for contributing! This project is an npm-workspaces monorepo:

- `packages/server` — Node + TypeScript API (Express + MySQL), publishable as `@videonim/server`
- `packages/web` — React (Vite) SPA, served by nginx

## Getting started

```bash
cp .env.example .env          # fill in secrets (openssl rand -hex 32 for JWT_SECRET)
docker compose up --build     # http://localhost:8080
```

With Node 20+:

```bash
npm install
npm run build      # server (tsup) + web (vite)
npm test           # server + web Vitest suites
npm run typecheck  # server tsc --noEmit
```

Server API tests need MySQL (`docker compose up -d db`); they use an isolated
`videonim_test` database.

## Coding standards

### Naming & readability
- **snake_case** for our own variables, functions/methods, and parameters.
- Concise but **descriptive** names.
- Leave framework/language-mandated identifiers as-is: TypeScript type/interface
  names (PascalCase), React component names (PascalCase) and hooks (`useX`),
  React/DOM props & attributes (camelCase), and DB columns / JSON fields (already
  snake_case).
- **Comment each logical section** of a file and any non-obvious logic.

### Security
- No hardcoded secrets — only environment variables (`JWT_SECRET`, `DB_PASSWORD`,
  `DB_ROOT_PASSWORD`); the server fails fast if one is missing.
- Parameterized queries only (no string-built SQL).
- Validate all input with zod (length caps, allowed chars, tag limits).
- Scope every query to the current user; check ownership on create/update/delete.
- bcrypt for passwords, JWT for auth, generic auth errors, non-root containers,
  nginx security headers. Never commit `.env` or secrets.

### Configuration
- Behavior is selected by `ENVIRONMENT` (`local`|`test`|`preprod`|`prod`; empty → `local`).
- Non-secret settings live in `packages/server/config/<env>.yaml`; secrets via env vars.

### Data model
- Exactly two tables — `users` and `links` (with a `user_id` foreign key). Tags are
  a JSON array on `links`.

### Domain rules
- Accept only valid X/Twitter links; parse the author + tweet id from the URL.
- Search matches author OR tag. Duplicates are rejected per user (by tweet id).
- Tags are normalized and may contain Unicode letters (incl. Hebrew), numbers,
  spaces, `_` and `-`; max 20 tags, 30 chars each.

## Before opening a PR
- `npm run typecheck`, `npm test`, and `npm run build` all pass.
- Verify the change end-to-end with `docker compose up --build`.
- Add/adjust tests for new behavior.
- Don't introduce Terraform/cloud infra (local-first for now).
