<template>
  <div ref="chartEl" :style="{ width, height }" />
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref, watch } from "vue";
import type { EChartsOption } from "echarts";
import { echarts } from "../echarts";

const props = withDefaults(
  defineProps<{
    option: EChartsOption;
    width?: string;
    height?: string;
  }>(),
  { width: "100%", height: "400px" }
);

const emit = defineEmits<{ select: [name: string] }>();

const chartEl = ref<HTMLDivElement | null>(null);
let chart: ReturnType<typeof echarts.init> | null = null;
let observer: ResizeObserver | null = null;

onMounted(() => {
  if (!chartEl.value) return;
  chart = echarts.init(chartEl.value);
  chart.setOption(props.option);
  chart.on("click", (params) => emit("select", params.name));
  observer = new ResizeObserver(() => chart?.resize());
  observer.observe(chartEl.value);
});

watch(
  () => props.option,
  (option) => chart?.setOption(option, { notMerge: true })
);

onBeforeUnmount(() => {
  observer?.disconnect();
  chart?.dispose();
});
</script>
