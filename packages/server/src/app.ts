/**
 * Videonim API application factory.
 *
 * `create_app(settings, pool)` returns a configured Express app exposing the API
 * under `/api`. It is the published library entrypoint — mount it into another
 * app, or run it standalone via the CLI in `index.ts`.
 */

import cors from 'cors'
import express, { type NextFunction, type Request, type Response } from 'express'
import type { Pool } from 'mysql2/promise'

import type { Settings } from './config'
import { auth_router } from './routes/auth'
import { links_router } from './routes/links'

export function create_app(settings: Settings, pool: Pool): express.Express {
  const app = express()
  app.disable('x-powered-by')
  app.use(express.json({ limit: '16kb' }))

  // Cross-origin requests are only relevant when not behind the nginx proxy.
  if (settings.cors_origins.length > 0) {
    app.use(cors({ origin: settings.cors_origins, credentials: true }))
  }

  // ── Routes (all under /api) ───────────────────────────────────────────────────
  const api = express.Router()
  api.get('/healthz', (_req, res) => {
    res.json({ status: 'ok', environment: settings.environment })
  })
  api.use('/auth', auth_router(settings, pool))
  api.use('/links', links_router(settings, pool))
  app.use('/api', api)

  // ── Error handler (must have 4 args to be recognized by Express) ───────────────
  app.use((error: unknown, _req: Request, res: Response, _next: NextFunction) => {
    // eslint-disable-next-line no-console
    console.error(error)
    if (res.headersSent) return
    res.status(500).json({ detail: 'Internal server error' })
  })

  return app
}

// Re-export the bits a library consumer needs to build their own server.
export type { Settings } from './config'
export { create_pool, ensure_schema } from './db'
