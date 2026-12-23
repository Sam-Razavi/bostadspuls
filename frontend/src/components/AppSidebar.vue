<template>
  <nav
    id="menu"
    :class="[
      menuOpen ? 'block' : 'hidden',
      'fixed inset-x-0 top-14 z-20 max-h-[calc(100dvh-3.5rem)] overflow-y-auto py-2 shadow-lg',
      'md:block md:static md:z-auto md:max-h-none md:w-52 md:min-h-screen md:shrink-0 md:py-4 md:shadow-none',
      'bg-white border-b md:border-b-0 md:border-r border-gray-200',
    ]"
  >
    <ul class="space-y-1 px-3">
      <li v-for="page in PAGES" :key="page.path">
        <RouterLink
          :to="page.path"
          class="flex items-center gap-2 px-3 py-2 touch:py-2.5 rounded-lg text-gray-700 hover:bg-blue-50 hover:text-blue-700 transition-colors"
          active-class="bg-blue-50 text-blue-700 font-medium"
          @click="menuOpen = false"
        >
          {{ page.label }}
        </RouterLink>
      </li>
    </ul>
  </nav>
</template>

<script setup lang="ts">
import { PAGES } from "../pages";

const menuOpen = defineModel<boolean>("menuOpen", { required: true });
</script>
