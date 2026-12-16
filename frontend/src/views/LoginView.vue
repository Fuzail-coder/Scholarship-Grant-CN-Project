<script setup>
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import AlertBox from '../components/AlertBox.vue'
import { login, homeFor } from '../auth'

const route = useRoute()
const router = useRouter()
const email = ref(route.query.email || '')
const password = ref('')
const error = ref('')
const busy = ref(false)

async function submit() {
  error.value = ''
  busy.value = true
  try {
    const user = await login(email.value.trim(), password.value)
    // Go back to the page that asked for login (e.g. /apply), if it is an internal path.
    const next = route.query.next
    const safe = typeof next === 'string' && next.startsWith('/') && !next.startsWith('//')
    // The router sends the user to their own home if 'next' is not for their role.
    router.push(safe ? next : homeFor(user))
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="auth-card card">
    <h1>Log in</h1>
    <p class="muted">Students and admins both log in here.</p>
    <AlertBox v-if="route.query.registered" kind="success">Account created. You can log in now.</AlertBox>
    <AlertBox v-if="error">{{ error }}</AlertBox>
    <form @submit.prevent="submit" novalidate>
      <label>E-mail
        <input v-model="email" type="email" autocomplete="username" required placeholder="bscs25001@gmail.com" />
      </label>
      <label>Password
        <input v-model="password" type="password" autocomplete="current-password" required />
      </label>
      <button class="btn btn-block" :disabled="busy || !email || !password">
        {{ busy ? 'Logging in…' : 'Log in' }}
      </button>
    </form>
    <p class="muted small center">No account yet? <RouterLink to="/register">Sign up</RouterLink></p>
  </div>
</template>
