/** Zod input schemas — strict validation (length caps, allowed chars, tag limits). */

import { z, type ZodError } from 'zod'

// ── Limits & allowed characters ───────────────────────────────────────────────
export const MAX_TAGS = 20
export const MAX_TAG_LEN = 30

const USERNAME_PATTERN = /^[A-Za-z0-9_.-]+$/
// Unicode letters (incl. Hebrew), numbers, combining marks, spaces, '_' and '-'.
const TAG_PATTERN = /^[\p{L}\p{N}\p{M} _-]+$/u

// ── Tag normalization ─────────────────────────────────────────────────────────
/** Strip, collapse inner whitespace, lowercase, validate and de-duplicate tags. */
export function normalize_tags(raw_tags: string[]): string[] {
  const cleaned_tags: string[] = []
  const seen_tags = new Set<string>()
  for (const raw_tag of raw_tags) {
    const tag = raw_tag.trim().replace(/\s+/g, ' ').toLowerCase()
    if (!tag) continue
    if (tag.length > MAX_TAG_LEN) {
      throw new RangeError(`each tag must be at most ${MAX_TAG_LEN} characters`)
    }
    if (!TAG_PATTERN.test(tag)) {
      throw new RangeError("tags may only contain letters, numbers, spaces, '_' and '-'")
    }
    if (!seen_tags.has(tag)) {
      seen_tags.add(tag)
      cleaned_tags.push(tag)
    }
  }
  return cleaned_tags
}

// A reusable tags field: cap the count, then normalize (which also validates).
const tags_schema = z
  .array(z.string(), { invalid_type_error: 'tags must be an array of strings' })
  .max(MAX_TAGS, `at most ${MAX_TAGS} tags are allowed`)
  .default([])
  .superRefine((raw_tags, ctx) => {
    try {
      normalize_tags(raw_tags)
    } catch (error) {
      ctx.addIssue({ code: z.ZodIssueCode.custom, message: (error as Error).message })
    }
  })
  .transform((raw_tags) => normalize_tags(raw_tags))

// ── Request schemas ───────────────────────────────────────────────────────────
export const user_create_schema = z.object({
  username: z.string().trim().min(3).max(50).regex(USERNAME_PATTERN, {
    message: "username may only contain letters, numbers, '.', '_' and '-'",
  }),
  // bcrypt only uses the first 72 bytes, so cap there to avoid silent truncation.
  password: z.string().min(8).max(72),
})

export const user_login_schema = z.object({
  username: z.string().min(1).max(50),
  password: z.string().min(1).max(72),
})

export const link_create_schema = z.object({
  url: z.string().min(1).max(512),
  tags: tags_schema,
})

export const link_update_schema = z.object({
  tags: tags_schema,
})

export type UserCreate = z.infer<typeof user_create_schema>
export type LinkCreate = z.infer<typeof link_create_schema>

// ── Error formatting ──────────────────────────────────────────────────────────
/** Flatten a ZodError into a single human-readable string for the API response. */
export function format_zod_error(error: ZodError): string {
  return error.issues.map((issue) => issue.message).join('; ')
}
