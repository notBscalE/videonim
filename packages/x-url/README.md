# @videonim/x-url

Parse & validate X (Twitter) status/video URLs. Pure, zero runtime dependencies —
usable in Node or the browser.

```ts
import { parse_x_video_url } from '@videonim/x-url'

parse_x_video_url('https://x.com/Jack/status/20/video/1')
// → { author: 'jack', tweet_id: '20' }

parse_x_video_url('https://evil.com/foo') // → null
```

`author` is lowercased; a trailing query string is ignored. Returns `null` for
anything that isn't a valid X/Twitter status URL.
