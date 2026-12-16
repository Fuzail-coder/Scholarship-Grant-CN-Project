<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import CountdownTimer from '../components/CountdownTimer.vue'
import { ELIGIBILITY } from '../config'
import { auth } from '../auth'
import { portal, loadSettings } from '../settings'

const router = useRouter()
const isOpen = computed(() => portal.loaded && !portal.deadline_passed)

// The deadline comes from the database (admins set it on the dashboard).
onMounted(() => loadSettings().catch(() => {}))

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
        </template>
      </div>
      <p v-if="!auth.user" class="muted small">
        New here? <RouterLink to="/register">Sign up with your university e-mail</RouterLink>.
      </p>
      <p v-if="auth.user?.role === 'admin'" class="muted small">
        Admins cannot apply. Go to the <RouterLink to="/admin">admin dashboard</RouterLink>.
      </p>
    </div>
    <div>
      <CountdownTimer v-if="portal.loaded" :deadline="portal.application_deadline" @ended="loadSettings" />
      <p v-if="portal.loaded" class="seats">
        <strong>{{ portal.merit_seats }}</strong> merit based and
        <strong>{{ portal.need_seats }}</strong> need based scholarships available
      </p>
    </div>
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
