import { useCallback, useEffect, useState } from 'react'
import { api } from '../api.js'
import AddLink from './AddLink.jsx'
import SearchBar from './SearchBar.jsx'
import LinkCard from './LinkCard.jsx'

export default function Board() {
  const [links, set_links] = useState([])
  const [query, set_query] = useState('')
  const [error, set_error] = useState('')
  const [loading, set_loading] = useState(true)

  // Load (optionally filtered) links for the current user.
  const load = useCallback(async (search_term) => {
    set_loading(true)
    set_error('')
    try {
      set_links(await api.list_links(search_term))
    } catch (load_error) {
      set_error(load_error.message)
    } finally {
      set_loading(false)
    }
  }, [])

  // Debounce search so we don't fire a request on every keystroke.
  useEffect(() => {
    const debounce_handle = setTimeout(() => load(query.trim()), 250)
    return () => clearTimeout(debounce_handle)
  }, [query, load])

  // ── Actions wired to the cards ──────────────────────────────────────────────
  async function handle_add(url, tags) {
    await api.add_link(url, tags)
    await load(query.trim())
  }

  async function handle_delete(id) {
    await api.delete_link(id)
    set_links((current_links) => current_links.filter((link) => link.id !== id))
  }

  async function handle_update(id, tags) {
    const updated_link = await api.update_link(id, tags)
    set_links((current_links) =>
      current_links.map((link) => (link.id === id ? updated_link : link)),
    )
  }

  return (
    <>
      <AddLink onAdd={handle_add} />
      <SearchBar value={query} onChange={set_query} />
      {error && <p className="error">{error}</p>}
      {loading ? (
        <p className="muted">Loading…</p>
      ) : links.length === 0 ? (
        <p className="muted empty">
          {query
            ? `No videos match “${query}”.`
            : 'No videos yet — paste an X video link above to get started.'}
        </p>
      ) : (
        <div className="grid">
          {links.map((link) => (
            <LinkCard
              key={link.id}
              link={link}
              onDelete={handle_delete}
              onUpdate={handle_update}
              onTagClick={set_query}
            />
          ))}
        </div>
      )}
    </>
  )
}
