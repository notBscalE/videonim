// Thin fetch wrapper around the backend API. Attaches the JWT (when present)
// and normalizes error messages coming back from the server.

const BASE_URL = '/api'
const TOKEN_KEY = 'videonim_token'

// ── Token storage ─────────────────────────────────────────────────────────────
export function get_token() {
  return localStorage.getItem(TOKEN_KEY)
}

export function set_token(token) {
  if (token) localStorage.setItem(TOKEN_KEY, token)
  else localStorage.removeItem(TOKEN_KEY)
}

// ── Error shaping ─────────────────────────────────────────────────────────────
function extract_error(body, status) {
  const detail = body && body.detail
  if (typeof detail === 'string') return detail
  // Some validation errors may arrive as an array of objects.
  if (Array.isArray(detail) && detail.length > 0) {
    return detail.map((entry) => entry.msg || JSON.stringify(entry)).join('; ')
  }
  return `Request failed (${status})`
}

// ── Core request ──────────────────────────────────────────────────────────────
async function request(path, { method = 'GET', body, auth = true } = {}) {
  const headers = {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  if (auth) {
    const token = get_token()
    if (token) headers['Authorization'] = `Bearer ${token}`
  }

  const response = await fetch(`${BASE_URL}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })

  if (response.status === 204) return null

  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const error = new Error(extract_error(data, response.status))
    error.status = response.status
    throw error
  }
  return data
}

// ── Public API surface ──────────────────────────────────────────────────────────
export const api = {
  register: (username, password) =>
    request('/auth/register', { method: 'POST', body: { username, password }, auth: false }),
  login: (username, password) =>
    request('/auth/login', { method: 'POST', body: { username, password }, auth: false }),
  me: () => request('/auth/me'),
  list_links: (search_term) =>
    request(`/links${search_term ? `?q=${encodeURIComponent(search_term)}` : ''}`),
  add_link: (url, tags) => request('/links', { method: 'POST', body: { url, tags } }),
  update_link: (id, tags) => request(`/links/${id}`, { method: 'PATCH', body: { tags } }),
  delete_link: (id) => request(`/links/${id}`, { method: 'DELETE' }),
}
