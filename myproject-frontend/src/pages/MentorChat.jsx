import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api.js'
import { useAuth } from '../auth.jsx'
import Trail, { RoadmapDetails } from '../Trail.jsx'
import { Problem } from '../ui.jsx'

const openers = [
  'I liked science in +2 but I don’t want to be a doctor',
  'How do I start in cybersecurity?',
  'Which careers suit someone who is good at drawing?',
]

export default function MentorChat() {
  const { user } = useAuth()
  const [messages, setMessages] = useState(null)
  const [draft, setDraft] = useState('')
  const [waiting, setWaiting] = useState('')
  const [problem, setProblem] = useState('')
  const [ready, setReady] = useState(true)
  const end = useRef(null)

  useEffect(() => {
    api.get('chat/').then(setMessages).catch((error) => {
      setMessages([])
      setProblem(error.message)
    })
    api.get('config/').then((config) => setReady(config.mentor_ready)).catch(() => {})
  }, [])

  useEffect(() => {
    if (messages?.length || waiting) end.current?.scrollIntoView({ block: 'end' })
  }, [messages, waiting])

  const send = async (text) => {
    text = text.trim()
    if (!text || waiting) return
    setWaiting(text)
    setDraft('')
    setProblem('')
    try {
      const added = await api.post('chat/', { message: text })
      setMessages((old) => [...old, ...added])
    } catch (error) {
      setProblem(error.message)
      setDraft(text) // Nothing the student wrote is lost
    } finally {
      setWaiting('')
    }
  }

  const restart = async () => {
    if (!window.confirm('Clear this conversation? Your saved trails stay.')) return
    try {
      await api.delete('chat/')
      setMessages([])
    } catch (error) {
      setProblem(error.message)
    }
  }

  if (!messages) return <p className="wait">Loading your conversation</p>
  const latest = messages.findLast((message) => message.roadmap)?.roadmap

  return (
    <section className={latest ? 'chat with-trail' : 'chat'}>
      <div className="talk">
        <div className="talk-head">
          <h1>AI mentor</h1>
          {messages.length > 0 && <button type="button" className="plain" onClick={restart}>Start again</button>}
        </div>

        <div className="messages" aria-live="polite">
          <div className="message assistant">
            <p>
              Namaste{user.first_name && ` ${user.first_name}`}. What have you enjoyed studying or doing lately? It’s
              fine if it has nothing to do with a job.
            </p>
          </div>
          {messages.map((message) => (
            <div key={message.id} className={`message ${message.role}`}>
              <p>{message.text}</p>
              {message.roadmap && (
                <details>
                  <summary>Trail: {message.roadmap.career}</summary>
                  <Trail roadmap={message.roadmap} />
                </details>
              )}
            </div>
          ))}
          {waiting && (
            <>
              <div className="message user"><p>{waiting}</p></div>
              <div className="message assistant thinking"><p>Thinking</p></div>
            </>
          )}
          {!ready && (
            <Problem>The AI mentor isn’t set up on this site yet. You can still book a person.</Problem>
          )}
          <Problem>{problem}</Problem>
          <div ref={end} />
        </div>

        {messages.length === 0 && !waiting && (
          <div className="openers">
            {openers.map((text) => (
              <button key={text} type="button" onClick={() => send(text)}>{text}</button>
            ))}
          </div>
        )}

        <form
          className="compose"
          onSubmit={(event) => {
            event.preventDefault()
            send(draft)
          }}
        >
          <label className="sr-only" htmlFor="draft">Your message</label>
          <textarea
            id="draft"
            rows="2"
            maxLength="2000"
            placeholder="Write to the mentor"
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === 'Enter' && !event.shiftKey && !event.nativeEvent.isComposing) {
                event.preventDefault()
                send(draft)
              }
            }}
          />
          <button className="button" disabled={!draft.trim() || Boolean(waiting)}>Send</button>
        </form>
      </div>

      {latest && (
        <aside>
          <h2>{latest.career}</h2>
          <p>{latest.summary}</p>
          <p className="time">{latest.timeline}</p>
          <Trail roadmap={latest} />
          <RoadmapDetails roadmap={latest} />
          <Link className="button ghost" to="/dashboard">Track it in My trails</Link>
        </aside>
      )}
    </section>
  )
}
