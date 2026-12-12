<script setup>
import { STATUS_LABELS } from '../config'
defineProps({ status: { type: String, required: true } })
</script>

<template>
  <span :class="['badge', 'badge-' + status]">{{ STATUS_LABELS[status] || status }}</span>
</template>
