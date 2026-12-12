import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'

// In development the Vite server forwards every /api request to FastAPI.
// On the VMs, Nginx on VM1 does the same job, so the frontend code never
// needs to know the backend's address (same origin, no CORS).
export default defineConfig({
  plugins: [vue()],
  server: {
    port: 5173,
    proxy: {
      '/api': 'http://127.0.0.1:8000',
    },
  },
})
