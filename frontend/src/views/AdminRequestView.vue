<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import AlertBox from '../components/AlertBox.vue'
import StatusBadge from '../components/StatusBadge.vue'
import ReadonlyRecord from '../components/ReadonlyRecord.vue'
import { api } from '../api'
import { DOCUMENTS, TYPE_LABELS } from '../config'
import { portal, loadSettings } from '../settings'

// One request, read-only. The admin can open each file, discard an irrelevant
// one (the student must upload it again) and cancel the request.
const route = useRoute()
const id = route.params.id
const req = ref(null)
const error = ref('')
const notice = ref('')
const loading = ref(true)
const busy = ref(false)
const confirmDiscard = ref('')   // field waiting for "Yes, discard"
const confirmCancel = ref(false)

const labels = computed(() => (req.value ? DOCUMENTS[req.value.scholarship_type] : {}))
const cancelled = computed(() => req.value?.status === 'cancelled')
// After the deadline the results are final: no discarding or cancelling.
const locked = computed(() => portal.deadline_passed)

async function load() {
  loading.value = true
  try {
    await loadSettings()
    req.value = await api.get('/admin/requests/' + encodeURIComponent(id))
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

function fileUrl(field) {
  // Same-origin link: the browser sends the login cookie, the backend checks the admin role.
  return `/api/v1/admin/requests/${encodeURIComponent(id)}/documents/${field}`
}

async function discard(field) {
  busy.value = true
  error.value = notice.value = ''
  try {
    req.value = await api.del(`/admin/requests/${encodeURIComponent(id)}/documents/${field}`)
    notice.value = `${labels.value[field]} was discarded. The student will be asked to upload it again.`
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = false
    confirmDiscard.value = ''
  }
}

async function cancelRequest() {
  busy.value = true
  error.value = notice.value = ''
  try {
    req.value = await api.post(`/admin/requests/${encodeURIComponent(id)}/cancel`)
    notice.value = 'The request was cancelled.'
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = false
    confirmCancel.value = false
  }
}

function when(iso) {
  return new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

onMounted(load)
</script>

<template>
  <RouterLink to="/admin" class="back-link">← All requests</RouterLink>

  <div v-if="loading" class="card muted">Loading…</div>
  <AlertBox v-else-if="!req">{{ error }}</AlertBox>

  <template v-else>
    <div class="page-head row">
      <h1>Request {{ req.application_id }}</h1>
      <StatusBadge :status="req.status" />
    </div>

    <AlertBox v-if="notice" kind="success">{{ notice }}</AlertBox>
    <AlertBox v-if="error">{{ error }}</AlertBox>

    <div class="summary-row">
      <div class="stat card"><span class="stat-label">Student</span><span class="stat-value">{{ req.full_name }}</span></div>
      <div class="stat card"><span class="stat-label">Scholarship ID</span><span class="stat-value">{{ req.scholarship_id }}</span></div>
      <div class="stat card"><span class="stat-label">Type</span><span class="stat-value">{{ TYPE_LABELS[req.scholarship_type] }}</span></div>
      <div class="stat card"><span class="stat-label">Submitted</span><span class="stat-value">{{ when(req.submitted_at) }}</span></div>
      <div class="stat card">
        <span class="stat-label">{{ req.scholarship_type === 'merit_based' ? 'CGPA' : 'Monthly income (PKR)' }}</span>
        <span class="stat-value">{{ req.scholarship_type === 'merit_based' ? req.cgpa?.toFixed(2) : (req.family_income?.toLocaleString() ?? '—') }}</span>
      </div>
      <div class="stat card"><span class="stat-label">Rank</span><span class="stat-value">{{ req.rank ?? 'Not ranked' }}</span></div>
    </div>

    <div class="card">
      <h2>Documents</h2>
      <p class="muted small">Open a file to check it. Discard it if it is wrong or irrelevant: the file is deleted and the student uploads that one again.</p>
      <div class="table-wrap">
        <table class="doc-table">
          <tbody>
            <tr v-for="d in req.documents" :key="d.field">
              <td style="width: 2rem"><span :class="['tick', d.file_name ? 'on' : 'off']">{{ d.file_name ? '✓' : '✕' }}</span></td>
              <td><strong>{{ labels[d.field] }}</strong></td>
              <td>
                <span v-if="d.file_name" class="mono">{{ d.file_name }}</span>
                <span v-else class="missing-text">Missing, waiting for the student</span>
                <span v-if="d.file_name && !d.on_server" class="missing-text"> (file not found on server)</span>
              </td>
              <td>
                <div v-if="d.file_name" class="doc-actions">
                  <a v-if="d.on_server" :href="fileUrl(d.field)" target="_blank" rel="noopener" class="btn btn-small btn-ghost">Open</a>
                  <button v-if="!locked" class="btn btn-small btn-danger" :disabled="busy" @click="confirmDiscard = d.field">Discard</button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <div v-if="confirmDiscard" class="confirm-box">
        <p>Discard <strong>{{ labels[confirmDiscard] }}</strong>? The file is deleted from the server. This cannot be undone.</p>
        <div class="actions">
          <button class="btn btn-small btn-danger-solid" :disabled="busy" @click="discard(confirmDiscard)">Yes, discard</button>
          <button class="btn btn-small btn-ghost" :disabled="busy" @click="confirmDiscard = ''">Keep it</button>
        </div>
      </div>
    </div>

    <div class="card">
      <h2>Student details</h2>
      <p class="muted small">From the university records. Read-only.</p>
      <ReadonlyRecord :record="req" />
      <label class="mt">Home address
        <textarea :value="req.address" rows="2" readonly class="readonly"></textarea>
      </label>
    </div>

    <div class="card">
      <h2>Cancel this request</h2>
      <template v-if="locked && !cancelled">
        <p class="muted">The deadline has passed and the results are final, so requests can no longer be cancelled.</p>
      </template>
      <template v-else-if="cancelled">
        <p class="muted">This request is cancelled. The student can no longer upload documents for it.</p>
      </template>
      <template v-else>
        <p class="muted">The request stays in the records with the status "Cancelled". The student sees that it was cancelled.</p>
        <button v-if="!confirmCancel" class="btn btn-danger" :disabled="busy" @click="confirmCancel = true">Cancel request</button>
        <div v-else class="confirm-box">
          <p>Cancel request <strong>{{ req.application_id }}</strong> of {{ req.full_name }}?</p>
          <div class="actions">
            <button class="btn btn-small btn-danger-solid" :disabled="busy" @click="cancelRequest">Yes, cancel it</button>
            <button class="btn btn-small btn-ghost" :disabled="busy" @click="confirmCancel = false">No</button>
          </div>
        </div>
      </template>
    </div>
  </template>
</template>
