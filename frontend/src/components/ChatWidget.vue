<script setup>
// Floating "Ask GrantTrack" chat button, shown on every page (added in App.vue).
// Questions go to POST /api/v1/chat. The backend picks the closest answer from faq.json.
import { nextTick, ref } from 'vue'
import { api } from '../api'

const open = ref(false)
const input = ref('')
const busy = ref(false)
const topics = ref([])
const messages = ref([
  { from: 'bot', text: 'Hi! I can answer questions about the scholarship: eligibility, documents, fees, deadlines and more. What would you like to know?' },
])
const list = ref(null)

async function toggle() {
  open.value = !open.value
  if (open.value && topics.value.length === 0) {
    try {
      topics.value = await api.get('/chat/topics')
    } catch {
      // Starter buttons are optional.
    }
  }
  scrollDown()
}

async function scrollDown() {
  await nextTick()
  if (list.value) list.value.scrollTop = list.value.scrollHeight
}

async function send(text) {
  const question = (text ?? input.value).trim()
  if (!question || busy.value) return
  input.value = ''
  messages.value.push({ from: 'me', text: question })
  busy.value = true
  scrollDown()
  try {
    const reply = await api.post('/chat', { message: question.slice(0, 300) })
    messages.value.push({ from: 'bot', text: reply.answer, suggestions: reply.suggestions })
  } catch (err) {
    messages.value.push({ from: 'bot', text: err.message, error: true })
  } finally {
    busy.value = false
    scrollDown()
  }
}
</script>

<template>
  <div class="chat">
    <section v-if="open" class="chat-panel" aria-label="Scholarship help chat">
      <header class="chat-head">
        <strong>Ask GrantTrack</strong>
        <button class="chat-close" aria-label="Close chat" @click="toggle">×</button>
      </header>

      <div ref="list" class="chat-list">
        <div v-for="(m, i) in messages" :key="i" class="chat-row" :class="m.from">
          <div class="bubble" :class="{ error: m.error }">{{ m.text }}</div>
          <div v-if="m.suggestions?.length" class="chips">
            <span class="chips-label">Did you mean:</span>
            <button v-for="s in m.suggestions" :key="s" class="chip" @click="send(s)">{{ s }}</button>
          </div>
        </div>
        <div v-if="busy" class="chat-row bot"><div class="bubble typing">Typing…</div></div>

        <div v-if="messages.length === 1 && topics.length" class="chips">
          <button v-for="t in topics" :key="t" class="chip" @click="send(t)">{{ t }}</button>
        </div>
      </div>

      <form class="chat-form" @submit.prevent="send()">
        <input v-model="input" maxlength="300" placeholder="Type your question…" aria-label="Your question" />
        <button class="btn btn-small" :disabled="busy || !input.trim()">Send</button>
      </form>
    </section>

    <button class="chat-fab" :aria-expanded="open" @click="toggle">
      {{ open ? 'Close' : 'Questions? Ask us' }}
    </button>
  </div>
</template>

<style scoped>
.chat { position: fixed; right: 1.25rem; bottom: 1.25rem; z-index: 50; display: flex; flex-direction: column; align-items: flex-end; gap: .75rem; }
.chat-fab { background: var(--primary); color: #fff; border: 0; border-radius: 99px; padding: .75rem 1.15rem; font-weight: 600; font-size: .95rem; cursor: pointer; box-shadow: 0 6px 20px rgba(29, 78, 216, .35); }
.chat-fab:hover { background: var(--primary-dark); }
.chat-panel { width: min(360px, calc(100vw - 2.5rem)); height: min(500px, calc(100vh - 7rem)); background: var(--card); border: 1px solid var(--border); border-radius: var(--radius); box-shadow: 0 12px 40px rgba(15, 23, 42, .18); display: flex; flex-direction: column; overflow: hidden; }
.chat-head { display: flex; justify-content: space-between; align-items: center; padding: .75rem 1rem; background: var(--primary); color: #fff; }
.chat-close { background: none; border: 0; color: #fff; font-size: 1.4rem; line-height: 1; cursor: pointer; }
.chat-list { flex: 1; overflow-y: auto; padding: 1rem; display: flex; flex-direction: column; gap: .6rem; background: var(--bg); }
.chat-row { display: flex; flex-direction: column; }
.chat-row.me { align-items: flex-end; }
.chat-row.bot { align-items: flex-start; }
.bubble { max-width: 85%; padding: .55rem .8rem; border-radius: 14px; font-size: .92rem; white-space: pre-wrap; }
.me .bubble { background: var(--primary); color: #fff; border-bottom-right-radius: 4px; }
.bot .bubble { background: #fff; border: 1px solid var(--border); border-bottom-left-radius: 4px; }
.bubble.error { color: var(--danger); }
.typing { color: var(--muted); font-style: italic; }
.chips { display: flex; flex-wrap: wrap; gap: .4rem; margin-top: .4rem; align-items: center; }
.chips-label { font-size: .78rem; color: var(--muted); width: 100%; }
.chip { background: var(--primary-soft); color: var(--primary); border: 1px solid #bfdbfe; border-radius: 99px; padding: .3rem .7rem; font-size: .8rem; cursor: pointer; text-align: left; }
.chip:hover { background: #dbeafe; }
.chat-form { display: flex; gap: .5rem; padding: .65rem; border-top: 1px solid var(--border); }
.chat-form input { flex: 1; border: 1px solid var(--border); border-radius: 8px; padding: .5rem .65rem; font: inherit; font-size: .92rem; }
.chat-form input:focus { outline: 2px solid var(--primary-soft); border-color: var(--primary); }
</style>
