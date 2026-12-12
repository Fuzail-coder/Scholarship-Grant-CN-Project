<script setup>
import { onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import AlertBox from '../components/AlertBox.vue'
import StatusBadge from '../components/StatusBadge.vue'
import ReadonlyRecord from '../components/ReadonlyRecord.vue'
import DocumentUpload from '../components/DocumentUpload.vue'
import { api } from '../api'
import { DOCUMENTS, TYPE_LABELS } from '../config'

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
    <p class="muted">Start your scholarship application. It takes a few minutes.</p>
    <RouterLink to="/apply" class="btn">Apply now</RouterLink>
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

    <div class="card">
      <h2>Documents</h2>
      <template v-if="documents?.uploaded">
        <ul class="doc-list">
          <li v-for="(label, field) in DOCUMENTS[record.scholarship_type]" :key="field">
            <span class="tick on">✓</span> {{ label }} <span class="muted small">{{ documents.files[field] }}</span>
          </li>
        </ul>
      </template>
      <template v-else>
        <AlertBox kind="info">Your documents are missing. Upload them to complete your application.</AlertBox>
        <DocumentUpload :scholarship-type="record.scholarship_type" @uploaded="onUploaded" />
      </template>
    </div>

    <div class="card">
      <h2>Application details</h2>
      <p class="muted small">Submitted {{ when(record.submitted_at) }}</p>
      <ReadonlyRecord :record="record" />
      <label class="mt">Home address
        <textarea :value="record.address" rows="2" readonly class="readonly"></textarea>
      </label>
    </div>
  </template>
</template>
