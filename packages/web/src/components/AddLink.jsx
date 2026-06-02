import { useState } from 'react'

export default function AddLink({ onAdd }) {
  const [url, set_url] = useState('')
  const [tags, set_tags] = useState('')
  const [error, set_error] = useState('')
  const [busy, set_busy] = useState(false)

  async function handle_submit(event) {
    event.preventDefault()
    set_error('')
    set_busy(true)
    // Split the comma-separated input into a clean tag list.
    const tag_list = tags
      .split(',')
      .map((tag) => tag.trim())
      .filter(Boolean)
    try {
      await onAdd(url.trim(), tag_list)
      set_url('')
      set_tags('')
    } catch (submit_error) {
      set_error(submit_error.message)
    } finally {
      set_busy(false)
    }
  }

  return (
    <form className="card addform" onSubmit={handle_submit}>
      <h2>Add a video</h2>
      <div className="addrow">
        <input
          className="grow"
          placeholder="https://x.com/username/status/…"
          value={url}
          onChange={(event) => set_url(event.target.value)}
          required
        />
        <input
          placeholder="tags (comma separated)"
          value={tags}
          onChange={(event) => set_tags(event.target.value)}
        />
        <button className="btn primary" disabled={busy}>
          {busy ? 'Saving…' : 'Save'}
        </button>
      </div>
      {error && <p className="error">{error}</p>}
    </form>
  )
}
