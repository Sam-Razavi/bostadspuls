import type { PeriodType } from "./api/client";

export const formatMkr = (sek: number, decimals = 2) => `${(sek / 1e6).toFixed(decimals)} Mkr`;

export const formatPct = (pct: number) => `${pct > 0 ? "+" : ""}${pct.toFixed(1)}%`;

/** "2026-07-01" -> "2026 Q3" or "2026" */
export function formatPeriod(periodStart: string, periodType: PeriodType): string {
  const [year, month] = periodStart.split("-");
  return periodType === "year" ? year : `${year} Q${Math.ceil(Number(month) / 3)}`;
}

export const formatYears = (years: number) => `${years.toFixed(1)} years`;
