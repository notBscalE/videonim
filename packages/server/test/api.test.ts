import type { Express } from 'express'
import request from 'supertest'
import { afterAll, beforeAll, beforeEach, describe, expect, it } from 'vitest'

import { clean_db, close_db, get_test_app } from './helpers'

const SAMPLE_URL = 'https://x.com/avisol2025/status/2061750925677539401/video/1'

let app: Express

beforeAll(async () => {
  ;({ app } = await get_test_app())
})
beforeEach(clean_db)
afterAll(close_db)

/** Register + log in a user, returning an Authorization header. */
async function auth_header(username = 'alice', password = 'supersecret1') {
  await request(app).post('/api/auth/register').send({ username, password })
  const res = await request(app).post('/api/auth/login').send({ username, password })
  return { Authorization: `Bearer ${res.body.access_token}` }
}

describe('health', () => {
  it('reports ok', async () => {
    const res = await request(app).get('/api/healthz')
    expect(res.status).toBe(200)
    expect(res.body).toMatchObject({ status: 'ok', environment: 'local' })
  })
})

describe('auth', () => {
  it('registers and rejects duplicates', async () => {
    const res = await request(app)
      .post('/api/auth/register')
      .send({ username: 'alice', password: 'supersecret1' })
    expect(res.status).toBe(201)
    expect(res.body.username).toBe('alice')
    expect(res.body.password).toBeUndefined()
    expect(res.body.password_hash).toBeUndefined()

    const duplicate = await request(app)
      .post('/api/auth/register')
      .send({ username: 'alice', password: 'supersecret1' })
    expect(duplicate.status).toBe(409)
  })

  it('logs in and returns the current user', async () => {
    await request(app).post('/api/auth/register').send({ username: 'bob', password: 'supersecret1' })
    const login = await request(app)
      .post('/api/auth/login')
      .send({ username: 'bob', password: 'supersecret1' })
    expect(login.status).toBe(200)
    const me = await request(app)
      .get('/api/auth/me')
      .set('Authorization', `Bearer ${login.body.access_token}`)
    expect(me.status).toBe(200)
    expect(me.body.username).toBe('bob')
  })

  it('rejects a wrong password', async () => {
    await request(app)
      .post('/api/auth/register')
      .send({ username: 'carol', password: 'supersecret1' })
    const res = await request(app)
      .post('/api/auth/login')
      .send({ username: 'carol', password: 'wrong-one' })
    expect(res.status).toBe(401)
  })

  it('requires auth for /me', async () => {
    const res = await request(app).get('/api/auth/me')
    expect(res.status).toBe(403)
  })

  it('rejects a short password on register', async () => {
    const res = await request(app)
      .post('/api/auth/register')
      .send({ username: 'dave', password: 'short' })
    expect(res.status).toBe(422)
  })
})

describe('links', () => {
  it('creates a link, parsing author and normalizing tags', async () => {
    const headers = await auth_header()
    const res = await request(app)
      .post('/api/links')
      .set(headers)
      .send({ url: SAMPLE_URL, tags: ['Funny', 'cat'] })
    expect(res.status).toBe(201)
    expect(res.body.author).toBe('avisol2025')
    expect(res.body.tweet_id).toBe('2061750925677539401')
    expect(res.body.tags).toEqual(['funny', 'cat'])
  })

  it('searches by author and by tag', async () => {
    const headers = await auth_header()
    await request(app)
      .post('/api/links')
      .set(headers)
      .send({ url: SAMPLE_URL, tags: ['funny', 'cat'] })

    const by_author = await request(app).get('/api/links?q=avisol2025').set(headers)
    expect(by_author.body).toHaveLength(1)

    const by_tag = await request(app).get('/api/links?q=cat').set(headers)
    expect(by_tag.body).toHaveLength(1)

    const miss = await request(app).get('/api/links?q=zzz').set(headers)
    expect(miss.body).toEqual([])
  })

  it('rejects a duplicate video (same tweet, different URL form)', async () => {
    const headers = await auth_header()
    const first = await request(app)
      .post('/api/links')
      .set(headers)
      .send({ url: SAMPLE_URL, tags: [] })
    expect(first.status).toBe(201)

    const duplicate = await request(app)
      .post('/api/links')
      .set(headers)
      .send({ url: 'https://twitter.com/avisol2025/status/2061750925677539401', tags: [] })
    expect(duplicate.status).toBe(409)

    const list = await request(app).get('/api/links').set(headers)
    expect(list.body).toHaveLength(1)
  })

  it('allows the same video for different users', async () => {
    const alice = await auth_header('alice')
    const bob = await auth_header('bob')
    expect(
      (await request(app).post('/api/links').set(alice).send({ url: SAMPLE_URL })).status,
    ).toBe(201)
    expect((await request(app).post('/api/links').set(bob).send({ url: SAMPLE_URL })).status).toBe(
      201,
    )
  })

  it('supports Hebrew and spaced tags (add + search)', async () => {
    const headers = await auth_header()
    const created = await request(app)
      .post('/api/links')
      .set(headers)
      .send({ url: SAMPLE_URL, tags: ['חתול', 'funny cat'] })
    expect(created.status).toBe(201)
    expect(created.body.tags).toEqual(['חתול', 'funny cat'])

    const by_hebrew = await request(app)
      .get(`/api/links?q=${encodeURIComponent('חתול')}`)
      .set(headers)
    expect(by_hebrew.body).toHaveLength(1)

    const by_spaced = await request(app)
      .get(`/api/links?q=${encodeURIComponent('funny cat')}`)
      .set(headers)
    expect(by_spaced.body).toHaveLength(1)
  })

  it('rejects an invalid (non-X) URL', async () => {
    const headers = await auth_header()
    const res = await request(app)
      .post('/api/links')
      .set(headers)
      .send({ url: 'https://evil.com/x', tags: [] })
    expect(res.status).toBe(422)
  })

  it('requires auth', async () => {
    const res = await request(app).get('/api/links')
    expect(res.status).toBe(403)
  })

  it('only shows the current user their own links', async () => {
    const alice = await auth_header('alice')
    await request(app).post('/api/links').set(alice).send({ url: SAMPLE_URL, tags: ['x'] })
    const bob = await auth_header('bob')
    const res = await request(app).get('/api/links').set(bob)
    expect(res.body).toEqual([])
  })

  it('updates tags (normalized + persisted)', async () => {
    const headers = await auth_header()
    const created = await request(app)
      .post('/api/links')
      .set(headers)
      .send({ url: SAMPLE_URL, tags: ['old'] })
    const link_id = created.body.id

    const res = await request(app)
      .patch(`/api/links/${link_id}`)
      .set(headers)
      .send({ tags: ['New', 'new', 'fresh'] })
    expect(res.status).toBe(200)
    expect(res.body.tags).toEqual(['new', 'fresh'])

    const found = await request(app).get('/api/links?q=fresh').set(headers)
    expect(found.body[0].id).toBe(link_id)
  })

  it('rejects bad tag input on update', async () => {
    const headers = await auth_header()
    const link_id = (
      await request(app).post('/api/links').set(headers).send({ url: SAMPLE_URL, tags: [] })
    ).body.id
    const res = await request(app)
      .patch(`/api/links/${link_id}`)
      .set(headers)
      .send({ tags: ['a<b>'] })
    expect(res.status).toBe(422)
  })

  it('enforces ownership on update', async () => {
    const alice = await auth_header('alice')
    const link_id = (
      await request(app).post('/api/links').set(alice).send({ url: SAMPLE_URL, tags: [] })
    ).body.id
    const bob = await auth_header('bob')
    const res = await request(app).patch(`/api/links/${link_id}`).set(bob).send({ tags: ['x'] })
    expect(res.status).toBe(404)
  })

  it('enforces ownership on delete', async () => {
    const alice = await auth_header('alice')
    const link_id = (
      await request(app).post('/api/links').set(alice).send({ url: SAMPLE_URL, tags: [] })
    ).body.id

    const bob = await auth_header('bob')
    expect((await request(app).delete(`/api/links/${link_id}`).set(bob)).status).toBe(404)

    expect((await request(app).delete(`/api/links/${link_id}`).set(alice)).status).toBe(204)
    expect((await request(app).get('/api/links').set(alice)).body).toEqual([])
  })
})
