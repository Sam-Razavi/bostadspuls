<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-800 mb-2">Price Distribution</h1>
    <p class="text-sm text-gray-500 mb-4">How many counties fall in each average-price band, {{ store.regions[0]?.year }}.</p>
    <FilterBar @change="store.fetchRegions" />
    <ErrorAlert v-if="store.error" :message="store.error" :on-retry="store.fetchRegions" />
    <LoadingSpinner v-else-if="store.loading" />
    <EmptyState v-else-if="!store.regions.length" title="No data" />
    <EChart v-else :option="chartOption" height="440px" />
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
import { useHousingStore } from "../stores/housing";

const store = useHousingStore();
onMounted(store.fetchRegions);

const BAND = 500_000;

const chartOption = computed<EChartsOption>(() => {
  const bands = store.regions.map((r) => Math.floor(r.avg_price_sek / BAND));
  const first = Math.min(...bands);
  const all = Array.from({ length: Math.max(...bands) - first + 1 }, (_, i) => first + i);
  const mkr = (band: number) => ((band * BAND) / 1e6).toFixed(1);

  return {
    tooltip: { trigger: "axis", axisPointer: { type: "shadow" } },
    grid: { left: 40, right: 20, top: 40, bottom: 50 },
    xAxis: {
      type: "category",
      name: "Average price, Mkr",
      nameLocation: "middle",
      nameGap: 30,
      data: all.map((b) => `${mkr(b)}–${mkr(b + 1)}`),
    },
    yAxis: { type: "value", name: "Counties", minInterval: 1 },
    series: [
      { name: "Counties", type: "bar", data: all.map((b) => bands.filter((x) => x === b).length) },
    ],
  };
});
</script>
