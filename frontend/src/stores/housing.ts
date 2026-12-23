import { defineStore } from "pinia";
import { ref } from "vue";
import {
  api,
  type PeriodType,
  type PropertyType,
  type RegionSummary,
  type TrendPoint,
} from "../api/client";
import { SWEDEN } from "../constants";

export const useHousingStore = defineStore("housing", () => {
  // Filters, shared between views
  const propertyType = ref<PropertyType>("house");
  const periodType = ref<PeriodType>("quarter");
  const regionCode = ref(SWEDEN); // "" = every county

  const trends = ref<TrendPoint[]>([]);
  const regions = ref<RegionSummary[]>([]);
  const loading = ref(false);
  const error = ref<string | null>(null);
  let latestRequest = 0;

  /** Runs a request; if a newer one has started meanwhile, its result is dropped. */
  async function load<T>(request: () => Promise<T>, apply: (result: T) => void) {
    const id = ++latestRequest;
    loading.value = true;
    error.value = null;
    try {
      const result = await request();
      if (id === latestRequest) apply(result);
    } catch (e) {
      if (id === latestRequest) error.value = (e as Error).message;
    } finally {
      if (id === latestRequest) loading.value = false;
    }
  }

  function fetchTrends() {
    // SCB publishes quarterly figures per county for houses only
    if (propertyType.value !== "house") periodType.value = "year";
    return load(
      () => api.trends(propertyType.value, periodType.value, regionCode.value || undefined),
      (rows) => {
        trends.value = regionCode.value ? rows : rows.filter((r) => r.region_code !== SWEDEN);
      }
    );
  }

  const fetchRegions = () =>
    load(() => api.regions("county", propertyType.value), (rows) => (regions.value = rows));

  const fetchAllRegions = () => load(() => api.regions("county"), (rows) => (regions.value = rows));

  return {
    propertyType,
    periodType,
    regionCode,
    trends,
    regions,
    loading,
    error,
    fetchTrends,
    fetchRegions,
    fetchAllRegions,
  };
});
