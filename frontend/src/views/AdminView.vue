<script setup>
import { onMounted, ref } from 'vue'
import AlertBox from '../components/AlertBox.vue'
import ApplicationsTable from '../components/ApplicationsTable.vue'
import { api } from '../api'

const summary = ref(null)
const error = ref('')

onMounted(async () => {
  try {
    summary.value = await api.get('/admin/summary')
  } catch (err) {
    error.value = err.message
  }
})
</script>

<template>
  <div class="page-head">
    <h1>Admin dashboard</h1>
  </div>

  <AlertBox v-if="error">{{ error }}</AlertBox>

  <div v-if="summary" class="summary-row">
    <div class="stat card"><span class="stat-label">Scholarships</span><span class="stat-value big">{{ summary.total_scholarships }}</span></div>
    <div class="stat card"><span class="stat-label">Applications</span><span class="stat-value big">{{ summary.total_applications }}</span></div>
    <div class="stat card"><span class="stat-label">Pending</span><span class="stat-value big">{{ summary.applications_by_status.pending }}</span></div>
    <div class="stat card"><span class="stat-label">Under review</span><span class="stat-value big">{{ summary.applications_by_status.under_review }}</span></div>
    <div class="stat card"><span class="stat-label">Approved</span><span class="stat-value big">{{ summary.applications_by_status.approved }}</span></div>
    <div class="stat card"><span class="stat-label">Rejected</span><span class="stat-value big">{{ summary.applications_by_status.rejected }}</span></div>
  </div>

  <ApplicationsTable />
</template>
