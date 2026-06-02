/** Row -> API response shaping. */

export interface UserRow {
  id: number
  username: string
  created_at: Date | string
}

export interface LinkRow {
  id: number
  url: string
  author: string
  tweet_id: string
  tags: unknown
  created_at: Date | string
}

/** Public fields of a user (never exposes the password hash). */
export function serialize_user(row: UserRow) {
  return { id: row.id, username: row.username, created_at: row.created_at }
}

/** Public fields of a link, with tags as a string array. */
export function serialize_link(row: LinkRow) {
  // mysql2 usually parses JSON columns already; guard in case it returns a string.
  const tags = typeof row.tags === 'string' ? JSON.parse(row.tags) : (row.tags ?? [])
  return {
    id: row.id,
    url: row.url,
    author: row.author,
    tweet_id: row.tweet_id,
    tags: tags as string[],
    created_at: row.created_at,
  }
}
