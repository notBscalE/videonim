# @videonim/web

The Videonim web UI — a **React (Vite)** single-page app, served in production by
**nginx** (which also reverse-proxies `/api` to the server). Private to the
[Videonim](https://github.com/notBscalE/videonim) monorepo (not published to a registry).

## Develop

From the repo root (recommended — installs the whole workspace):

```bash
npm install
npm run dev:web                  # Vite dev server (proxies /api → http://localhost:8000)
npm run build -w @videonim/web   # production build → dist/
npm run test -w @videonim/web    # Vitest + React Testing Library (no services needed)
```

To run the full stack (db + server + web) locally, use Docker Compose from the repo
root — see the repo README.
