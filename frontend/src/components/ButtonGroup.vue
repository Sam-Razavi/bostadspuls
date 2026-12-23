<template>
  <div class="flex flex-col gap-1">
    <span class="text-xs font-medium text-gray-500 uppercase tracking-wide">{{ label }}</span>
    <div class="flex flex-wrap gap-2">
      <button
        v-for="option in options"
        :key="option.value"
        :class="[
          'px-3 py-1 touch:py-2.5 rounded text-sm font-medium transition-colors disabled:opacity-40 disabled:cursor-not-allowed',
          model === option.value
            ? 'bg-blue-600 text-white'
            : 'bg-gray-100 text-gray-700 hover:bg-gray-200',
        ]"
        :aria-pressed="model === option.value"
        :disabled="option.disabled"
        :title="option.title"
        @click="model = option.value; emit('change')"
      >
        {{ option.label }}
      </button>
    </div>
  </div>
</template>

<script setup lang="ts" generic="T extends string">
defineProps<{
  label: string;
  options: { value: T; label: string; disabled?: boolean; title?: string }[];
}>();
const model = defineModel<T>({ required: true });
const emit = defineEmits<{ change: [] }>();
</script>
