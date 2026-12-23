import * as echarts from "echarts/core";
import { BarChart, LineChart, MapChart } from "echarts/charts";
import {
  GridComponent,
  LegendComponent,
  MarkLineComponent,
  TooltipComponent,
  VisualMapComponent,
} from "echarts/components";
import { CanvasRenderer } from "echarts/renderers";
import type { RegionLevel } from "./api/client";
import counties from "./assets/sweden-counties.json";

// Every chart type and component used in a view must be registered here, or it renders blank.
echarts.use([
  BarChart,
  LineChart,
  MapChart,
  GridComponent,
  LegendComponent,
  MarkLineComponent,
  TooltipComponent,
  VisualMapComponent,
  CanvasRenderer,
]);

/** Registers the borders for a level, as a map with the same name. Call before drawing it. */
export async function loadMap(level: RegionLevel) {
  if (echarts.getMap(level)) return;
  const borders =
    level === "county" ? counties : (await import("./assets/sweden-municipalities.json")).default;
  echarts.registerMap(level, borders as never);
}

export { echarts };
