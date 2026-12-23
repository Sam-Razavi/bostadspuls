<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-800 mb-2">Dashboard</h1>
    <p class="text-gray-500 mb-6">Average sale prices in Sweden, from Statistics Sweden (SCB).</p>

    <ErrorAlert v-if="error" class="mb-8" :message="error" :on-retry="load" />
    <div v-else class="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
      <StatCard
        v-for="p in latest"
        :key="p.property_type"
        :label="`${PROPERTY_TYPES[p.property_type]}, ${formatPeriod(p.period_start, p.period_type)}`"
        :value="formatMkr(p.avg_price_sek)"
      >
        <template v-if="p.yoy_pct_change !== null">{{ formatPct(p.yoy_pct_change) }} in a year, </template>
        {{ p.sales_count.toLocaleString("sv-SE") }} sales
      </StatCard>
    </div>

    <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
      <RouterLink
        v-for="card in cards"
        :key="card.to"
        :to="card.to"
        class="block p-5 bg-white rounded-lg border border-gray-200 shadow-sm hover:border-blue-400 hover:shadow transition-all"
      >
        <p class="text-lg font-semibold text-gray-800">{{ card.title }}</p>
        <p class="text-sm text-gray-500 mt-1">{{ card.description }}</p>
      </RouterLink>
    </div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from "vue";
import { api, type TrendPoint } from "../api/client";
import ErrorAlert from "../components/ErrorAlert.vue";
import StatCard from "../components/StatCard.vue";
import { PROPERTY_TYPES, SWEDEN } from "../constants";
import { formatMkr, formatPct, formatPeriod } from "../format";

const latest = ref<TrendPoint[]>([]);
const error = ref<string | null>(null);

async function load() {
  error.value = null;
  try {
    const series = await Promise.all([
      api.trends("house", "quarter", SWEDEN),
      api.trends("apartment", "year", SWEDEN),
      api.trends("holiday_home", "year", SWEDEN),
    ]);
    latest.value = series.flatMap((points) => points.slice(-1));
  } catch (e) {
    error.value = (e as Error).message;
  }
}
onMounted(load);

const cards = [
  { to: "/trends", title: "Price Trends", description: "Average prices since 1981, by county." },
  { to: "/regions", title: "Regions", description: "Counties ranked by average price." },
  { to: "/map", title: "Map", description: "Prices by county or municipality." },
  { to: "/municipalities", title: "Municipalities", description: "Look up house prices in any of the 290." },
  { to: "/affordability", title: "Affordability", description: "Prices compared with incomes and mortgage rates." },
  { to: "/distribution", title: "Distribution", description: "How county prices are spread." },
  { to: "/by-type", title: "By Type", description: "Houses, apartments and holiday homes compared." },
  { to: "/compare", title: "Compare", description: "Year-over-year price change." },
];
</script>
