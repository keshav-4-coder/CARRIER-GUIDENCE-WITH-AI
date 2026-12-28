import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import Trail, { RoadmapDetails } from '../Trail.jsx'
import { Problem, when } from '../ui.jsx'

const swap = (list, item) => list.map((old) => (old.id === item.id ? item : old))
const labels = { pending: 'Waiting for the mentor', confirmed: 'Confirmed', completed: 'Completed', cancelled: 'Cancelled' }

export default function Dashboard() {
  const { user } = useAuth()
  const [trails, setTrails] = useState(null)
  const [sessions, setSessions] = useState([])
  const [open, setOpen] = useState(0)
  const [problem, setProblem] = useState('')

  useEffect(() => {
    Promise.all([api.get('chat/roadmaps/'), api.get('bookings/')])
      .then(([roadmaps, bookings]) => {
        setTrails(roadmaps)
        setSessions(bookings.filter((booking) => booking.student_email === user.email))
      })
      .catch((error) => {
        setTrails([])
        setProblem(error.message)
      })
  }, [user.email])

  const run = (promise) => promise.then(() => setProblem('')).catch((error) => setProblem(error.message))

  const toggle = (trail, step) => {
    const done = trail.done_steps.includes(step)
      ? trail.done_steps.filter((i) => i !== step)
      : [...trail.done_steps, step]
    // Tick straight away, and put it back if saving fails
    setTrails((old) => swap(old, { ...trail, done_steps: done }))
    run(
      api.patch(`chat/roadmaps/${trail.id}/`, { done_steps: done }).catch((error) => {
        setTrails((old) => swap(old, trail))
        throw error
      }),
    )
  }
  const remove = (trail) => {
    if (!window.confirm(`Delete your ${trail.career} trail?`)) return
    run(api.delete(`chat/roadmaps/${trail.id}/`).then(() => {
      setTrails((old) => old.filter((item) => item.id !== trail.id))
      setOpen(0)
    }))
  }
  const act = (session, action, body) =>
    run(api.post(`bookings/${session.id}/${action}/`, body).then((saved) => setSessions((old) => swap(old, saved))))

  if (!trails) return <p className="wait">Loading your trails</p>
  const trail = trails[open]

  return (
    <section className="page">
      <h1>My trails</h1>
      <Problem>{problem}</Problem>

      {trail ? (
        <>
          {trails.length > 1 && (
            <div className="tabs">
              {trails.map((item, i) => (
                <button key={item.id} type="button" aria-pressed={i === open} onClick={() => setOpen(i)}>
                  {item.career}
                </button>
              ))}
            </div>
          )}
          <article className="roadmap">
            <div className="roadmap-head">
              <h2>{trail.career}</h2>
              <p>{trail.content.summary}</p>
              <p className="time">
                {trail.done_steps.length} of {trail.content.steps.length} steps done. {trail.content.timeline}
              </p>
            </div>
            <Trail roadmap={trail.content} done={trail.done_steps} onToggle={(step) => toggle(trail, step)} />
            <RoadmapDetails roadmap={trail.content} />
            <div className="row no-print">
              <button type="button" className="button ghost" onClick={() => window.print()}>Print or save as PDF</button>
              <button type="button" className="plain" onClick={() => remove(trail)}>Delete this trail</button>
            </div>
          </article>
        </>
      ) : (
        <p className="empty">
          No trail yet. <Link to="/assessment">Talk to the mentor</Link> and ask for a path when a direction feels right.
        </p>
      )}

      <h2 className="no-print">Sessions with people</h2>
      {sessions.length === 0 && (
        <p className="empty no-print">Nothing booked. <Link to="/mentors">Find a mentor</Link>.</p>
      )}
      <ul className="lines no-print">
        {sessions.map((session) => (
          <li key={session.id}>
            <div>
              <h3>{session.mentor_name}</h3>
              <p>{when(session.booking_date, session.booking_time)}, {session.topic}</p>
            </div>
            <p className={`state ${session.status}`}>{labels[session.status]}</p>
            {['pending', 'confirmed'].includes(session.status) && (
              <button type="button" className="plain" onClick={() => act(session, 'cancel')}>Cancel session</button>
            )}
            {session.status === 'completed' && (
              <div className="rate" role="group" aria-label="Rate this session">
                {[1, 2, 3, 4, 5].map((n) => (
                  <button
                    key={n}
                    type="button"
                    aria-label={`${n} out of 5`}
                    aria-pressed={session.rating === n}
                    onClick={() => act(session, 'rate', { rating: n })}
                  >
                    {n}
                  </button>
                ))}
              </div>
            )}
          </li>
        ))}
      </ul>
    </section>
  )
}
