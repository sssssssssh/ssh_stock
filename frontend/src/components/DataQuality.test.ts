import { mount } from "@vue/test-utils";
import { describe, expect, it } from "vitest";
import DataQuality from "./DataQuality.vue";
import type { DataCalendarRow } from "../types";

const ALL_STATUSES: DataCalendarRow["coverage_status"][] = [
  "CLOSED",
  "MISSING",
  "RAW_ONLY",
  "ANALYZED",
  "CORE_COMPLETE",
  "OPPORTUNITY_COMPLETE",
  "DEGRADED"
];

const STATUS_LABELS: Record<DataCalendarRow["coverage_status"], string> = {
  CLOSED: "休",
  MISSING: "缺",
  RAW_ONLY: "原",
  ANALYZED: "算",
  CORE_COMPLETE: "核",
  OPPORTUNITY_COMPLETE: "全",
  DEGRADED: "差"
};

function makeCalendarRow(
  date: string,
  coverage_status: DataCalendarRow["coverage_status"]
): DataCalendarRow {
  return {
    date,
    is_open: coverage_status !== "CLOSED",
    coverage_status,
    stock_daily_rows: 100,
    daily_basic_rows: 100,
    adj_factor_rows: 100,
    index_daily_rows: 10,
    factor_rows: 100,
    market_rows: 1,
    sector_factor_rows: 20,
    state_rows: 100,
    signal_rows: 5,
    signal_eval_rows: 5,
    theme_daily_rows: 10,
    theme_factor_rows: 10,
    opportunity_rows: 5
  };
}

describe("DataQuality calendar status classes", () => {
  it("renders lowercase coverage_status classes for every status including opportunity_complete and core_complete", () => {
    const cells = ALL_STATUSES.map((status, idx) => ({
      key: `2026-09-0${idx + 1}`,
      day: idx + 1,
      row: makeCalendarRow(`2026-09-0${idx + 1}`, status)
    }));

    const wrapper = mount(DataQuality, {
      props: {
        collapsed: false,
        summary: { open: 6, pulled: 6, analyzed: 3 },
        monthTitle: "2026 年 9 月",
        cells,
        selectedDate: "",
        selectedRow: null,
        pageRows: [],
        totalRows: 0,
        page: 1,
        pageSize: 20,
        pageSizes: [20, 50],
        totalPages: 1,
        pageStart: 0,
        pageEnd: 0,
        statusLabel: (status) => (status ? STATUS_LABELS[status] : "--")
      }
    });

    const buttons = wrapper.findAll("button.calendar-day");
    expect(buttons).toHaveLength(ALL_STATUSES.length);
    for (const [idx, status] of ALL_STATUSES.entries()) {
      expect(buttons[idx].classes()).toContain(status.toLowerCase());
      expect(buttons[idx].find("strong").text()).toBe(STATUS_LABELS[status]);
    }
  });

  it("defines explicit CSS rules for every DataCalendarRow coverage_status", async () => {
    const fsModuleName = "node:fs";
    const { readFileSync } = (await import(/* @vite-ignore */ fsModuleName)) as {
      readFileSync: (path: string, encoding: string) => string;
    };
    const styleCss = readFileSync("src/style.css", "utf-8");
    const darkQuantCss = readFileSync("src/theme-dark-quant.css", "utf-8");
    for (const status of ALL_STATUSES) {
      const cls = status.toLowerCase();
      expect(styleCss).toContain(`.calendar-day.${cls}`);
      expect(styleCss).toContain(`.calendar-day.${cls} strong`);
      expect(darkQuantCss).toContain(`.calendar-day.${cls}`);
      expect(darkQuantCss).toContain(`.calendar-day.${cls} strong`);
    }
  });
});
