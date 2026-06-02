import { describe, expect, it } from 'vitest'

import { link_create_schema, normalize_tags, user_create_schema } from '../src/schemas'

const VALID_URL = 'https://x.com/a/status/1'

describe('user_create_schema', () => {
  it('rejects a too-short username', () => {
    expect(user_create_schema.safeParse({ username: 'ab', password: 'supersecret1' }).success).toBe(
      false,
    )
  })

  it('rejects a too-short password', () => {
    expect(user_create_schema.safeParse({ username: 'alice', password: 'short' }).success).toBe(
      false,
    )
  })

  it('rejects bad username characters', () => {
    expect(
      user_create_schema.safeParse({ username: 'bad name!', password: 'supersecret1' }).success,
    ).toBe(false)
  })
})

describe('tag handling', () => {
  it('normalizes and de-duplicates tags', () => {
    const parsed = link_create_schema.parse({
      url: VALID_URL,
      tags: ['  Funny ', 'FUNNY', 'cat', ''],
    })
    expect(parsed.tags).toEqual(['funny', 'cat'])
  })

  it('allows spaces and Hebrew letters', () => {
    const parsed = link_create_schema.parse({
      url: VALID_URL,
      tags: ['funny cat', 'מצחיק', 'חתול חמוד'],
    })
    expect(parsed.tags).toEqual(['funny cat', 'מצחיק', 'חתול חמוד'])
  })

  it('collapses inner whitespace', () => {
    const parsed = link_create_schema.parse({ url: VALID_URL, tags: ['funny   cat'] })
    expect(parsed.tags).toEqual(['funny cat'])
  })

  it('rejects an over-long tag', () => {
    expect(link_create_schema.safeParse({ url: VALID_URL, tags: ['x'.repeat(31)] }).success).toBe(
      false,
    )
  })

  it('rejects too many tags', () => {
    const tags = Array.from({ length: 21 }, (_value, index) => `t${index}`)
    expect(link_create_schema.safeParse({ url: VALID_URL, tags }).success).toBe(false)
  })

  it('rejects symbol/punctuation characters', () => {
    expect(link_create_schema.safeParse({ url: VALID_URL, tags: ['a<b>'] }).success).toBe(false)
    expect(link_create_schema.safeParse({ url: VALID_URL, tags: ['a;b'] }).success).toBe(false)
  })

  it('normalize_tags helper works directly', () => {
    expect(normalize_tags(['A', 'a', 'b'])).toEqual(['a', 'b'])
  })
})
