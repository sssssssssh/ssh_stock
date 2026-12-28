<script setup lang="ts">
import { LineChart } from "echarts/charts";
import { GridComponent, MarkLineComponent, TooltipComponent } from "echarts/components";
import { init, use, type EChartsType } from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";
import { nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import type { AnalyticsSeries, AnalyticsSummary } from "../types";
import { buildDrawdownSeries } from "../services/analytics";

const props = defineProps<{ rows: AnalyticsSeries[]; summary: AnalyticsSummary }>();
const chartRef = ref<HTMLDivElement | null>(null);
let chart: EChartsType | null = null;
use([LineChart, GridComponent, MarkLineComponent, TooltipComponent, CanvasRenderer]);

function render() {
  if (!chartRef.value || !props.rows.length) return;
  chart ||= init(chartRef.value);
  const markers = [
    props.summary.performance.max_drawdown_peak_date,
    props.summary.performance.max_drawdown_trough_date,
    props.summary.performance.max_drawdown_recovery_date
  ].filter((value): value is string => Boolean(value));
  chart.setOption({
    color: ["#fb7185"],
    animation: false,
    tooltip: {
      trigger: "axis",
      backgroundColor: "#141d30",
      borderColor: "#2c3e5e",
      textStyle: { color: "#eef2f8" },
      valueFormatter: (value: unknown) => `${(Number(value) * 100).toFixed(2)}%`
    },
    grid: { left: 58, right: 22, top: 26, bottom: 34 },
    xAxis: {
      type: "time",
      axisLabel: { color: "#8fa3bf" },
      axisLine: { lineStyle: { color: "#273754" } }
    },
    yAxis: {
      type: "value",
      axisLabel: { color: "#8fa3bf", formatter: (value: number) => `${(value * 100).toFixed(0)}%` },
      splitLine: { lineStyle: { color: "#1d293e" } }
    },
    series: [{
      name: "Drawdown",
      type: "line",
      symbol: "none",
      areaStyle: { opacity: 0.2 },
      data: buildDrawdownSeries(props.rows),
      markLine: { symbol: "none", lineStyle: { color: "#fbbf24" }, data: markers.map((value) => ({ xAxis: value })) }
    }]
  });
}

function resize() { chart?.resize(); }
onMounted(async () => { window.addEventListener("resize", resize); await nextTick(); render(); });
watch(() => [props.rows, props.summary], async () => { await nextTick(); render(); }, { deep: true });
onBeforeUnmount(() => { window.removeEventListener("resize", resize); chart?.dispose(); });
</script>

<template><div ref="chartRef" class="analytics-chart" aria-label="回撤图"></div></template>
