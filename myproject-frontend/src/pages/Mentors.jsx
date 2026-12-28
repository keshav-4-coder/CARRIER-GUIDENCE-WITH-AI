import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import { Dialog, Field, Problem, formData, when } from '../ui.jsx'

const categories = ['Academic Guidance', 'Career & Skills', 'Technology & Coding']
const inDays = (n) => new Date(Date.now() + n * 864e5).toLocaleDateString('en-CA')

function Booking({ mentor, onClose }) {
  const [day, setDay] = useState(inDays(1))
  const [slots, setSlots] = useState(null)
  const [problem, setProblem] = useState('')
  const [booked, setBooked] = useState(null)

  useEffect(() => {
    let current = true
    api
      .get(`mentors/${mentor.id}/slots/?date=${day}`)
      .then((free) => current && setSlots(free))
      .catch((error) => current && setProblem(error.message))
    return () => {
      current = false
    }
  }, [mentor.id, day])

  if (booked) {
    return (
      <Dialog title="Request sent" onClose={onClose}>
        <p>
          You asked for {when(booked.booking_date, booked.booking_time)} with {mentor.full_name}. We’ll email{' '}
          {booked.student_email} when it’s confirmed.
        </p>
      </Dialog>
    )
  }

  const submit = async (event) => {
    const data = formData(event)
    setProblem('')
    if (!data.booking_time) return setProblem('Pick a time.')
    try {
      setBooked(await api.post('bookings/', { ...data, mentor: mentor.id }))
    } catch (error) {
      setProblem(error.message)
    }
  }

  return (
    <Dialog title={`Book ${mentor.full_name}`} onClose={onClose}>
      <form onSubmit={submit}>
        <Field
          label="Day" name="booking_date" type="date" required min={inDays(0)} max={inDays(60)} value={day}
          onChange={(event) => {
            setSlots(null)
            if (event.target.value) setDay(event.target.value)
          }}
        />
        <fieldset>
          <legend>Time</legend>
          {slots?.length === 0 && <p className="note">Fully booked. Try another day.</p>}
          <div className="slots">
            {(slots ?? []).map((slot) => (
              <label key={slot}>
                <input type="radio" name="booking_time" value={slot} />
                <span>{new Date(`2000-01-01T${slot}`).toLocaleTimeString('en-US', { hour: 'numeric', hour12: true })}</span>
              </label>
            ))}
          </div>
        </fieldset>
        <Field label="What do you want to talk about?" name="topic" required maxLength="255" />
        <Field label="Anything they should know first?" name="notes" as="textarea" rows="3" />
        <Problem>{problem}</Problem>
        <button className="button">Ask for this time</button>
      </form>
    </Dialog>
  )
}

function Apply({ onClose }) {
  const [errors, setErrors] = useState({})
  const [sent, setSent] = useState(false)
  const submit = async (event) => {
    try {
      await api.post('mentors/', formData(event))
      setSent(true)
    } catch (error) {
      setErrors({ ...error.fields, problem: error.message })
    }
  }
  if (sent) {
    return (
      <Dialog title="Thank you" onClose={onClose}>
        <p>The team will read your application. Your profile appears here once it’s approved.</p>
      </Dialog>
    )
  }
  return (
    <Dialog title="Become a mentor" onClose={onClose}>
      <form onSubmit={submit}>
        <Field label="Full name" name="full_name" required error={errors.full_name} />
        <Field label="Email" name="email" type="email" required hint="Only the team sees this" error={errors.email} />
        <Field label="What can you help with?" name="expertise" required error={errors.expertise} />
        <Field label="Category" name="category" as="select">
          {categories.map((name) => <option key={name}>{name}</option>)}
        </Field>
        <Field label="About you" name="short_bio" as="textarea" rows="4" required error={errors.short_bio} />
        <div className="pair">
          <Field label="Education" name="education" />
          <Field label="Experience" name="experience" />
        </div>
        <Problem>{errors.problem}</Problem>
        <button className="button">Send application</button>
      </form>
    </Dialog>
  )
}

export default function Mentors() {
  const { user } = useAuth()
  const navigate = useNavigate()
  const [mentors, setMentors] = useState(null)
  const [category, setCategory] = useState('')
  const [search, setSearch] = useState('')
  const [booking, setBooking] = useState(null)
  const [applying, setApplying] = useState(false)
  const [problem, setProblem] = useState('')

  useEffect(() => {
    const timer = setTimeout(() => {
      const query = new URLSearchParams({ ...(category && { category }), ...(search && { search }) })
      api
        .get(`mentors/?${query}`)
        .then((list) => {
          setMentors(list.filter((mentor) => mentor.is_approved !== false))
          setProblem('')
        })
        .catch((error) => setProblem(error.message))
    }, search ? 250 : 0)
    return () => clearTimeout(timer)
  }, [category, search])

  return (
    <section className="page">
      <h1>Talk to a person</h1>
      <p className="lead">Pick someone who knows the field, choose an hour, and bring your questions.</p>
      <div className="filters">
        <Field label="Search" name="search" type="search" value={search} onChange={(e) => setSearch(e.target.value)} />
        <Field label="Category" name="filter" as="select" value={category} onChange={(e) => setCategory(e.target.value)}>
          <option value="">All</option>
          {categories.map((name) => <option key={name}>{name}</option>)}
        </Field>
      </div>
      <Problem>{problem}</Problem>
      {mentors?.length === 0 && (
        <p className="empty">{search || category ? 'Nobody matches that. Try a wider search.' : 'No mentors have joined yet.'}</p>
      )}
      <ul className="lines">
        {(mentors ?? []).map((mentor) => (
          <li key={mentor.id}>
            <div>
              <h3>{mentor.full_name}</h3>
              <p className="expertise">{mentor.expertise}</p>
              <p>{mentor.short_bio}</p>
              {mentor.total_sessions > 0 && (
                <p className="time">
                  {mentor.total_sessions} {mentor.total_sessions === 1 ? 'session' : 'sessions'}
                  {mentor.rating > 0 && `, rated ${mentor.rating} out of 5`}
                </p>
              )}
            </div>
            <button
              type="button"
              className="button"
              onClick={() => (user ? setBooking(mentor) : navigate('/login', { state: { from: '/mentors' } }))}
            >
              Book an hour
            </button>
          </li>
        ))}
      </ul>
      <p className="invite">
        Want to help students? <button type="button" className="link" onClick={() => setApplying(true)}>Become a mentor</button>
      </p>
      {booking && <Booking mentor={booking} onClose={() => setBooking(null)} />}
      {applying && <Apply onClose={() => setApplying(false)} />}
    </section>
  )
}
