// Every call uses a relative URL (/api/v1/...). In development Vite forwards it,
// on the VMs Nginx forwards it. The login cookie is HttpOnly, so this code never
// sees the token: the browser sends the cookie by itself (same origin).

export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.status = status
  }
}

async function request(method, path, body) {
  const options = { method, credentials: 'same-origin', headers: {} }
  if (body instanceof FormData) {
    options.body = body // the browser sets the multipart boundary itself
  } else if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json'
    options.body = JSON.stringify(body)
  }

  let response
  try {
    response = await fetch('/api/v1' + path, options)
  } catch {
    throw new ApiError(0, 'Cannot reach the server. Check your connection.')
  }

  let json = null
  try {
    json = await response.json()
  } catch {
    // Nginx error pages (502, 413 ...) are HTML, not JSON.
  }

  if (!response.ok || !json || json.success === false) {
    let message = json?.error?.message
    if (!message) {
      if (response.status === 413) message = 'Files are too large for the server.'
      else if (response.status === 502 || response.status === 504) message = 'The backend server is not responding.'
      else message = `Request failed (HTTP ${response.status})`
    }
    if (response.status === 401 && path !== '/auth/login' && path !== '/auth/me') {
      window.location.assign('/login') // the login expired
    }
    throw new ApiError(response.status, message)
  }
  return json.data
}

export const api = {
  get: (path) => request('GET', path),
  post: (path, body) => request('POST', path, body),
  patch: (path, body) => request('PATCH', path, body),
  del: (path) => request('DELETE', path),
}
