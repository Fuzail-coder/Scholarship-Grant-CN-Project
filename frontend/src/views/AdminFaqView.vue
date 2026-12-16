<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import AlertBox from '../components/AlertBox.vue'
import { api } from '../api'

// Admins add questions and answers for the student chatbot.
// The chatbot uses them straight away (no restart).
const added = ref([])
const builtin = ref([])
const error = ref('')
const notice = ref('')
const loading = ref(true)
const busy = ref(false)
const editingId = ref(null)          // null = adding a new one
const confirmDelete = ref(null)
const form = reactive({ answer: '', questions: '' })

const questionList = computed(() => form.questions.split('\n').map((q) => q.trim()).filter(Boolean))
const canSave = computed(() =>
  form.answer.trim().length >= 5 && form.answer.trim().length <= 1000 &&
  questionList.value.length >= 1 && questionList.value.length <= 15 &&
  questionList.value.every((q) => q.length >= 3 && q.length <= 200),
)

// Try the chatbot right here
const tryText = ref('')
const tryReply = ref(null)

async function load() {
  loading.value = true
  try {
    const data = await api.get('/admin/faqs')
    added.value = data.added
    builtin.value = data.builtin
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}

function resetForm() {
  editingId.value = null
  form.answer = ''
  form.questions = ''
}

function edit(faq) {
  editingId.value = faq.faq_id
  form.answer = faq.answer
  form.questions = faq.questions.join('\n')
  notice.value = error.value = ''
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

async function save() {
  busy.value = true
  error.value = notice.value = ''
  const body = { answer: form.answer.trim(), questions: questionList.value }
  try {
    if (editingId.value) {
      await api.put(`/admin/faqs/${editingId.value}`, body)
      notice.value = 'Saved. The chatbot uses the new answer now.'
    } else {
      await api.post('/admin/faqs', body)
      notice.value = 'Added. Students can ask it in the chatbot now.'
    }
    tryText.value = body.questions[0]
    resetForm()
    await load()
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = false
  }
}

async function remove(faq) {
  busy.value = true
  error.value = notice.value = ''
  try {
    await api.del(`/admin/faqs/${faq.faq_id}`)
    notice.value = 'Deleted.'
    if (editingId.value === faq.faq_id) resetForm()
    await load()
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = false
    confirmDelete.value = null
  }
}

async function tryIt() {
  tryReply.value = null
  try {
    tryReply.value = await api.post('/chat', { message: tryText.value.trim().slice(0, 300) })
  } catch (err) {
    tryReply.value = { answer: err.message }
  }
}

function when(iso) {
  return new Date(iso).toLocaleString(undefined, { dateStyle: 'medium', timeStyle: 'short' })
}

onMounted(load)
</script>

<template>
  <RouterLink to="/admin" class="back-link">← Dashboard</RouterLink>
  <div class="page-head">
    <h1>Chatbot questions and answers</h1>
    <p class="muted">Add an answer and a few ways students might ask for it. The chatbot uses it immediately.</p>
  </div>

  <AlertBox v-if="notice" kind="success">{{ notice }}</AlertBox>
  <AlertBox v-if="error">{{ error }}</AlertBox>

  <div class="grid-2">
    <form class="card" @submit.prevent="save">
      <h2>{{ editingId ? 'Edit question' : 'Add a question' }}</h2>
      <label>Questions students might ask
        <textarea v-model="form.questions" rows="4" placeholder="Is there a hostel for scholarship students?&#10;Can I get a hostel room?"></textarea>
        <span class="hint">One per line, up to 15. More ways of asking = better matching.</span>
      </label>
      <label>Answer
        <textarea v-model="form.answer" rows="4" maxlength="1000" placeholder="Yes. Scholarship students get priority in the hostel…"></textarea>
        <span class="hint">{{ form.answer.trim().length }}/1000 characters.</span>
      </label>
      <div class="actions">
        <button v-if="editingId" type="button" class="btn btn-ghost" @click="resetForm">Cancel edit</button>
        <button class="btn" :disabled="busy || !canSave">{{ editingId ? 'Save changes' : 'Add question' }}</button>
      </div>
    </form>

    <form class="card" @submit.prevent="tryIt">
      <h2>Try the chatbot</h2>
      <p class="muted small">Ask like a student would, to check the answer.</p>
      <label>Question
        <input v-model="tryText" placeholder="Is there a hostel facility?" maxlength="300" />
      </label>
      <button class="btn btn-ghost" :disabled="!tryText.trim()">Ask</button>
      <div v-if="tryReply" class="try-answer">
        {{ tryReply.answer }}
        <div v-if="tryReply.score !== undefined" class="small muted">match {{ Math.round(tryReply.score * 100) }}%</div>
      </div>
    </form>
  </div>

  <div class="card">
    <h2>Added by admins ({{ added.length }})</h2>
    <div v-if="loading" class="muted">Loading…</div>
    <p v-else-if="!added.length" class="muted">None yet. Add the first one above.</p>
    <div v-for="faq in added" :key="faq.faq_id" class="faq-item">
      <ul class="q"><li v-for="q in faq.questions" :key="q">{{ q }}</li></ul>
      <p class="a">{{ faq.answer }}</p>
      <div class="faq-meta">
        <span class="small muted">{{ faq.created_by }} · {{ when(faq.updated_at) }}</span>
        <div class="doc-actions">
          <button class="btn btn-small btn-ghost" :disabled="busy" @click="edit(faq)">Edit</button>
          <button class="btn btn-small btn-danger" :disabled="busy" @click="confirmDelete = faq.faq_id">Delete</button>
        </div>
      </div>
      <div v-if="confirmDelete === faq.faq_id" class="confirm-box">
        <p>Delete this question and answer?</p>
        <div class="actions">
          <button class="btn btn-small btn-danger-solid" :disabled="busy" @click="remove(faq)">Yes, delete</button>
          <button class="btn btn-small btn-ghost" @click="confirmDelete = null">Keep it</button>
        </div>
      </div>
    </div>
  </div>

  <div class="card">
    <details>
      <summary>Built-in questions ({{ builtin.length }}), from app/faq.json</summary>
      <p class="muted small">These come with the code. Change them by editing faq.json.</p>
      <div v-for="(faq, i) in builtin" :key="i" class="faq-item">
        <ul class="q"><li v-for="q in faq.questions" :key="q">{{ q }}</li></ul>
        <p class="a">{{ faq.answer }}</p>
      </div>
    </details>
  </div>
</template>
