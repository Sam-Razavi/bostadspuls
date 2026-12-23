import type { EChartsOption } from "echarts";
import type { TrendPoint } from "./api/client";
import { formatPeriod } from "./format";

interface Row {
  region_name: string;
}

/** Line chart over time with one line per region. Periods must sort alphabetically. */
export function regionLineChart<T extends Row>(
  rows: T[],
  period: (row: T) => string,
  value: (row: T) => number | null,
  format: (value: number) => string,
  { zeroLine = false } = {}
): EChartsOption {
  const periods = [...new Set(rows.map(period))].sort();
  const byRegion = new Map<string, Map<string, number | null>>();
  for (const row of rows) {
    if (!byRegion.has(row.region_name)) byRegion.set(row.region_name, new Map());
    byRegion.get(row.region_name)!.set(period(row), value(row));
  }

  return {
    tooltip: {
      trigger: "axis",
      confine: true,
      order: "valueDesc",
      textStyle: { fontSize: 11 },
      valueFormatter: (v) => (v == null ? "–" : format(Number(v))),
    },
    legend: { type: "scroll", top: 0 },
    grid: { left: 10, right: 20, top: 40, bottom: 10 },
    xAxis: { type: "category", data: periods },
    yAxis: { type: "value", axisLabel: { formatter: (v: number) => format(v) } },
    series: [...byRegion].map(([name, values], i) => ({
      name,
      type: "line",
      showSymbol: false,
      data: periods.map((p) => values.get(p) ?? null),
      markLine:
        zeroLine && i === 0
          ? {
              silent: true,
              symbol: "none",
              label: { show: false },
              lineStyle: { color: "#9ca3af" },
              data: [{ yAxis: 0 }],
            }
          : undefined,
    })),
  };
}

export const trendPeriod = (p: TrendPoint) => formatPeriod(p.period_start, p.period_type);
