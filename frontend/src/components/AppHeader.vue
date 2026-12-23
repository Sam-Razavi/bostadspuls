<template>
  <header
    class="sticky top-0 z-30 h-14 px-4 md:static md:h-auto md:px-6 md:py-4 flex items-center justify-between bg-white border-b border-gray-200"
  >
    <div class="flex items-center gap-3">
      <span class="text-2xl font-bold text-blue-700">Bostadspuls</span>
      <span class="hidden sm:inline text-sm text-gray-500">Swedish Housing Market</span>
    </div>
    <button
      class="md:hidden -mr-2 p-2.5 rounded-lg text-gray-700 hover:bg-gray-100"
      :aria-label="menuOpen ? 'Close menu' : 'Open menu'"
      :aria-expanded="menuOpen"
      aria-controls="menu"
      @click="menuOpen = !menuOpen"
    >
      <svg class="h-6 w-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true">
        <path :d="menuOpen ? 'M6 6l12 12M18 6L6 18' : 'M4 6h16M4 12h16M4 18h16'" />
      </svg>
    </button>
  </header>
</template>

<script setup lang="ts">
const menuOpen = defineModel<boolean>("menuOpen", { required: true });
</script>
