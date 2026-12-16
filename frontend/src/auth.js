import { reactive } from 'vue'
import { api, ApiError } from './api'

// The frontend cannot read the HttpOnly cookie, so it asks the backend
// who is logged in: GET /api/v1/auth/me -> { email, role, roll_no }.
export const auth = reactive({
  user: null,      // null = not logged in
  checked: false,  // true once /auth/me has answered at least once
})

export async function refreshUser() {
  try {
    auth.user = await api.get('/auth/me')
  } catch (err) {
    if (!(err instanceof ApiError) || err.status !== 401) console.warn(err)
    auth.user = null
  }
  auth.checked = true
  return auth.user
}

export async function login(email, password) {
  await api.post('/auth/login', { email, password })
  return refreshUser()
}

export async function logout() {
  try {
    await api.post('/auth/logout')
  } finally {
    auth.user = null
  }
}

// Where to go after login. Students -> their application.
// Admins -> home for now (the admin dashboard comes in another chunk, then '/admin').
export function homeFor(user) {
  if (!user) return '/login'
  return user.role === 'user' ? '/my-application' : '/admin'
}
