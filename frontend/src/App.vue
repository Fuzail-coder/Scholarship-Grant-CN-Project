<script setup>
import { useRouter } from 'vue-router'
import { auth, logout } from './auth'
import ChatWidget from './components/ChatWidget.vue'

const router = useRouter()

async function onLogout() {
  await logout()
  router.push('/login')
}
</script>

<template>
  <header class="topbar">
    <div class="container topbar-inner">
      <RouterLink to="/" class="brand">
        <img src="/favicon.svg" alt="" width="28" height="28" />
        <span>GrantTrack</span>
      </RouterLink>

      <nav class="nav">
        <template v-if="!auth.user">
          <RouterLink to="/login">Log in</RouterLink>
          <RouterLink to="/register" class="btn btn-small">Sign up</RouterLink>
        </template>
        <template v-else>
          <RouterLink v-if="auth.user.role === 'user'" to="/my-application">My application</RouterLink>
          <RouterLink v-if="auth.user.role === 'admin'" to="/admin">Dashboard</RouterLink>
          <RouterLink v-if="auth.user.role === 'admin'" to="/admin/faqs">Chatbot Q&amp;A</RouterLink>
          <span class="who" :title="auth.user.email">
            {{ auth.user.email }}
            <span class="role-tag">{{ auth.user.role === 'admin' ? 'Admin' : 'Student' }}</span>
          </span>
          <button class="btn btn-small btn-ghost" @click="onLogout">Log out</button>
        </template>
      </nav>
    </div>
  </header>

  <main class="container main">
    <RouterView />
  </main>

  <footer class="footer">
    <div class="container">GrantTrack scholarship portal · for enrolled students of this university only</div>
  </footer>

  <ChatWidget />
</template>
