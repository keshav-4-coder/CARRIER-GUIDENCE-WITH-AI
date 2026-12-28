import { useEffect, useRef } from 'react'

export function Field({ label, error, hint, as: Tag = 'input', children, ...props }) {
  const id = `field-${props.name}`
  const note = error ? [error].flat()[0] : hint
  return (
    <div className="field">
      <label htmlFor={id}>{label}</label>
      <Tag id={id} aria-invalid={Boolean(error)} aria-describedby={note ? `${id}-note` : undefined} {...props}>
        {children}
      </Tag>
      {note && (
        <p id={`${id}-note`} className={error ? 'note bad' : 'note'}>
          {note}
        </p>
      )}
    </div>
  )
}

export const Problem = ({ children }) => children && <p className="problem" role="alert">{children}</p>

export function Dialog({ title, onClose, children }) {
  const ref = useRef(null)
  useEffect(() => {
    const dialog = ref.current
    dialog.showModal()
    return () => dialog.close()
  }, [])
  return (
    <dialog
      ref={ref}
      aria-label={title}
      onCancel={(event) => {
        event.preventDefault()
        onClose()
      }}
      onClick={(event) => event.target === ref.current && onClose()}
    >
      <div className="dialog-body">
        <div className="dialog-head">
          <h2>{title}</h2>
          <button type="button" className="plain" onClick={onClose}>Close</button>
        </div>
        {children}
      </div>
    </dialog>
  )
}

export const formData = (event) => {
  event.preventDefault()
  return Object.fromEntries(new FormData(event.currentTarget))
}

export const when = (date, time) =>
  new Date(`${date}T${time}`).toLocaleString('en-GB', {
    weekday: 'short', day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit', hour12: true,
  })
