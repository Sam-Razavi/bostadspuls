<template>
  <div class="p-5 md:p-4 lg:p-5 bg-white rounded-lg border border-gray-200 shadow-sm">
    <p class="text-sm text-gray-500">{{ label }}</p>
    <p class="text-3xl md:text-2xl lg:text-3xl whitespace-nowrap font-bold text-gray-800 mt-1">{{ value }}</p>
    <p class="text-sm text-gray-500 mt-1"><slot /></p>
  </div>
</template>

<script setup lang="ts">
defineProps<{ label: string; value: string }>();
</script>
