import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { Navigate, useLocation } from 'react-router-dom'
import { api, tokens } from './api.js'

const Auth = createContext(null)
export const useAuth = () => useContext(Auth)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [ready, setReady] = useState(() => !tokens.get())

  useEffect(() => {
    const leave = () => setUser(null)
    window.addEventListener('signed-out', leave)
    if (tokens.get()) {
      api.get('accounts/profile/').then(setUser).catch(() => {}).finally(() => setReady(true))
    }
    return () => window.removeEventListener('signed-out', leave)
  }, [])

  const enter = useCallback((session) => {
    tokens.set(session.tokens)
    setUser(session.user)
  }, [])

  const leave = useCallback(async () => {
    await api.post('accounts/logout/', { refresh: tokens.get()?.refresh }).catch(() => {})
    tokens.clear()
    setUser(null)
  }, [])

  const value = useMemo(() => ({ user, setUser, ready, enter, leave }), [user, ready, enter, leave])
  return <Auth.Provider value={value}>{children}</Auth.Provider>
}

export function Private({ staff = false, children }) {
  const { user, ready } = useAuth()
  const { pathname } = useLocation()
  if (!ready) return <p className="wait">Loading</p>
  if (!user) return <Navigate to="/login" state={{ from: pathname }} replace />
  if (staff && !user.is_staff) return <Navigate to="/dashboard" replace />
  return children
}
