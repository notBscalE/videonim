# @videonim/contracts

Shared validation contract for Videonim — zod request schemas, tag-normalization
rules, and limits. Consumed by the server for request validation; the web app can
use the same schemas/limits for client-side validation so both stay in lockstep.

```ts
import {
  user_create_schema,
  link_create_schema,
  normalize_tags,
  format_zod_error,
  MAX_TAGS,
  MAX_TAG_LEN,
} from '@videonim/contracts'

const parsed = link_create_schema.safeParse(body)
if (!parsed.success) throw new Error(format_zod_error(parsed.error))
```

Exports: `user_create_schema`, `user_login_schema`, `link_create_schema`,
`link_update_schema`, `normalize_tags`, `format_zod_error`, `MAX_TAGS`,
`MAX_TAG_LEN`, and the `UserCreate` / `LinkCreate` types.
