<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-800 mb-2">Price Trends</h1>
    <p class="text-sm text-gray-500 mb-4">Average sale price over time.</p>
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
import { formatMkr } from "../format";
import { useHousingStore } from "../stores/housing";

const store = useHousingStore();
onMounted(store.fetchTrends);

const chartOption = computed(() =>
  regionLineChart(store.trends, trendPeriod, (p) => p.avg_price_sek, (v) => formatMkr(v, 1))
);
</script>
