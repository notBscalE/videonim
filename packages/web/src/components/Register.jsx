import { useState } from 'react'
import { useAuth } from '../auth.jsx'

export default function Register({ onSwitch }) {
  const { register } = useAuth()
  const [username, set_username] = useState('')
  const [password, set_password] = useState('')
  const [error, set_error] = useState('')
  const [busy, set_busy] = useState(false)

  async function handle_submit(event) {
    event.preventDefault()
    set_error('')
    set_busy(true)
    try {
      await register(username.trim(), password)
    } catch (submit_error) {
      set_error(submit_error.message)
    } finally {
      set_busy(false)
    }
  }

  return (
    <div className="card auth-card">
      <h2>Create your account</h2>
      <p className="muted">Start saving and tagging X videos.</p>
      <form onSubmit={handle_submit}>
        <label>
          Username
          <input
            value={username}
            onChange={(event) => set_username(event.target.value)}
            autoComplete="username"
            minLength={3}
            maxLength={50}
            required
          />
        </label>
        <label>
          Password
          <input
            type="password"
            value={password}
            onChange={(event) => set_password(event.target.value)}
            autoComplete="new-password"
            minLength={8}
            maxLength={72}
            required
          />
        </label>
        <p className="hint muted">At least 8 characters.</p>
        {error && <p className="error">{error}</p>}
        <button className="btn primary" disabled={busy}>
          {busy ? 'Creating…' : 'Create account'}
        </button>
      </form>
      <p className="muted switch">
        Already have an account?{' '}
        <button type="button" className="link" onClick={onSwitch}>
          Sign in
        </button>
      </p>
    </div>
  )
}
