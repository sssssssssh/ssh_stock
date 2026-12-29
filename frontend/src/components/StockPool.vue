<script setup lang="ts">
import type { StockPoolItem } from "../types";
import type { ResearchContext } from "../services/agent";

defineProps<{
  title: string;
  subtitle?: string;
  rows: StockPoolItem[];
  highlightTsCode?: string;
  highlightTradeDate?: string;
  warning?: boolean;
  showQualityColumns?: boolean;
  emptyText: string;
  formatNumber: (value: number | null | undefined, digits?: number) => string;
  reasonText: (value: StockPoolItem["reason_codes"]) => string;
}>();

defineEmits<{
  select: [row: StockPoolItem];
  research: [context: ResearchContext];
}>();
</script>

<template>
  <article class="panel wide">
    <div class="panel-title">
      <h2>{{ title }}</h2>
      <span v-if="subtitle">{{ subtitle }}</span>
      <slot name="actions" />
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>代码</th><th>名称</th><th>状态</th>
            <template v-if="showQualityColumns">
              <th>RPS120</th><th>MA20乖离%</th><th>扣非ROE%</th><th>净利同比%</th><th>营收同比%</th><th>PE(TTM)</th><th>PB</th>
            </template>
            <template v-else>
              <th>机会</th><th>右侧</th><th>趋势</th>
            </template>
            <th>行业</th><th>原因</th><th>研究</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="row in rows" :key="`${row.ts_code}-${row.trade_date}`" :class="{ 'research-highlight': row.ts_code === highlightTsCode && (!highlightTradeDate || row.trade_date === highlightTradeDate) }">
            <td>
              <button class="stock-code-button" type="button" @click="$emit('select', row)">
                {{ row.ts_code }}
              </button>
            </td>
            <td class="stock-name-cell">{{ row.name || "--" }}</td>
            <td><span class="state-pill" :class="{ warning }">{{ row.state }}</span></td>
            <template v-if="showQualityColumns">
              <td class="score-cell">
                <div class="score-inline">
                  <span>{{ formatNumber(row.rps120, 1) }}</span>
                  <div class="score-bar score-bar-green"><i :style="{ width: `${Math.max(0, Math.min(Number(row.rps120 ?? 0), 100))}%` }"></i></div>
                </div>
              </td>
              <td>{{ formatNumber(row.ma20_extension_pct, 1) }}%</td>
              <td>{{ formatNumber(row.roe_dt, 1) }}%</td>
              <td>{{ formatNumber(row.netprofit_yoy, 1) }}%</td>
              <td>{{ formatNumber(row.or_yoy, 1) }}%</td>
              <td>{{ formatNumber(row.pe_ttm, 1) }}</td>
              <td>{{ formatNumber(row.pb, 2) }}</td>
            </template>
            <template v-else>
              <td class="score-cell">
                <div class="score-inline">
                  <span>{{ formatNumber(row.opportunity_score, 1) }}</span>
                  <div class="score-bar"><i :style="{ width: `${Math.max(0, Math.min(Number(row.opportunity_score ?? 0), 100))}%` }"></i></div>
                </div>
              </td>
              <td class="score-cell">
                <div class="score-inline">
                  <span>{{ formatNumber(row.right_side_score, 1) }}</span>
                  <div class="score-bar score-bar-cyan"><i :style="{ width: `${Math.max(0, Math.min(Number(row.right_side_score ?? 0), 100))}%` }"></i></div>
                </div>
              </td>
              <td class="score-cell">
                <div class="score-inline">
                  <span>{{ formatNumber(row.trend_score, 1) }}</span>
                  <div class="score-bar score-bar-green"><i :style="{ width: `${Math.max(0, Math.min(Number(row.trend_score ?? 0), 100))}%` }"></i></div>
                </div>
              </td>
            </template>
            <td class="sector-tag-cell">{{ row.sector_name || row.industry || "--" }}</td>
            <td class="reason-cell">{{ reasonText(row.reason_codes) }}</td>
            <td><button class="stock-code-button research-jump-btn" type="button" title="带入智能研究" @click="$emit('research', { view: 'long', ts_code: row.ts_code, trade_date: row.trade_date, source_tool: 'ui.stock_pool' })">↗</button></td>
          </tr>
          <tr v-if="!rows.length"><td :colspan="showQualityColumns ? 13 : 9" class="empty-cell">{{ emptyText }}</td></tr>
        </tbody>
      </table>
    </div>
  </article>
</template>

<style scoped>
.research-highlight { background: #fff7d6; box-shadow: inset 3px 0 #d97706; }
</style>
