<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-800 mb-2">Price Map</h1>
    <p class="text-sm text-gray-500 mb-4">
      Average sale price{{ regions?.length ? `, ${regions[0].year}` : "" }}. Select an area to see its trend{{ level === "municipality" ? "; pinch or scroll to zoom" : "" }}.
    </p>
    <FilterBar @change="load">
      <ButtonGroup v-model="level" label="Areas" :options="LEVELS" @change="load" />
    </FilterBar>
    <ErrorAlert v-if="error" :message="error" :on-retry="load" />
    <LoadingSpinner v-else-if="loading" />
    <EmptyState
      v-else-if="!regions?.length"
      title="No data"
      description="SCB publishes apartment prices per county only."
    />
    <EChart v-else :option="chartOption" :height="narrow ? '65vh' : '680px'" @select="openRegion" />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import type { EChartsOption } from "echarts";
import { useRouter } from "vue-router";
import { api, type RegionLevel } from "../api/client";
import ButtonGroup from "../components/ButtonGroup.vue";
import EChart from "../components/EChart.vue";
import EmptyState from "../components/EmptyState.vue";
import ErrorAlert from "../components/ErrorAlert.vue";
import FilterBar from "../components/FilterBar.vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import { useLoad } from "../composables/useLoad";
import { useNarrow } from "../composables/useNarrow";
import { loadMap } from "../echarts";
import { formatMkr, formatPct } from "../format";
import { useHousingStore } from "../stores/housing";

const LEVELS: { value: RegionLevel; label: string }[] = [
  { value: "county", label: "Counties" },
  { value: "municipality", label: "Municipalities" },
];

const store = useHousingStore();
const router = useRouter();
const narrow = useNarrow();
const level = ref<RegionLevel>("county");

const { data: regions, loading, error, load } = useLoad(async () => {
  const [rows] = await Promise.all([
    api.regions(level.value, store.propertyType),
    loadMap(level.value),
  ]);
  return rows;
});
onMounted(load);

const chartOption = computed<EChartsOption>(() => {
  const rows = regions.value ?? [];
  const mapName = rows[0].region_level;
  const prices = rows.map((r) => r.avg_price_sek).sort((a, b) => a - b);
  const min = prices[0];
  // A few very expensive municipalities would otherwise make all the others look the same
  const max =
    mapName === "municipality" ? prices[Math.floor(prices.length * 0.95)] : prices[prices.length - 1];
  const capped = max < prices[prices.length - 1];

  return {
    visualMap: {
      min,
      max,
      calculable: true,
      inRange: { color: ["#dbeafe", "#60a5fa", "#1e3a8a"] },
      formatter: (v) => formatMkr(Number(v), 1) + (capped && Number(v) >= max ? "+" : ""),
      ...(narrow.value
        ? { orient: "horizontal", left: "center", bottom: 0, itemHeight: 110 }
        : { right: 20, top: "center" }),
    },
    tooltip: {
      trigger: "item",
      formatter: (params) => {
        const name = (Array.isArray(params) ? params[0] : params).name;
        const r = rows.find((row) => row.region_name === name);
        if (!r) return `<b>${name}</b><br/>No sales`;
        const change = r.yoy_pct_change == null ? "" : ` (${formatPct(r.yoy_pct_change)})`;
        return `<b>${name}</b><br/>${formatMkr(r.avg_price_sek)}${change}<br/>${r.sales_count.toLocaleString("sv-SE")} sales`;
      },
    },
    series: [
      {
        type: "map",
        map: mapName,
        aspectScale: 0.5, // longitude shrinks with latitude: cos(62°) ≈ 0.47
        ...(narrow.value && { top: 0, bottom: 75 }),
        roam: mapName === "municipality",
        data: rows.map((r) => ({ name: r.region_name, value: Math.min(r.avg_price_sek, max) })),
      },
    ],
  };
});

function openRegion(name: string) {
  const region = regions.value?.find((r) => r.region_name === name);
  if (!region) return;
  if (region.region_level === "municipality") {
    router.push(`/municipalities/${region.region_code}`);
  } else {
    store.regionCode = region.region_code;
    router.push("/trends");
  }
}
</script>
