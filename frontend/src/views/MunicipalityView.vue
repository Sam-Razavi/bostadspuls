<template>
  <div>
    <RouterLink to="/municipalities" class="inline-block touch:py-2.5 text-sm text-blue-700 hover:underline">
      ← All municipalities
    </RouterLink>
    <ErrorAlert v-if="error" class="mt-4" :message="error" :on-retry="load" />
    <LoadingSpinner v-else-if="loading" />
    <EmptyState v-else-if="!data?.latest.length" title="Municipality not found" />
    <template v-else>
      <h1 class="text-2xl font-bold text-gray-800 mt-2">{{ data.latest[0].region_name }}</h1>
      <p class="text-sm text-gray-500 mb-6">{{ countyName(data.latest[0].county_code) }}</p>

      <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-8">
        <StatCard
          v-for="r in data.latest"
          :key="r.property_type"
          :label="`${PROPERTY_TYPES[r.property_type]}, ${r.year}`"
          :value="formatMkr(r.avg_price_sek)"
        >
          <template v-if="r.yoy_pct_change !== null">{{ formatPct(r.yoy_pct_change) }} in a year, </template>
          {{ r.sales_count.toLocaleString("sv-SE") }} sales, no. {{ r.price_rank }} by price in Sweden
        </StatCard>
      </div>

      <h2 class="text-lg font-semibold text-gray-800 mb-2">House prices</h2>
      <EChart :option="priceChart" height="420px" />

      <h2 class="text-lg font-semibold text-gray-800 mt-8">House prices in yearly incomes</h2>
      <p class="text-sm text-gray-500 mb-2">
        Average price divided by the local median yearly income before tax, ages 20–64.
      </p>
      <EChart :option="incomeChart" height="420px" />
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, watch } from "vue";
import { api } from "../api/client";
import { regionLineChart, trendPeriod } from "../charts";
import EChart from "../components/EChart.vue";
import EmptyState from "../components/EmptyState.vue";
import ErrorAlert from "../components/ErrorAlert.vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import StatCard from "../components/StatCard.vue";
import { useLoad } from "../composables/useLoad";
import { countyName, PROPERTY_TYPES, SWEDEN } from "../constants";
import { formatMkr, formatPct, formatYears } from "../format";

const props = defineProps<{ code: string }>();

const { data, loading, error, load } = useLoad(async () => {
  const types = Object.keys(PROPERTY_TYPES);
  const latest = (await api.regions("municipality"))
    .filter((r) => r.region_code === props.code)
    .sort((a, b) => types.indexOf(a.property_type) - types.indexOf(b.property_type));
  if (!latest.length) return { latest, trends: [] };
  const codes = [props.code, latest[0].county_code, SWEDEN];
  const trends = await Promise.all(codes.map((code) => api.trends("house", "year", code)));
  return { latest, trends: trends.flat() };
});
watch(() => props.code, load, { immediate: true });

const priceChart = computed(() =>
  regionLineChart(data.value?.trends ?? [], trendPeriod, (p) => p.avg_price_sek, (v) => formatMkr(v, 1))
);

const incomeChart = computed(() =>
  regionLineChart(
    (data.value?.trends ?? []).filter((p) => p.median_income_sek !== null),
    trendPeriod,
    (p) => p.price_to_income,
    formatYears
  )
);
</script>
