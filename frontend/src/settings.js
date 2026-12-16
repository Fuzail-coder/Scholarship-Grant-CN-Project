import { reactive } from 'vue'
import { api } from './api'

// Deadline and number of scholarships, set by admins on the dashboard.
// GET /api/v1/settings is public, so the home page countdown works before login.
export const portal = reactive({
  loaded: false,
  application_deadline: null,   // ISO string with time zone
  merit_seats: 0,
  need_seats: 0,
  deadline_passed: false,
  results_published_at: null,
})

export async function loadSettings() {
  const data = await api.get('/settings')
  Object.assign(portal, data, { loaded: true })
  return portal
}

export function formatDeadline(iso) {
  return new Date(iso).toLocaleString(undefined, { dateStyle: 'long', timeStyle: 'short' })
}
