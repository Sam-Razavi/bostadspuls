<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-800 mb-2">Year-over-Year Change</h1>
    <p class="text-sm text-gray-500 mb-4">Average price compared with the same period a year earlier. The mix of homes sold also affects this.</p>
    <FilterBar period region @change="store.fetchTrends" />
    <ErrorAlert v-if="store.error" :message="store.error" :on-retry="store.fetchTrends" />
    <LoadingSpinner v-else-if="store.loading" />
    <EmptyState v-else-if="!store.trends.length" title="No data for this selection" />
    <EChart v-else :option="chartOption" height="480px" />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from "vue";
import { regionLineChart, trendPeriod } from "../charts";
import EChart from "../components/EChart.vue";
import EmptyState from "../components/EmptyState.vue";
import ErrorAlert from "../components/ErrorAlert.vue";
import FilterBar from "../components/FilterBar.vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import { formatPct } from "../format";
import { useHousingStore } from "../stores/housing";

const store = useHousingStore();
onMounted(store.fetchTrends);

const chartOption = computed(() =>
  regionLineChart(store.trends, trendPeriod, (p) => p.yoy_pct_change, formatPct, { zeroLine: true })
);
</script>
