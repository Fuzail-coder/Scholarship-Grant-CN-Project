<script setup>
import { computed, ref } from 'vue'
import { useRouter } from 'vue-router'
import AlertBox from '../components/AlertBox.vue'
import { api } from '../api'

const router = useRouter()
const email = ref('')
const password = ref('')
const confirm = ref('')
const error = ref('')
const busy = ref(false)

const problems = computed(() => {
  const list = []
  if (password.value && password.value.length < 8) list.push('Password must be at least 8 characters.')
  if (password.value.length > 64) list.push('Password must be at most 64 characters.')
  if (confirm.value && confirm.value !== password.value) list.push('Passwords do not match.')
  return list
})
const canSubmit = computed(() =>
  email.value && password.value.length >= 8 && password.value === confirm.value && !problems.value.length,
)

async function submit() {
  error.value = ''
  busy.value = true
  try {
    const data = await api.post('/auth/register', { email: email.value.trim(), password: password.value })
    router.push({ path: '/login', query: { registered: '1', email: data.email } })
  } catch (err) {
    error.value = err.status === 404
      ? 'This e-mail is not in the university records, so no account was created.'
      : err.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="auth-card card">
    <h1>Sign up</h1>
    <p class="muted">Use your official university e-mail. It is checked against the university records.</p>
    <AlertBox v-if="error">{{ error }}</AlertBox>
    <form @submit.prevent="submit" novalidate>
      <label>University e-mail
        <input v-model="email" type="email" autocomplete="username" required placeholder="bscs25001@gmail.com" />
      </label>
      <label>Password
        <input v-model="password" type="password" autocomplete="new-password" required />
        <span class="hint">8 to 64 characters.</span>
      </label>
      <label>Confirm password
        <input v-model="confirm" type="password" autocomplete="new-password" required />
      </label>
      <ul v-if="problems.length" class="field-errors">
        <li v-for="p in problems" :key="p">{{ p }}</li>
      </ul>
      <button class="btn btn-block" :disabled="busy || !canSubmit">
        {{ busy ? 'Creating account…' : 'Create account' }}
      </button>
    </form>
    <p class="muted small center">Already have an account? <RouterLink to="/login">Log in</RouterLink></p>
  </div>
</template>
