import { useState } from 'react'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import { Field, Problem, formData } from '../ui.jsx'

function useForm(save) {
  const [state, setState] = useState({ errors: {}, done: false })
  const submit = async (event) => {
    const form = event.currentTarget
    const data = formData(event)
    try {
      await save(data, form)
      setState({ errors: {}, done: true })
    } catch (error) {
      setState({ errors: { ...error.fields, problem: Object.keys(error.fields).length ? '' : error.message }, done: false })
    }
  }
  return [state, submit]
}

export default function Profile() {
  const { user, setUser } = useAuth()
  const [details, saveDetails] = useForm(async (data) =>
    setUser(await api.patch('accounts/profile/', { ...data, date_of_birth: data.date_of_birth || null })),
  )
  const [password, savePassword] = useForm(async (data, form) => {
    await api.post('accounts/password/', data)
    form.reset()
  })

  return (
    <section className="page narrow">
      <h1>Profile</h1>
      <form onSubmit={saveDetails}>
        <div className="pair">
          <Field label="First name" name="first_name" defaultValue={user.first_name} required error={details.errors.first_name} />
          <Field label="Last name" name="last_name" defaultValue={user.last_name} />
        </div>
        <Field label="Email" name="shown_email" value={user.email} readOnly />
        <Field label="Phone" name="phone" type="tel" defaultValue={user.phone ?? ''} error={details.errors.phone} />
        <Field label="Date of birth" name="date_of_birth" type="date" defaultValue={user.date_of_birth ?? ''} error={details.errors.date_of_birth} />
        <Field label="About you" name="bio" as="textarea" rows="4" defaultValue={user.bio ?? ''} />
        <Problem>{details.errors.problem}</Problem>
        <button className="button">Save profile</button>
        {details.done && <p role="status" className="saved">Profile saved</p>}
      </form>
      {user.auth_provider !== 'google' && (
        <>
          <h2>Change password</h2>
          <form onSubmit={savePassword}>
            <Field label="Current password" name="old_password" type="password" autoComplete="current-password" required error={password.errors.old_password} />
            <Field label="New password" name="new_password" type="password" autoComplete="new-password" required error={password.errors.new_password} />
            <Problem>{password.errors.problem}</Problem>
            <button className="button">Change password</button>
            {password.done && <p role="status" className="saved">Password changed</p>}
          </form>
        </>
      )}
    </section>
  )
}
