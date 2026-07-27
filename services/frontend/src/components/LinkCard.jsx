import { useEffect, useRef, useState } from 'react'
import { load_twitter_widgets } from '../twitter.js'

export default function LinkCard({ link, onDelete, onUpdate, onTagClick }) {
  const created_label = link.created_at ? new Date(link.created_at).toLocaleDateString() : ''
  const embed_ref = useRef(null)
  // 'loading' | 'ready' | 'failed'
  const [embed_state, set_embed_state] = useState('loading')

  const [editing, set_editing] = useState(false)
  const [tag_draft, set_tag_draft] = useState(link.tags.join(', '))
  const [saving, set_saving] = useState(false)
  const [copied, set_copied] = useState(false)
  const [action_error, set_action_error] = useState('')

  // Canonical "post video" link in the requested format.
  const post_url = `https://x.com/${link.author}/status/${link.tweet_id}/video/1`

  // ── Embed the tweet (falls back to a link if it can't render) ────────────────
  useEffect(() => {
    let cancelled = false
    set_embed_state('loading')

    load_twitter_widgets()
      .then((twttr) => {
        if (cancelled || !twttr || !embed_ref.current) return
        embed_ref.current.innerHTML = ''
        return twttr.widgets.createTweet(link.tweet_id, embed_ref.current, {
          theme: 'dark',
          align: 'center',
          conversation: 'none',
          dnt: true,
        })
      })
      .then((embed_element) => {
        if (cancelled) return
        set_embed_state(embed_element ? 'ready' : 'failed')
      })
      .catch(() => {
        if (!cancelled) set_embed_state('failed')
      })

    return () => {
      cancelled = true
    }
  }, [link.tweet_id])

  // ── Copy the canonical link ──────────────────────────────────────────────────
  async function handle_copy() {
    set_action_error('')
    try {
      await navigator.clipboard.writeText(post_url)
      set_copied(true)
      setTimeout(() => set_copied(false), 1500)
    } catch {
      set_action_error('Could not copy link to clipboard')
    }
  }

  // ── Tag editing ───────────────────────────────────────────────────────────────
  function start_edit() {
    set_tag_draft(link.tags.join(', '))
    set_action_error('')
    set_editing(true)
  }

  function cancel_edit() {
    set_editing(false)
    set_action_error('')
  }

  async function save_tags() {
    set_saving(true)
    set_action_error('')
    const tag_list = tag_draft
      .split(',')
      .map((tag) => tag.trim())
      .filter(Boolean)
    try {
      await onUpdate(link.id, tag_list)
      set_editing(false)
    } catch (save_error) {
      set_action_error(save_error.message)
    } finally {
      set_saving(false)
    }
  }

  return (
    <div className="card linkcard">
      {/* Header: author handle links to their profile */}
      <div className="linkhead">
        <a
          className="author"
          href={`https://x.com/${link.author}`}
          target="_blank"
          rel="noreferrer noopener"
        >
          @{link.author}
        </a>
      </div>

      {/* Embedded video (or loading / fallback states) */}
      <div className="embed" ref={embed_ref} />
      {embed_state === 'loading' && <p className="muted embed-status">Loading video…</p>}
      {embed_state === 'failed' && (
        <a className="videolink" href={link.url} target="_blank" rel="noreferrer noopener">
          ▶ Watch on X
        </a>
      )}

      {/* Tags: editable list or clickable chips */}
      {editing ? (
        <div className="tag-edit">
          <input
            value={tag_draft}
            onChange={(event) => set_tag_draft(event.target.value)}
            placeholder="tags (comma separated)"
            aria-label="Edit tags"
            autoFocus
          />
          <div className="edit-actions">
            <button className="btn primary small" onClick={save_tags} disabled={saving}>
              {saving ? 'Saving…' : 'Save'}
            </button>
            <button className="btn ghost small" onClick={cancel_edit} disabled={saving}>
              Cancel
            </button>
          </div>
        </div>
      ) : (
        link.tags.length > 0 && (
          <div className="tags">
            {link.tags.map((tag) => (
              <button key={tag} className="tag" onClick={() => onTagClick(tag)}>
                #{tag}
              </button>
            ))}
          </div>
        )
      )}

      {action_error && <p className="error">{action_error}</p>}

      {/* Per-card actions */}
      <div className="card-actions">
        <button className="btn ghost small" onClick={handle_copy}>
          {copied ? 'Copied!' : 'Copy link'}
        </button>
        {!editing && (
          <button className="btn ghost small" onClick={start_edit}>
            Edit tags
          </button>
        )}
        <button className="btn ghost small danger" onClick={() => onDelete(link.id)}>
          Delete
        </button>
      </div>

      {created_label && <div className="meta">{created_label}</div>}
    </div>
  )
}
