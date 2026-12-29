<script setup lang="ts">
import { BarChart, CandlestickChart, LineChart, PieChart } from "echarts/charts";
import {
  DataZoomComponent,
  GridComponent,
  LegendComponent,
  TooltipComponent
} from "echarts/components";
import { init, use, type EChartsType } from "echarts/core";
import { CanvasRenderer } from "echarts/renderers";
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from "vue";

import DashboardView from "./components/DashboardView.vue";
import DataQuality from "./components/DataQuality.vue";
import JobCenter from "./components/JobCenter.vue";
import OpportunityTable from "./components/OpportunityTable.vue";
import ResearchSummary from "./components/ResearchSummary.vue";
import ResearchLab from "./components/ResearchLab.vue";
import SectorHeatPanel from "./components/SectorHeat.vue";
import StockPool from "./components/StockPool.vue";
import LongMonitorPanel from "./components/LongMonitorPanel.vue";
import ThemeDetail from "./components/ThemeDetail.vue";
import ThemeHeatTable from "./components/ThemeHeatTable.vue";
import LoginView from "./components/LoginView.vue";
import ChangePasswordView from "./components/ChangePasswordView.vue";
import UserMenu from "./components/UserMenu.vue";
import BacktestAnalyticsView from "./components/BacktestAnalyticsView.vue";
import AgentResearchWorkbench from "./components/AgentResearchWorkbench.vue";
import AgentResearchReports from "./components/AgentResearchReports.vue";
import WalkForwardEvidenceView from "./components/WalkForwardEvidenceView.vue";
import DecisionPaperWorkbench from "./components/DecisionPaperWorkbench.vue";
import { fetchCurrentUser, logout } from "./services/auth";
import type { ResearchContext, ResearchNavigationContext } from "./services/agent";
import type { ReportSourceSelection } from "./services/agentReports";
import {
  ApiError,
  cancelJob,
  enqueueBackfillJob,
  enqueueRecalculateJob,
  enqueueSyncBasicJob,
  fetchDashboardSummary,
  fetchDataCalendar,
  fetchDataCoverage,
  fetchDecayPool,
  fetchJobs,
  fetchLeftReversal,
  fetchLongQualityMonitor,
  fetchLongQualityPool,
  fetchOpportunityRightSide,
  fetchOpportunityTrends,
  fetchRealtimeKline,
  fetchResearchStats,
  fetchRightSidePool,
  fetchSectorHeat,
  fetchSystemStatus,
  fetchSystemRuntime,
  fetchThemeHeat,
  fetchThemeOverview,
  fetchTrendPool
} from "./services/api";
import type {
  DashboardSummary,
  DataCalendarRow,
  DataCoverageRow,
  JobRun,
  LongMonitorItem,
  OpportunityItem,
  RealtimeKlineResponse,
  RealtimeKlineRow,
  ResearchStats,
  SectorHeat,
  StockPoolItem,
  SystemStatus,
  SystemRuntime,
  ThemeHeat,
  ThemeOverview,
  AuthUser
} from "./types";
import { businessDaysAgoIso, businessTodayIso } from "./utils/businessTime";
import { createJobPoller } from "./utils/jobPolling";

type ViewKey = "overview" | "data" | "long" | "short" | "analytics" | "agent" | "reports" | "walk_forward" | "paper";
type PoolTab = "right" | "trend" | "quality";
type DataPanelKey = "recalc" | "tasks" | "coverage";

use([
  BarChart,
  CandlestickChart,
  LineChart,
  PieChart,
  DataZoomComponent,
  GridComponent,
  LegendComponent,
  TooltipComponent,
  CanvasRenderer
]);

const loading = ref(true);
const authLoading = ref(true);
const authUser = ref<AuthUser | null>(null);
const showChangePassword = ref(false);
const submittingBasicInfo = ref(false);
const cancellingJobs = ref<string[]>([]);
const jobsLoading = ref(true);
const jobsError = ref("");
const submittingIngestion = ref(false);
const submittingRecalculation = ref(false);
const errorMessage = ref("");
const jobMessage = ref("");
const activeView = ref<ViewKey>("overview");
const agentContext = ref<ResearchContext | null>(null);
const researchNavigation = ref<ResearchNavigationContext | null>(null);
const researchNavigationNotice = ref("");
const reportSource = ref<ReportSourceSelection | null>(null);
const overviewMode = ref<"market" | "research">("market");
const activePool = ref<PoolTab>("right");
const collapsedDataPanels = ref<Record<DataPanelKey, boolean>>({
  recalc: false,
  tasks: false,
  coverage: false
});
const backfillStart = ref(businessDaysAgoIso(30));
const backfillEnd = ref(businessTodayIso());
const recalcStart = ref(businessDaysAgoIso(180));
const recalcEnd = ref(businessTodayIso());
const recalcEvaluateSignals = ref(true);
const calendarMonth = ref(businessTodayIso().slice(0, 7));
const selectedCalendarDate = ref("");
const coveragePage = ref(1);
const coveragePageSize = ref(20);
const selectedKlineStock = ref<StockPoolItem | null>(null);
const selectedKlineDays = ref(180);
const klineData = ref<RealtimeKlineResponse | null>(null);
const klineLoading = ref(false);
const klineError = ref("");
const nowMs = ref(Date.now());
const status = ref<SystemStatus | null>(null);
const runtime = ref<SystemRuntime | null>(null);
const summary = ref<DashboardSummary | null>(null);
const sectorHeat = ref<SectorHeat[]>([]);
const dataCoverage = ref<DataCoverageRow[]>([]);
const dataCalendar = ref<DataCalendarRow[]>([]);
const jobs = ref<JobRun[]>([]);
const rightSidePool = ref<StockPoolItem[]>([]);
const trendPool = ref<StockPoolItem[]>([]);
const longQualityPool = ref<StockPoolItem[]>([]);
const longMonitorRows = ref<LongMonitorItem[]>([]);
const decayPool = ref<StockPoolItem[]>([]);
const researchStats = ref<ResearchStats | null>(null);
const themeHeat = ref<ThemeHeat[]>([]);
const leftOpportunities = ref<OpportunityItem[]>([]);
const rightOpportunities = ref<OpportunityItem[]>([]);
const trendOpportunities = ref<OpportunityItem[]>([]);
const selectedTheme = ref<ThemeHeat | null>(null);
const themeOverview = ref<ThemeOverview | null>(null);
const themeDetailLoading = ref(false);
const marketChartRef = ref<HTMLDivElement | null>(null);
const sectorChartRef = ref<HTMLDivElement | null>(null);
const klineChartRef = ref<HTMLDivElement | null>(null);
let marketChart: EChartsType | null = null;
let sectorChart: EChartsType | null = null;
let klineChart: EChartsType | null = null;
let jobPollTimer: number | undefined;
let elapsedTimer: number | undefined;
let workspaceGeneration = 0;

const jobPoller = createJobPoller({
  fetchJobs,
  publishJobs: (nextJobs) => {
    jobs.value = nextJobs; jobsLoading.value = false; jobsError.value = "";
  },
  onJobError: (error) => {
    jobsLoading.value = false;
    jobsError.value = error instanceof Error ? error.message : "任务状态查询失败";
  },
  refreshCoverage: async (signal) => {
    const month = calendarMonth.value;
    const coverage = await fetchDataCoverage(signal);
    if (signal.aborted) return;
    const calendar = await fetchDataCalendar(monthStartIso(month), monthEndIso(month), signal);
    if (signal.aborted) return;
    dataCoverage.value = coverage;
    if (month === calendarMonth.value) dataCalendar.value = calendar;
  },
  onError: (error) => {
    errorMessage.value = error instanceof Error ? error.message : "任务状态刷新失败";
  }
});

const navItems: Array<{ key: ViewKey; label: string; description: string }> = [
  { key: "overview", label: "总览", description: "市场状态与后验表现" },
  { key: "data", label: "数据", description: "覆盖、拉取和任务进度" },
  { key: "long", label: "长线", description: "V2精选、右侧池、趋势池、行业热度" },
  { key: "short", label: "短线", description: "风险池、信号和短期动量" },
  { key: "analytics", label: "回测分析", description: "收益、风险、交易与周期对比" },
  { key: "agent", label: "智能研究", description: "只读工具、证据与研究会话" },
  { key: "reports", label: "研究报告", description: "冻结快照、导出与口径比较" },
  { key: "paper", label: "决策与模拟", description: "人工决策、独立 PAPER 账本" }
];

const activeNav = computed(() => navItems.find((item) => item.key === activeView.value) || (
  activeView.value === "walk_forward"
    ? { key: "walk_forward", label: "Walk-forward 明细", description: "证据定位窗口" }
    : undefined
));

const currentPool = computed(() => {
  if (activePool.value === "quality") return longQualityPool.value;
  if (activePool.value === "trend") return trendPool.value;
  return rightSidePool.value;
});

const shortSectorRows = computed(() =>
  [...sectorHeat.value]
    .sort((left, right) => (right.heat_momentum3 ?? -999) - (left.heat_momentum3 ?? -999))
    .slice(0, 12)
);

const dataTypes = new Set(["daily", "backfill", "recalculate", "sync_basic", "validate_data", "catchup"]);
const dataJobs = computed(() => jobs.value.filter((job) => !job.parent_job_id && dataTypes.has(job.job_type)));
const activeJob = computed(() => dataJobs.value.find((job) => job.status === "RUNNING"));
const queuedDataCount = computed(() => dataJobs.value.filter((job) => job.status === "QUEUED").length);
const runningDataCount = computed(() => dataJobs.value.filter((job) => job.status === "RUNNING").length);

const latestJobs = computed(() => jobs.value);

const coveragePageSizeOptions = [10, 20, 50, 100];
const klineDayOptions = [90, 180, 365];

const coverageTotalPages = computed(() =>
  Math.max(1, Math.ceil(dataCoverage.value.length / coveragePageSize.value))
);

const pagedDataCoverage = computed(() => {
  const start = (coveragePage.value - 1) * coveragePageSize.value;
  return dataCoverage.value.slice(start, start + coveragePageSize.value);
});

const coveragePageStart = computed(() =>
  dataCoverage.value.length ? (coveragePage.value - 1) * coveragePageSize.value + 1 : 0
);

const coveragePageEnd = computed(() =>
  Math.min(dataCoverage.value.length, coveragePage.value * coveragePageSize.value)
);

const klineTitle = computed(() => {
  const stock = selectedKlineStock.value;
  if (!stock) return "实时 K 线";
  return `${stock.name || stock.ts_code} ${stock.ts_code}`;
});

const calendarRowsByDate = computed(() => {
  const rows = new Map<string, DataCalendarRow>();
  for (const row of dataCalendar.value) rows.set(row.date, row);
  return rows;
});

const calendarCells = computed(() => buildCalendarCells(calendarMonth.value, calendarRowsByDate.value));

const calendarMonthTitle = computed(() => {
  const [year, month] = calendarMonth.value.split("-");
  return `${year} 年 ${Number(month)} 月`;
});

const selectedCalendarRow = computed(() =>
  selectedCalendarDate.value ? calendarRowsByDate.value.get(selectedCalendarDate.value) : null
);

const calendarSummary = computed(() => {
  const openRows = dataCalendar.value.filter((row) => row.is_open !== false);
  return {
    open: openRows.length,
    pulled: openRows.filter((row) => row.stock_daily_rows > 0).length,
    analyzed: openRows.filter((row) => row.factor_rows > 0 && row.state_rows > 0).length,
    complete: openRows.filter((row) =>
      ["CORE_COMPLETE", "OPPORTUNITY_COMPLETE"].includes(row.coverage_status)
    ).length
  };
});

watch([dataCoverage, coveragePageSize], clampCoveragePage);

const metrics = computed(() => {
  const market = summary.value?.market;
  return [
    {
      label: "交易日",
      value: summary.value?.trade_date || status.value?.latest_state_date || "--",
      tone: "neutral"
    },
    {
      label: "市场温度",
      value: formatNumber(market?.market_score, 1),
      sub: market?.regime || "--",
      tone: scoreTone(market?.market_score)
    },
    {
      label: "上涨占比",
      value: formatPercent(market?.up_rate),
      sub: `${market?.up_count ?? 0} 涨 / ${market?.down_count ?? 0} 跌`,
      tone: "green"
    },
    {
      label: "右侧新增",
      value: `${rightSidePool.value.length}`,
      sub: "S3 new",
      tone: "amber"
    },
    {
      label: "趋势池",
      value: `${trendPool.value.length}`,
      sub: "S4/S5",
      tone: "blue"
    },
    {
      label: "后验样本",
      value: `${researchStats.value?.count ?? 0}`,
      sub: "RIGHT_SIDE_NEW",
      tone: "neutral"
    }
  ];
});

async function loadData() {
  const generation = workspaceGeneration;
  loading.value = true;
  errorMessage.value = "";
  try {
    const [
      nextStatus,
      nextRuntime,
      nextSummary,
      nextRightSide,
      nextTrend,
      nextLongQuality,
      nextLongMonitor,
      nextDecay,
      nextSectorHeat,
      nextResearchStats,
      nextThemeHeat,
      nextLeftOpportunities,
      nextRightOpportunities,
      nextTrendOpportunities,
      coverageLoaded
    ] = await Promise.all([
      fetchSystemStatus(),
      fetchSystemRuntime(),
      fetchDashboardSummary(),
      fetchRightSidePool(),
      fetchTrendPool(),
      fetchLongQualityPool().catch(() => []),
      fetchLongQualityMonitor().catch(() => []),
      fetchDecayPool(),
      fetchSectorHeat(),
      fetchResearchStats(),
      fetchThemeHeat(),
      fetchLeftReversal(),
      fetchOpportunityRightSide(),
      fetchOpportunityTrends(),
      jobPoller.refreshCoverage(),
      jobPoller.refresh()
    ]);
    if (generation !== workspaceGeneration || !authUser.value) return;
    status.value = nextStatus;
    runtime.value = nextRuntime;
    summary.value = nextSummary;
    jobPoller.observe(jobs.value, coverageLoaded);
    rightSidePool.value = nextRightSide;
    trendPool.value = nextTrend;
    longQualityPool.value = nextLongQuality;
    longMonitorRows.value = nextLongMonitor;
    decayPool.value = nextDecay;
    sectorHeat.value = nextSectorHeat.length ? nextSectorHeat : nextSummary.sector_heat_top;
    researchStats.value = nextResearchStats;
    themeHeat.value = nextThemeHeat;
    leftOpportunities.value = nextLeftOpportunities;
    rightOpportunities.value = nextRightOpportunities;
    trendOpportunities.value = nextTrendOpportunities;
    await nextTick();
    renderCharts();
  } catch (error) {
    if (generation === workspaceGeneration) {
      errorMessage.value = error instanceof Error ? error.message : "加载失败";
    }
  } finally {
    if (generation === workspaceGeneration) loading.value = false;
  }
}

async function refreshJobStatus() {
  await jobPoller.refresh();
}

async function openThemeDetail(theme: ThemeHeat) {
  selectedTheme.value = theme;
  themeOverview.value = null;
  themeDetailLoading.value = true;
  try {
    themeOverview.value = await fetchThemeOverview(theme.theme_code);
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "题材详情加载失败";
  } finally {
    themeDetailLoading.value = false;
  }
}

function closeThemeDetail() {
  selectedTheme.value = null;
  themeOverview.value = null;
}

async function loadCoverageCalendar() {
  const month = calendarMonth.value;
  const rows = await fetchDataCalendar(
    monthStartIso(month),
    monthEndIso(month)
  );
  if (month === calendarMonth.value && authUser.value) dataCalendar.value = rows;
}

async function submitBackfill() {
  if (submittingIngestion.value) return;
  errorMessage.value = "";
  jobMessage.value = "";
  if (!backfillStart.value || !backfillEnd.value) {
    errorMessage.value = "请选择开始日期和结束日期";
    return;
  }
  if (backfillEnd.value < backfillStart.value) {
    errorMessage.value = "结束日期不能早于开始日期";
    return;
  }

  submittingIngestion.value = true;
  try {
    const job = await enqueueBackfillJob({
      start: backfillStart.value,
      end: backfillEnd.value
    });
    jobMessage.value = jobMessageText(job);
    void jobPoller.refreshAfterMutation();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "任务提交失败";
  } finally {
    submittingIngestion.value = false;
  }
}

async function submitBasicInfo() {
  if (submittingBasicInfo.value) return;
  errorMessage.value = "";
  jobMessage.value = "";
  submittingBasicInfo.value = true;
  try {
    const job = await enqueueSyncBasicJob();
    jobMessage.value = jobMessageText(job);
    void jobPoller.refreshAfterMutation();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "基础信息同步任务提交失败";
  } finally {
    submittingBasicInfo.value = false;
  }
}

async function submitRecalculation() {
  if (submittingRecalculation.value) return;
  errorMessage.value = "";
  jobMessage.value = "";
  if (!recalcStart.value || !recalcEnd.value) {
    errorMessage.value = "请选择补算开始日期和结束日期";
    return;
  }
  if (recalcEnd.value < recalcStart.value) {
    errorMessage.value = "补算结束日期不能早于开始日期";
    return;
  }

  submittingRecalculation.value = true;
  try {
    const job = await enqueueRecalculateJob({
      start: recalcStart.value,
      end: recalcEnd.value,
      evaluate_signals: recalcEvaluateSignals.value
    });
    jobMessage.value = jobMessageText(job);
    void jobPoller.refreshAfterMutation();
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : "补算任务提交失败";
  } finally {
    submittingRecalculation.value = false;
  }
}

async function handleCancelConflictRefresh(jobId: string, generation: number) {
  await jobPoller.refreshAfterMutation();
  if (generation !== workspaceGeneration) return;
  if (jobsError.value) {
    errorMessage.value = "取消状态回读失败，请手动刷新确认";
    return;
  }
  const refreshed = jobs.value.find((row) => row.id === jobId);
  if (!refreshed) {
    errorMessage.value = "未在当前任务列表找到该任务，请手动刷新确认";
    return;
  }
  const topPub =
    refreshed.publication && typeof refreshed.publication === "object"
      ? (refreshed.publication as Record<string, unknown>)
      : null;
  const metaRaw = (refreshed.metadata as Record<string, unknown> | undefined)?.publication;
  const metaPub = metaRaw && typeof metaRaw === "object" ? (metaRaw as Record<string, unknown>) : null;
  const topState = topPub && "state" in topPub ? String(topPub.state ?? "") : "";
  const metaState = metaPub && "state" in metaPub ? String(metaPub.state ?? "") : "";
  const pub = topPub || metaPub;
  const pubState = topPub ? topState : metaState;
  const parentOwned = Boolean(pub && pub.parent_owned);
  const stateConflict = Boolean(topState && metaState && topState !== metaState);

  if (refreshed.status === "SUCCESS") {
    if (stateConflict) {
      errorMessage.value = `发布状态存在冲突（当前为 ${topState}），请手动刷新确认`;
    } else if (pubState === "PUBLISHED") {
      jobMessage.value = "任务已完成并已发布";
    } else if (pubState === "NO_CHANGES") {
      jobMessage.value = "任务已完成（无发布变更）";
    } else if (pubState === "ABORTED") {
      errorMessage.value = "任务已完成但未发布（候选未替换已发布结果）";
    } else if (parentOwned) {
      jobMessage.value = "子任务候选已完成，等待父任务整体发布";
    } else if (pubState === "PREPARING") {
      jobMessage.value = "任务已完成，候选尚未发布";
    } else {
      jobMessage.value = "任务已完成（无发布信息）";
    }
  } else if (refreshed.status === "CANCELLED") {
    jobMessage.value = "任务已取消";
  } else if (refreshed.status === "PARTIAL") {
    errorMessage.value = "任务已部分完成，无法取消";
  } else if (refreshed.status === "FAILED" || refreshed.status === "BLOCKED") {
    errorMessage.value = "任务已失败结束，无法取消";
  } else if (refreshed.execution_unconfirmed) {
    errorMessage.value = "任务执行状态待确认，暂不可取消";
  } else if (refreshed.status === "RUNNING" && refreshed.cancel_requested) {
    jobMessage.value = "已请求取消，等待当前安全点";
  } else if (refreshed.status === "RUNNING" || refreshed.status === "QUEUED") {
    if (refreshed.can_cancel === false) {
      errorMessage.value = "当前任务不可取消";
    } else {
      errorMessage.value = "任务正忙，取消请求尚未登记，请稍后手动重试";
    }
  } else {
    errorMessage.value = "任务状态已更新，请确认当前状态";
  }
}

async function requestJobCancellation(jobId: string) {
  if (cancellingJobs.value.includes(jobId)) return;
  const job = jobs.value.find((row) => row.id === jobId);
  if (!job || !window.confirm(job.status === "QUEUED" ? "确认取消排队？" :
    "确认请求安全取消？将等待当前调用结束并到达安全点，已提交数据不会清除。")) return;
  const generation = workspaceGeneration;
  cancellingJobs.value = [...cancellingJobs.value, jobId];
  errorMessage.value = "";
  jobMessage.value = "";
  try {
    const result = await cancelJob(jobId);
    if (generation !== workspaceGeneration) return;
    jobMessage.value = result.status === "CANCELLED" ? "已取消" : "已请求取消，等待当前安全点";
    await jobPoller.refreshAfterMutation();
  } catch (error) {
    if (generation === workspaceGeneration) {
      if (
        error instanceof ApiError &&
        (error.code === "JOB_CANCEL_BUSY" ||
          error.code === "JOB_CANCEL_LOCK_BUSY" ||
          error.code === "JOB_ALREADY_TERMINAL")
      ) {
        await handleCancelConflictRefresh(jobId, generation);
      } else if (error instanceof ApiError && error.code === "JOB_EXECUTION_UNCONFIRMED") {
        errorMessage.value = "任务执行状态待确认，暂不可取消";
        await jobPoller.refreshAfterMutation();
      } else {
        errorMessage.value = error instanceof Error ? error.message : "取消请求失败";
      }
    }
  } finally {
    if (generation === workspaceGeneration) {
      cancellingJobs.value = cancellingJobs.value.filter((id) => id !== jobId);
    }
  }
}

async function openRealtimeKline(row: StockPoolItem) {
  selectedKlineStock.value = row;
  await loadRealtimeKline();
}

async function loadRealtimeKline() {
  const stock = selectedKlineStock.value;
  if (!stock) return;
  klineLoading.value = true;
  klineError.value = "";
  klineData.value = null;
  try {
    klineData.value = await fetchRealtimeKline(stock.ts_code, selectedKlineDays.value);
    klineLoading.value = false;
    await nextTick();
    renderKlineChart();
  } catch (error) {
    klineError.value = error instanceof Error ? error.message : "K 线加载失败";
    klineLoading.value = false;
  }
}

async function setKlineDays(days: number) {
  selectedKlineDays.value = days;
  if (selectedKlineStock.value) {
    await loadRealtimeKline();
  }
}

function closeRealtimeKline() {
  selectedKlineStock.value = null;
  klineData.value = null;
  klineError.value = "";
  klineChart?.dispose();
  klineChart = null;
}

function renderCharts() {
  renderMarketChart();
  renderSectorChart();
  renderKlineChart();
}

function renderMarketChart() {
  if (!marketChartRef.value) return;
  marketChart ||= init(marketChartRef.value);
  const market = summary.value?.market;
  marketChart.setOption({
    color: ["#059669", "#dc2626", "#94a3b8"],
    tooltip: {
      trigger: "item",
      backgroundColor: "#ffffff",
      borderColor: "#dbe3ef",
      textStyle: { color: "#0f172a" }
    },
    legend: { bottom: 0, textStyle: { color: "#64748b" } },
    series: [
      {
        type: "pie",
        radius: ["48%", "72%"],
        center: ["50%", "46%"],
        avoidLabelOverlap: true,
        label: { show: false },
        data: [
          { name: "上涨", value: market?.up_count ?? 0 },
          { name: "下跌", value: market?.down_count ?? 0 },
          { name: "平盘", value: market?.flat_count ?? 0 }
        ]
      }
    ]
  });
}

function renderSectorChart() {
  if (!sectorChartRef.value) return;
  sectorChart ||= init(sectorChartRef.value);
  const rows = sectorHeat.value.slice(0, 10).reverse();
  sectorChart.setOption({
    color: ["#2563eb"],
    grid: { left: 92, right: 18, top: 12, bottom: 24 },
    tooltip: {
      trigger: "axis",
      backgroundColor: "#ffffff",
      borderColor: "#dbe3ef",
      textStyle: { color: "#0f172a" }
    },
    xAxis: {
      type: "value",
      max: 100,
      axisLabel: { color: "#64748b" },
      axisLine: { lineStyle: { color: "#cbd5e1" } },
      splitLine: { lineStyle: { color: "#e5eaf2" } }
    },
    yAxis: {
      type: "category",
      data: rows.map((row) => row.name || row.sector_name || `${row.sector_id}`),
      axisLabel: { color: "#334155", width: 82, overflow: "truncate" },
      axisLine: { lineStyle: { color: "#cbd5e1" } }
    },
    series: [
      {
        type: "bar",
        data: rows.map((row) => row.heat_score ?? 0),
        barWidth: 14,
        itemStyle: { borderRadius: [0, 4, 4, 0] }
      }
    ]
  });
}

function renderKlineChart() {
  if (!klineChartRef.value || !klineData.value?.rows.length) return;
  klineChart ||= init(klineChartRef.value);
  const rows = klineData.value.rows.filter(
    (row) =>
      row.open !== null && row.close !== null && row.low !== null && row.high !== null
  );
  const dates = rows.map((row) => row.trade_date);
  const candles = rows.map((row) => [row.open, row.close, row.low, row.high]);
  const closes = rows.map((row) => row.close);
  klineChart.setOption({
    color: ["#2563eb", "#0891b2", "#d97706"],
    animation: false,
    tooltip: {
      trigger: "axis",
      axisPointer: { type: "cross" },
      backgroundColor: "#ffffff",
      borderColor: "#dbe3ef",
      textStyle: { color: "#0f172a" },
      valueFormatter: (value: unknown) =>
        typeof value === "number" ? value.toFixed(2) : `${value ?? "--"}`
    },
    legend: {
      top: 0,
      data: ["K线", "MA5", "MA20", "MA60"],
      textStyle: { color: "#64748b" }
    },
    grid: { left: 56, right: 20, top: 34, bottom: 54 },
    xAxis: {
      type: "category",
      data: dates,
      boundaryGap: true,
      axisLabel: { color: "#64748b" },
      axisLine: { lineStyle: { color: "#cbd5e1" } }
    },
    yAxis: {
      type: "value",
      scale: true,
      axisLabel: { color: "#64748b" },
      splitLine: { lineStyle: { color: "#e5eaf2" } }
    },
    dataZoom: [
      { type: "inside", start: 45, end: 100 },
      {
        type: "slider",
        height: 22,
        bottom: 16,
        start: 45,
        end: 100,
        borderColor: "#dbe3ef",
        backgroundColor: "#f8fafd",
        fillerColor: "rgba(37, 99, 235, 0.14)",
        textStyle: { color: "#64748b" }
      }
    ],
    series: [
      {
        name: "K线",
        type: "candlestick",
        data: candles,
        itemStyle: {
          color: "#dc2626",
          color0: "#059669",
          borderColor: "#dc2626",
          borderColor0: "#059669"
        }
      },
      lineSeries("MA5", movingAverage(closes, 5)),
      lineSeries("MA20", movingAverage(closes, 20)),
      lineSeries("MA60", movingAverage(closes, 60))
    ]
  });
}

function handleResize() {
  marketChart?.resize();
  sectorChart?.resize();
  klineChart?.resize();
}

async function setActiveView(view: ViewKey) {
  activeView.value = view;
  await nextTick();
  renderCharts();
}

async function openAgentResearch(value: ResearchContext) {
  agentContext.value = {
    ...value,
    view: value.view || (activeView.value === "analytics" ? "analytics" : "long"),
    source_tool: value.source_tool || `ui.${activeView.value}`
  };
  researchNavigationNotice.value = "";
  await setActiveView("agent");
}

async function openResearchReport(source: ReportSourceSelection) {
  reportSource.value = source;
  await setActiveView("reports");
}

async function navigateFromAgent(target: ResearchNavigationContext) {
  researchNavigation.value = target;
  researchNavigationNotice.value = "";
  if (target.view === "analytics") {
    if (!target.run_id) {
      researchNavigationNotice.value = "该证据缺少 run_id，无法精准定位回测。";
      return;
    }
  } else if (target.view === "long") {
    const notices: string[] = [];
    if (target.ts_code) {
      if (trendPool.value.some((row) => row.ts_code === target.ts_code)) activePool.value = "trend";
      else if (rightSidePool.value.some((row) => row.ts_code === target.ts_code)) activePool.value = "right";
      else notices.push(`股票 ${target.ts_code} 不在当前长线池，无法在本页高亮。`);
      const row = currentPool.value.find((item) => item.ts_code === target.ts_code);
      if (row && target.trade_date && row.trade_date !== target.trade_date) {
        notices.push(`本页该股票日期为 ${row.trade_date}，证据日期为 ${target.trade_date}，不作为同日定位。`);
      }
    }
    if (target.sector_id) {
      const row = sectorHeat.value.find((item) => String(item.sector_id) === target.sector_id);
      if (!row) notices.push(`行业 ${target.sector_id} 不在当前行业榜，无法在本页高亮。`);
      else if (target.trade_date && row.trade_date !== target.trade_date) {
        notices.push(`本页该行业日期为 ${row.trade_date}，证据日期为 ${target.trade_date}，不作为同日定位。`);
      }
    }
    researchNavigationNotice.value = notices.join(" ");
  }
  await setActiveView(target.view);
  document.querySelector(".research-highlight")?.scrollIntoView({ block: "center", behavior: "smooth" });
}

async function shiftCalendarMonth(delta: number) {
  calendarMonth.value = shiftMonth(calendarMonth.value, delta);
  selectedCalendarDate.value = "";
  await loadCoverageCalendar();
}

function selectCalendarDay(row: DataCalendarRow | null) {
  selectedCalendarDate.value = row?.date || "";
}

function movingAverage(values: Array<RealtimeKlineRow["close"]>, windowSize: number) {
  return values.map((_, index) => {
    if (index < windowSize - 1) return null;
    const windowValues = values.slice(index + 1 - windowSize, index + 1);
    if (windowValues.some((value) => value === null)) return null;
    const numericValues = windowValues as number[];
    const sum = numericValues.reduce((total, value) => total + value, 0);
    return Number((sum / windowSize).toFixed(2));
  });
}

function lineSeries(name: string, data: Array<number | null>) {
  return {
    name,
    type: "line",
    data,
    smooth: true,
    symbol: "none",
    lineStyle: { width: 1.4 }
  };
}

window.addEventListener("resize", handleResize);

function startWorkspace() {
  if (jobPollTimer) return;
  void loadData();
  jobPollTimer = window.setInterval(() => {
    void refreshJobStatus();
  }, 5000);
  elapsedTimer = window.setInterval(() => {
    nowMs.value = Date.now();
  }, 1000);
}

function stopWorkspace() {
  workspaceGeneration++;
  cancellingJobs.value = [];
  jobsLoading.value = true;
  jobsError.value = "";
  if (jobPollTimer) window.clearInterval(jobPollTimer);
  if (elapsedTimer) window.clearInterval(elapsedTimer);
  jobPollTimer = undefined;
  elapsedTimer = undefined;
  jobPoller.reset();
}

function handleAuthenticated(user: AuthUser) {
  authUser.value = user;
  showChangePassword.value = user.must_change_password;
  if (!user.must_change_password) startWorkspace();
}

async function handleLogout() {
  try {
    await logout();
  } finally {
    stopWorkspace();
    authUser.value = null;
    showChangePassword.value = false;
  }
}

function handlePasswordChanged() {
  stopWorkspace();
  authUser.value = null;
  showChangePassword.value = false;
}

function handleAuthRequired() {
  stopWorkspace();
  authUser.value = null;
  showChangePassword.value = false;
}

function handlePasswordRequired() {
  showChangePassword.value = true;
}

onMounted(async () => {
  window.addEventListener("auth-required", handleAuthRequired);
  window.addEventListener("password-change-required", handlePasswordRequired);
  try {
    handleAuthenticated(await fetchCurrentUser());
  } catch {
    authUser.value = null;
  } finally {
    authLoading.value = false;
  }
});

onUnmounted(() => {
  stopWorkspace();
  window.removeEventListener("resize", handleResize);
  window.removeEventListener("auth-required", handleAuthRequired);
  window.removeEventListener("password-change-required", handlePasswordRequired);
  if (jobPollTimer) {
    window.clearInterval(jobPollTimer);
  }
  if (elapsedTimer) {
    window.clearInterval(elapsedTimer);
  }
});

function formatNumber(value: number | null | undefined, digits = 2) {
  if (value === null || value === undefined || Number.isNaN(value)) return "--";
  return value.toFixed(digits);
}

function formatPercent(value: number | null | undefined) {
  if (value === null || value === undefined || Number.isNaN(value)) return "--";
  return `${(value * 100).toFixed(1)}%`;
}

function formatJobElapsed(job: JobRun | null | undefined) {
  if (!job?.started_at) return "--";
  const startedAt = Date.parse(job.execution_started_at || job.started_at);
  if (Number.isNaN(startedAt)) return "--";
  const finishedAt = job.finished_at ? Date.parse(job.finished_at) : nowMs.value;
  if (Number.isNaN(finishedAt) || finishedAt < startedAt) return "--";
  return formatDuration(finishedAt - startedAt);
}

function formatDuration(durationMs: number) {
  const totalSeconds = Math.max(0, Math.floor(durationMs / 1000));
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;
  if (hours > 0) {
    return `${hours}小时${String(minutes).padStart(2, "0")}分${String(seconds).padStart(2, "0")}秒`;
  }
  if (minutes > 0) {
    return `${minutes}分${String(seconds).padStart(2, "0")}秒`;
  }
  return `${seconds}秒`;
}

function scoreTone(value: number | null | undefined) {
  if (value === null || value === undefined) return "neutral";
  if (value >= 70) return "green";
  if (value < 45) return "red";
  return "amber";
}

function reasonText(value: StockPoolItem["reason_codes"]) {
  if (!value) return "--";
  if (Array.isArray(value)) return value.join(", ");
  return Object.keys(value).join(", ");
}

function monthStartIso(month: string) {
  return `${month}-01`;
}

function monthEndIso(month: string) {
  const [year, monthNumber] = month.split("-").map(Number);
  const date = new Date(year, monthNumber, 0);
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(
    date.getDate()
  ).padStart(2, "0")}`;
}

function shiftMonth(month: string, delta: number) {
  const [year, monthNumber] = month.split("-").map(Number);
  const date = new Date(year, monthNumber - 1 + delta, 1);
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}`;
}

function buildCalendarCells(month: string, rowsByDate: Map<string, DataCalendarRow>) {
  const [year, monthNumber] = month.split("-").map(Number);
  const first = new Date(year, monthNumber - 1, 1);
  const last = new Date(year, monthNumber, 0);
  const leading = (first.getDay() + 6) % 7;
  const cells: Array<{ key: string; day: number | null; row: DataCalendarRow | null }> = [];
  for (let index = 0; index < leading; index += 1) {
    cells.push({ key: `blank-start-${index}`, day: null, row: null });
  }
  for (let day = 1; day <= last.getDate(); day += 1) {
    const key = `${month}-${String(day).padStart(2, "0")}`;
    cells.push({ key, day, row: rowsByDate.get(key) || null });
  }
  while (cells.length % 7 !== 0) {
    cells.push({ key: `blank-end-${cells.length}`, day: null, row: null });
  }
  return cells;
}

function calendarStatusLabel(status: DataCalendarRow["coverage_status"] | undefined) {
  const map: Record<DataCalendarRow["coverage_status"], string> = {
    CLOSED: "休",
    MISSING: "缺",
    RAW_ONLY: "原",
    ANALYZED: "算",
    CORE_COMPLETE: "核",
    OPPORTUNITY_COMPLETE: "全",
    DEGRADED: "差"
  };
  return status ? map[status] : "--";
}

function jobMessageText(job: JobRun) {
  const shortId = job.id.slice(0, 8);
  return `${job.submission_deduplicated ? "已存在同参数任务" : "已加入队列"}：${job.job_type} / ${job.status} / ${shortId}`;
}

function progressPct(job: JobRun | undefined) {
  if (!job) return 0;
  const value = job.metadata.progress_pct;
  if (typeof value === "number") return Math.max(0, Math.min(value, 100));
  if (typeof value === "string") return Math.max(0, Math.min(Number(value) || 0, 100));
  if (job.status === "SUCCESS") return 100;
  return 0;
}

function metadataText(job: JobRun) {
  const start = typeof job.metadata.start === "string" ? job.metadata.start : null;
  const end = typeof job.metadata.end === "string" ? job.metadata.end : null;
  const stage = typeof job.metadata.stage === "string" ? job.metadata.stage : null;
  const current =
    typeof job.metadata.current_trade_date === "string" ? job.metadata.current_trade_date : null;
  const deferredDate =
    typeof job.metadata.deferred_trade_date === "string"
      ? job.metadata.deferred_trade_date
      : null;
  const completed =
    typeof job.metadata.completed_open_days === "number" ? job.metadata.completed_open_days : null;
  const currentIndex =
    typeof job.metadata.current_open_day_index === "number"
      ? job.metadata.current_open_day_index
      : null;
  const total = typeof job.metadata.open_days === "number" ? job.metadata.open_days : null;
  const factorChunkIndex =
    typeof job.metadata.factor_chunk_index === "number" ? job.metadata.factor_chunk_index : null;
  const factorChunkCount =
    typeof job.metadata.factor_chunk_count === "number" ? job.metadata.factor_chunk_count : null;
  const factorChunkStart =
    typeof job.metadata.factor_chunk_start === "string" ? job.metadata.factor_chunk_start : null;
  const factorChunkEnd =
    typeof job.metadata.factor_chunk_end === "string" ? job.metadata.factor_chunk_end : null;
  const themeChunkIndex =
    typeof job.metadata.theme_chunk_index === "number" ? job.metadata.theme_chunk_index : null;
  const themeChunkCount =
    typeof job.metadata.theme_chunk_count === "number" ? job.metadata.theme_chunk_count : null;
  const themeChunkStart =
    typeof job.metadata.theme_chunk_start === "string" ? job.metadata.theme_chunk_start : null;
  const themeChunkEnd =
    typeof job.metadata.theme_chunk_end === "string" ? job.metadata.theme_chunk_end : null;
  const opportunityChunkIndex =
    typeof job.metadata.opportunity_chunk_index === "number"
      ? job.metadata.opportunity_chunk_index
      : null;
  const opportunityChunkCount =
    typeof job.metadata.opportunity_chunk_count === "number"
      ? job.metadata.opportunity_chunk_count
      : null;
  const opportunityChunkStart =
    typeof job.metadata.opportunity_chunk_start === "string"
      ? job.metadata.opportunity_chunk_start
      : null;
  const opportunityChunkEnd =
    typeof job.metadata.opportunity_chunk_end === "string"
      ? job.metadata.opportunity_chunk_end
      : null;
  const skippedRawDays =
    typeof job.metadata.skipped_raw_days === "number" ? job.metadata.skipped_raw_days : 0;
  const isDailyStage =
    stage === "daily" ||
    stage === "eod_deferred" ||
    Boolean(job.step?.startsWith("30 sync daily"));
  const datePart = start && end ? `${start} 到 ${end}` : job.target_trade_date || "--";
  const stagePart = stage && stage !== "daily" ? ` / ${jobStageText(job)}` : "";
  const chunkPart = factorChunkIndex !== null && factorChunkCount !== null
    ? ` / 因子分块 ${factorChunkIndex}/${factorChunkCount}`
    : themeChunkIndex !== null && themeChunkCount !== null
      ? ` / 题材分块 ${themeChunkIndex}/${themeChunkCount}`
      : opportunityChunkIndex !== null && opportunityChunkCount !== null
        ? ` / 机会池分块 ${opportunityChunkIndex}/${opportunityChunkCount}`
        : "";
  const chunkStart = factorChunkStart || themeChunkStart || opportunityChunkStart;
  const chunkEnd = factorChunkEnd || themeChunkEnd || opportunityChunkEnd;
  const chunkDatePart = chunkStart && chunkEnd ? `：${chunkStart} 到 ${chunkEnd}` : "";
  const progressPart = isDailyStage && currentIndex !== null && total !== null
    ? ` / 第 ${currentIndex}/${total} 个交易日`
    : isDailyStage && completed !== null && total !== null
      ? ` / 已完成 ${completed}/${total} 个交易日`
      : "";
  const skippedPart = isDailyStage && skippedRawDays > 0
    ? ` / 已跳过 ${skippedRawDays} 个已完整交易日`
    : "";
  const totalPart = !isDailyStage && total !== null ? ` / 覆盖 ${total} 个交易日` : "";
  const currentPart = isDailyStage && current ? ` / 当前 ${current}` : "";
  const deferredPart = stage === "eod_deferred" && deferredDate
    ? ` / 待更新 ${deferredDate}`
    : "";
  return `${datePart}${stagePart}${chunkPart}${chunkDatePart}${progressPart}${skippedPart}${totalPart}${currentPart}${deferredPart}`;
}

function jobStageText(job: JobRun) {
  const stage = typeof job.metadata.stage === "string" ? job.metadata.stage : "";
  const map: Record<string, string> = {
    starting: "准备任务",
    calendar: "同步交易日历",
    metadata: "同步基础资料",
    stock_basic: "同步股票基础信息",
    sector_metadata: "同步行业分类",
    sector_members: "同步行业成分",
    fina_indicator: "同步近两期财报指标",
    daily: "拉取交易日数据",
    validate_data: "校验存量数据",
    factors: "计算个股因子",
    market: "计算市场温度",
    sectors: "计算行业热度",
    themes: "计算题材热度",
    states: "计算趋势状态与策略信号",
    opportunities: "计算机会池",
    cross_table_quality: "校验跨表质量",
    signal_eval: "评估信号后验",
    eod_deferred: "历史数据已完成，今日 EOD 数据待更新",
    success: "任务完成"
  };
  return map[stage] || jobStepText(job);
}

function jobStepText(job: JobRun) {
  const step = job.step || "--";
  if (step.startsWith("00 start sync basic info")) return "00 准备同步基础信息";
  if (step.startsWith("00 start backfill")) return "00 准备拉取任务";
  if (step.startsWith("00 start validate data")) return "00 准备校验存量数据";
  if (step.startsWith("10 sync trade_calendar")) return "10 同步交易日历";
  if (step.startsWith("20 sync stock_basic")) return "20 同步股票基础信息";
  if (step.startsWith("25 sync sector metadata")) return "25 同步行业分类";
  if (step.startsWith("26 sync sector members")) return "26 同步行业成分";
  if (step.startsWith("30 skip existing raw")) {
    return `30 跳过已完整交易日 ${step.replace("30 skip existing raw", "").trim()}`;
  }
  if (step.startsWith("30 sync daily")) return `30 拉取交易日数据 ${step.replace("30 sync daily", "").trim()}`;
  if (step.startsWith("70 validate raw data")) {
    return `70 校验存量原始数据 ${step.replace("70 validate raw data", "").trim()}`;
  }
  if (step.startsWith("70 raw day complete")) return `70 原始数据当日校验完成 ${step.replace("70 raw day complete", "").trim()}`;
  if (step.startsWith("90 factors done")) return "90 个股因子分块完成";
  if (step.startsWith("90 factors")) return "90 计算个股因子分块";
  if (step.startsWith("90 calculate stock factors")) return "90 计算个股因子";
  if (step.startsWith("100 calculate market score")) return "100 计算市场温度";
  if (step.startsWith("110 calculate sector heat")) return "110 计算行业热度";
  if (step.startsWith("115 theme heat")) return "115 计算题材热度分块";
  if (step.startsWith("120 calculate trend states")) return "120 计算趋势状态与策略信号";
  if (step.startsWith("130 opportunities")) return "130 计算机会池分块";
  if (step.startsWith("180 validate cross table quality")) return "180 校验跨表质量";
  if (step.startsWith("175 raw sync complete; current EOD deferred")) {
    return "175 历史数据已完成，今日 EOD 数据待更新";
  }
  if (step.startsWith("180 sync basic info complete")) return "180 基础信息同步完成";
  if (step.startsWith("180 raw sync complete")) return "180 原始数据拉取完成";
  if (step.startsWith("180 mark SUCCESS")) return "180 任务完成";
  if (step.startsWith("190 evaluate signals")) return "190 评估信号后验";
  if (step.startsWith("200 signal eval complete")) return "200 信号后验完成";
  if (step.startsWith("200 recalculation complete")) return "200 重算完成";
  if (step.startsWith("200 validate data complete")) return "200 存量数据校验完成";
  return step;
}

function jobTooltip(job: JobRun) {
  const parts = [
    `类型：${jobTypeText(job.job_type)}`,
    `状态：${statusLabel(job.status)}`,
    `步骤：${jobStepText(job)}`,
    `原始步骤：${job.step || "--"}`,
    `范围：${metadataText(job)}`,
    `耗时：${formatJobElapsed(job)}`
  ];
  if (job.error_message) {
    parts.push(`错误：${job.error_message}`);
  }
  return parts.join("\n");
}

function jobTypeText(jobType: string) {
  const map: Record<string, string> = {
    sync_basic: "基础信息",
    backfill: "原始数据",
    recalculate: "补算",
    validate_data: "校验",
    daily: "日更"
  };
  return map[jobType] || jobType;
}

function rowCountHint(job: JobRun) {
  const stage = typeof job.metadata.stage === "string" ? job.metadata.stage : "";
  if (stage === "factors" && typeof job.metadata.factor_chunk_index === "number") {
    return "当前因子分块完成后更新行数";
  }
  if (stage === "themes" && typeof job.metadata.theme_chunk_index === "number") {
    return "当前题材分块完成后更新行数";
  }
  if (
    stage === "opportunities" &&
    typeof job.metadata.opportunity_chunk_index === "number"
  ) {
    return "当前机会池分块完成后更新行数";
  }
  if (stage === "daily" && job.metadata.current_day_action === "skip") {
    return "该交易日原始数据已完整，已跳过重复拉取";
  }
  if (
    [
      "factors",
      "market",
      "sectors",
      "themes",
      "states",
      "opportunities",
      "cross_table_quality",
      "signal_eval"
    ].includes(stage)
  ) {
    return "当前计算阶段完成后更新行数";
  }
  return "";
}

function clampCoveragePage() {
  coveragePage.value = Math.min(Math.max(coveragePage.value, 1), coverageTotalPages.value);
}

function setCoveragePage(page: number) {
  coveragePage.value = Math.min(Math.max(page, 1), coverageTotalPages.value);
}

function toggleDataPanel(panel: DataPanelKey) {
  collapsedDataPanels.value[panel] = !collapsedDataPanels.value[panel];
}

function statusLabel(status: string) {
  const map: Record<string, string> = {
    QUEUED: "排队中",
    RUNNING: "运行中",
    SUCCESS: "已完成",
    FAILED: "失败",
    PARTIAL: "部分完成",
    CANCELLED: "已取消", BLOCKED: "依赖阻塞"
  };
  return map[status] || status;
}
</script>

<template>
  <main v-if="authLoading" class="auth-shell"><div class="auth-loading">正在确认登录状态</div></main>
  <LoginView v-else-if="!authUser" @authenticated="handleAuthenticated" />
  <ChangePasswordView
    v-else-if="showChangePassword"
    :username="authUser.username"
    :required="authUser.must_change_password"
    @changed="handlePasswordChanged"
    @cancel="showChangePassword = false"
  />
  <main v-else class="workspace-shell">
    <aside class="side-nav">
      <div class="brand-block">
        <div class="brand-logo" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
            <polygon points="12 2 21 7 21 17 12 22 3 17 3 7 12 2" />
            <polyline points="3.3 7 12 12 20.7 7" />
            <line x1="12" y1="22" x2="12" y2="12" />
          </svg>
        </div>
        <div class="brand-copy">
          <div class="brand-title-row">
            <h1>空间</h1>
            <span class="brand-ver">QUANT</span>
          </div>
          <p>A 股机会研究工作台</p>
        </div>
      </div>

      <nav class="nav-menu" aria-label="功能目录">
        <button
          v-for="item in navItems"
          :key="item.key"
          class="nav-button"
          :class="[`nav-key-${item.key}`, { active: activeView === item.key }]"
          type="button"
          @click="setActiveView(item.key)"
        >
          <span class="nav-icon" aria-hidden="true">
            <svg v-if="item.key === 'overview'" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="7" rx="1.5" /><rect x="14" y="3" width="7" height="7" rx="1.5" /><rect x="14" y="14" width="7" height="7" rx="1.5" /><rect x="3" y="14" width="7" height="7" rx="1.5" /></svg>
            <svg v-else-if="item.key === 'data'" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3" /><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5" /><path d="M3 12c0 1.66 4 3 9 3s9-1.34 9-3" /></svg>
            <svg v-else-if="item.key === 'long'" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 7 13.5 15.5 8.5 10.5 2 17" /><polyline points="16 7 22 7 22 13" /></svg>
            <svg v-else-if="item.key === 'short'" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2" /></svg>
            <svg v-else-if="item.key === 'analytics'" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18" /><path d="M7 16l4-5 4 3 5-7" /></svg>
            <svg v-else-if="item.key === 'agent'" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l1.8 4.6L18.5 9l-4.7 1.4L12 15l-1.8-4.6L5.5 9l4.7-1.4L12 3z" /><path d="M19 15l.9 2.1L22 18l-2.1.9L19 21l-.9-2.1L16 18l2.1-.9L19 15z" /></svg>
            <svg v-else-if="item.key === 'reports'" viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" /><polyline points="14 2 14 8 20 8" /><line x1="16" y1="13" x2="8" y2="13" /><line x1="16" y1="17" x2="8" y2="17" /></svg>
            <svg v-else viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="7" width="20" height="14" rx="2" /><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2" /><line x1="12" y1="12" x2="12" y2="16" /><line x1="10" y1="14" x2="14" y2="14" /></svg>
          </span>
          <span class="nav-text">
            <span class="nav-label">{{ item.label }}</span>
            <small>{{ item.description }}</small>
          </span>
        </button>
      </nav>

      <div class="side-telemetry">
        <div class="data-badges">
          <span><b>RAW</b>{{ status?.latest_raw_date || "--" }}</span>
          <span><b>FAC</b>{{ status?.latest_factor_date || "--" }}</span>
        </div>
        <div class="nav-footer">
          <span>状态日期</span>
          <strong>{{ status?.latest_state_date || "--" }}</strong>
        </div>
      </div>
    </aside>

    <section class="content-shell">
      <header class="topbar">
        <div class="page-heading">
          <div class="heading-inline">
            <h2>{{ activeNav?.label || "总览" }}</h2>
            <span class="heading-sep" aria-hidden="true">/</span>
            <p>{{ activeNav?.description || "市场状态与后验表现" }}</p>
          </div>
        </div>
        <div class="topbar-actions">
          <div class="topbar-status-pills" aria-label="数据水位">
            <span class="status-chip"><i class="dot dot-cyan"></i>RAW <b>{{ status?.latest_raw_date || "--" }}</b></span>
            <span class="status-chip"><i class="dot dot-green"></i>FAC <b>{{ status?.latest_factor_date || "--" }}</b></span>
          </div>
          <button class="refresh-button" :disabled="loading" @click="loadData">
            <svg class="btn-icon" :class="{ spin: loading }" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
              <polyline points="23 4 23 10 17 10" /><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10" />
            </svg>
            {{ loading ? "刷新中" : "刷新" }}
          </button>
          <UserMenu
            :username="authUser.username"
            @change-password="showChangePassword = true"
            @logout="handleLogout"
          />
        </div>
      </header>

      <div v-if="errorMessage" class="error-strip">{{ errorMessage }}</div>
      <div v-if="jobMessage" class="success-strip">{{ jobMessage }}</div>
      <div v-if="researchNavigationNotice" class="navigation-strip" role="status">{{ researchNavigationNotice }}</div>

      <section v-show="activeView === 'overview'" class="view-stack">
        <div class="overview-mode-switch" role="tablist" aria-label="总览视图">
          <button type="button" role="tab" :aria-selected="overviewMode === 'market'"
            :class="{ selected: overviewMode === 'market' }" @click="overviewMode = 'market'">市场</button>
          <button type="button" role="tab" :aria-selected="overviewMode === 'research'"
            :class="{ selected: overviewMode === 'research' }" @click="overviewMode = 'research'">研究</button>
        </div>
        <template v-if="overviewMode === 'market'">
        <DashboardView
          :metrics="metrics"
          :market-regime="summary?.market?.regime || 'NO_DATA'"
          :sector-count="sectorHeat.length"
        >
          <template #market>
            <div ref="marketChartRef" class="chart"></div>
          </template>
          <template #sector>
            <div v-if="sectorHeat.length" ref="sectorChartRef" class="chart"></div>
            <div v-else class="empty-chart">暂无行业热度数据</div>
          </template>
          <template #research>
            <ResearchSummary :stats="researchStats" :format-percent="formatPercent" />
          </template>
        </DashboardView>
        <section class="discovery-grid">
          <SectorHeatPanel
            title="热门行业"
            subtitle="申万一级行业"
            :rows="sectorHeat.slice(0, 15)"
            :format-number="formatNumber"
            @research="openAgentResearch"
          />
          <ThemeHeatTable
            :rows="themeHeat"
            :format-number="formatNumber"
            @select="openThemeDetail"
          />
        </section>
        <section class="discovery-grid">
          <OpportunityTable
            title="左侧反转"
            kind="left"
            :rows="leftOpportunities"
            :format-number="formatNumber"
          />
          <OpportunityTable
            title="新右侧确认"
            kind="right"
            :rows="rightOpportunities"
            :format-number="formatNumber"
          />
        </section>
        <OpportunityTable
          title="趋势强股"
          kind="trend"
          :rows="trendOpportunities"
          :format-number="formatNumber"
        />
        </template>
        <ResearchLab v-else />
      </section>

      <section v-show="activeView === 'data'" class="view-stack">
        <section class="runtime-strip" aria-label="运行状态" title="服务状态来自最近整页刷新；实时任务心跳以下方队列为准">
          <div><span>Backend / 数据库</span><strong>{{ runtime?.services?.backend?.status || "--" }} / {{ runtime?.services?.database?.status || "--" }}</strong></div>
          <div><span>Worker / Scheduler</span><strong>{{ runtime?.services?.worker?.status || "--" }} / {{ runtime?.services?.scheduler?.status || "--" }}</strong></div>
          <div><span>当前任务</span><strong>{{ activeJob?.step || (jobsLoading || jobsError ? "待确认" : "无") }}</strong></div>
          <div><span>数据排队 / 运行</span><strong>{{ jobsLoading || jobsError ? "待确认" : `${queuedDataCount} / ${runningDataCount}` }}</strong></div>
          <div><span>Raw / 分析 / 机会</span><strong>{{ runtime?.latest_raw_date || "--" }} / {{ runtime?.latest_analysis_date || "--" }} / {{ runtime?.latest_opportunity_date || "--" }}</strong></div>
        </section>
        <p v-if="runtime?.scheduler_compensation?.pending_count" class="job-error" role="alert">
          调度待处理 {{ runtime.scheduler_compensation.pending_count }} 项（最近整页刷新快照）：
          <span v-for="item in runtime.scheduler_compensation.items" :key="`${item.kind}/${item.target_date}`">
            {{ item.target_date }} / {{ item.kind }} / {{ item.error_code || item.state }}；
          </span>
          已登记补偿的计划会限速重试；需人工处理的计划不会自动解锁。可刷新查看最新告警。
        </p>
        <article class="panel action-panel" :class="{ collapsed: collapsedDataPanels.recalc }">
          <div class="panel-title coverage-title">
            <div>
              <h2>
                <button
                  class="panel-title-button"
                  type="button"
                  :aria-expanded="!collapsedDataPanels.recalc"
                  @click="toggleDataPanel('recalc')"
                >
                  <span class="collapse-icon" aria-hidden="true"></span>
                  <span>补算因子与股票池</span>
                </button>
              </h2>
              <span>原始行情补充后，用这里重新计算分析结果</span>
            </div>
            <form class="coverage-actions" @submit.prevent="submitRecalculation">
              <label>
                <span>开始</span>
                <input v-model="recalcStart" type="date" />
              </label>
              <label>
                <span>结束</span>
                <input v-model="recalcEnd" type="date" />
              </label>
              <label class="checkbox-label">
                <input v-model="recalcEvaluateSignals" type="checkbox" />
                <span>评估信号</span>
              </label>
              <button class="primary-button" type="submit" :disabled="submittingRecalculation">
                {{ submittingRecalculation ? "提交中" : "开始补算" }}
              </button>
            </form>
          </div>
          <div v-show="!collapsedDataPanels.recalc" class="panel-collapsible">
            <div class="recalc-flow">
              <span><i>01</i>因子</span>
              <span><i>02</i>市场</span>
              <span><i>03</i>行业</span>
              <span><i>04</i>状态</span>
              <span><i>05</i>信号</span>
            </div>
          </div>
        </article>

        <JobCenter
          v-model:backfill-start="backfillStart"
          v-model:backfill-end="backfillEnd"
          :collapsed="collapsedDataPanels.tasks"
          :submitting-basic-info="submittingBasicInfo"
          :submitting-ingestion="submittingIngestion"
          :active-job="activeJob"
          :jobs="latestJobs"
          :cancelling-jobs="cancellingJobs"
          :loading="jobsLoading"
          :load-error="jobsError"
          :status-label="statusLabel"
          :progress-pct="progressPct"
          :job-step-text="jobStepText"
          :metadata-text="metadataText"
          :format-job-elapsed="formatJobElapsed"
          :row-count-hint="rowCountHint"
          :job-tooltip="jobTooltip"
          :job-type-text="jobTypeText"
          @toggle="toggleDataPanel('tasks')"
          @sync-basic="submitBasicInfo"
          @submit-backfill="submitBackfill"
          @cancel="requestJobCancellation"
        />

        <DataQuality
          v-model:page-size="coveragePageSize"
          :collapsed="collapsedDataPanels.coverage"
          :summary="calendarSummary"
          :month-title="calendarMonthTitle"
          :cells="calendarCells"
          :selected-date="selectedCalendarDate"
          :selected-row="selectedCalendarRow"
          :page-rows="pagedDataCoverage"
          :total-rows="dataCoverage.length"
          :page="coveragePage"
          :page-sizes="coveragePageSizeOptions"
          :total-pages="coverageTotalPages"
          :page-start="coveragePageStart"
          :page-end="coveragePageEnd"
          :status-label="calendarStatusLabel"
          @toggle="toggleDataPanel('coverage')"
          @previous-month="shiftCalendarMonth(-1)"
          @next-month="shiftCalendarMonth(1)"
          @select-date="selectCalendarDay"
          @set-page="setCoveragePage"
        />
      </section>

      <section v-show="activeView === 'long'" class="view-stack">
        <StockPool
          title="长线股票池"
          :subtitle="activePool === 'quality' ? 'V2-C 技术质量 + 严格 PIT 财报精选' : undefined"
          :rows="currentPool"
          :show-quality-columns="activePool === 'quality'"
          empty-text="暂无符合条件的股票"
          :format-number="formatNumber"
          :reason-text="reasonText"
          :highlight-ts-code="researchNavigation?.view === 'long' ? researchNavigation.ts_code : undefined"
          :highlight-trade-date="researchNavigation?.view === 'long' ? researchNavigation.trade_date : undefined"
          @select="openRealtimeKline"
          @research="openAgentResearch"
        >
          <template #actions>
            <div class="segmented">
              <button :class="{ active: activePool === 'quality' }" @click="activePool = 'quality'">
                V2精选 ({{ longQualityPool.length }})
              </button>
              <button :class="{ active: activePool === 'right' }" @click="activePool = 'right'">
                右侧
              </button>
              <button :class="{ active: activePool === 'trend' }" @click="activePool = 'trend'">
                趋势
              </button>
            </div>
          </template>
        </StockPool>
        <LongMonitorPanel
          :rows="longMonitorRows"
          :format-number="formatNumber"
          @select="openRealtimeKline"
          @research="openAgentResearch"
        />
        <SectorHeatPanel
          title="长线行业"
          subtitle="按热度排序"
          :rows="researchNavigation?.sector_id ? sectorHeat : sectorHeat.slice(0, 20)"
          :format-number="formatNumber"
          :highlight-sector-id="researchNavigation?.view === 'long' ? researchNavigation.sector_id : undefined"
          :highlight-trade-date="researchNavigation?.view === 'long' ? researchNavigation.trade_date : undefined"
          @research="openAgentResearch"
        />
      </section>

      <section v-show="activeView === 'short'" class="view-stack">
        <section class="dashboard-grid short-grid">
          <StockPool
            title="短线风险池"
            subtitle="衰退 / 破位观察"
            :rows="decayPool"
            warning
            empty-text="暂无短线风险股票"
            :format-number="formatNumber"
            :reason-text="reasonText"
            :highlight-ts-code="researchNavigation?.view === 'long' ? researchNavigation.ts_code : undefined"
            :highlight-trade-date="researchNavigation?.view === 'long' ? researchNavigation.trade_date : undefined"
            @select="openRealtimeKline"
            @research="openAgentResearch"
          />

          <article class="panel">
            <div class="panel-title">
              <h2>信号计数</h2>
              <span>{{ summary?.trade_date || "--" }}</span>
            </div>
            <div class="signal-list">
              <div v-for="row in summary?.signal_counts || []" :key="row.signal_type">
                <span>{{ row.signal_type }}</span>
                <strong>{{ row.count }}</strong>
              </div>
              <div v-if="!(summary?.signal_counts || []).length" class="empty-block compact-empty">
                暂无策略信号
              </div>
            </div>
          </article>

          <SectorHeatPanel
            title="短线行业动量"
            subtitle="按 Heat Momentum 3 排序"
            :rows="shortSectorRows"
            momentum
            :format-number="formatNumber"
            :highlight-sector-id="researchNavigation?.view === 'long' ? researchNavigation.sector_id : undefined"
            :highlight-trade-date="researchNavigation?.view === 'long' ? researchNavigation.trade_date : undefined"
            @research="openAgentResearch"
          />
        </section>
      </section>

      <section v-show="activeView === 'analytics'" class="view-stack">
        <BacktestAnalyticsView :initial-run-id="researchNavigation?.view === 'analytics' ? researchNavigation.run_id : agentContext?.run_id" :navigation="researchNavigation?.view === 'analytics' ? researchNavigation : null" @research="openAgentResearch" />
      </section>

      <section v-show="activeView === 'agent'" class="view-stack">
        <AgentResearchWorkbench :key="authUser.username" :owner-id="authUser.username" :visible="activeView === 'agent'" :initial-context="agentContext" @navigate="navigateFromAgent" @create-report="openResearchReport" />
      </section>

      <section v-show="activeView === 'reports'" class="view-stack">
        <AgentResearchReports :initial-source="reportSource" @navigate="navigateFromAgent" />
      </section>

      <section v-show="activeView === 'paper'" class="view-stack">
        <DecisionPaperWorkbench :key="authUser.username" :owner-id="authUser.username" :visible="activeView === 'paper'" />
      </section>

      <section v-show="activeView === 'walk_forward'" class="view-stack">
        <WalkForwardEvidenceView :navigation="researchNavigation" @back="setActiveView('agent')" />
      </section>
    </section>

    <div v-if="selectedKlineStock" class="modal-backdrop" @click.self="closeRealtimeKline">
      <section class="kline-modal" role="dialog" aria-modal="true" :aria-label="klineTitle">
        <header class="kline-header">
          <div>
            <span>实时 K 线</span>
            <h2>{{ klineTitle }}</h2>
          </div>
          <div class="kline-actions">
            <div class="segmented">
              <button
                v-for="days in klineDayOptions"
                :key="days"
                type="button"
                :class="{ active: selectedKlineDays === days }"
                @click="setKlineDays(days)"
              >
                {{ days }}日
              </button>
            </div>
            <button class="ghost-button" type="button" :disabled="klineLoading" @click="loadRealtimeKline">
              {{ klineLoading ? "加载中" : "刷新" }}
            </button>
            <button class="icon-button" type="button" aria-label="关闭" @click="closeRealtimeKline">
              ×
            </button>
          </div>
        </header>
        <div class="kline-meta">
          <span>{{ klineData?.start || "--" }} 到 {{ klineData?.end || "--" }}</span>
          <span>{{ klineData?.rows.length || 0 }} 个交易日</span>
          <span>{{ klineData?.source || "tushare" }} / 不入库</span>
        </div>
        <div v-if="klineError" class="empty-block kline-error">{{ klineError }}</div>
        <div v-else-if="klineLoading" class="empty-block">加载中</div>
        <div v-else-if="klineData?.rows.length" ref="klineChartRef" class="kline-chart"></div>
        <div v-else class="empty-block">暂无 K 线数据</div>
      </section>
    </div>
    <ThemeDetail
      v-if="selectedTheme"
      :data="themeOverview"
      :loading="themeDetailLoading"
      @close="closeThemeDetail"
    />
  </main>
</template>
