<script setup>
import { computed, reactive, ref } from 'vue'
import AlertBox from './AlertBox.vue'
import { api } from '../api'
import { DOCUMENTS } from '../config'

const props = defineProps({
  scholarshipType: { type: String, required: true },
  // Only these documents (e.g. the ones an admin discarded). Empty = all of them.
  only: { type: Array, default: () => [] },
})
const emit = defineEmits(['uploaded'])

const MAX_BYTES = 5 * 1024 * 1024
const ACCEPT = '.pdf,.jpg,.jpeg,.png'

const labels = computed(() => {
  const all = DOCUMENTS[props.scholarshipType]
  if (!props.only.length) return all
  return Object.fromEntries(Object.entries(all).filter(([field]) => props.only.includes(field)))
})
const files = reactive({})
const fieldErrors = reactive({})
const error = ref('')
const busy = ref(false)

function pick(field, event) {
  const file = event.target.files[0]
  fieldErrors[field] = ''
  files[field] = null
  if (!file) return
  const ext = file.name.slice(file.name.lastIndexOf('.')).toLowerCase()
  if (!ACCEPT.split(',').includes(ext)) {
    fieldErrors[field] = 'Only PDF, JPG or PNG files.'
  } else if (file.size > MAX_BYTES) {
    fieldErrors[field] = 'File is larger than 5 MB.'
  } else {
    files[field] = file
  }
}

const ready = computed(() => Object.keys(labels.value).every((f) => files[f]))

function size(file) {
  return file.size > 1024 * 1024 ? (file.size / 1024 / 1024).toFixed(1) + ' MB' : Math.ceil(file.size / 1024) + ' KB'
}

async function submit() {
  error.value = ''
  busy.value = true
  const form = new FormData()
  for (const field of Object.keys(labels.value)) form.append(field, files[field])
  try {
    const result = await api.post('/scholarships/me/documents', form)
    emit('uploaded', result)
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <form class="upload" @submit.prevent="submit">
    <p class="muted">PDF, JPG or PNG, up to 5 MB each. {{ only.length ? 'Upload the documents listed below again.' : 'All documents are required and are sent together.' }}</p>
    <AlertBox v-if="error">{{ error }}</AlertBox>
    <div v-for="(label, field) in labels" :key="field" class="upload-row">
      <div class="upload-label">
        <strong>{{ label }}</strong>
        <span v-if="files[field]" class="small muted">{{ files[field].name }} · {{ size(files[field]) }}</span>
        <span v-else-if="fieldErrors[field]" class="small error-text">{{ fieldErrors[field] }}</span>
      </div>
      <label class="btn btn-small btn-ghost file-btn">
        {{ files[field] ? 'Change' : 'Choose file' }}
        <input type="file" :accept="ACCEPT" @change="pick(field, $event)" />
      </label>
      <span class="tick" :class="{ on: files[field] }">✓</span>
    </div>
    <button class="btn" :disabled="!ready || busy">{{ busy ? 'Uploading…' : 'Upload documents' }}</button>
  </form>
</template>
