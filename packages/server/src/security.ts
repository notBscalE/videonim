/** Password hashing, JWT issuing/verification, and the auth middleware. */

import bcrypt from 'bcryptjs'
import type { NextFunction, Request, RequestHandler, Response } from 'express'
import jwt, { type Algorithm } from 'jsonwebtoken'
import type { Pool } from 'mysql2/promise'

import type { Settings } from './config'

const BCRYPT_ROUNDS = 10

// ── Types ───────────────────────────────────────────────────────────────────
export interface AuthUser {
  id: number
  username: string
  created_at: Date | string
}

/** Express request augmented with the authenticated user. */
export interface AuthedRequest extends Request {
  user?: AuthUser
}

// ── Passwords ─────────────────────────────────────────────────────────────────
export async function hash_password(plain_password: string): Promise<string> {
  return bcrypt.hash(plain_password, BCRYPT_ROUNDS)
}

export async function verify_password(plain_password: string, password_hash: string): Promise<boolean> {
  return bcrypt.compare(plain_password, password_hash)
}

// ── JWT ───────────────────────────────────────────────────────────────────────
export function create_access_token(settings: Settings, subject: string): string {
  return jwt.sign({ sub: subject }, settings.jwt.secret, {
    algorithm: settings.jwt.algorithm as Algorithm,
    expiresIn: settings.jwt.expires_in_minutes * 60,
    issuer: settings.jwt.issuer,
  })
}

// ── Auth middleware ───────────────────────────────────────────────────────────
/**
 * A missing/malformed Authorization header is 403; an invalid/expired token or
 * unknown user is 401 (mirrors the original API behavior).
 */
export function require_auth(settings: Settings, pool: Pool): RequestHandler {
  return async (req: AuthedRequest, res: Response, next: NextFunction) => {
    const auth_header = req.headers.authorization ?? ''
    const bearer_match = /^Bearer (.+)$/.exec(auth_header)
    if (!bearer_match) {
      res.status(403).json({ detail: 'Not authenticated' })
      return
    }
    try {
      const payload = jwt.verify(bearer_match[1], settings.jwt.secret, {
        algorithms: [settings.jwt.algorithm as Algorithm],
        issuer: settings.jwt.issuer,
      }) as jwt.JwtPayload
      const user_id = Number(payload.sub)
      if (!Number.isInteger(user_id)) {
        res.status(401).json({ detail: 'Could not validate credentials' })
        return
      }
      const [rows] = await pool.query('SELECT id, username, created_at FROM users WHERE id = ?', [
        user_id,
      ])
      const user = (rows as AuthUser[])[0]
      if (!user) {
        res.status(401).json({ detail: 'Could not validate credentials' })
        return
      }
      req.user = user
      next()
    } catch {
      res.status(401).json({ detail: 'Could not validate credentials' })
    }
  }
}

// ── Async helper ──────────────────────────────────────────────────────────────
/** Wrap an async handler so rejected promises reach Express's error handler. */
export function async_handler(
  handler: (req: AuthedRequest, res: Response, next: NextFunction) => Promise<unknown>,
): RequestHandler {
  return (req, res, next) => {
    handler(req as AuthedRequest, res, next).catch(next)
  }
}
