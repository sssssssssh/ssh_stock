from dataclasses import dataclass
from datetime import date
from typing import Any

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class PositionConfig:
    ma20_extended: float = 0.15
    ma20_extreme: float = 0.20
    amount_overheat: float = 2.5
    amount_extreme: float = 3.0


@dataclass(frozen=True)
class OpportunityConfig:
    left_weights: dict[str, float]
    trend_weights: dict[str, float]
    left_watch: float
    left_strong: float
    position: PositionConfig = PositionConfig()
    left_structure_weight: float = 0.80
    left_context_weight: float = 0.20
    trend_quality_weight: float = 0.70
    trend_position_weight: float = 0.30
    right_score_weight: float = 0.75
    right_context_weight: float = 0.15
    right_market_weight: float = 0.10

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> "OpportunityConfig":
        left = value.get("left_reversal", {})
        position = value.get("position", {})
        opportunity = value.get("opportunity", {})
        right_side = value.get("right_side", {})
        return cls(
            left_weights={key: float(weight) for key, weight in left.get("weights", {}).items()},
            trend_weights={
                key: float(weight)
                for key, weight in value.get("trend_pool", {}).get("weights", {}).items()
            },
            left_watch=float(left.get("watch_score", 60)),
            left_strong=float(left.get("strong_score", 75)),
            position=PositionConfig(
                ma20_extended=float(position.get("ma20_extended", 0.15)),
                ma20_extreme=float(position.get("ma20_extreme", 0.20)),
                amount_overheat=float(position.get("amount_overheat", 2.5)),
                amount_extreme=float(position.get("amount_extreme", 3.0)),
            ),
            left_structure_weight=float(opportunity.get("left_structure_weight", 0.80)),
            left_context_weight=float(opportunity.get("left_context_weight", 0.20)),
            trend_quality_weight=float(opportunity.get("trend_quality_weight", 0.70)),
            trend_position_weight=float(opportunity.get("trend_position_weight", 0.30)),
            right_score_weight=float(right_side.get("right_score_weight", 0.75)),
            right_context_weight=float(right_side.get("context_weight", 0.15)),
            right_market_weight=float(right_side.get("market_weight", 0.10)),
        )


def calculate_opportunities(
    factors: pd.DataFrame,
    states: pd.DataFrame,
    market: pd.DataFrame,
    sector_members: pd.DataFrame,
    sector_factors: pd.DataFrame,
    themes: pd.DataFrame,
    theme_members: pd.DataFrame,
    theme_factors: pd.DataFrame,
    start: date,
    end: date,
    algo_version: str,
    config: OpportunityConfig,
    market_trade_dates: list[date] | None = None,
    optimize_latency: bool = False,
) -> pd.DataFrame:
    if states.empty or factors.empty:
        return pd.DataFrame()
    values = _prepare_factor_context(factors, optimize_latency=optimize_latency)
    state_values = states.copy()
    state_values["trade_date"] = pd.to_datetime(state_values["trade_date"]).dt.date
    values = values.merge(state_values, on=["trade_date", "ts_code"], how="inner")
    for column in ("right_side_score", "trend_score"):
        values[column] = values[column].map(_number).astype(float)
    if not market.empty:
        market = market.copy()
        market["trade_date"] = pd.to_datetime(market["trade_date"]).dt.date
        values = values.merge(market[["trade_date", "market_score"]], on="trade_date", how="left")
    else:
        values["market_score"] = np.nan

    open_dates = market_trade_dates or sorted(factors["trade_date"].unique())
    values = _left_scores(values, config, open_dates, optimize_latency=optimize_latency)
    columns = [
        "trade_date",
        "ts_code",
        "algo_version",
        "state",
        "previous_state",
        "state_day_count",
        "left_reversal_score",
        "left_reversal_new",
        "right_side_score",
        "trend_score",
        "trend_rank_score",
        "position_score",
        "extension_risk",
        "market_score",
        "industry_sector_id",
        "industry_heat",
        "industry_lifecycle",
        "primary_theme_code",
        "primary_theme_name",
        "primary_theme_heat",
        "primary_theme_lifecycle",
        "hot_theme_count",
        "context_score",
        "opportunity_stage",
        "opportunity_score",
        "reason_codes",
    ]
    if optimize_latency:
        values = values[(values["trade_date"] >= start) & (values["trade_date"] <= end)].copy()
        if values.empty:
            return pd.DataFrame(columns=columns)
    values = _industry_context(values, sector_members, sector_factors)
    values = _theme_context(values, themes, theme_members, theme_factors)
    values["context_score"] = _weighted_available(
        values,
        {"industry_heat": 0.40, "primary_theme_heat": 0.60},
    )
    values["trend_rank_score"] = _weighted_available(
        values,
        {
            "trend_score": config.trend_weights.get("trend_score", 0.55),
            "rps60": config.trend_weights.get("rps60", 0.20),
            "rps120": config.trend_weights.get("rps120", 0.10),
            "context_score": config.trend_weights.get("context", 0.10),
            "market_score": config.trend_weights.get("market", 0.05),
        },
    ).where(values["state"].isin(["S4", "S5"]))
    values["position_score"] = _position_score(values, config.position).where(
        values["state"].isin(["S4", "S5"])
    )
    values["extension_risk"] = values.apply(
        lambda row: _extension_risk(row, config.position), axis=1
    )
    values["opportunity_stage"] = values.apply(lambda row: _stage(row, config), axis=1)
    values["opportunity_score"] = values.apply(
        lambda row: _opportunity_score(row, config), axis=1
    )
    values["reason_codes"] = values.apply(_reason_codes, axis=1)
    values["algo_version"] = algo_version

    output = (
        values
        if optimize_latency
        else values[(values["trade_date"] >= start) & (values["trade_date"] <= end)].copy()
    )
    return output[columns].replace({np.nan: None, np.inf: None, -np.inf: None})


def _prepare_factor_context(
    factors: pd.DataFrame, *, optimize_latency: bool = False
) -> pd.DataFrame:
    values = factors.copy()
    boolean_columns = {"eligible", "higher_low", "cross_above_ma20", "cross_above_ma60"}
    numeric_columns = {
        "adj_close", "ma20", "ma60", "return20", "ma20_slope5", "atr20_pct",
        "amount_ratio20", "higher_low_pct", "drawdown_high60", "rps20", "rps60",
        "rps120", "rps20_delta5", "rps60_delta5",
    }
    for column in numeric_columns & set(values):
        values[column] = values[column].map(_number).astype(float)
    for column in boolean_columns & set(values):
        values[column] = values[column].map(_truth).astype(bool)
    values["trade_date"] = pd.to_datetime(values["trade_date"]).dt.date
    values = values.sort_values(["ts_code", "trade_date"])
    grouped = values.groupby("ts_code", group_keys=False)
    values["return20_lag5"] = grouped["return20"].shift(5)
    values["ma20_slope_prev"] = grouped["ma20_slope5"].shift(1)
    values["left_previous"] = np.nan
    if optimize_latency:
        values["atr_percentile60"] = grouped["atr20_pct"].transform(
            lambda series: series.rolling(60, min_periods=10).rank(pct=True, method="average")
        )
    else:
        values["atr_percentile60"] = grouped["atr20_pct"].transform(
            lambda series: series.rolling(60, min_periods=10).apply(
                lambda window: pd.Series(window).rank(pct=True).iloc[-1], raw=False
            )
        )
    for column in ("rps20_delta5", "rps60_delta5"):
        values[f"{column}_rank"] = values.groupby("trade_date")[column].rank(pct=True) * 100
    return values


def _left_scores(
    values: pd.DataFrame,
    config: OpportunityConfig,
    market_trade_dates: list[date],
    *,
    optimize_latency: bool = False,
) -> pd.DataFrame:
    values = values.sort_values(["ts_code", "trade_date"]).copy()
    eligible = values["eligible"].fillna(False) & values["state"].isin(["S1", "S2"])
    if optimize_latency:
        n = len(values)

        def _fcol(name: str) -> np.ndarray:
            if name not in values.columns:
                return np.full(n, np.nan, dtype=float)
            return values[name].to_numpy(dtype=float, copy=False)

        def _bcol(name: str) -> np.ndarray:
            if name not in values.columns:
                return np.zeros(n, dtype=bool)
            return values[name].fillna(False).to_numpy(dtype=bool, copy=False)

        dd = _fcol("drawdown_high60")
        ret20 = _fcol("return20")
        ret20_lag = _fcol("return20_lag5")
        slope = _fcol("ma20_slope5")
        slope_prev = _fcol("ma20_slope_prev")
        hl = _bcol("higher_low")
        hl_pct = _fcol("higher_low_pct")
        c60 = _bcol("cross_above_ma60")
        c20 = _bcol("cross_above_ma20")
        close = _fcol("adj_close")
        ma20 = _fcol("ma20")
        ratio = _fcol("amount_ratio20")
        with np.errstate(divide="ignore", invalid="ignore"):
            base_dd = np.select(
                [dd > -0.05, dd > -0.08, dd >= -0.30, dd >= -0.45],
                [30.0, 60.0, 100.0, 80.0],
                default=40.0,
            )
            bonus = np.where(
                ret20 > ret20_lag,
                np.minimum(20.0, np.maximum(5.0, (ret20 - ret20_lag) * 200.0)),
                0.0,
            )
            values["stabilization"] = np.where(
                ~np.isnan(dd), np.minimum(100.0, base_dd + bonus), 0.0
            )
            values["ma20_turn"] = np.select(
                [
                    np.isnan(slope),
                    (~np.isnan(slope_prev)) & (slope_prev < 0) & (slope >= 0),
                    slope > 0,
                    (~np.isnan(slope_prev)) & (slope > slope_prev) & (slope >= -0.01),
                ],
                [0.0, 100.0, 75.0, 80.0],
                default=np.maximum(0.0, 30.0 + slope * 1000.0),
            )
            values["higher_low_score"] = np.where(
                hl,
                np.where((~np.isnan(hl_pct)) & (hl_pct >= 0.05), 100.0, 80.0),
                np.where((~np.isnan(hl_pct)) & (hl_pct >= -0.02), 40.0, 0.0),
            )
            bad_ma = np.isnan(close) | np.isnan(ma20) | (ma20 == 0.0)
            dist = np.where(bad_ma, np.nan, close / ma20 - 1.0)
            values["price_recovery"] = np.select(
                [c60, c20, bad_ma, dist > 0, dist >= -0.03],
                [100.0, 85.0, 0.0, 70.0, 55.0],
                default=20.0,
            )
            values["volume_structure"] = np.select(
                [
                    np.isnan(ratio),
                    c20 & (ratio >= 1.0) & (ratio <= 1.8),
                    (ratio >= 0.6) & (ratio <= 1.0),
                    ratio > 2.5,
                ],
                [0.0, 100.0, 80.0, 40.0],
                default=60.0,
            )
    else:
        values["stabilization"] = values.apply(_stabilization, axis=1)
        values["ma20_turn"] = values.apply(_ma20_turn, axis=1)
        values["higher_low_score"] = values.apply(_higher_low, axis=1)
        values["price_recovery"] = values.apply(_price_recovery, axis=1)
        values["volume_structure"] = values.apply(_volume_structure, axis=1)
    values["rps_recovery"] = (
        0.50 * values["rps20"].fillna(0)
        + 0.30 * values["rps20_delta5_rank"].fillna(0)
        + 0.20 * values["rps60_delta5_rank"].fillna(0)
    )
    values["volatility_contraction"] = values["atr_percentile60"].map(_atr_score)
    component_map = {
        "stabilization": "stabilization",
        "ma20_turn": "ma20_turn",
        "higher_low": "higher_low_score",
        "rps_recovery": "rps_recovery",
        "price_recovery": "price_recovery",
        "volatility_contraction": "volatility_contraction",
        "volume_structure": "volume_structure",
    }
    score = pd.Series(0.0, index=values.index)
    for name, column in component_map.items():
        score += values[column].fillna(0) * config.left_weights.get(name, 0)
    values["left_reversal_score"] = score.clip(0, 100).where(eligible)
    previous_dates = {
        trade_date: market_trade_dates[index - 1]
        for index, trade_date in enumerate(market_trade_dates)
        if index > 0
    }
    grouped = values.groupby("ts_code")
    previous_date = grouped["trade_date"].shift(1)
    previous_state = grouped["state"].shift(1)
    previous_score = grouped["left_reversal_score"].shift(1)
    values["left_reversal_new"] = (
        eligible
        & (values["left_reversal_score"] >= config.left_strong)
        & previous_date.eq(values["trade_date"].map(previous_dates))
        & (
            ~previous_state.isin(["S1", "S2"])
            | (previous_score < config.left_strong)
        )
    )
    return values


def _stabilization(row: pd.Series) -> float:
    drawdown = _number(row.get("drawdown_high60"))
    if pd.isna(drawdown):
        return 0
    score = (
        30
        if drawdown > -0.05
        else 60
        if drawdown > -0.08
        else 100
        if drawdown >= -0.30
        else 80
        if drawdown >= -0.45
        else 40
    )
    current, previous = _number(row.get("return20")), _number(row.get("return20_lag5"))
    if current > previous:
        score += min(20, max(5, (current - previous) * 200))
    return min(100, score)


def _ma20_turn(row: pd.Series) -> float:
    current, previous = _number(row.get("ma20_slope5")), _number(row.get("ma20_slope_prev"))
    if pd.isna(current):
        return 0
    if not pd.isna(previous) and previous < 0 <= current:
        return 100
    if current > 0:
        return 75
    if not pd.isna(previous) and current > previous and current >= -0.01:
        return 80
    return max(0, 30 + current * 1000)


def _higher_low(row: pd.Series) -> float:
    pct = _number(row.get("higher_low_pct"))
    if _truth(row.get("higher_low")):
        return 100 if not pd.isna(pct) and pct >= 0.05 else 80
    return 40 if not pd.isna(pct) and pct >= -0.02 else 0


def _price_recovery(row: pd.Series) -> float:
    if _truth(row.get("cross_above_ma60")):
        return 100
    if _truth(row.get("cross_above_ma20")):
        return 85
    close, ma20 = _number(row.get("adj_close")), _number(row.get("ma20"))
    if pd.isna(close) or pd.isna(ma20) or not ma20:
        return 0
    distance = close / ma20 - 1
    if distance > 0:
        return 70
    return 55 if distance >= -0.03 else 20


def _atr_score(percentile: float | None) -> float:
    percentile = _number(percentile)
    if percentile is None or pd.isna(percentile):
        return 0
    return (
        100
        if percentile <= 0.30
        else 80
        if percentile <= 0.50
        else 50
        if percentile <= 0.70
        else 20
    )


def _volume_structure(row: pd.Series) -> float:
    ratio = _number(row.get("amount_ratio20"))
    if pd.isna(ratio):
        return 0
    if _truth(row.get("cross_above_ma20")) and 1 <= ratio <= 1.8:
        return 100
    if 0.6 <= ratio <= 1:
        return 80
    if ratio > 2.5:
        return 40
    return 60


def _industry_context(
    values: pd.DataFrame, members: pd.DataFrame, factors: pd.DataFrame
) -> pd.DataFrame:
    result = values.copy()
    result[["industry_sector_id", "industry_heat"]] = np.nan
    result["industry_lifecycle"] = pd.Series(None, index=result.index, dtype=object)
    if members.empty or factors.empty:
        return result
    member_values = members.copy()
    member_values["valid_from"] = pd.to_datetime(member_values["valid_from"]).dt.date
    member_values["valid_to"] = pd.to_datetime(member_values["valid_to"], errors="coerce").dt.date
    factor_values = factors.copy()
    factor_values["trade_date"] = pd.to_datetime(factor_values["trade_date"]).dt.date
    left = result[["trade_date", "ts_code"]].copy()
    left["_row_id"] = range(len(left))
    candidates = left.merge(member_values, on="ts_code", how="left")
    candidates = candidates[
        (candidates["valid_from"] <= candidates["trade_date"])
        & (
            candidates["valid_to"].isna()
            | (candidates["valid_to"] >= candidates["trade_date"])
        )
    ].merge(
        factor_values[["trade_date", "sector_id", "heat_score", "lifecycle"]],
        on=["trade_date", "sector_id"],
        how="inner",
    )
    if candidates.empty:
        return result
    top = (
        candidates.sort_values(
            ["_row_id", "heat_score", "sector_id"],
            ascending=[True, False, True],
        )
        .drop_duplicates("_row_id")
        .set_index("_row_id")
    )
    positions = top.index.to_numpy(dtype=int)
    result.iloc[positions, result.columns.get_loc("industry_sector_id")] = top[
        "sector_id"
    ].to_numpy()
    result.iloc[positions, result.columns.get_loc("industry_heat")] = top[
        "heat_score"
    ].to_numpy()
    result.iloc[positions, result.columns.get_loc("industry_lifecycle")] = top[
        "lifecycle"
    ].to_numpy()
    return result


def _theme_context(
    values: pd.DataFrame,
    themes: pd.DataFrame,
    members: pd.DataFrame,
    factors: pd.DataFrame,
) -> pd.DataFrame:
    result = values.copy()
    columns = [
        "primary_theme_code",
        "primary_theme_name",
        "primary_theme_heat",
        "primary_theme_lifecycle",
        "hot_theme_count",
    ]
    for column in columns:
        result[column] = None
    if members.empty or factors.empty:
        return result
    member_values, factor_values = members.copy(), factors.copy()
    member_values["trade_date"] = pd.to_datetime(member_values["trade_date"]).dt.date
    factor_values["trade_date"] = pd.to_datetime(factor_values["trade_date"]).dt.date
    left = result[["trade_date", "ts_code"]].copy()
    left["_row_id"] = range(len(left))
    candidates = (
        left.merge(
            member_values[["trade_date", "theme_code", "ts_code"]],
            on=["trade_date", "ts_code"],
            how="inner",
        )
        .merge(
            factor_values[["trade_date", "theme_code", "heat_score", "lifecycle"]],
            on=["trade_date", "theme_code"],
            how="inner",
        )
    )
    if candidates.empty:
        return result
    candidates["hot_theme_count"] = candidates.groupby("_row_id")["heat_score"].transform(
        lambda values: int((values >= 60).sum())
    )
    top = (
        candidates.sort_values(
            ["_row_id", "heat_score", "theme_code"], ascending=[True, False, True]
        )
        .drop_duplicates("_row_id")
        .merge(themes[["theme_code", "name"]], on="theme_code", how="left")
        .set_index("_row_id")
    )
    positions = top.index.to_numpy(dtype=int)
    assignments = {
        "primary_theme_code": "theme_code",
        "primary_theme_name": "name",
        "primary_theme_heat": "heat_score",
        "primary_theme_lifecycle": "lifecycle",
        "hot_theme_count": "hot_theme_count",
    }
    for target, source in assignments.items():
        result.iloc[positions, result.columns.get_loc(target)] = top[source].to_numpy()
    return result


def _weighted_available(values: pd.DataFrame, weights: dict[str, float]) -> pd.Series:
    numerator = pd.Series(0.0, index=values.index)
    denominator = pd.Series(0.0, index=values.index)
    for column, weight in weights.items():
        numbers = values[column].map(_number).astype(float)
        numerator += numbers.fillna(0) * weight
        denominator += numbers.notna().astype(float) * weight
    return numerator.div(denominator.replace(0, np.nan))


def _position_score(values: pd.DataFrame, config: PositionConfig) -> pd.Series:
    distance = values["adj_close"] / values["ma20"] - 1
    ma_score = distance.map(lambda value: _ma20_distance_score(value, config))
    drawdown_score = values["drawdown_high60"].map(_drawdown_position_score)
    atr_score = values["atr_percentile60"].map(_atr_position_score)
    volume_score = values["amount_ratio20"].map(_volume_heat_score)
    return 0.40 * ma_score + 0.30 * drawdown_score + 0.20 * atr_score + 0.10 * volume_score


def _ma20_distance_score(value: float, config: PositionConfig) -> float:
    value = _number(value)
    if pd.isna(value):
        return 0
    if value < -0.05:
        return 20
    if value < 0:
        return 70
    if value <= 0.05:
        return 100
    if value <= 0.10:
        return 90
    if value <= config.ma20_extended:
        return 65
    if value <= config.ma20_extreme:
        return 35
    return 10


def _drawdown_position_score(value: float) -> float:
    value = _number(value)
    if pd.isna(value):
        return 0
    if value >= -0.03:
        return 70
    if value >= -0.10:
        return 100
    if value >= -0.15:
        return 70
    if value >= -0.20:
        return 40
    return 15


def _atr_position_score(value: float) -> float:
    value = _number(value)
    if pd.isna(value):
        return 0
    return 70 if value <= 0.30 else 100 if value <= 0.60 else 60 if value <= 0.80 else 25


def _volume_heat_score(value: float) -> float:
    value = _number(value)
    if pd.isna(value):
        return 0
    if 0.8 <= value <= 1.5:
        return 100
    if value <= 2.5:
        return 65
    return 25


def _extension_risk(row: pd.Series, config: PositionConfig) -> str | None:
    if _label(row.get("state")) not in {"S4", "S5"}:
        return None
    close, ma20, ma60 = (_number(row.get(key)) for key in ("adj_close", "ma20", "ma60"))
    if pd.isna(close) or pd.isna(ma20) or not ma20:
        return None
    distance = close / ma20 - 1
    if not pd.isna(ma60) and close < ma60:
        return "BROKEN"
    if -0.03 <= distance <= 0.03 and (pd.isna(ma60) or close > ma60):
        return "PULLBACK"
    if distance > config.ma20_extreme or _number(row.get("amount_ratio20")) > config.amount_extreme:
        return "EXTREME"
    if (
        distance > config.ma20_extended
        or _number(row.get("amount_ratio20")) > config.amount_overheat
    ):
        return "EXTENDED"
    return "NORMAL"


def _stage(row: pd.Series, config: OpportunityConfig) -> str:
    state, left = _label(row.get("state")), _number(row.get("left_reversal_score"))
    if state == "S5":
        return "STRONG_TREND"
    if state == "S4":
        return "TREND"
    if state == "S3":
        return "RIGHT_SIDE_NEW" if _truth(row.get("is_new_state")) else "RIGHT_SIDE"
    if state in {"S1", "S2"} and not pd.isna(left):
        if left >= config.left_strong:
            return "LEFT_REVERSAL"
        if left >= config.left_watch:
            return "LEFT_WATCH"
    return "OTHER"


def _opportunity_score(row: pd.Series, config: OpportunityConfig) -> float | None:
    stage = _label(row.get("opportunity_stage")) or "OTHER"
    if stage.startswith("LEFT"):
        context = _number(row.get("context_score"))
        left = _number(row.get("left_reversal_score"))
        if pd.isna(left):
            return None
        return (
            left
            if pd.isna(context)
            else config.left_structure_weight * left
            + config.left_context_weight * context
        )
    if stage.startswith("RIGHT"):
        scores = [
            (row.get("right_side_score"), config.right_score_weight),
            (row.get("context_score"), config.right_context_weight),
            (row.get("market_score"), config.right_market_weight),
        ]
        valid = [
            (_number(score), weight) for score, weight in scores if not pd.isna(_number(score))
        ]
        return (
            sum(score * weight for score, weight in valid) / sum(weight for _, weight in valid)
            if valid and sum(weight for _, weight in valid) != 0
            else None
        )
    if stage in {"TREND", "STRONG_TREND"}:
        rank, position = _number(row.get("trend_rank_score")), _number(row.get("position_score"))
        if pd.isna(rank) or pd.isna(position):
            return None
        return (
            config.trend_quality_weight * rank
            + config.trend_position_weight * position
        )
    return None


def _reason_codes(row: pd.Series) -> dict[str, list[str]]:
    codes: list[str] = []
    if _number(row.get("drawdown_high60")) <= -0.08:
        codes.append("DRAWDOWN_BASE")
    if _number(row.get("return20")) > _number(row.get("return20_lag5")):
        codes.append("RETURN20_STABILIZING")
    if _number(row.get("ma20_turn")) >= 75:
        codes.append("MA20_TURN_UP")
    if _truth(row.get("higher_low")):
        codes.append("HIGHER_LOW")
    if _number(row.get("rps20_delta5")) > 0:
        codes.append("RPS20_RECOVERING")
    if _number(row.get("rps60_delta5")) > 0:
        codes.append("RPS60_RECOVERING")
    if _truth(row.get("cross_above_ma20")):
        codes.append("CROSS_MA20")
    elif _number(row.get("price_recovery")) >= 70:
        codes.append("ABOVE_MA20")
    if _number(row.get("volatility_contraction")) >= 80:
        codes.append("VOLATILITY_CONTRACTING")
    if _number(row.get("volume_structure")) == 80:
        codes.append("VOLUME_CONTRACTION")
    if _number(row.get("volume_structure")) == 100:
        codes.append("VOLUME_CONFIRMATION")
    if _number(row.get("primary_theme_heat")) >= 60:
        codes.append("HOT_THEME")
    if _number(row.get("industry_heat")) >= 60:
        codes.append("HOT_INDUSTRY")
    if _number(row.get("position_score")) >= 70:
        codes.append("GOOD_POSITION")
    if _label(row.get("extension_risk")) in {"EXTENDED", "EXTREME"}:
        codes.append("OVEREXTENDED")
    if _number(row.get("rps60")) >= 80:
        codes.append("STRONG_RPS")
    if _number(row.get("trend_score")) >= 80:
        codes.append("STRONG_TREND")
    return {"codes": codes}


def _number(value: Any) -> float:
    # Only finite real numeric scalars are evidence. Strings/objects/bools are
    # unavailable, not zero or truthy indicators. Existing component defaults
    # and weighted-available policies remain at their original call sites.
    if isinstance(value, (bool, np.bool_, str, bytes)) or not pd.api.types.is_scalar(value):
        return np.nan
    try:
        number = float(value)
    except (TypeError, ValueError, OverflowError):
        return np.nan
    return number if np.isfinite(number) else np.nan


def _truth(value: Any) -> bool:
    return isinstance(value, (bool, np.bool_)) and bool(value)


def _label(value: Any) -> str | None:
    return value if isinstance(value, str) else None
