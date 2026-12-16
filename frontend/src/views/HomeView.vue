<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import CountdownTimer from '../components/CountdownTimer.vue'
import { APPLICATION_DEADLINE, ELIGIBILITY } from '../config'
import { auth } from '../auth'

const router = useRouter()
const isOpen = computed(() => new Date(APPLICATION_DEADLINE).getTime() > Date.now())

function applyNow() {
  if (!auth.user) router.push({ path: '/login', query: { next: '/apply' } })
  else router.push('/apply')
}
</script>

<template>
  <section class="hero">
    <div class="hero-text">
      <h1>Scholarship grants for our own students</h1>
      <p class="lead">
        Apply for a merit based or need based scholarship in a few minutes. Your academic details
        come straight from the university records, so you only add your address and documents.
      </p>
      <div class="hero-actions">
        <button class="btn btn-large" :disabled="!isOpen || auth.user?.role === 'admin'" @click="applyNow">Apply now</button>
        <template v-if="!auth.user">
          <RouterLink to="/login" class="btn btn-large btn-ghost">Log in</RouterLink>
          <RouterLink to="/register" class="btn btn-large btn-ghost">Sign up</RouterLink>
        </template>
      </div>
      <p v-if="auth.user?.role === 'admin'" class="muted small">
        Admins cannot apply. <RouterLink to="/admin">Open the dashboard</RouterLink>.
      </p>
    </div>
    <CountdownTimer :deadline="APPLICATION_DEADLINE" />
  </section>

  <section class="grid-2">
    <div class="card">
      <h2>Eligibility criteria</h2>
      <ul class="checklist">
        <li v-for="rule in ELIGIBILITY" :key="rule">{{ rule }}</li>
      </ul>
    </div>
    <div class="card">
      <h2>How it works</h2>
      <ol class="steps">
        <li><strong>Sign up</strong> with your university e-mail and set a password.</li>
        <li><strong>Enter your roll number.</strong> Your details are filled in from the university records.</li>
        <li><strong>Add your address</strong> and choose merit based or need based.</li>
        <li><strong>Upload your documents</strong> and track your application status.</li>
      </ol>
    </div>
  </section>
</template>
