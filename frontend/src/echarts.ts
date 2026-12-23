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
import swedenGeoJSON from "./assets/sweden-counties.json";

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

// Must come after use(): registering a map needs MapChart to be loaded.
echarts.registerMap("sweden", swedenGeoJSON as never);

export { echarts };
