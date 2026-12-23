<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-800 mb-2">Affordability</h1>
    <p class="text-sm text-gray-500 mb-4">How prices compare with what people in the same area earn.</p>
    <FilterBar region @change="load">
      <ButtonGroup v-model="metric" label="Measure" :options="METRICS" />
    </FilterBar>
    <ErrorAlert v-if="error" :message="error" :on-retry="load" />
    <LoadingSpinner v-else-if="loading" />
    <EmptyState v-else-if="!rows.length" title="No data for this selection" />
    <template v-else>
      <EChart :option="chartOption" height="460px" />
      <div class="mt-6 max-w-3xl text-sm text-gray-600 space-y-2">
        <p v-if="metric === 'price_to_income'">
          Average sale price divided by the median yearly income, before tax, of people aged 20–64.
        </p>
        <p v-else>
          One year's interest on a loan for 85% of the average price, at that year's average rate
          for new mortgages, as a share of one median income before tax. Repayments and the tax
          deduction for interest are not included.
        </p>
        <p>Both measures use one income. For a household with two such incomes, halve the figures.</p>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { api } from "../api/client";
import { regionLineChart, trendPeriod } from "../charts";
import ButtonGroup from "../components/ButtonGroup.vue";
import EChart from "../components/EChart.vue";
import EmptyState from "../components/EmptyState.vue";
import ErrorAlert from "../components/ErrorAlert.vue";
import FilterBar from "../components/FilterBar.vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import { useLoad } from "../composables/useLoad";
import { SWEDEN } from "../constants";
import { formatYears } from "../format";
import { useHousingStore } from "../stores/housing";

type Metric = "price_to_income" | "interest_pct_of_income";

const METRICS: { value: Metric; label: string }[] = [
  { value: "price_to_income", label: "Price in yearly incomes" },
  { value: "interest_pct_of_income", label: "Interest share of income" },
];

const store = useHousingStore();
const metric = ref<Metric>("price_to_income");

const { data, loading, error, load } = useLoad(() =>
  api.trends(store.propertyType, "year", store.regionCode || undefined)
);
onMounted(load);

const rows = computed(() =>
  (data.value ?? [])
    .filter((r) => r[metric.value] !== null)
    .filter((r) => store.regionCode || r.region_code !== SWEDEN)
);

const chartOption = computed(() =>
  regionLineChart(
    rows.value,
    trendPeriod,
    (r) => r[metric.value],
    metric.value === "price_to_income" ? formatYears : (v) => `${v.toFixed(0)}%`
  )
);
</script>
