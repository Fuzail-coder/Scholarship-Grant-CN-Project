<script setup>
import { computed, onMounted, onUnmounted, ref, watch } from 'vue'

const props = defineProps({ deadline: { type: String, required: true } })
const emit = defineEmits(['ended'])

const now = ref(Date.now())
let timer
onMounted(() => { timer = setInterval(() => (now.value = Date.now()), 1000) })
onUnmounted(() => clearInterval(timer))

const end = computed(() => new Date(props.deadline).getTime())
const left = computed(() => Math.max(0, end.value - now.value))
const closed = computed(() => left.value === 0)
const parts = computed(() => {
  const s = Math.floor(left.value / 1000)
  return [
    { label: 'Days', value: Math.floor(s / 86400) },
    { label: 'Hours', value: Math.floor((s % 86400) / 3600) },
    { label: 'Minutes', value: Math.floor((s % 3600) / 60) },
    { label: 'Seconds', value: s % 60 },
  ]
})
const deadlineText = computed(() =>
  new Date(props.deadline).toLocaleString(undefined, { dateStyle: 'long', timeStyle: 'short' }),
)
defineExpose({ closed })

// Tell the page when time runs out, so it can load the results.
watch(closed, (now, before) => { if (now && !before) emit('ended') })
</script>

<template>
  <div class="countdown">
    <p class="countdown-title">{{ closed ? 'Applications are closed' : 'Applications close in' }}</p>
    <div v-if="!closed" class="countdown-grid">
      <div v-for="p in parts" :key="p.label" class="countdown-cell">
        <span class="countdown-value">{{ String(p.value).padStart(2, '0') }}</span>
        <span class="countdown-label">{{ p.label }}</span>
      </div>
    </div>
    <p class="countdown-deadline">Deadline: {{ deadlineText }}</p>
  </div>
</template>
