<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-800 mb-2">By Property Type</h1>
    <p class="text-sm text-gray-500 mb-4">Average sale price per county and property type, latest full year.</p>
    <ErrorAlert v-if="store.error" :message="store.error" :on-retry="store.fetchAllRegions" />
    <LoadingSpinner v-else-if="store.loading" />
    <EmptyState v-else-if="!store.regions.length" title="No data" />
    <EChart v-else :option="chartOption" height="760px" />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from "vue";
import type { EChartsOption } from "echarts";
import EChart from "../components/EChart.vue";
import EmptyState from "../components/EmptyState.vue";
import ErrorAlert from "../components/ErrorAlert.vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import type { PropertyType } from "../api/client";
import { COUNTIES, PROPERTY_TYPES } from "../constants";
import { formatMkr } from "../format";
import { useHousingStore } from "../stores/housing";

const store = useHousingStore();
onMounted(store.fetchAllRegions);

const chartOption = computed<EChartsOption>(() => ({
  tooltip: {
    trigger: "axis",
    axisPointer: { type: "shadow" },
    valueFormatter: (v) => (v == null ? "–" : formatMkr(Number(v))),
  },
  legend: { top: 0 },
  grid: { left: 10, right: 30, top: 40, bottom: 10 },
  xAxis: { type: "value", axisLabel: { hideOverlap: true, formatter: (v: number) => formatMkr(v, 1) } },
  yAxis: { type: "category", inverse: true, data: COUNTIES.map((c) => c.name) },
  series: (Object.keys(PROPERTY_TYPES) as PropertyType[]).map((type) => ({
    name: PROPERTY_TYPES[type],
    type: "bar" as const,
    data: COUNTIES.map(
      (c) =>
        store.regions.find((r) => r.region_code === c.code && r.property_type === type)
          ?.avg_price_sek ?? null
    ),
  })),
}));
</script>
