/** MySQL connection pool and idempotent schema creation. */

import mysql, { type Pool } from 'mysql2/promise'

import type { Settings } from './config'

// ── Connection pool ──────────────────────────────────────────────────────────
export function create_pool(settings: Settings): Pool {
  return mysql.createPool({
    host: settings.db.host,
    port: settings.db.port,
    user: settings.db.user,
    password: settings.db.password,
    database: settings.db.name,
    charset: 'utf8mb4',
    waitForConnections: true,
    connectionLimit: 10,
  })
}

// ── Schema ────────────────────────────────────────────────────────────────────
/** Create the two tables if they don't exist (mirrors db/init.sql). */
export async function ensure_schema(pool: Pool): Promise<void> {
  // users: one row per account.
  await pool.query(`
    CREATE TABLE IF NOT EXISTS users (
      id            BIGINT       NOT NULL AUTO_INCREMENT,
      username      VARCHAR(50)  NOT NULL,
      password_hash VARCHAR(255) NOT NULL,
      created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
      PRIMARY KEY (id),
      UNIQUE KEY uq_users_username (username)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
  `)

  // links: saved videos, owned by a user via the user_id foreign key.
  await pool.query(`
    CREATE TABLE IF NOT EXISTS links (
      id         BIGINT       NOT NULL AUTO_INCREMENT,
      user_id    BIGINT       NOT NULL,
      url        VARCHAR(512) NOT NULL,
      author     VARCHAR(50)  NOT NULL,
      tweet_id   VARCHAR(32)  NOT NULL,
      tags       JSON         NOT NULL,
      created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
      PRIMARY KEY (id),
      KEY ix_links_user_id (user_id),
      KEY ix_links_user_author (user_id, author),
      UNIQUE KEY uq_links_user_tweet (user_id, tweet_id),
      CONSTRAINT fk_links_user FOREIGN KEY (user_id) REFERENCES users (id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
  `)
}

export type { Pool }
