<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import AlertBox from '../components/AlertBox.vue'
import { api } from '../api'

const router = useRouter()
const email = ref('')
const password = ref('')
const confirm = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  if (password.value.length < 8) {
    error.value = 'Password must be at least 8 characters.'
    return
  }
  if (password.value !== confirm.value) {
    error.value = 'The two passwords do not match.'
    return
  }
  busy.value = true
  try {
    await api.post('/auth/register', { email: email.value.trim(), password: password.value })
    router.push({ path: '/login', query: { email: email.value.trim(), registered: '1' } })
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="auth-card card">
    <h1>Sign up</h1>
    <p class="muted">Use your university e-mail address.</p>
    <AlertBox v-if="error">{{ error }}</AlertBox>
    <form @submit.prevent="submit" novalidate>
      <label>University e-mail
        <input v-model="email" type="email" autocomplete="username" />
      </label>
      <label>Password (at least 8 characters)
        <input v-model="password" type="password" autocomplete="new-password" />
      </label>
      <label>Confirm password
        <input v-model="confirm" type="password" autocomplete="new-password" />
      </label>
      <button class="btn btn-block" :disabled="busy || !email || !password || !confirm">
        {{ busy ? 'Creating account…' : 'Sign up' }}
      </button>
    </form>
  </div>
</template>
