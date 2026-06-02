import { useState } from 'react'
import { useAuth } from '../auth.jsx'

export default function Login({ onSwitch }) {
  const { login } = useAuth()
  const [username, set_username] = useState('')
  const [password, set_password] = useState('')
  const [error, set_error] = useState('')
  const [busy, set_busy] = useState(false)

  async function handle_submit(event) {
    event.preventDefault()
    set_error('')
    set_busy(true)
    try {
      await login(username.trim(), password)
    } catch (submit_error) {
      set_error(submit_error.message)
    } finally {
      set_busy(false)
    }
  }

  return (
    <div className="card auth-card">
      <h2>Welcome back</h2>
      <p className="muted">Sign in to your video board.</p>
      <form onSubmit={handle_submit}>
        <label>
          Username
          <input
            value={username}
            onChange={(event) => set_username(event.target.value)}
            autoComplete="username"
            required
          />
        </label>
        <label>
          Password
          <input
            type="password"
            value={password}
            onChange={(event) => set_password(event.target.value)}
            autoComplete="current-password"
            required
          />
        </label>
        {error && <p className="error">{error}</p>}
        <button className="btn primary" disabled={busy}>
          {busy ? 'Signing in…' : 'Sign in'}
        </button>
      </form>
      <p className="muted switch">
        No account?{' '}
        <button type="button" className="link" onClick={onSwitch}>
          Create one
        </button>
      </p>
    </div>
  )
}
