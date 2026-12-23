<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-800 mb-2">Regions</h1>
    <p class="text-sm text-gray-500 mb-4">Counties ranked by average sale price, {{ store.regions[0]?.year }}.</p>
    <FilterBar @change="store.fetchRegions" />
    <ErrorAlert v-if="store.error" :message="store.error" :on-retry="store.fetchRegions" />
    <LoadingSpinner v-else-if="store.loading" />
    <EmptyState v-else-if="!store.regions.length" title="No data" />
    <EChart v-else :option="chartOption" height="560px" />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from "vue";
import type { EChartsOption } from "echarts";
import EChart from "../components/EChart.vue";
import EmptyState from "../components/EmptyState.vue";
import ErrorAlert from "../components/ErrorAlert.vue";
import FilterBar from "../components/FilterBar.vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import { formatMkr } from "../format";
import { useHousingStore } from "../stores/housing";

const store = useHousingStore();
onMounted(store.fetchRegions);

const chartOption = computed<EChartsOption>(() => ({
  tooltip: { trigger: "axis", axisPointer: { type: "shadow" }, valueFormatter: (v) => formatMkr(Number(v)) },
  grid: { left: 10, right: 30, top: 10, bottom: 10 },
  xAxis: { type: "value", axisLabel: { hideOverlap: true, formatter: (v: number) => formatMkr(v, 1) } },
  yAxis: { type: "category", inverse: true, data: store.regions.map((r) => r.region_name) },
  series: [{ name: "Average price", type: "bar", data: store.regions.map((r) => r.avg_price_sek) }],
}));
</script>
