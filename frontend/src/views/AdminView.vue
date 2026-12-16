<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import AlertBox from '../components/AlertBox.vue'
import StatusBadge from '../components/StatusBadge.vue'
import { api } from '../api'
import { STATUS_LABELS, TYPE_LABELS } from '../config'
import { formatDeadline } from '../settings'

// Admins view requests here. They never edit a student's data.
const router = useRouter()
const data = ref(null)
const error = ref('')
const loading = ref(true)
const statusFilter = ref('')
const typeFilter = ref('')
const search = ref('')

// ---------- Settings: deadline + number of scholarships ----------
const form = reactive({ deadline: '', merit: 0, need: 0 })
const savingSettings = ref(false)
const settingsMsg = ref('')
const confirmPast = ref(false)

// <input type="datetime-local"> works in the admin's local time without a zone.
function toLocalInput(iso) {
  const d = new Date(iso)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`
}

function fillForm(settings) {
  form.deadline = toLocalInput(settings.application_deadline)
  form.merit = settings.merit_seats
  form.need = settings.need_seats
}

const formValid = computed(() =>
  form.deadline && Number.isInteger(Number(form.merit)) && Number(form.merit) >= 0 &&
  Number.isInteger(Number(form.need)) && Number(form.need) >= 0,
)
const deadlineInPast = computed(() => form.deadline && new Date(form.deadline).getTime() <= Date.now())

async function saveSettings() {
  if (deadlineInPast.value && !confirmPast.value) {
    confirmPast.value = true          // ask first: a past deadline publishes the results now
    return
  }
  savingSettings.value = true
  settingsMsg.value = error.value = ''
  try {
    const s = await api.put('/admin/settings', {
      application_deadline: new Date(form.deadline).toISOString(),   // local time -> UTC with zone
      merit_seats: Number(form.merit),
      need_seats: Number(form.need),
    })
    settingsMsg.value = s.deadline_passed
      ? 'Saved. The deadline has passed, so the results were worked out with these numbers.'
      : 'Saved. The countdown on the home page now uses this deadline.'
    await load()
  } catch (err) {
    error.value = err.message
  } finally {
    savingSettings.value = false
    confirmPast.value = false
  }
}

async function load() {
  loading.value = true
  error.value = ''
  try {
    data.value = await api.get('/admin/dashboard')
    fillForm(data.value.settings)
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

const filtered = computed(() => {
  if (!data.value) return []
  const q = search.value.trim().toLowerCase()
  return data.value.requests.filter((r) =>
    (!statusFilter.value || r.status === statusFilter.value) &&
    (!typeFilter.value || r.scholarship_type === typeFilter.value) &&
    (!q || [r.application_id, r.scholarship_id, r.roll_no, r.full_name].some((v) => v.toLowerCase().includes(q))),
  ).sort((a, b) =>
    // Group by type, then by rank (unranked last), like the results list.
    a.scholarship_type.localeCompare(b.scholarship_type) || (a.rank ?? 1e9) - (b.rank ?? 1e9),
  )
})

function open(r) {
  router.push('/admin/requests/' + r.application_id)
}

function when(iso) {
  return new Date(iso).toLocaleDateString(undefined, { dateStyle: 'medium' })
}

onMounted(load)
</script>

<template>
  <div class="page-head row">
    <h1>Admin dashboard</h1>
    <div class="admin-tabs">
      <RouterLink to="/admin/faqs" class="btn btn-small btn-ghost">Chatbot Q&amp;A</RouterLink>
      <button class="btn btn-small btn-ghost" :disabled="loading" @click="load">Refresh</button>
    </div>
  </div>

  <AlertBox v-if="error">{{ error }}</AlertBox>
  <div v-if="loading && !data" class="card muted">Loading…</div>

  <template v-if="data">
    <form class="card" @submit.prevent="saveSettings">
      <h2>Application settings</h2>
      <div class="settings-grid">
        <label>Application deadline (your local time)
          <input v-model="form.deadline" type="datetime-local" required />
        </label>
        <label>Merit based scholarships
          <input v-model="form.merit" type="number" min="0" step="1" required />
        </label>
        <label>Need based scholarships
          <input v-model="form.need" type="number" min="0" step="1" required />
        </label>
        <button class="btn" :disabled="savingSettings || !formValid">{{ savingSettings ? 'Saving…' : 'Save' }}</button>
      </div>
      <div v-if="confirmPast" class="confirm-box">
        <p>This deadline is in the past. Saving closes applications and publishes the results <strong>now</strong>
          (top {{ form.merit }} merit by CGPA, top {{ form.need }} need based by lowest income are approved, the rest rejected).</p>
        <div class="actions">
          <button type="button" class="btn btn-small btn-danger-solid" :disabled="savingSettings" @click="saveSettings">Yes, publish results</button>
          <button type="button" class="btn btn-small btn-ghost" @click="confirmPast = false">Go back</button>
        </div>
      </div>
      <AlertBox v-if="settingsMsg" kind="success" class="mt">{{ settingsMsg }}</AlertBox>
      <p v-if="data.settings.results_published_at" class="result-note">
        <strong>Results published</strong> on {{ formatDeadline(data.settings.results_published_at) }}.
        Changing the number of scholarships works the results out again. Moving the deadline into the
        future reopens applications and sets every request back to Submitted.
      </p>
      <p v-else class="result-note muted">
        Applications are open until {{ formatDeadline(data.settings.application_deadline) }}. Then the results are worked
        out automatically: merit by highest CGPA, need based by lowest family income. Rank shows the current order.
      </p>
    </form>

    <div class="summary-row">
      <div class="stat card"><span class="stat-label">Total scholarships</span><span class="stat-value big">{{ data.total_scholarships }}</span></div>
      <div class="stat card"><span class="stat-label">Total applications</span><span class="stat-value big">{{ data.total_applications }}</span></div>
      <div v-for="(count, status) in data.applications_by_status" :key="status" class="stat card">
        <span class="stat-label"><StatusBadge :status="status" /></span>
        <span class="stat-value big">{{ count }}</span>
      </div>
    </div>

    <div class="card">
      <div class="table-head">
        <h2>Requests</h2>
        <div class="filters">
          <input v-model="search" placeholder="Search name, roll no or ID" />
          <select v-model="statusFilter">
            <option value="">All statuses</option>
            <option v-for="(label, value) in STATUS_LABELS" :key="value" :value="value">{{ label }}</option>
          </select>
          <select v-model="typeFilter">
            <option value="">All types</option>
            <option v-for="(label, value) in TYPE_LABELS" :key="value" :value="value">{{ label }}</option>
          </select>
        </div>
      </div>
      <p class="muted small">Click a request to see the student's details and documents.</p>
      <div class="table-wrap">
        <table class="clickable">
          <thead>
            <tr>
              <th>Application</th><th>Student</th><th>Roll no</th><th>Type</th>
              <th>Rank</th><th>CGPA</th><th>Income (PKR)</th><th>Documents</th><th>Submitted</th><th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in filtered" :key="r.application_id" @click="open(r)">
              <td class="mono"><RouterLink :to="'/admin/requests/' + r.application_id" @click.stop>{{ r.application_id }}</RouterLink></td>
              <td>{{ r.full_name }}</td>
              <td class="mono">{{ r.roll_no }}</td>
              <td>{{ TYPE_LABELS[r.scholarship_type] }}</td>
              <td class="rank">{{ r.rank ?? '—' }}</td>
              <td>{{ r.cgpa?.toFixed(2) ?? '—' }}</td>
              <td>{{ r.family_income != null ? r.family_income.toLocaleString() : '—' }}</td>
              <td :class="['doc-count', { incomplete: r.documents_on_file < r.documents_required }]">
                {{ r.documents_on_file }} / {{ r.documents_required }}
              </td>
              <td>{{ when(r.submitted_at) }}</td>
              <td><StatusBadge :status="r.status" /></td>
            </tr>
            <tr v-if="!filtered.length"><td colspan="10" class="center muted">No requests match.</td></tr>
          </tbody>
        </table>
      </div>
    </div>
  </template>
</template>
