<template>
  <div class="min-h-screen bg-gray-50">
    <AppHeader v-model:menu-open="menuOpen" />
    <div class="md:flex">
      <AppSidebar v-model:menu-open="menuOpen" />
      <!-- min-w-0 lets charts shrink with the window; isolate keeps tooltips below the menu -->
      <main class="flex-1 min-w-0 isolate p-4 md:p-6">
        <RouterView />
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import { useRoute } from "vue-router";
import AppHeader from "./components/AppHeader.vue";
import AppSidebar from "./components/AppSidebar.vue";

/** Phones only; wider screens always show the menu. */
const menuOpen = ref(false);
const route = useRoute();
watch(
  () => route.fullPath,
  () => (menuOpen.value = false)
);
</script>
