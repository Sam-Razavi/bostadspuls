<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-800 mb-2">Price Map</h1>
    <p class="text-sm text-gray-500 mb-4">Average sale price by county, {{ store.regions[0]?.year }}. Click a county to see its trend.</p>
    <FilterBar @change="store.fetchRegions" />
    <ErrorAlert v-if="store.error" :message="store.error" :on-retry="store.fetchRegions" />
    <LoadingSpinner v-else-if="store.loading" />
    <EmptyState v-else-if="!store.regions.length" title="No data" />
    <EChart v-else :option="chartOption" height="680px" @select="openTrend" />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from "vue";
import type { EChartsOption } from "echarts";
import { useRouter } from "vue-router";
import EChart from "../components/EChart.vue";
import EmptyState from "../components/EmptyState.vue";
import ErrorAlert from "../components/ErrorAlert.vue";
import FilterBar from "../components/FilterBar.vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import { COUNTIES } from "../constants";
import { formatMkr, formatPct } from "../format";
import { useHousingStore } from "../stores/housing";

const store = useHousingStore();
const router = useRouter();
onMounted(store.fetchRegions);

const chartOption = computed<EChartsOption>(() => {
  const prices = store.regions.map((r) => r.avg_price_sek);
  return {
    visualMap: {
      min: Math.min(...prices),
      max: Math.max(...prices),
      calculable: true,
      inRange: { color: ["#dbeafe", "#60a5fa", "#1e3a8a"] },
      formatter: (v) => formatMkr(Number(v), 1),
      right: 20,
      top: "center",
    },
    tooltip: {
      trigger: "item",
      formatter: (params) => {
        const name = (Array.isArray(params) ? params[0] : params).name;
        const r = store.regions.find((region) => region.county === name);
        if (!r) return name;
        const change = r.yoy_pct_change == null ? "" : ` (${formatPct(r.yoy_pct_change)})`;
        return `<b>${name}</b><br/>${formatMkr(r.avg_price_sek)}${change}<br/>${r.sales_count.toLocaleString("sv-SE")} sales`;
      },
    },
    series: [
      {
        type: "map",
        map: "sweden",
        aspectScale: 0.5, // longitude shrinks with latitude: cos(62°) ≈ 0.47
        data: store.regions.map((r) => ({ name: r.county, value: r.avg_price_sek })),
      },
    ],
  };
});

function openTrend(name: string) {
  const county = COUNTIES.find((c) => c.name === name);
  if (!county) return;
  store.regionCode = county.code;
  router.push("/trends");
}
</script>
