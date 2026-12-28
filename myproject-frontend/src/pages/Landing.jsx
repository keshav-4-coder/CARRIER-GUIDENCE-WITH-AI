import { Link } from 'react-router-dom'
import Trail from '../Trail.jsx'

const sample = {
  steps: [
    { title: 'Networking basics', duration: '1 to 2 months', details: 'TCP/IP, DNS, HTTP and the OSI model.' },
    { title: 'Linux and the command line', duration: '1 month', details: 'Get comfortable running and scripting a system.' },
    { title: 'Python', duration: '2 to 3 months', details: 'Automate small security tasks.' },
    { title: 'Hands-on practice', duration: '2 to 3 months', details: 'Practice labs such as TryHackMe and Hack The Box.' },
    { title: 'First certificate', duration: '2 to 3 months', details: 'Security+ or CEH, then start applying.' },
  ],
}

export default function Landing() {
  return (
    <>
      <section className="hero">
        <div>
          <h1>Finished +2 and not sure what’s next?</h1>
          <p className="lead">
            Tell the AI mentor what you enjoy and where you are now. It asks questions, suggests directions, and
            marks out a trail you can follow one step at a time.
          </p>
          <div className="row">
            <Link className="button" to="/assessment">Talk to the mentor</Link>
            <Link className="button ghost" to="/mentors">Book a person instead</Link>
          </div>
        </div>
        <figure>
          <figcaption>A trail into cybersecurity</figcaption>
          <Trail roadmap={sample} done={[0, 1]} />
        </figure>
      </section>

      <section className="page">
        <h2>How it works</h2>
        <div className="ways">
          <div>
            <h3>Talk it through</h3>
            <p>Chat about your subjects, marks and interests. You don’t need to know the name of a career.</p>
          </div>
          <div>
            <h3>Follow your trail</h3>
            <p>When a direction fits, you get steps with realistic times. Tick them off, or print them.</p>
          </div>
          <div>
            <h3>Ask someone who’s been there</h3>
            <p>Book an hour with a mentor. They confirm by email, and you rate the session afterwards.</p>
          </div>
        </div>
      </section>
    </>
  )
}
