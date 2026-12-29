<script setup lang="ts">
import { computed, ref } from "vue";
import type { LongMonitorAction, LongMonitorItem, StockPoolItem } from "../types";
import type { ResearchContext } from "../services/agent";

const props = defineProps<{
  rows: LongMonitorItem[];
  formatNumber: (value: number | null | undefined, digits?: number) => string;
}>();

defineEmits<{
  select: [row: StockPoolItem];
  research: [context: ResearchContext];
}>();

type FilterKey = "ALL" | LongMonitorAction;
const activeFilter = ref<FilterKey>("ALL");

const counts = computed(() => {
  const c = { ALL: props.rows.length, NEW: 0, HOLD: 0, WARN: 0, EXIT: 0 };
  for (const row of props.rows) {
    c[row.action_status] += 1;
  }
  return c;
});

const filteredRows = computed(() => {
  if (activeFilter.value === "ALL") return props.rows;
  return props.rows.filter((row) => row.action_status === activeFilter.value);
});

function actionLabel(status: LongMonitorAction): string {
  if (status === "NEW") return "新入池";
  if (status === "HOLD") return "趋势持有";
  if (status === "WARN") return "预警观察";
  return "建议移出";
}

function signedPct(val: number | null | undefined): string {
  if (val === null || val === undefined || Number.isNaN(val)) return "--";
  const sign = val > 0 ? "+" : "";
  return `${sign}${val.toFixed(1)}%`;
}
</script>

<template>
  <article class="panel wide">
    <div class="panel-title">
      <div>
        <h2>长线趋势跟踪与移出预警</h2>
        <span>追踪近 40 个交易日 V2-C 入池标的：跌破 MA20 预警，跌破 MA60 / 转 S6 / 业绩转负建议移出</span>
      </div>
      <div class="segmented monitor-filters">
        <button :class="{ active: activeFilter === 'ALL' }" @click="activeFilter = 'ALL'">
          全部 ({{ counts.ALL }})
        </button>
        <button :class="{ active: activeFilter === 'NEW' }" @click="activeFilter = 'NEW'">
          新入池 ({{ counts.NEW }})
        </button>
        <button :class="{ active: activeFilter === 'HOLD' }" @click="activeFilter = 'HOLD'">
          持有 ({{ counts.HOLD }})
        </button>
        <button :class="{ active: activeFilter === 'WARN' }" @click="activeFilter = 'WARN'">
          预警 ({{ counts.WARN }})
        </button>
        <button :class="{ active: activeFilter === 'EXIT' }" @click="activeFilter = 'EXIT'">
          移出 ({{ counts.EXIT }})
        </button>
      </div>
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>信号</th>
            <th>代码</th>
            <th>名称</th>
            <th>状态</th>
            <th>入池日</th>
            <th>持有</th>
            <th>区间收益</th>
            <th>MA20偏离</th>
            <th>MA60偏离</th>
            <th>RPS120</th>
            <th>操作提示</th>
            <th>研究</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in filteredRows" :key="`${row.ts_code}-${row.entry_date}`">
            <td>
              <span class="action-badge" :class="`action-${row.action_status.toLowerCase()}`">
                {{ actionLabel(row.action_status) }}
              </span>
            </td>
            <td>
              <button class="stock-code-button" type="button" @click="$emit('select', row)">
                {{ row.ts_code }}
              </button>
            </td>
            <td class="stock-name-cell">{{ row.name || "--" }}</td>
            <td>
              <span class="state-pill" :class="{ warning: row.state === 'S6' }">{{ row.state }}</span>
            </td>
            <td>{{ row.entry_date }}</td>
            <td>{{ row.holding_days }}天</td>
            <td :class="{ 'ret-up': (row.return_pct ?? 0) > 0, 'ret-down': (row.return_pct ?? 0) < 0 }">
              {{ signedPct(row.return_pct) }}
            </td>
            <td :class="{ 'ret-down': (row.ma20_gap_pct ?? 0) < 0 }">
              {{ signedPct(row.ma20_gap_pct) }}
            </td>
            <td :class="{ 'ret-down': (row.ma60_gap_pct ?? 0) < 0 }">
              {{ signedPct(row.ma60_gap_pct) }}
            </td>
            <td>{{ formatNumber(row.rps120, 1) }}</td>
            <td class="reason-cell">{{ row.action_reason }}</td>
            <td>
              <button
                class="stock-code-button research-jump-btn"
                type="button"
                title="带入智能研究"
                @click="$emit('research', { view: 'long', ts_code: row.ts_code, trade_date: row.trade_date, source_tool: 'ui.long_monitor' })"
              >
                ↗
              </button>
            </td>
          </tr>
          <tr v-if="!filteredRows.length">
            <td colspan="12" class="empty-cell">当前筛选下暂无长线跟踪标的</td>
          </tr>
        </tbody>
      </table>
    </div>
  </article>
</template>

<style scoped>
.action-badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}
.action-new { background: #dcfce7; color: #15803d; }
.action-hold { background: #dbeafe; color: #1d4ed8; }
.action-warn { background: #fef3c7; color: #b45309; }
.action-exit { background: #fee2e2; color: #b91c1c; }
.ret-up { color: #dc2626; font-weight: 600; }
.ret-down { color: #16a34a; font-weight: 600; }
.monitor-filters { flex-wrap: wrap; }
</style>
