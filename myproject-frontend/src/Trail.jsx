// A roadmap drawn as a marked trail. The red and white blocks are the paint marks used on trekking routes.
export default function Trail({ roadmap, done = [], onToggle, compact = false }) {
  return (
    <div className={compact ? 'trail compact' : 'trail'}>
      <ol>
        {roadmap.steps.map((step, i) => {
          const passed = done.includes(i)
          return (
            <li key={step.title} className={passed ? 'passed' : ''}>
              <span className="blaze" aria-hidden="true" />
              <div>
                <h4>{step.title}</h4>
                <p className="time">{step.duration}</p>
                {!compact && <p>{step.details}</p>}
                {onToggle && (
                  <label className="tick">
                    <input type="checkbox" checked={passed} onChange={() => onToggle(i)} />
                    Done
                  </label>
                )}
              </div>
            </li>
          )
        })}
      </ol>
    </div>
  )
}

export function RoadmapDetails({ roadmap }) {
  return (
    <dl className="facts">
      <div>
        <dt>Skills to build</dt>
        <dd>{roadmap.skills.join(', ')}</dd>
      </div>
      <div>
        <dt>Jobs it leads to</dt>
        <dd>{roadmap.jobs.join(', ')}</dd>
      </div>
      <div>
        <dt>Where to learn</dt>
        <dd>{roadmap.resources.map((r) => `${r.name} (${r.what})`).join(', ')}</dd>
      </div>
    </dl>
  )
}
