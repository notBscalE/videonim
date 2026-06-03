/** Authentication routes: register, login, me. */

import { Router } from 'express'
import type { Pool } from 'mysql2/promise'

import type { Settings } from '../config'
import {
  async_handler,
  create_access_token,
  hash_password,
  require_auth,
  verify_password,
  type AuthedRequest,
} from '../security'
import { format_zod_error, user_create_schema, user_login_schema } from '@videonim/contracts'
import { serialize_user, type UserRow } from '../serializers'

interface UserWithHash extends UserRow {
  password_hash: string
}

export function auth_router(settings: Settings, pool: Pool): Router {
  const router = Router()

  // ── Register: create a new account ──────────────────────────────────────────
  router.post(
    '/register',
    async_handler(async (req, res) => {
      const parsed = user_create_schema.safeParse(req.body)
      if (!parsed.success) {
        res.status(422).json({ detail: format_zod_error(parsed.error) })
        return
      }
      const { username, password } = parsed.data

      const [existing_rows] = await pool.query('SELECT id FROM users WHERE username = ?', [username])
      if ((existing_rows as UserRow[]).length > 0) {
        res.status(409).json({ detail: 'Username already taken' })
        return
      }

      const password_hash = await hash_password(password)
      try {
        const [insert_result] = await pool.query(
          'INSERT INTO users (username, password_hash) VALUES (?, ?)',
          [username, password_hash],
        )
        const new_user_id = (insert_result as { insertId: number }).insertId
        const [rows] = await pool.query(
          'SELECT id, username, created_at FROM users WHERE id = ?',
          [new_user_id],
        )
        res.status(201).json(serialize_user((rows as UserRow[])[0]))
      } catch (error) {
        // Guards against a race between the check above and the insert.
        if ((error as { code?: string }).code === 'ER_DUP_ENTRY') {
          res.status(409).json({ detail: 'Username already taken' })
          return
        }
        throw error
      }
    }),
  )

  // ── Login: verify credentials and issue a JWT ────────────────────────────────
  router.post(
    '/login',
    async_handler(async (req, res) => {
      const parsed = user_login_schema.safeParse(req.body)
      if (!parsed.success) {
        res.status(422).json({ detail: format_zod_error(parsed.error) })
        return
      }
      const { username, password } = parsed.data

      const [rows] = await pool.query('SELECT * FROM users WHERE username = ?', [username])
      const user = (rows as UserWithHash[])[0]
      // Same generic error whether the user is missing or the password is wrong.
      if (!user || !(await verify_password(password, user.password_hash))) {
        res.status(401).json({ detail: 'Invalid username or password' })
        return
      }
      const access_token = create_access_token(settings, String(user.id))
      res.json({ access_token, token_type: 'bearer' })
    }),
  )

  // ── Me: return the current user ───────────────────────────────────────────────
  router.get('/me', require_auth(settings, pool), (req: AuthedRequest, res) => {
    res.json(serialize_user(req.user as UserRow))
  })

  return router
}
