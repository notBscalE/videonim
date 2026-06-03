/** Link routes: list/search, create (+dedupe), update tags, delete — owner-scoped. */

import { Router } from 'express'
import type { Pool } from 'mysql2/promise'

import type { Settings } from '../config'
import { async_handler, require_auth, type AuthUser } from '../security'
import { format_zod_error, link_create_schema, link_update_schema } from '@videonim/contracts'
import { parse_x_video_url } from '@videonim/x-url'
import { serialize_link, type LinkRow } from '../serializers'

const SELECT_COLUMNS = 'id, url, author, tweet_id, tags, created_at'

export function links_router(settings: Settings, pool: Pool): Router {
  const router = Router()
  const auth = require_auth(settings, pool)

  // ── List / search the current user's links ────────────────────────────────────
  router.get(
    '/',
    auth,
    async_handler(async (req, res) => {
      const user_id = (req.user as AuthUser).id
      const raw_query = (req.query.q ?? '').toString()
      if (raw_query.length > 100) {
        res.status(422).json({ detail: 'search query too long' })
        return
      }
      const search_term = raw_query.trim().toLowerCase()

      let sql = `SELECT ${SELECT_COLUMNS} FROM links WHERE user_id = ?`
      const params: unknown[] = [user_id]
      if (search_term) {
        // Bound params (no string building) -> injection-safe. Matches author OR any tag.
        const like_pattern = `%${search_term}%`
        sql += ' AND (author LIKE ? OR JSON_SEARCH(tags, ?, ?) IS NOT NULL)'
        params.push(like_pattern, 'one', like_pattern)
      }
      sql += ' ORDER BY created_at DESC, id DESC'

      const [rows] = await pool.query(sql, params)
      res.json((rows as LinkRow[]).map(serialize_link))
    }),
  )

  // ── Create a link (rejects non-X URLs and per-user duplicates) ─────────────────
  router.post(
    '/',
    auth,
    async_handler(async (req, res) => {
      const parsed = link_create_schema.safeParse(req.body)
      if (!parsed.success) {
        res.status(422).json({ detail: format_zod_error(parsed.error) })
        return
      }
      const { url, tags } = parsed.data

      const parsed_link = parse_x_video_url(url)
      if (!parsed_link) {
        res.status(422).json({
          detail:
            'URL must be a valid X (Twitter) status/video link, ' +
            'e.g. https://x.com/<user>/status/<id>/video/1',
        })
        return
      }

      const user_id = (req.user as AuthUser).id

      // Duplicate check is per user, keyed on the tweet id.
      const [duplicate_rows] = await pool.query(
        'SELECT id FROM links WHERE user_id = ? AND tweet_id = ?',
        [user_id, parsed_link.tweet_id],
      )
      if ((duplicate_rows as LinkRow[]).length > 0) {
        res.status(409).json({ detail: 'This video is already on your board' })
        return
      }

      try {
        const [insert_result] = await pool.query(
          'INSERT INTO links (user_id, url, author, tweet_id, tags) VALUES (?, ?, ?, ?, ?)',
          [user_id, url.trim(), parsed_link.author, parsed_link.tweet_id, JSON.stringify(tags)],
        )
        const new_link_id = (insert_result as { insertId: number }).insertId
        const [rows] = await pool.query(`SELECT ${SELECT_COLUMNS} FROM links WHERE id = ?`, [
          new_link_id,
        ])
        res.status(201).json(serialize_link((rows as LinkRow[])[0]))
      } catch (error) {
        if ((error as { code?: string }).code === 'ER_DUP_ENTRY') {
          res.status(409).json({ detail: 'This video is already on your board' })
          return
        }
        throw error
      }
    }),
  )

  // ── Update the tags of one of your links ───────────────────────────────────────
  router.patch(
    '/:id',
    auth,
    async_handler(async (req, res) => {
      const parsed = link_update_schema.safeParse(req.body)
      if (!parsed.success) {
        res.status(422).json({ detail: format_zod_error(parsed.error) })
        return
      }
      const user_id = (req.user as AuthUser).id
      const link_id = Number(req.params.id)

      // Ownership check: only the owner may edit.
      const [owned_rows] = await pool.query('SELECT id FROM links WHERE id = ? AND user_id = ?', [
        link_id,
        user_id,
      ])
      if ((owned_rows as LinkRow[]).length === 0) {
        res.status(404).json({ detail: 'Link not found' })
        return
      }

      await pool.query('UPDATE links SET tags = ? WHERE id = ? AND user_id = ?', [
        JSON.stringify(parsed.data.tags),
        link_id,
        user_id,
      ])
      const [rows] = await pool.query(`SELECT ${SELECT_COLUMNS} FROM links WHERE id = ?`, [link_id])
      res.json(serialize_link((rows as LinkRow[])[0]))
    }),
  )

  // ── Delete one of your links ────────────────────────────────────────────────────
  router.delete(
    '/:id',
    auth,
    async_handler(async (req, res) => {
      const user_id = (req.user as AuthUser).id
      const link_id = Number(req.params.id)
      const [delete_result] = await pool.query('DELETE FROM links WHERE id = ? AND user_id = ?', [
        link_id,
        user_id,
      ])
      if ((delete_result as { affectedRows: number }).affectedRows === 0) {
        res.status(404).json({ detail: 'Link not found' })
        return
      }
      res.status(204).end()
    }),
  )

  return router
}
