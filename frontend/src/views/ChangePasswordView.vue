<script setup>
import { ref } from 'vue'
import AlertBox from '../components/AlertBox.vue'
import { api } from '../api'

const oldPassword = ref('')
const newPassword = ref('')
const confirm = ref('')
const error = ref('')
const done = ref(false)
const busy = ref(false)

async function submit() {
  error.value = ''
  done.value = false
  if (newPassword.value.length < 8) {
    error.value = 'New password must be at least 8 characters.'
    return
  }
  if (newPassword.value !== confirm.value) {
    error.value = 'The two new passwords do not match.'
    return
  }
  busy.value = true
  try {
    await api.post('/auth/change-password', { old_password: oldPassword.value, new_password: newPassword.value })
    done.value = true
    oldPassword.value = newPassword.value = confirm.value = ''
  } catch (err) {
    error.value = err.message
  } finally {
    busy.value = false
  }
}
</script>

<template>
  <div class="auth-card card">
    <h1>Change password</h1>
    <AlertBox v-if="done" kind="success">Your password was changed.</AlertBox>
    <AlertBox v-if="error">{{ error }}</AlertBox>
    <form @submit.prevent="submit" novalidate>
      <label>Old password
        <input v-model="oldPassword" type="password" autocomplete="current-password" />
      </label>
      <label>New password (at least 8 characters)
        <input v-model="newPassword" type="password" autocomplete="new-password" />
      </label>
      <label>Confirm new password
        <input v-model="confirm" type="password" autocomplete="new-password" />
      </label>
      <button class="btn btn-block" :disabled="busy || !oldPassword || !newPassword || !confirm">
        {{ busy ? 'Saving…' : 'Change password' }}
      </button>
    </form>
  </div>
</template>
