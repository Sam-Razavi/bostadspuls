<template>
  <div class="flex flex-wrap gap-6 mb-6 p-4 bg-white rounded-lg border border-gray-200">
    <div class="flex flex-col gap-1">
      <span class="text-xs font-medium text-gray-500 uppercase tracking-wide">Property type</span>
      <div class="flex gap-2">
        <button
          v-for="(label, type) in PROPERTY_TYPES"
          :key="type"
          :class="buttonClass(store.propertyType === type)"
          @click="store.propertyType = type; emit('change')"
        >
          {{ label }}
        </button>
      </div>
    </div>

    <template v-if="trends">
      <div class="flex flex-col gap-1">
        <span class="text-xs font-medium text-gray-500 uppercase tracking-wide">Period</span>
        <div class="flex gap-2">
          <button
            v-for="period in periods"
            :key="period.value"
            :class="buttonClass(store.periodType === period.value)"
            :disabled="period.value === 'quarter' && store.propertyType !== 'house'"
            :title="period.value === 'quarter' ? 'Quarterly figures exist for houses only' : undefined"
            @click="store.periodType = period.value; emit('change')"
          >
            {{ period.label }}
          </button>
        </div>
      </div>

      <label class="flex flex-col gap-1">
        <span class="text-xs font-medium text-gray-500 uppercase tracking-wide">Region</span>
        <select
          v-model="store.regionCode"
          class="border border-gray-300 rounded px-3 py-1 text-sm"
          @change="emit('change')"
        >
          <option :value="SWEDEN">Sweden</option>
          <option value="">All counties</option>
          <option v-for="c in COUNTIES" :key="c.code" :value="c.code">{{ c.name }}</option>
        </select>
      </label>
    </template>
  </div>
</template>

<script setup lang="ts">
import type { PeriodType } from "../api/client";
import { COUNTIES, PROPERTY_TYPES, SWEDEN } from "../constants";
import { useHousingStore } from "../stores/housing";

defineProps<{ trends?: boolean }>();
const emit = defineEmits<{ change: [] }>();
const store = useHousingStore();

const periods: { value: PeriodType; label: string }[] = [
  { value: "quarter", label: "Quarterly" },
  { value: "year", label: "Yearly" },
];

const buttonClass = (active: boolean) => [
  "px-3 py-1 rounded text-sm font-medium transition-colors disabled:opacity-40 disabled:cursor-not-allowed",
  active ? "bg-blue-600 text-white" : "bg-gray-100 text-gray-700 hover:bg-gray-200",
];
</script>
