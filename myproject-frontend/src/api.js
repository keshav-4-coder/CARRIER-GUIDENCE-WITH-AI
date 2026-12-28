// Every request to the backend goes through here.

const KEY = 'pathfinders.tokens'

export const tokens = {
  get: () => JSON.parse(localStorage.getItem(KEY) || 'null'),
  set: (value) => localStorage.setItem(KEY, JSON.stringify(value)),
  clear: () => localStorage.removeItem(KEY),
}

export class ApiError extends Error {
  constructor(status, body) {
    super(readable(status, body))
    this.status = status
    this.fields = body && typeof body === 'object' ? body : {}
  }
}

function readable(status, body) {
  if (status === 429) return 'That’s a lot of requests. Wait a minute, then try again.'
  if (body?.detail) return body.detail
  const first = body && typeof body === 'object' && Object.values(body).flat()[0]
  return typeof first === 'string' ? first : 'Something went wrong on our side. Try again.'
}

const send = (path, method, body, access) =>
  fetch(`/api/${path}`, {
    method,
    headers: {
      ...(body && { 'Content-Type': 'application/json' }),
      ...(access && { Authorization: `Bearer ${access}` }),
    },
    body: body && JSON.stringify(body),
  }).catch(() => {
    throw new ApiError(0, { detail: 'Can’t reach PathFinders. Check your connection.' })
  })

let refreshing = null
function refresh() {
  // Several requests can expire together. They share one refresh, because each refresh token works once.
  refreshing ??= send('token/refresh/', 'POST', { refresh: tokens.get()?.refresh })
    .then(async (reply) => {
      if (!reply.ok) {
        tokens.clear()
        window.dispatchEvent(new Event('signed-out'))
        return false
      }
      tokens.set({ ...tokens.get(), ...(await reply.json()) })
      return true
    })
    .finally(() => {
      refreshing = null
    })
  return refreshing
}

async function request(path, method = 'GET', body) {
  let reply = await send(path, method, body, tokens.get()?.access)
  if (reply.status === 401 && tokens.get() && (await refresh())) {
    reply = await send(path, method, body, tokens.get()?.access)
  }
  if (reply.status === 204) return null
  const data = await reply.json().catch(() => null)
  if (!reply.ok) throw new ApiError(reply.status, data)
  return data
}

export const api = {
  get: (path) => request(path),
  post: (path, body = {}) => request(path, 'POST', body),
  patch: (path, body) => request(path, 'PATCH', body),
  delete: (path) => request(path, 'DELETE'),
}
