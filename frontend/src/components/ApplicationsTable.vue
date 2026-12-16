<script setup>
import { computed, onMounted, ref } from 'vue'
import AlertBox from './AlertBox.vue'
import StatusBadge from './StatusBadge.vue'
import { api } from '../api'
import { STATUS_LABELS, TYPE_LABELS } from '../config'

const rows = ref([])
const error = ref('')
const status = ref('')
const filtered = computed(() => rows.value.filter((row) => !status.value || row.status === status.value))

onMounted(async () => {
  try {
    rows.value = await api.get('/applications')
  } catch (err) {
    error.value = err.message
  }
})
</script>

<template>
  <div class="card">
    <div class="table-head">
      <h2>Applications</h2>
      <div class="filters">
        <select v-model="status" aria-label="Filter by status">
          <option value="">All statuses</option>
          <option v-for="(label, key) in STATUS_LABELS" :key="key" :value="key">{{ label }}</option>
        </select>
      </div>
    </div>
    <AlertBox v-if="error">{{ error }}</AlertBox>
    <div class="table-wrap">
      <table>
        <thead>
          <tr><th>ID</th><th>Roll no</th><th>Name</th><th>Type</th><th>CGPA</th><th>Status</th><th>Submitted</th></tr>
        </thead>
        <tbody>
          <tr v-for="row in filtered" :key="row.application_id">
            <td>{{ row.application_id }}</td>
            <td>{{ row.roll_no }}</td>
            <td>{{ row.full_name }}</td>
            <td>{{ TYPE_LABELS[row.scholarship_type] }}</td>
            <td>{{ row.cgpa }}</td>
            <td><StatusBadge :status="row.status" /></td>
            <td>{{ new Date(row.submitted_at).toLocaleDateString() }}</td>
          </tr>
        </tbody>
      </table>
      <p v-if="!filtered.length" class="muted center">No applications to show.</p>
    </div>
  </div>
</template>
