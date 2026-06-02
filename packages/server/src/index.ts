#!/usr/bin/env node
/** Runnable server / CLI entry: load config, connect to MySQL, start listening. */

import http from 'node:http'

import { create_app } from './app'
import { create_pool, ensure_schema } from './db'
import { get_settings } from './loadSettings'

const sleep = (ms: number) => new Promise((resolve) => setTimeout(resolve, ms))

async function main(): Promise<void> {
  // Load validated settings and open the connection pool.
  const settings = get_settings()
  const pool = create_pool(settings)

  // The DB container may still be warming up; retry a few times.
  let last_error: unknown
  for (let attempt = 1; attempt <= 20; attempt += 1) {
    try {
      await ensure_schema(pool)
      last_error = undefined
      break
    } catch (error) {
      last_error = error
      // eslint-disable-next-line no-console
      console.warn(`Database not ready (attempt ${attempt}/20): ${(error as Error).message}`)
      await sleep(3000)
    }
  }
  if (last_error) {
    throw new Error(`Could not connect to the database: ${(last_error as Error).message}`)
  }

  // Build the app and start the HTTP server.
  const app = create_app(settings, pool)
  const port = Number(process.env.PORT || 8000)
  http.createServer(app).listen(port, () => {
    // eslint-disable-next-line no-console
    console.log(`Videonim server listening on :${port} (environment=${settings.environment})`)
  })
}

main().catch((error) => {
  // eslint-disable-next-line no-console
  console.error(error)
  process.exit(1)
})
