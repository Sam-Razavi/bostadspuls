<template>
  <div class="flex flex-wrap gap-x-6 gap-y-4 mb-6 p-4 bg-white rounded-lg border border-gray-200">
    <ButtonGroup
      v-model="store.propertyType"
      label="Property type"
      :options="typeOptions"
      @change="emit('change')"
    />

    <ButtonGroup
      v-if="period"
      v-model="store.periodType"
      label="Period"
      :options="periodOptions"
      @change="emit('change')"
    />

    <label v-if="region" class="flex flex-col gap-1">
      <span class="text-xs font-medium text-gray-500 uppercase tracking-wide">Region</span>
      <select
        v-model="store.regionCode"
        class="border border-gray-300 rounded px-3 py-1 touch:py-2 text-sm touch:text-base"
        @change="emit('change')"
      >
        <option :value="SWEDEN">Sweden</option>
        <option value="">All counties</option>
        <option v-for="c in COUNTIES" :key="c.code" :value="c.code">{{ c.name }}</option>
      </select>
    </label>

    <slot />
  </div>
</template>

<script setup lang="ts">
import { computed } from "vue";
import type { PropertyType } from "../api/client";
import { COUNTIES, PROPERTY_TYPES, SWEDEN } from "../constants";
import { useHousingStore } from "../stores/housing";
import ButtonGroup from "./ButtonGroup.vue";

defineProps<{ period?: boolean; region?: boolean }>();
const emit = defineEmits<{ change: [] }>();
const store = useHousingStore();

const typeOptions = (Object.keys(PROPERTY_TYPES) as PropertyType[]).map((value) => ({
  value,
  label: PROPERTY_TYPES[value],
}));

const periodOptions = computed(() => [
  {
    value: "quarter" as const,
    label: "Quarterly",
    disabled: store.propertyType !== "house",
    title: "Quarterly figures exist for houses only",
  },
  { value: "year" as const, label: "Yearly" },
]);
</script>
