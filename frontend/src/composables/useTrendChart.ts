import { computed } from "vue";
import type { EChartsOption } from "echarts";
import type { TrendPoint } from "../api/client";
import { formatPeriod } from "../format";
import { useHousingStore } from "../stores/housing";

/** Line chart of one TrendPoint measure over time, one line per region. */
export function useTrendChart(
  measure: (point: TrendPoint) => number | null,
  format: (value: number) => string,
  zeroLine = false
) {
  const store = useHousingStore();

  return computed<EChartsOption>(() => {
    const periods = [...new Set(store.trends.map((p) => p.period_start))].sort();
    const byCounty = new Map<string, Map<string, number | null>>();
    for (const p of store.trends) {
      if (!byCounty.has(p.county)) byCounty.set(p.county, new Map());
      byCounty.get(p.county)!.set(p.period_start, measure(p));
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
      xAxis: { type: "category", data: periods.map((p) => formatPeriod(p, store.periodType)) },
      yAxis: { type: "value", axisLabel: { formatter: (v: number) => format(v) } },
      series: [...byCounty].map(([county, values], i) => ({
        name: county,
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
  });
}
