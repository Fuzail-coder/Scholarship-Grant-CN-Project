<script setup>
defineProps({ kind: { type: String, default: 'error' } })
</script>

<template>
  <div :class="['alert', 'alert-' + kind]" role="alert"><slot /></div>
</template>
