import { createRouter, createWebHistory } from 'vue-router'
import { auth, refreshUser, homeFor } from './auth'

import HomeView from './views/HomeView.vue'
import LoginView from './views/LoginView.vue'
import NotFoundView from './views/NotFoundView.vue'
import ApplyView from './views/ApplyView.vue'
import MyApplicationView from './views/MyApplicationView.vue'
import RegisterView from './views/RegisterView.vue'
import AdminView from './views/AdminView.vue'
import AdminRequestView from './views/AdminRequestView.vue'
import AdminFaqView from './views/AdminFaqView.vue'

// Chunk 1: home (eligibility + countdown) and login.
// Chunk 3: apply form (fetched university data + document upload) and my application.
// Chunk 2: sign up and change password.
// Chunk 4: admin dashboard (requests, one request, chatbot questions and answers).
const routes = [
  { path: '/', component: HomeView },
  { path: '/login', component: LoginView, meta: { guestOnly: true } },
  { path: '/register', component: RegisterView, meta: { guestOnly: true } },
  { path: '/apply', component: ApplyView, meta: { requiresAuth: true, role: 'user' } },
  { path: '/my-application', component: MyApplicationView, meta: { requiresAuth: true, role: 'user' } },
  { path: '/admin', component: AdminView, meta: { requiresAuth: true, role: 'admin' } },
  { path: '/admin/requests/:id', component: AdminRequestView, meta: { requiresAuth: true, role: 'admin' } },
  { path: '/admin/faqs', component: AdminFaqView, meta: { requiresAuth: true, role: 'admin' } },
  { path: '/:pathMatch(.*)*', component: NotFoundView },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach(async (to) => {
  if (!auth.checked) await refreshUser()
  const user = auth.user

  // Pages that need login: send to /login and come back here afterwards.
  if (to.meta.requiresAuth && !user) return { path: '/login', query: { next: to.fullPath } }
  // Student-only pages: an admin is sent to their own home.
  if (to.meta.role && user && user.role !== to.meta.role) return homeFor(user)
  if (to.meta.guestOnly && user) return homeFor(user)
})

export default router
