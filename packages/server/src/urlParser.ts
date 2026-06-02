/** Parse and validate X (Twitter) video links. */

// Accepts e.g.
//   https://x.com/avisol2025/status/2061750925677539401/video/1
//   https://twitter.com/jack/status/20
// X handles are 1-15 chars of [A-Za-z0-9_]; a trailing query string is ignored.
const X_URL_PATTERN =
  /^https?:\/\/(?:www\.)?(?:x|twitter)\.com\/([A-Za-z0-9_]{1,15})\/status\/(\d{1,25})(?:\/video\/\d+)?\/?(?:\?\S*)?$/

export interface ParsedLink {
  author: string
  tweet_id: string
}

/** Return the parsed parts of a valid X URL, or null if it doesn't match. */
export function parse_x_video_url(url: string): ParsedLink | null {
  const match = X_URL_PATTERN.exec((url ?? '').trim())
  if (!match) return null
  return { author: match[1].toLowerCase(), tweet_id: match[2] }
}
