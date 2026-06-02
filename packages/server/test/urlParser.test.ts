import { describe, expect, it } from 'vitest'

import { parse_x_video_url } from '../src/urlParser'

describe('parse_x_video_url', () => {
  it.each([
    [
      'https://x.com/avisol2025/status/2061750925677539401/video/1',
      'avisol2025',
      '2061750925677539401',
    ],
    ['https://twitter.com/Jack/status/20', 'jack', '20'],
    ['https://www.x.com/User_123/status/123/video/2', 'user_123', '123'],
    ['http://x.com/foo/status/999?s=20', 'foo', '999'],
  ])('parses %s', (url, author, tweet_id) => {
    const parsed = parse_x_video_url(url)
    expect(parsed).not.toBeNull()
    expect(parsed?.author).toBe(author) // always lowercased
    expect(parsed?.tweet_id).toBe(tweet_id)
  })

  it.each([
    'https://evil.com/foo/status/1',
    'https://x.com/foo/statuses/1',
    'https://x.com/foo',
    'https://x.com/this_handle_is_way_too_long/status/1',
    'https://x.com/foo/status/abc',
    'javascript:alert(1)',
    'not a url',
    '',
  ])('rejects %s', (url) => {
    expect(parse_x_video_url(url)).toBeNull()
  })
})
