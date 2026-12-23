const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";
const DATA_URL = `${import.meta.env.BASE_URL}data`;

export type PropertyType = "house" | "apartment" | "holiday_home";
export type PeriodType = "quarter" | "year";

export interface TrendPoint {
  region_code: string;
  county: string;
  property_type: PropertyType;
  period_type: PeriodType;
  period_start: string;
  sales_count: number;
  avg_price_sek: number;
  median_price_sek: number | null;
  prior_year_avg_price_sek: number | null;
  yoy_pct_change: number | null;
}

export interface RegionSummary {
  region_code: string;
  county: string;
  property_type: PropertyType;
  year: number;
  sales_count: number;
  avg_price_sek: number;
  median_price_sek: number | null;
  yoy_pct_change: number | null;
  price_rank: number;
  sales_rank: number;
}

async function get<T>(address: string, params: Record<string, string | undefined> = {}): Promise<T> {
  const url = new URL(address, window.location.origin);
  for (const [key, value] of Object.entries(params)) {
    if (value) url.searchParams.set(key, value);
  }
  const res = await fetch(url);
  if (!res.ok) throw new Error(`Could not load data (${res.status}): ${url.pathname}`);
  return res.json() as Promise<T>;
}

const server = {
  trends: (property_type: PropertyType, period_type: PeriodType, region_code?: string) =>
    get<TrendPoint[]>(`${API_URL}/trends`, { property_type, period_type, region_code }),

  regions: (property_type?: PropertyType) =>
    get<RegionSummary[]>(`${API_URL}/regions`, { property_type }),
};

/** Same data from files written by `python -m app.export`, filtered here instead. */
const files: typeof server = {
  trends: async (property_type, period_type, region_code) => {
    const rows = await get<TrendPoint[]>(`${DATA_URL}/trends-${property_type}-${period_type}.json`);
    return region_code ? rows.filter((r) => r.region_code === region_code) : rows;
  },

  regions: async (property_type) => {
    const rows = await get<RegionSummary[]>(`${DATA_URL}/regions.json`);
    return property_type ? rows.filter((r) => r.property_type === property_type) : rows;
  },
};

export const api = import.meta.env.VITE_STATIC_DATA === "true" ? files : server;
