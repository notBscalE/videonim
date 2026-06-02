/**
 * Test helpers. Points the app at an isolated `videonim_test` database (never the
 * real data). DB host/user/password are inherited from the environment; only the
 * DB name is overridden. Env is set here (before get_settings() is ever called).
 */

import type { Express } from 'express'
import type { Pool } from 'mysql2/promise'

import { create_app } from '../src/app'
import { create_pool, ensure_schema } from '../src/db'
import { get_settings } from '../src/loadSettings'

process.env.DB_NAME = process.env.TEST_DB_NAME || 'videonim_test'
process.env.ENVIRONMENT = process.env.ENVIRONMENT || 'local'
process.env.JWT_SECRET = process.env.JWT_SECRET || 'test-only-secret-do-not-use-in-prod'

let shared_pool: Pool | null = null
let shared_app: Express | null = null

/** Build (once) and return the app + pool wired to the test database. */
export async function get_test_app(): Promise<{ app: Express; pool: Pool }> {
  if (!shared_pool || !shared_app) {
    const settings = get_settings()
    shared_pool = create_pool(settings)
    await ensure_schema(shared_pool)
    shared_app = create_app(settings, shared_pool)
  }
  return { app: shared_app, pool: shared_pool }
}

/** Empty both tables so each test starts clean. */
export async function clean_db(): Promise<void> {
  const { pool } = await get_test_app()
  await pool.query('SET FOREIGN_KEY_CHECKS=0')
  await pool.query('TRUNCATE TABLE links')
  await pool.query('TRUNCATE TABLE users')
  await pool.query('SET FOREIGN_KEY_CHECKS=1')
}

/** Close the pool so the test process can exit cleanly. */
export async function close_db(): Promise<void> {
  if (shared_pool) {
    await shared_pool.end()
    shared_pool = null
    shared_app = null
  }
}
