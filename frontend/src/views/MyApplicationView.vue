<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import AlertBox from '../components/AlertBox.vue'
import StatusBadge from '../components/StatusBadge.vue'
import ReadonlyRecord from '../components/ReadonlyRecord.vue'
import DocumentUpload from '../components/DocumentUpload.vue'
import { api } from '../api'
import { DOCUMENTS, TYPE_LABELS } from '../config'
import { portal, loadSettings, formatDeadline } from '../settings'

const route = useRoute()
const record = ref(null)
const documents = ref(null)
const notApplied = ref(false)
const error = ref('')
const loading = ref(true)
const justUploaded = ref(false)

async function load() {
  loading.value = true
  error.value = ''
  try {
    await loadSettings()
  } catch {
    // the page still works without it
  }
  try {
    record.value = await api.get('/scholarships/me')
  } catch (err) {
    // Only a 404 from /scholarships/me means "not applied yet".
    if (err.status === 404) notApplied.value = true
    else error.value = err.message
    loading.value = false
    return
  }
  try {
    documents.value = await api.get('/scholarships/me/documents')
  } catch (err) {
    error.value = err.status === 404
      ? 'The backend has no documents endpoint. Is the chunk 3 backend (app/documents.py) running? Restart uvicorn.'
      : err.message
  } finally {
    loading.value = false
  }
}

const hasSomeFiles = computed(() =>
  documents.value && Object.values(documents.value.files).some(Boolean),
)

function onUploaded(result) {
  documents.value = result
  record.value.documents_uploaded = true
  justUploaded.value = true
}

function when(iso) {
  return new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

onMounted(load)
</script>

<template>
  <div class="page-head">
    <h1>My application</h1>
  </div>

  <div v-if="loading" class="card muted">Loading…</div>
  <AlertBox v-else-if="error">{{ error }}</AlertBox>

  <div v-else-if="notApplied" class="card center">
    <h2>You have not applied yet</h2>
    <template v-if="portal.deadline_passed">
      <p class="muted">Applications are closed. The deadline was {{ formatDeadline(portal.application_deadline) }}.</p>
    </template>
    <template v-else>
      <p class="muted">Start your scholarship application. It takes a few minutes.</p>
      <RouterLink to="/apply" class="btn">Apply now</RouterLink>
    </template>
  </div>

  <template v-else>
    <AlertBox v-if="route.query.submitted || justUploaded" kind="success">
      Your documents were uploaded. Your application is complete.
    </AlertBox>

    <div class="summary-row">
      <div class="stat card"><span class="stat-label">Scholarship ID</span><span class="stat-value">{{ record.scholarship_id }}</span></div>
      <div class="stat card"><span class="stat-label">Application ID</span><span class="stat-value">{{ record.application_id }}</span></div>
      <div class="stat card"><span class="stat-label">Type</span><span class="stat-value">{{ TYPE_LABELS[record.scholarship_type] }}</span></div>
      <div class="stat card"><span class="stat-label">Status</span><span class="stat-value"><StatusBadge :status="record.status" /></span></div>
    </div>

    <AlertBox v-if="record.status === 'cancelled'" kind="info">
      This application was cancelled by the scholarship office (for example wrong details or documents).
      Contact them if you think this is a mistake.
    </AlertBox>
    <AlertBox v-else-if="record.status === 'pending' && portal.loaded" kind="info">
      Your application is submitted. Results are worked out automatically when applications close on
      <strong>{{ formatDeadline(portal.application_deadline) }}</strong>:
      {{ record.scholarship_type === 'merit_based' ? 'merit seats go to the highest CGPA' : 'need based seats go to the lowest family income' }}.
    </AlertBox>
    <AlertBox v-else-if="record.status === 'approved'" kind="success">
      Congratulations! Your scholarship has been <strong>approved</strong>. The scholarship office will contact you.
    </AlertBox>
    <AlertBox v-else-if="record.status === 'rejected'">
      Sorry, your application was not selected this time. All {{ record.scholarship_type === 'merit_based' ? portal.merit_seats : portal.need_seats }}
      {{ TYPE_LABELS[record.scholarship_type].toLowerCase() }} scholarships went to other applicants.
    </AlertBox>

    <div class="card">
      <h2>Documents</h2>
      <!-- Every document on file -->
      <ul v-if="documents?.uploaded" class="doc-list">
        <li v-for="(label, field) in DOCUMENTS[record.scholarship_type]" :key="field">
          <span class="tick on">✓</span> {{ label }} <span class="muted small">{{ documents.files[field] }}</span>
        </li>
      </ul>

      <!-- Some files were discarded by an admin: upload only those again -->
      <template v-else-if="hasSomeFiles">
        <ul class="doc-list">
          <li v-for="(label, field) in DOCUMENTS[record.scholarship_type]" :key="field">
            <template v-if="documents.files[field]">
              <span class="tick on">✓</span> {{ label }} <span class="muted small">{{ documents.files[field] }}</span>
            </template>
            <template v-else>
              <span class="tick off">✕</span> {{ label }} <span class="missing-text">removed by the scholarship office</span>
            </template>
          </li>
        </ul>
        <template v-if="record.status !== 'cancelled' && !portal.deadline_passed">
          <AlertBox kind="info" class="mt">
            The scholarship office removed {{ documents.missing.length === 1 ? 'a document' : 'some documents' }}
            because {{ documents.missing.length === 1 ? 'it was' : 'they were' }} not correct. Please upload {{ documents.missing.length === 1 ? 'it' : 'them' }} again.
          </AlertBox>
          <DocumentUpload :key="documents.missing.join()" :scholarship-type="record.scholarship_type" :only="documents.missing" @uploaded="onUploaded" />
        </template>
      </template>

      <!-- Nothing uploaded yet -->
      <template v-else-if="record.status !== 'cancelled' && !portal.deadline_passed">
        <AlertBox kind="info">Your documents are missing. Upload them to complete your application.</AlertBox>
        <DocumentUpload :scholarship-type="record.scholarship_type" @uploaded="onUploaded" />
      </template>
      <p v-else class="muted">No documents were uploaded{{ portal.deadline_passed ? ' before the deadline' : '' }}.</p>
    </div>

    <div class="card">
      <h2>Application details</h2>
      <p class="muted small">Submitted {{ when(record.submitted_at) }}</p>
      <ReadonlyRecord :record="record" />
      <label v-if="record.scholarship_type === 'need_based'">Monthly family income (PKR)
        <input :value="record.family_income?.toLocaleString() ?? '—'" readonly class="readonly" />
      </label>
      <label class="mt">Home address
        <textarea :value="record.address" rows="2" readonly class="readonly"></textarea>
      </label>
    </div>
  </template>
</template>
