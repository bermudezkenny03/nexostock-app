<!--
  Login chrome from Sakai Vue src/views/pages/auth/Login.vue.
  Sakai Vue © PrimeTek, MIT License — see src/assets/sakai/LICENSE.md.
-->
<script setup lang="ts">
import { computed } from 'vue';
import { useRoute } from 'vue-router';
import AppLogo from './AppLogo.vue';
import FloatingConfigurator from './FloatingConfigurator.vue';

const route = useRoute();
const isRegister = computed(() => route.name === 'register');
</script>

<template>
  <FloatingConfigurator />
  <div v-if="isRegister" class="min-h-screen overflow-auto bg-surface-50 dark:bg-surface-950">
    <header class="mx-auto flex w-full max-w-6xl items-center gap-3 px-4 py-6 sm:px-6">
      <AppLogo compact />
      <span class="text-xl font-medium text-surface-900 dark:text-surface-0">NexoStock</span>
    </header>
    <main class="mx-auto w-full max-w-6xl px-4 pb-12 sm:px-6">
      <router-view />
    </main>
  </div>
  <div v-else class="flex min-h-screen w-full items-center justify-center overflow-x-hidden bg-surface-50 px-4 py-8 dark:bg-surface-950">
    <div class="flex w-full max-w-lg flex-col items-center justify-center">
      <div class="w-full" style="border-radius: 1.75rem; padding: 0.3rem; background: linear-gradient(180deg, var(--primary-color) 10%, rgba(33, 150, 243, 0) 30%)">
        <div class="w-full bg-surface-0 px-5 py-10 dark:bg-surface-900 sm:px-10 sm:py-16" style="border-radius: 1.55rem">
          <div class="text-center mb-8">
            <AppLogo compact class="mb-8 mx-auto" />
            <div class="text-surface-900 dark:text-surface-0 text-3xl font-medium mb-4">Bienvenido a NexoStock</div>
            <span class="text-muted-color font-medium">Accede al panel de tu negocio</span>
          </div>
          <router-view />
        </div>
      </div>
    </div>
  </div>
</template>
