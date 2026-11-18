<script setup lang="ts">
import Message from 'primevue/message';

defineProps<{
  message: string;
}>();
</script>

<template>
  <Message severity="info" :closable="false" class="mb-4">{{ message }}</Message>
</template>
