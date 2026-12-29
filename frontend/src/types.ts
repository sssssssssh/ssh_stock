export type ApiEnvelope<T, M = Record<string, unknown>> = {
  code: number;
  message: string;
  data: T;
  meta: M;
};

export type BacktestRun = {
  id: string;
  name: string | null;
  account_mode: string;
  status: string;
  start_date: string;
  end_date: string;
  initial_cash: string;
  benchmark_code: string;
  created_at: string;
};

export type AnalyticsIdentity = {
  run_id: string;
  performance_id: string;
  risk_id: string;
  trade_id: string;
  period_id: string | null;
};

export type AnalyticsSummary = {
  schema_version: "analytics_read_v1";
  identity: AnalyticsIdentity;
  backtest: {
    name: string | null;
    status: string;
    start_date: string;
    end_date: string;
    initial_cash: string;
    benchmark_code: string;
  };
  performance: {
    cumulative_return: string;
    annualized_return: string;
    max_drawdown: string;
    max_drawdown_peak_date: string | null;
    max_drawdown_trough_date: string | null;
    max_drawdown_recovery_date: string | null;
    trade_days: number;
  };
  risk: {
    benchmark_code: string;
    benchmark_cumulative_return: string;
    benchmark_annualized_return: string;
    excess_cumulative_return: string;
    strategy_annualized_volatility: string | null;
    sharpe_ratio: string | null;
    sortino_ratio: string | null;
    calmar_ratio: string | null;
    tracking_error: string | null;
    information_ratio: string | null;
    alpha_annualized: string | null;
    beta: string | null;
    correlation: string | null;
  };
  trade: {
    total_turnover: string;
    annualized_turnover: string;
    traded_gross_amount: string;
    cash_fee_total: string;
    slippage_cost_total: string;
    total_execution_cost: string;
    total_cost_to_initial_capital: string;
    closed_episode_count: number;
    open_episode_count: number;
    win_rate: string | null;
    profit_factor: string | null;
    payoff_ratio: string | null;
    average_holding_trade_days: string | null;
    median_holding_trade_days: string | null;
    closed_realized_pnl: string;
  };
  warnings: string[];
  source_versions: Record<string, string>;
};

export type AnalyticsPeriod = {
  period_id: string;
  run_id: string;
  performance_id: string;
  risk_id: string;
  trade_id: string;
  period_type: "MONTH" | "YEAR";
  period_key: string;
  period_start_date: string;
  period_end_date: string;
  trade_days: number;
  strategy_return: string;
  benchmark_return: string;
  relative_return: string;
  return_spread: string;
  period_turnover: string;
  traded_gross_amount: string;
  commission: string;
  stamp_tax: string;
  transfer_fee: string;
  cash_fee_total: string;
  slippage_cost: string;
  total_execution_cost: string;
  closed_episode_count: number;
  win_count: number;
  loss_count: number;
  breakeven_count: number;
  win_rate: string | null;
  closed_realized_pnl: string;
};

export type PerformanceDaily = {
  trade_date: string;
  nav: string;
  drawdown: string;
};

export type RiskDaily = {
  trade_date: string;
  benchmark_nav: string;
};

export type AnalyticsSeries = {
  trade_date: string;
  strategy_nav: string;
  strategy_daily_return: string;
  strategy_cumulative_return: string;
  drawdown: string;
  benchmark_nav: string;
  benchmark_daily_return: string;
  active_return: string;
};

export type AnalyticsSeriesMeta = AnalyticsIdentity & {
  limit: number;
  offset: number;
  total: number;
};

export type TradeEpisodeMeta = {
  trade_id: string;
  performance_id: string;
  limit: number;
  offset: number;
  total: number;
};

export type TradeEpisode = {
  ts_code: string;
  episode_no: number;
  status: "OPEN" | "CLOSED";
  classification: "WIN" | "LOSS" | "BREAKEVEN" | null;
  entry_date: string;
  exit_date: string | null;
  holding_trade_days: number;
  realized_pnl: string;
  unrealized_pnl_end: string;
  episode_return: string | null;
  total_execution_cost: string;
};

export type AuthUser = {
  username: string;
  must_change_password: boolean;
};

export type SystemStatus = {
  latest_trade_date: string | null;
  latest_raw_date: string | null;
  latest_factor_date: string | null;
  latest_market_date: string | null;
  latest_sector_factor_date: string | null;
  latest_state_date: string | null;
  latest_signal_date: string | null;
  latest_signal_eval_date: string | null;
  latest_theme_daily_date: string | null;
  latest_theme_factor_date: string | null;
  latest_opportunity_date: string | null;
  latest_theme_member_snapshot: string | null;
};

export type SystemRuntime = {
  scheduler_compensation?: { pending_count: number; truncated: boolean; items: {
    kind: string; target_date: string; state: string; error_code: string | null;
    next_attempt_at: string;
  }[] };
  latest_job_heartbeat: string | null;
  worker_heartbeat: string | null;
  active_job: { id: string; job_type: string; step: string | null; started_at: string | null } | null;
  queued_count: number;
  running_count: number;
  services: Record<"backend" | "worker" | "scheduler" | "database", {
    status: "UP" | "STALE" | "DOWN";
    heartbeat_at: string | null;
    instance_id?: string | null;
  }>;
  scheduler_cron: { daily: string; basic_info: string; research: string };
  latest_raw_date: string | null;
  latest_analysis_date: string | null;
  latest_opportunity_date: string | null;
};

export type DataCoverageRow = {
  trade_date: string;
  stock_daily_rows: number;
  daily_basic_rows: number;
  adj_factor_rows: number;
  index_daily_rows: number;
  factor_rows: number;
  market_rows: number;
  sector_factor_rows: number;
  state_rows: number;
  signal_rows: number;
  signal_eval_rows: number;
  theme_daily_rows: number;
  theme_factor_rows: number;
  opportunity_rows: number;
  quality_status?: string | null;
};

export type DataCalendarRow = {
  date: string;
  is_open: boolean | null;
  coverage_status:
    | "CLOSED"
    | "MISSING"
    | "RAW_ONLY"
    | "ANALYZED"
    | "CORE_COMPLETE"
    | "OPPORTUNITY_COMPLETE"
    | "DEGRADED";
  stock_daily_rows: number;
  daily_basic_rows: number;
  adj_factor_rows: number;
  index_daily_rows: number;
  factor_rows: number;
  market_rows: number;
  sector_factor_rows: number;
  state_rows: number;
  signal_rows: number;
  signal_eval_rows: number;
  theme_daily_rows: number;
  theme_factor_rows: number;
  opportunity_rows: number;
  quality_status?: string | null;
};

export type JobRun = {
  publication?: { state: string; identity: string; published_at?: string | null;
    parent_owned?: boolean };
  id: string;
  job_type: string;
  target_trade_date: string | null;
  started_at: string | null;
  finished_at: string | null;
  heartbeat_at?: string | null;
  worker_id?: string | null;
  heartbeat_stale?: boolean;
  execution_unconfirmed?: boolean;
  cancel_requested?: boolean;
  execution_started_at?: string | null;
  cancel_requested_at?: string | null;
  last_progress_at?: string | null;
  queue_position?: number;
  can_cancel?: boolean;
  depends_on_job_id?: string | null;
  parent_job_id?: string | null;
  dependency_status?: string;
  progress_stalled?: boolean;
  cancel_delayed?: boolean;
  submission_deduplicated?: boolean;
  status: string;
  step: string | null;
  row_count: number;
  error_message: string | null;
  metadata: Record<string, unknown>;
};

export type MarketSummary = {
  trade_date: string;
  market_score: number | null;
  regime: string | null;
  breadth20: number | null;
  breadth60: number | null;
  up_count: number | null;
  down_count: number | null;
  flat_count: number | null;
  up_rate: number | null;
  new_high20_count: number | null;
  new_low20_count: number | null;
  total_amount: number | null;
  amount_ratio20: number | null;
};

export type StateCount = {
  state: string;
  count: number;
};

export type SignalCount = {
  signal_type: string;
  count: number;
};

export type SectorHeat = {
  trade_date: string;
  sector_id: number;
  name?: string;
  sector_name?: string;
  level: string | null;
  heat_score: number | null;
  heat_rank: number | null;
  rank_change: number | null;
  lifecycle: string | null;
  member_count: number | null;
  eligible_member_count: number | null;
  return5?: number | null;
  return20?: number | null;
  up_rate?: number | null;
  heat_momentum1?: number | null;
  heat_momentum3?: number | null;
};

export type StockPoolItem = {
  trade_date: string;
  ts_code: string;
  name: string | null;
  industry: string | null;
  state: string;
  previous_state: string | null;
  state_day_count: number | null;
  is_new_state: boolean;
  right_side_score: number | null;
  trend_score: number | null;
  opportunity_score: number | null;
  primary_sector_id: number | null;
  sector_name: string | null;
  sector_heat: number | null;
  market_score: number | null;
  fast_transition: boolean;
  reason_codes: string[] | Record<string, unknown> | null;
  rps120?: number | null;
  ma20_extension_pct?: number | null;
  amount_ratio20?: number | null;
  turnover_rate_f?: number | null;
  roe_dt?: number | null;
  netprofit_yoy?: number | null;
  or_yoy?: number | null;
  debt_to_assets?: number | null;
  ocfps?: number | null;
  fina_end_date?: string | null;
  pe_ttm?: number | null;
  pb?: number | null;
  total_mv_yi?: number | null;
};

export type LongMonitorAction = "NEW" | "HOLD" | "WARN" | "EXIT";

export type LongMonitorItem = StockPoolItem & {
  entry_date: string;
  holding_days: number;
  return_pct: number | null;
  ma20_gap_pct: number | null;
  ma60_gap_pct: number | null;
  action_status: LongMonitorAction;
  action_reason: string;
};

export type RealtimeKlineRow = {
  ts_code: string;
  trade_date: string;
  open: number | null;
  high: number | null;
  low: number | null;
  close: number | null;
  pre_close: number | null;
  change: number | null;
  pct_chg: number | null;
  vol: number | null;
  amount: number | null;
};

export type RealtimeKlineResponse = {
  stock: {
    ts_code: string;
    name?: string | null;
  } & Record<string, unknown>;
  source: string;
  stored: boolean;
  days: number;
  start: string;
  end: string;
  rows: RealtimeKlineRow[];
};

export type DashboardSummary = {
  trade_date: string | null;
  market: MarketSummary | null;
  state_counts: StateCount[];
  signal_counts: SignalCount[];
  sector_heat_top: SectorHeat[];
  industry_heat_top: SectorHeat[];
  theme_heat_top: ThemeHeat[];
  left_reversal_top: OpportunityItem[];
  right_side_new: OpportunityItem[];
  trend_leaders: OpportunityItem[];
};

export type ThemeHeat = {
  trade_date: string;
  theme_code: string;
  name: string;
  heat_score: number | null;
  heat_rank: number | null;
  heat_momentum3: number | null;
  rank_change: number | null;
  lifecycle: string | null;
  return1: number | null;
  return5: number | null;
  moneyflow_score: number | null;
  net_amount: number | null;
  limit_up_count: number | null;
  continuous_limit_count: number | null;
  breadth20: number | null;
  rps60_median: number | null;
  data_coverage: number | null;
  member_count?: number | null;
  eligible_member_count?: number | null;
};

export type OpportunityItem = {
  trade_date: string;
  ts_code: string;
  name: string | null;
  state: string;
  previous_state: string | null;
  left_reversal_score: number | null;
  left_reversal_new: boolean;
  right_side_score: number | null;
  trend_score: number | null;
  trend_rank_score: number | null;
  position_score: number | null;
  extension_risk: string | null;
  market_score: number | null;
  industry_name: string | null;
  industry_heat: number | null;
  primary_theme_code: string | null;
  primary_theme_name: string | null;
  primary_theme_heat: number | null;
  context_score: number | null;
  opportunity_stage: string;
  opportunity_score: number | null;
  rps20?: number | null;
  rps60?: number | null;
  rps120?: number | null;
  rps20_delta5?: number | null;
  ma20_slope5?: number | null;
  higher_low?: boolean | null;
  reason_codes: Record<string, unknown> | null;
};

export type ThemeOverview = {
  theme: Record<string, unknown>;
  factor: ThemeHeat | null;
  history: ThemeHeat[];
  member_distribution: Array<{ stage: string; count: number }>;
  top_members: Record<string, OpportunityItem[]>;
  member_context: {
    member_context_available: boolean;
    member_context_mode: "INTERVAL" | "SNAPSHOT" | "INTERVAL_SNAPSHOT" | "UNAVAILABLE";
    member_context_coverage: number | null;
    source_snapshot_date: string | null;
  };
  member_snapshot: {
    member_snapshot_date: string | null;
    member_snapshot_status: string | null;
    member_snapshot_coverage: number | null;
    member_snapshot_mode: "FULL" | "PARTIAL" | null;
  };
};

export type ResearchStats = {
  signal_type: string;
  algo_version: string;
  count: number;
  avg_ret5: number | null;
  avg_ret10: number | null;
  avg_ret20: number | null;
  avg_ret60: number | null;
  win_rate5: number | null;
  win_rate10: number | null;
  win_rate20: number | null;
  win_rate60: number | null;
  avg_mfe20: number | null;
  avg_mae20: number | null;
  latest_evaluated_until_date: string | null;
};

export type ResearchStatus = {
  research_version: string;
  research_config_hash: string;
  benchmark_code: string;
  latest_opportunity_eval_base_date: string | null;
  latest_theme_eval_base_date: string | null;
  latest_transition_eval_base_date: string | null;
  latest_evaluated_market_date: string | null;
  opportunity_eval_rows: number;
  theme_eval_rows: number;
  transition_eval_rows: number;
  mature5_rows: number;
  mature20_rows: number;
  mature60_rows: number;
};

export type ResearchHorizonStats = {
  horizon: number;
  event_count: number;
  mature_count: number;
  entry_executable_count: number;
  exit_executable_count: number;
  return_sample_count: number;
  mark_sample_count: number;
  delayed_exit_sample_count: number;
  net_return_sample_count: number;
  net_delayed_exit_sample_count: number;
  excess_sample_count: number;
  avg_return: number | null;
  median_return: number | null;
  p25_return: number | null;
  p75_return: number | null;
  win_rate: number | null;
  avg_benchmark_return: number | null;
  avg_excess_return: number | null;
  median_excess_return: number | null;
  excess_win_rate: number | null;
  avg_mark_return: number | null;
  median_mark_return: number | null;
  mark_win_rate: number | null;
  avg_delayed_exit_return: number | null;
  median_delayed_exit_return: number | null;
  delayed_exit_win_rate: number | null;
  avg_net_return: number | null;
  avg_net_delayed_exit_return: number | null;
  avg_exit_delay_days: number | null;
  delayed_exit_count: number;
  delayed_exit_rate: number | null;
  avg_positive_exit_delay_days: number | null;
  final_exit_success_count: number;
  final_exit_success_rate: number | null;
  final_exit_completed_count: number;
  final_exit_unresolved_count: number;
  unresolved_exit_rate: number | null;
  final_exit_pending_count: number;
  pending_exit_rate: number | null;
  final_exit_data_incomplete_count: number;
  data_incomplete_exit_rate: number | null;
  non_executable_rate: number | null;
  avg_mfe20: number | null;
  avg_mae20: number | null;
  sample_warning: boolean;
  return_sample_warning: boolean;
  mark_sample_warning: boolean;
  delayed_exit_sample_warning: boolean;
};

export type ResearchBucketRow = {
  group: string;
  event_count: number;
  horizons: ResearchHorizonStats[];
};

export type LeftThresholdRow = ResearchBucketRow & {
  reached_s3_20: number | null;
  reached_s4plus_20: number | null;
  reached_s5_20: number | null;
  avg_days_to_s3: number | null;
  avg_days_to_s4plus: number | null;
  avg_days_to_s5: number | null;
  hit_s0_20: number | null;
  hit_s6_20: number | null;
};

export type RightTransitionStats = LeftThresholdRow & {
  fell_below_s3_20: number | null;
};

export type TrendTopNRow = ResearchBucketRow;
export type PositionStatsRow = ResearchBucketRow;
export type ThemeTopNRow = ResearchBucketRow;
export type ThemeLifecycleRow = ResearchBucketRow;
