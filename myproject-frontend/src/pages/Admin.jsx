import { useCallback, useEffect, useState } from 'react'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import { Problem, when } from '../ui.jsx'

const sources = { Mentors: 'mentors/', Sessions: 'bookings/', People: 'accounts/users/' }

export default function Admin() {
  const { user } = useAuth()
  const [tab, setTab] = useState('Mentors')
  const [rows, setRows] = useState(null)
  const [problem, setProblem] = useState('')

  const load = useCallback(
    () => api.get(sources[tab]).then(setRows).catch((error) => setProblem(error.message)),
    [tab],
  )
  useEffect(() => {
    load()
  }, [load])

  const run = (promise) => {
    setProblem('')
    promise.then(load).catch((error) => setProblem(error.message))
  }
  const remove = (path, name) => window.confirm(`Delete ${name}? This can’t be undone.`) && run(api.delete(path))

  return (
    <section className="page">
      <h1>Manage</h1>
      <div className="tabs">
        {Object.keys(sources).map((name) => (
          <button
            key={name}
            type="button"
            aria-pressed={tab === name}
            onClick={() => {
              if (name === tab) return
              setRows(null)
              setTab(name)
            }}
          >
            {name}
          </button>
        ))}
      </div>
      <Problem>{problem}</Problem>
      {rows?.length === 0 && <p className="empty">Nothing here yet.</p>}
      <ul className="lines">
        {tab === 'Mentors' && rows?.map((mentor) => (
          <li key={mentor.id}>
            <div>
              <h3>{mentor.full_name}</h3>
              <p>{mentor.expertise}. {mentor.email}</p>
              <p>{mentor.short_bio}</p>
            </div>
            <button type="button" className={mentor.is_approved ? 'button ghost' : 'button'}
              onClick={() => run(api.patch(`mentors/${mentor.id}/`, { is_approved: !mentor.is_approved }))}>
              {mentor.is_approved ? 'Hide' : 'Approve'}
            </button>
            <button type="button" className="plain" onClick={() => remove(`mentors/${mentor.id}/`, mentor.full_name)}>Delete</button>
          </li>
        ))}
        {tab === 'Sessions' && rows?.map((session) => (
          <li key={session.id}>
            <div>
              <h3>{session.student_name} with {session.mentor_name}</h3>
              <p>{when(session.booking_date, session.booking_time)}, {session.topic}</p>
              {session.notes && <p>{session.notes}</p>}
            </div>
            <p className={`state ${session.status}`}>{session.status}</p>
            {session.status === 'pending' && (
              <button type="button" className="button" onClick={() => run(api.post(`bookings/${session.id}/confirm/`))}>Confirm</button>
            )}
            {session.status === 'confirmed' && (
              <button type="button" className="button" onClick={() => run(api.post(`bookings/${session.id}/complete/`))}>Mark completed</button>
            )}
            {['pending', 'confirmed'].includes(session.status) && (
              <button type="button" className="plain" onClick={() => run(api.post(`bookings/${session.id}/cancel/`))}>Cancel</button>
            )}
          </li>
        ))}
        {tab === 'People' && rows?.map((person) => (
          <li key={person.id}>
            <div>
              <h3>{person.full_name}</h3>
              <p>{person.email}</p>
            </div>
            {!person.is_active && <p className="state cancelled">Turned off</p>}
            {person.id !== user.id && (
              <>
                <button type="button" className="button ghost"
                  onClick={() => run(api.patch(`accounts/users/${person.id}/`, { is_active: !person.is_active }))}>
                  {person.is_active ? 'Turn off' : 'Turn on'}
                </button>
                <button type="button" className="plain" onClick={() => remove(`accounts/users/${person.id}/`, person.email)}>Delete</button>
              </>
            )}
          </li>
        ))}
      </ul>
    </section>
  )
}
