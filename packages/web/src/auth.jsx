import { createContext, useContext, useEffect, useState } from 'react'
import { api, set_token } from './api.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, set_user] = useState(null)
  const [loading, set_loading] = useState(true)

  // On first load, if we have a stored token, try to resolve the current user.
  useEffect(() => {
    let active = true
    api
      .me()
      .then((current_user) => active && set_user(current_user))
      .catch(() => set_token(null))
      .finally(() => active && set_loading(false))
    return () => {
      active = false
    }
  }, [])

  // ── Auth actions ──────────────────────────────────────────────────────────────
  async function login(username, password) {
    const { access_token } = await api.login(username, password)
    set_token(access_token)
    const current_user = await api.me()
    set_user(current_user)
    return current_user
  }

  async function register(username, password) {
    await api.register(username, password)
    return login(username, password)
  }

  function logout() {
    set_token(null)
    set_user(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  return useContext(AuthContext)
}
