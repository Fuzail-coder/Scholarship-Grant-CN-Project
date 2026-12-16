<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import AlertBox from '../components/AlertBox.vue'
import ReadonlyRecord from '../components/ReadonlyRecord.vue'
import DocumentUpload from '../components/DocumentUpload.vue'
import { api } from '../api'
import { TYPE_LABELS } from '../config'
import { portal, loadSettings } from '../settings'

const router = useRouter()

const step = ref(1)            // 1 roll number, 2 details, 3 documents
const loading = ref(true)
const error = ref('')
const busy = ref(false)

const rollNo = ref('')
const university = ref(null)   // record fetched from the university
const address = ref('')
const scholarshipType = ref('')
const created = ref(null)      // the saved scholarship record

const closed = computed(() => portal.loaded && portal.deadline_passed)
const familyIncome = ref('')
const incomeOk = computed(() =>
  scholarshipType.value !== 'need_based' ||
  (familyIncome.value !== '' && Number.isInteger(Number(familyIncome.value)) && Number(familyIncome.value) >= 0),
)
const addressOk = computed(() => address.value.trim().length >= 5 && address.value.trim().length <= 300)

onMounted(async () => {
  try {
    await loadSettings()   // is the deadline over?
  } catch (err) {
    error.value = err.message
  }
  // A student may apply only once: if a record exists, show it instead.
  try {
    await api.get('/scholarships/me')
    router.replace('/my-application')
    return
  } catch (err) {
    if (err.status !== 404) error.value = err.message
  }
  loading.value = false
})

async function lookup() {
  error.value = ''
  busy.value = true
  try {
    university.value = await api.get('/university/students/' + encodeURIComponent(rollNo.value.trim().toLowerCase()))
    step.value = 2
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = false
  }
}

async function submit() {
  error.value = ''
  busy.value = true
  try {
    created.value = await api.post('/scholarships', {
      roll_no: university.value.roll_no,
      address: address.value.trim(),
      scholarship_type: scholarshipType.value,
      family_income: scholarshipType.value === 'need_based' ? Number(familyIncome.value) : null,
    })
    step.value = 3
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = false
  }
}

function back() {
  error.value = ''
  step.value = 1
}

function done() {
  router.push({ path: '/my-application', query: { submitted: '1' } })
}
</script>

<template>
  <div class="page-head">
    <h1>Apply for a scholarship</h1>
    <ol class="stepper">
      <li :class="{ active: step === 1, done: step > 1 }">Roll number</li>
      <li :class="{ active: step === 2, done: step > 2 }">Your details</li>
      <li :class="{ active: step === 3 }">Documents</li>
    </ol>
  </div>

  <div v-if="loading" class="card muted">Loading…</div>

  <div v-else-if="closed && step < 3" class="card">
    <AlertBox kind="info">The application deadline has passed. New applications are closed and results have been announced.</AlertBox>
  </div>

  <template v-else>
    <AlertBox v-if="error">{{ error }}</AlertBox>

    <!-- Step 1: roll number -->
    <form v-if="step === 1" class="card narrow" @submit.prevent="lookup">
      <h2>Enter your roll number</h2>
      <p class="muted">Your details are fetched from the university records. You will not need to type them.</p>
      <label>Roll number
        <input v-model="rollNo" required placeholder="e.g. bscs25001" autocomplete="off" />
      </label>
      <button class="btn" :disabled="busy || !rollNo.trim()">{{ busy ? 'Fetching…' : 'Fetch my details' }}</button>
    </form>

    <!-- Step 2: fetched data (read-only) + the rest of the form -->
    <form v-else-if="step === 2" class="card" @submit.prevent="submit">
      <h2>University record</h2>
      <p class="muted">Fetched from the university. These fields cannot be changed.</p>
      <ReadonlyRecord :record="university" />

      <h2 class="mt">Your application</h2>
      <label>Home address
        <textarea v-model="address" rows="3" maxlength="300" required placeholder="House, street, area, city"></textarea>
        <span class="hint">{{ address.trim().length }}/300 characters, at least 5.</span>
      </label>

      <fieldset class="type-choice">
        <legend>Scholarship type</legend>
        <label v-for="(label, value) in TYPE_LABELS" :key="value" :class="['type-option', { selected: scholarshipType === value }]">
          <input v-model="scholarshipType" type="radio" name="type" :value="value" required />
          <span>
            <strong>{{ label }}</strong>
            <small v-if="value === 'merit_based'">Based on your academic results.</small>
            <small v-else>Based on your family's financial situation.</small>
          </span>
        </label>
      </fieldset>

      <label v-if="scholarshipType === 'need_based'" class="mt">Monthly family income (PKR)
        <input v-model="familyIncome" type="number" min="0" step="1" required placeholder="e.g. 35000" />
        <span class="hint">Total monthly income of your household. Need based seats go to the lowest incomes; the bank statement you upload must match it.</span>
      </label>

      <div class="actions">
        <button type="button" class="btn btn-ghost" @click="back">Back</button>
        <button class="btn" :disabled="busy || !addressOk || !scholarshipType || !incomeOk">
          {{ busy ? 'Submitting…' : 'Submit application' }}
        </button>
      </div>
    </form>

    <!-- Step 3: documents -->
    <div v-else class="card">
      <AlertBox kind="success">
        Application submitted. Scholarship ID <strong>{{ created.scholarship_id }}</strong>,
        application ID <strong>{{ created.application_id }}</strong>.
      </AlertBox>
      <h2>Upload your documents</h2>
      <DocumentUpload :scholarship-type="created.scholarship_type" @uploaded="done" />
      <p class="small muted mt">
        You can also upload them later from <RouterLink to="/my-application">My application</RouterLink>.
      </p>
    </div>
  </template>
</template>
