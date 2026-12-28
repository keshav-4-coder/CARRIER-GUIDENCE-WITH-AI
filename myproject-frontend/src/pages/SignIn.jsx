import { GoogleLogin, GoogleOAuthProvider } from '@react-oauth/google'
import { useEffect, useState } from 'react'
import { Link, Navigate, useLocation } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import { Field, Problem, formData } from '../ui.jsx'

export default function SignIn({ registering = false }) {
  const { user, enter } = useAuth()
  const { state } = useLocation()
  const [errors, setErrors] = useState({})
  const [problem, setProblem] = useState('')
  const [busy, setBusy] = useState(false)
  const [google, setGoogle] = useState('')

  useEffect(() => {
    api.get('config/').then((config) => setGoogle(config.google_client_id)).catch(() => {})
  }, [])

  if (user) return <Navigate to={state?.from || '/dashboard'} replace />

  const attempt = async (path, body) => {
    setBusy(true)
    setErrors({})
    setProblem('')
    try {
      enter(await api.post(path, body))
    } catch (error) {
      const known = ['email', 'password', 'first_name', 'last_name'].some((name) => error.fields[name])
      if (known) setErrors(error.fields)
      else setProblem(error.message)
      setBusy(false)
    }
  }

  return (
    <section className="page narrow">
      <h1>{registering ? 'Create your account' : 'Sign in'}</h1>
      <form onSubmit={(event) => attempt(registering ? 'accounts/register/' : 'accounts/login/', formData(event))}>
        {registering && (
          <div className="pair">
            <Field label="First name" name="first_name" autoComplete="given-name" required error={errors.first_name} />
            <Field label="Last name" name="last_name" autoComplete="family-name" error={errors.last_name} />
          </div>
        )}
        <Field label="Email" name="email" type="email" autoComplete="email" required error={errors.email} />
        <Field
          label="Password"
          name="password"
          type="password"
          autoComplete={registering ? 'new-password' : 'current-password'}
          required
          error={errors.password}
          hint={registering ? 'At least 8 characters' : undefined}
        />
        <Problem>{problem}</Problem>
        <button className="button" disabled={busy}>
          {busy ? 'One moment' : registering ? 'Create account' : 'Sign in'}
        </button>
      </form>
      {google && (
        <GoogleOAuthProvider clientId={google}>
          <GoogleLogin
            onSuccess={({ credential }) => attempt('accounts/google/', { token: credential })}
            onError={() => setProblem('Google sign-in didn’t finish. Try again.')}
          />
        </GoogleOAuthProvider>
      )}
      <p>
        {registering ? 'Already have an account? ' : 'New here? '}
        <Link to={registering ? '/login' : '/register'} state={state}>
          {registering ? 'Sign in' : 'Create an account'}
        </Link>
      </p>
    </section>
  )
}
