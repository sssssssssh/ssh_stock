import type {
  ApiEnvelope,
  DataCalendarRow,
  DataCoverageRow,
  DashboardSummary,
  JobRun,
  LongMonitorItem,
  OpportunityItem,
  RealtimeKlineResponse,
  ResearchStats,
  SectorHeat,
  StockPoolItem,
  SystemStatus,
  SystemRuntime,
  ThemeHeat,
  ThemeOverview
} from "../types";

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api/v1";

export class ApiError extends Error {
  constructor(
    public readonly code: string,
    public readonly status: number,
    public readonly detail: Record<string, unknown> | null = null
  ) {
    super(code);
  }
}

export type ApiPage<T, M = Record<string, unknown>> = { data: T; meta: M };

async function requestEnvelope<T, M = Record<string, unknown>>(
  path: string,
  init?: RequestInit
): Promise<ApiEnvelope<T, M>> {
  const response = await fetch(`${API_BASE_URL}${path}`, { ...init, credentials: "include" });
  const body = (await response.json().catch(() => null)) as
    | ApiEnvelope<T, M>
    | { detail?: string | { code?: string } }
    | null;
  if (!response.ok) {
    const detail = body && "detail" in body ? body.detail : null;
    const code = typeof detail === "object" && detail ? detail.code : null;
    if (response.status === 401) window.dispatchEvent(new Event("auth-required"));
    if (response.status === 403 && code === "PASSWORD_CHANGE_REQUIRED") {
      window.dispatchEvent(new Event("password-change-required"));
    }
    const message = code || (typeof detail === "string" ? detail : `HTTP ${response.status}`);
    throw new ApiError(
      message,
      response.status,
      typeof detail === "object" && detail ? detail : null
    );
  }
  if (!body || !("code" in body) || body.code !== 0) {
    throw new Error((body && "message" in body && body.message) || "API_ERROR");
  }
  return body;
}

export async function request<T>(path: string, init?: RequestInit): Promise<T> {
  return (await requestEnvelope<T>(path, init)).data;
}

export async function requestPage<T, M = Record<string, unknown>>(
  path: string,
  init?: RequestInit
): Promise<ApiPage<T, M>> {
  const body = await requestEnvelope<T, M>(path, init);
  return { data: body.data, meta: body.meta };
}

export function fetchSystemStatus(): Promise<SystemStatus> {
  return request<SystemStatus>("/system/status");
}

export function fetchSystemRuntime(): Promise<SystemRuntime> {
  return request<SystemRuntime>("/system/runtime");
}

export function fetchDashboardSummary(): Promise<DashboardSummary> {
  return request<DashboardSummary>("/dashboard/summary");
}

export function fetchDataCoverage(signal?: AbortSignal): Promise<DataCoverageRow[]> {
  return request<DataCoverageRow[]>("/system/data-coverage", { signal });
}

export function fetchDataCalendar(start: string, end: string, signal?: AbortSignal): Promise<DataCalendarRow[]> {
  return request<DataCalendarRow[]>(`/system/data-calendar?start=${start}&end=${end}`, { signal });
}

export async function fetchJobs(signal?: AbortSignal): Promise<JobRun[]> {
  const [history, queue] = await Promise.all([
    request<JobRun[]>("/jobs?limit=30", { signal }),
    request<{ running: JobRun[]; queued: JobRun[] }>("/jobs/queue", { signal })
  ]);
  // Active jobs come from the complete server queue, not a history page.
  const rows = new Map(history.map((job) => [job.id, job]));
  for (const job of [...queue.running, ...queue.queued]) rows.set(job.id, job);
  return [...rows.values()];
}

export function cancelJob(jobId: string): Promise<JobRun> {
  return request<JobRun>(`/jobs/${encodeURIComponent(jobId)}/cancel`, { method: "POST" });
}

async function createJob(path: string, init: RequestInit): Promise<JobRun> {
  const result = await requestEnvelope<JobRun>(path, init);
  return result.meta?.deduplicated === undefined ? result.data : {
    ...result.data, submission_deduplicated: Boolean(result.meta.deduplicated)
  };
}

export function fetchRightSidePool(): Promise<StockPoolItem[]> {
  return request<StockPoolItem[]>("/stocks/right-side?limit=80");
}

export function fetchTrendPool(): Promise<StockPoolItem[]> {
  return request<StockPoolItem[]>("/stocks/trends?states=S4,S5&limit=80");
}

export function fetchLongQualityPool(): Promise<StockPoolItem[]> {
  return request<StockPoolItem[]>("/stocks/long-quality?limit=80");
}

export function fetchLongQualityMonitor(): Promise<LongMonitorItem[]> {
  return request<LongMonitorItem[]>("/stocks/long-quality/monitor?lookback_days=40&limit=120");
}

export function fetchThemeHeat(): Promise<ThemeHeat[]> {
  return request<ThemeHeat[]>("/themes?limit=30");
}

export function fetchLeftReversal(): Promise<OpportunityItem[]> {
  return request<OpportunityItem[]>("/opportunities/left-reversal?limit=50");
}

export function fetchOpportunityRightSide(): Promise<OpportunityItem[]> {
  return request<OpportunityItem[]>("/opportunities/right-side?new_only=true&limit=50");
}

export function fetchOpportunityTrends(): Promise<OpportunityItem[]> {
  return request<OpportunityItem[]>("/opportunities/trends?limit=80");
}

export function fetchThemeOverview(themeCode: string): Promise<ThemeOverview> {
  return request<ThemeOverview>(`/themes/${encodeURIComponent(themeCode)}/overview`);
}

export function fetchDecayPool(): Promise<StockPoolItem[]> {
  return request<StockPoolItem[]>("/stocks/decay?limit=80");
}

export function fetchSectorHeat(): Promise<SectorHeat[]> {
  return request<SectorHeat[]>("/sectors/heat?limit=50");
}

export function fetchRealtimeKline(tsCode: string, days = 180): Promise<RealtimeKlineResponse> {
  return request<RealtimeKlineResponse>(
    `/stocks/${encodeURIComponent(tsCode)}/realtime-kline?days=${days}`
  );
}

export function fetchResearchStats(): Promise<ResearchStats> {
  return request<ResearchStats>("/research/signals/stats?signal_type=RIGHT_SIDE_NEW");
}

export function enqueueBackfillJob(payload: {
  start: string;
  end: string;
}): Promise<JobRun> {
  return createJob("/jobs/backfill", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function enqueueSyncBasicJob(): Promise<JobRun> {
  return createJob("/jobs/sync-basic", {
    method: "POST",
    headers: { "Content-Type": "application/json" }
  });
}

export function enqueueRecalculateJob(payload: {
  start: string;
  end: string;
  evaluate_signals?: boolean;
}): Promise<JobRun> {
  return createJob("/jobs/recalculate", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}

export function enqueueDailyJob(payload: { trade_date: string }): Promise<JobRun> {
  return createJob("/jobs/daily", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
}
