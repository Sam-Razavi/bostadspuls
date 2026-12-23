<template>
  <div>
    <h1 class="text-2xl font-bold text-gray-800 mb-2">Municipalities</h1>
    <p class="text-sm text-gray-500 mb-4">
      Average sale prices{{ data?.length ? `, ${data[0].year}` : "" }}. “Yearly incomes” is the price in local median incomes{{ incomeYear ? `, ${incomeYear}` : "" }}. A dash means fewer than 10 sales.
    </p>

    <div class="flex flex-wrap items-end gap-6 mb-6 p-4 bg-white rounded-lg border border-gray-200">
      <ButtonGroup v-model="propertyType" label="Property type" :options="TYPES" @change="load" />
      <label class="flex flex-col gap-1">
        <span class="text-xs font-medium text-gray-500 uppercase tracking-wide">County</span>
        <select v-model="county" class="border border-gray-300 rounded px-3 py-1 text-sm">
          <option value="">All counties</option>
          <option v-for="c in COUNTIES" :key="c.code" :value="c.code">{{ c.name }}</option>
        </select>
      </label>
      <label class="flex flex-col gap-1">
        <span class="text-xs font-medium text-gray-500 uppercase tracking-wide">Search</span>
        <input
          v-model.trim="search"
          type="search"
          placeholder="Municipality"
          class="border border-gray-300 rounded px-3 py-1 text-sm"
        >
      </label>
    </div>

    <ErrorAlert v-if="error" :message="error" :on-retry="load" />
    <LoadingSpinner v-else-if="loading" />
    <EmptyState v-else-if="!rows.length" title="No municipality matches" />
    <div v-else class="bg-white rounded-lg border border-gray-200 overflow-x-auto">
      <table class="w-full text-sm">
        <thead class="text-left text-gray-500 border-b border-gray-200">
          <tr>
            <th
              v-for="col in COLUMNS"
              :key="col.key"
              :class="['px-4 py-2 font-medium', { 'text-right': col.numeric }]"
              :aria-sort="sortKey === col.key ? (descending ? 'descending' : 'ascending') : 'none'"
            >
              <button class="hover:text-blue-700" @click="sortBy(col)">
                {{ col.label }}{{ sortKey === col.key ? (descending ? " ↓" : " ↑") : "" }}
              </button>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="r in rows"
            :key="r.region_code"
            class="border-b border-gray-100 last:border-0 hover:bg-blue-50"
          >
            <td class="px-4 py-2">
              <RouterLink
                :to="`/municipalities/${r.region_code}`"
                class="font-medium text-blue-700 hover:underline"
              >
                {{ r.region_name }}
              </RouterLink>
              <span class="ml-2 text-gray-400">{{ countyName(r.county_code) }}</span>
            </td>
            <td class="px-4 py-2 text-right tabular-nums">{{ formatMkr(r.avg_price_sek) }}</td>
            <td class="px-4 py-2 text-right tabular-nums">
              {{ r.yoy_pct_change === null ? "–" : formatPct(r.yoy_pct_change) }}
            </td>
            <td class="px-4 py-2 text-right tabular-nums">
              {{ r.price_to_income === null ? "–" : r.price_to_income.toFixed(1) }}
            </td>
            <td class="px-4 py-2 text-right tabular-nums">
              {{ r.sales_count.toLocaleString("sv-SE") }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { api, type PropertyType, type RegionSummary } from "../api/client";
import ButtonGroup from "../components/ButtonGroup.vue";
import EmptyState from "../components/EmptyState.vue";
import ErrorAlert from "../components/ErrorAlert.vue";
import LoadingSpinner from "../components/LoadingSpinner.vue";
import { useLoad } from "../composables/useLoad";
import { COUNTIES, countyName, MUNICIPAL_TYPES as TYPES } from "../constants";
import { formatMkr, formatPct } from "../format";

type SortKey =
  | "region_name"
  | "avg_price_sek"
  | "yoy_pct_change"
  | "price_to_income"
  | "sales_count";
interface Column {
  key: SortKey;
  label: string;
  numeric: boolean;
}

const COLUMNS: Column[] = [
  { key: "region_name", label: "Municipality", numeric: false },
  { key: "avg_price_sek", label: "Average price", numeric: true },
  { key: "yoy_pct_change", label: "In a year", numeric: true },
  { key: "price_to_income", label: "Yearly incomes", numeric: true },
  { key: "sales_count", label: "Sales", numeric: true },
];

const propertyType = ref<PropertyType>("house");
const county = ref("");
const search = ref("");
const sortKey = ref<SortKey>("avg_price_sek");
const descending = ref(true);

const { data, loading, error, load } = useLoad(() =>
  api.regions("municipality", propertyType.value)
);
onMounted(load);

function sortBy(col: Column) {
  descending.value = sortKey.value === col.key ? !descending.value : col.numeric;
  sortKey.value = col.key;
}

/** Missing values always go last, whichever way the column is sorted. */
function compare(a: RegionSummary, b: RegionSummary): number {
  const x = a[sortKey.value];
  const y = b[sortKey.value];
  if (x === null || y === null) return Number(x === null) - Number(y === null);
  const order = typeof x === "string" ? x.localeCompare(String(y), "sv") : x - Number(y);
  return descending.value ? -order : order;
}

const incomeYear = computed(
  () => data.value?.find((r) => r.price_to_income_year !== null)?.price_to_income_year
);

const rows = computed(() => {
  const term = search.value.toLocaleLowerCase("sv");
  return (data.value ?? [])
    .filter((r) => !county.value || r.county_code === county.value)
    .filter((r) => r.region_name.toLocaleLowerCase("sv").includes(term))
    .sort(compare);
});
</script>
