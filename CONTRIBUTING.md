# Contributing to Videonim

Thanks for contributing! Videonim is an npm-workspaces monorepo:

- `packages/server` — Node + TypeScript API (Express + MySQL), published as `@videonim/server`
- `packages/web` — React (Vite) SPA, served by nginx
- `packages/x-url` — `@videonim/x-url`, pure X/Twitter URL parsing (zero deps)
- `packages/contracts` — `@videonim/contracts`, shared zod validation schemas + tag rules

External contributors work from a **fork**. You can build, run, and test everything
locally **without** a Fly account — Fly is only needed if you want *your fork's* CI to
publish artifacts or to try the deployment-tracking flow (see
**Using Fly on your fork** below).

## 1. Fork & branch

1. **Fork** this repo on GitHub → `https://github.com/<you>/videonim`.
2. **Clone** your fork and wire up the upstream remote:
   ```bash
   git clone https://github.com/<you>/videonim.git
   cd videonim
   git remote add upstream https://github.com/notBscalE/videonim.git
   ```
3. **Branch** off `main` for your change:
   ```bash
   git checkout -b my-feature
   ```
   Keep your fork current with `git fetch upstream && git rebase upstream/main`.

## 2. Run it locally

No Fly account required — base images default to public Docker Hub.

```bash
cp .env.example .env          # set DB_PASSWORD, DB_ROOT_PASSWORD, JWT_SECRET
docker compose up --build     # → http://localhost:8080
```

Or with Node 20+ (24 recommended):

```bash
npm install
npm run build       # libs → server (tsup) + web (vite)
npm run typecheck   # libs + server
npm test            # x-url + contracts + server + web (Vitest)
```

The **server** test suite needs MySQL (`docker compose up -d db`) and uses an isolated
`videonim_test` database. The exact environment variables for each setup are listed in
the README's per-setup variable tables.

## 3. Using Fly on your fork (optional)

Only needed if you want **your fork's** CI to publish images/packages, pull base images
through a registry, or exercise deployment tracking. Plain local development and opening
a PR do **not** require it.

The registry host is **not hardcoded** — CI resolves it from `jfrog/fly-action` via
GitHub OIDC at run time, so once your fork is connected, its CI publishes to **your own**
Fly tenant (never the upstream project's).

1. **Install JFrog Fly Desktop** and sign in with your own account. If you don't have an account - sign up and set up your team subdomain
2. **Connect your fork** (`<you>/videonim`) to Fly via the GitHub App, so CI OIDC auth
   and decision-record capture work for your repo.
3. **(Local, optional)** to pull base images through your Fly instead of Docker Hub, set
   in `.env`:
   ```
   FLY_REGISTRY=<your-subdomain>.jfrog.io/docker/
   ```
4. **(Optional) create your own Fly runtime environment** to try deployment tracking —
   e.g. a `test` environment — and generate an **environment-scoped image pull secret**
   for it. These are yours; don't reuse the upstream project's environments or tokens.

Once connected, every push to your fork's `main` runs the same CI (test → build/scan/push
images → publish the npm packages) against your tenant, and the decisions you make with
your coding agent are captured into your fork's gitignored
`.fly/agent-trace-decision-records.md`.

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
- Keep it local-first — don't introduce Terraform / cloud infra.
- Push your branch to your fork and open a PR against `notBscalE/videonim` `main`.
