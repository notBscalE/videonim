import { useState } from 'react'
import { useAuth } from './auth.jsx'
import Login from './components/Login.jsx'
import Register from './components/Register.jsx'
import Board from './components/Board.jsx'

export default function App() {
  const { user, loading, logout } = useAuth()
  const [show_register, set_show_register] = useState(false)

  if (loading) {
    return <div className="center muted">Loading…</div>
  }

  return (
    <div className="app">
      {/* Top bar: brand + current user / log out */}
      <header className="topbar">
        <h1 className="brand">🎬 Videonim</h1>
        {user && (
          <div className="userbox">
            <span className="muted">@{user.username}</span>
            <button className="btn ghost" onClick={logout}>
              Log out
            </button>
          </div>
        )}
      </header>

      {/* Main: board when logged in, otherwise the auth screens */}
      <main className="container">
        {user ? (
          <Board />
        ) : show_register ? (
          <Register onSwitch={() => set_show_register(false)} />
        ) : (
          <Login onSwitch={() => set_show_register(true)} />
        )}
      </main>
    </div>
  )
}
