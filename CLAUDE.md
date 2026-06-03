# Videonim — Project Instructions

Videonim is a personal board for saving and tagging X (Twitter) videos. It is an
npm-workspaces monorepo: `packages/server` (Node + TypeScript API, Express +
MySQL — publishable as `@videonim/server`) and `packages/web` (React + Vite, served
by nginx), plus two shared libraries published to Fly — `packages/x-url`
(`@videonim/x-url`, pure X-URL parsing) and `packages/contracts`
(`@videonim/contracts`, zod validation schemas + tag rules). The server bundles
the shared libs into its image via tsup (so its Dockerfile builds from the repo
root). All services are containerized; MySQL is local in Docker now and moves to
EC2 when deployed.

These guidelines are **binding**. Follow them for all new and changed code.

## Naming & readability
- **Use snake_case** for our own variables, function/method names, and parameters
  (server and web alike).
- Names must be **concise but descriptive** (`like_pattern`, `new_link_id`,
  `current_user` — not `p`, `x`, `tmp`).
- **Exceptions that stay as-is** (framework/language mandated):
  - TypeScript **type/interface names** → PascalCase (`Settings`, `LinkRow`).
  - React **component names** → PascalCase; **hooks** → `useX`.
  - React/DOM **props & attributes** → camelCase (`onClick`, `className`,
    `autoComplete`, and our callback props `onAdd`/`onDelete`/`onUpdate`/`onTagClick`).
  - **DB columns / JSON API fields** are already snake_case (`tweet_id`, `created_at`).
- **Comment each logical section** of a file (what it does), plus inline notes on
  non-obvious logic. Use banner comments (`// ── Section ──`) for larger files.

## Security (keep it tight)
- **No hardcoded secrets.** Secrets come only from environment variables
  (`JWT_SECRET`, `DB_PASSWORD`, `DB_ROOT_PASSWORD`). **Fail fast** if a required
  secret is missing.
- **No SQL injection** — parameterized queries only; never build SQL by string
  concatenation (including the `JSON_SEARCH` tag search).
- **Validate all input** with strict schemas (zod): length caps, allowed
  characters, tag count/length limits. Reject oversized/abusive input.
- **Authorization** — every link query is scoped to the current user; create,
  update, and delete check ownership (no IDOR). Boards are private per user.
- Passwords hashed with **bcrypt**; **JWT** auth; generic auth errors (no user
  enumeration). nginx sends security headers/CSP. Containers run **non-root**.
  Keep `.env` and secrets out of images and git.

## Configuration & environments
- Active environment from **`ENVIRONMENT`**: `local` | `test` | `preprod` | `prod`.
  **Empty/unset → `local`.**
- Each environment has its **own config file**: `packages/server/config/<env>.yaml`
  (non-secret settings only). Secrets only via env vars.

## Architecture & data
- **Containerized microservices**; the UI (`web`) is its own container.
- **MySQL** with **exactly 2 tables**: `users` and `links`, joined by a `user_id`
  **foreign key** (`ON DELETE CASCADE`). Tags live as a JSON array on `links` to
  preserve the 2-table rule.
- **Shared packages are a future-split artifact, not a runtime dependency.**
  `@videonim/x-url` and `@videonim/contracts` are published to Fly as standalone
  artifacts so the monorepo *can* later split into separate services. **For now
  the running code is built from local monorepo source via the Dockerfile** —
  the server imports them as workspace source and tsup **bundles** them into its
  image. The server declares **no `@videonim/*` deps**, so the image never pulls
  the published packages at build or run time. (When a real split happens, flip
  the server to consume the versioned packages instead of local source.)
- Keep it **simple** — don't over-engineer.

## Domain rules
- Only valid **X/Twitter** links are accepted; the **author** is parsed from the
  URL into its own indexed column, and `tweet_id` is extracted.
- **Search** matches author OR any tag (case-insensitive).
- **Duplicate prevention is per user**, keyed on `tweet_id`.
- **Tags**: normalize (trim, collapse inner whitespace, lowercase, de-duplicate);
  allow Unicode letters (incl. Hebrew), numbers, spaces, `_`, `-`; cap at 20 tags /
  30 chars each.

## Process & quality
- **No Terraform / cloud infra yet** — local-first. CI builds and pushes the
  Docker images and publishes the npm packages (`@videonim/x-url`,
  `@videonim/contracts`, `@videonim/server`) to JFrog Fly; it does **not** deploy
  to any cluster.
- **Package versions are CI-derived**: published as `<major>.<minor>.<run_number>`
  at publish time (no commit-back). Bump major/minor by editing `package.json`.
- **Security gate is Trivy** (fail on HIGH/CRITICAL, `--ignore-unfixed`). Fly has
  **no** native CVE scanning or CI gate, so Trivy stays — do not remove it in
  favor of Fly. Fly is for artifact/release/deployment tracking, not scanning.
- **Verify end-to-end after every change**: typecheck, build, run the test suites
  (Vitest: x-url + contracts + server + web), and a live `docker compose` check.
- Keep tests green and add coverage for new behavior.

## Common commands
- Run locally: `docker compose up --build` → http://localhost:8080
- Build: `npm run build` · Test: `npm test` · Typecheck: `npm run typecheck`
- Health: `curl localhost:8080/api/healthz`
