from datetime import date
from decimal import Decimal
from types import SimpleNamespace

from app.api.v1 import stocks as stocks_api
from app.services.fundamentals import recent_quarterly_periods


class _FakeResult:
    def __init__(self, rows: list[dict]):
        self._rows = rows

    def mappings(self):
        return self

    def all(self):
        return self._rows


class _FakeDB:
    def __init__(self, rows: list[dict]):
        self._rows = rows

    def execute(self, _stmt):
        return _FakeResult(self._rows)


def _row(
    ts_code: str,
    *,
    adj_close: float = 10.5,
    ma20: float = 10.0,
    rps120: float = 85.0,
    industry_lifecycle: str = "START",
    pe_ttm: float = 25.0,
    pb: float = 3.2,
    total_mv: float = 2500000.0,
) -> dict:
    return {
        "trade_date": date(2026, 12, 25),
        "ts_code": ts_code,
        "name": f"Stock {ts_code}",
        "industry": "Tech",
        "state": "S4",
        "previous_state": "S3",
        "state_day_count": 3,
        "is_new_state": False,
        "right_side_score": Decimal("75"),
        "trend_score": Decimal("82"),
        "opportunity_score": Decimal("80"),
        "primary_sector_id": "SW01",
        "sector_name": "Tech",
        "sector_heat": Decimal("70"),
        "market_score": Decimal("65"),
        "fast_transition": False,
        "reason_codes": ["TREND_UP"],
        "adj_close": Decimal(str(adj_close)),
        "ma20": Decimal(str(ma20)),
        "rps120": Decimal(str(rps120)),
        "amount_ratio20": Decimal("1.4"),
        "turnover_rate_f": Decimal("4.2"),
        "pe_ttm": Decimal(str(pe_ttm)),
        "pb": Decimal(str(pb)),
        "total_mv": Decimal(str(total_mv)),
        "industry_lifecycle": industry_lifecycle,
    }


def _fina(
    *,
    roe_dt: float = 12.0,
    netprofit_yoy: float = 25.0,
    or_yoy: float = 15.0,
    ocfps: float = 1.2,
    debt_to_assets: float = 40.0,
) -> SimpleNamespace:
    return SimpleNamespace(
        end_date=date(2026, 9, 30),
        roe_dt=Decimal(str(roe_dt)),
        netprofit_yoy=Decimal(str(netprofit_yoy)),
        or_yoy=Decimal(str(or_yoy)),
        ocfps=Decimal(str(ocfps)),
        debt_to_assets=Decimal(str(debt_to_assets)),
    )


def test_long_quality_filters_tech_and_pit_fundamentals(monkeypatch):
    rows = [
        _row("000001.SZ", adj_close=10.5, ma20=10.0, rps120=88.0, industry_lifecycle="START"),
        # ext 10% >= 8%
        _row("000002.SZ", adj_close=11.0, ma20=10.0, rps120=92.0, industry_lifecycle="START"),
        # excluded lifecycle
        _row("000003.SZ", adj_close=10.3, ma20=10.0, rps120=90.0, industry_lifecycle="CLIMAX"),
        # fails ROE
        _row("000004.SZ", adj_close=10.4, ma20=10.0, rps120=85.0, industry_lifecycle="MAIN"),
        # passes, higher RPS
        _row("000005.SZ", adj_close=10.2, ma20=10.0, rps120=95.0, industry_lifecycle="MAIN"),
    ]
    fina_map = {
        "000001.SZ": _fina(roe_dt=11.5, netprofit_yoy=22.0, or_yoy=12.0),
        "000004.SZ": _fina(roe_dt=3.0),
        "000005.SZ": _fina(roe_dt=18.0, netprofit_yoy=35.0, or_yoy=20.0),
    }
    monkeypatch.setattr(stocks_api, "load_pit_fundamentals", lambda _db, _dt, _codes: fina_map)

    resp = stocks_api.long_quality(trade_date=date(2026, 12, 25), db=_FakeDB(rows))
    data = resp["data"]
    assert [item["ts_code"] for item in data] == ["000005.SZ", "000001.SZ"]
    assert data[0]["ma20_extension_pct"] == 2.0
    assert data[0]["roe_dt"] == 18.0
    assert data[0]["pe_ttm"] == 25.0
    assert data[0]["pb"] == 3.2
    assert data[0]["total_mv_yi"] == 250.0
    assert data[0]["fina_end_date"] == "2026-09-30"
    assert resp["meta"]["preset"] == "V2_C_TECH_PIT_QUALITY"
    assert resp["meta"]["total"] == 2

    filtered = stocks_api.long_quality(
        trade_date=date(2026, 12, 25), max_pe_ttm=20.0, db=_FakeDB(rows)
    )
    assert filtered["data"] == []


def test_recent_quarterly_periods():
    assert recent_quarterly_periods(date(2026, 12, 30), count=2) == ["20260630", "20260930"]
    assert recent_quarterly_periods(date(2026, 4, 15), count=2) == ["20251231", "20260331"]


def test_classify_long_monitor_action():
    t = date(2026, 12, 25)
    prev = date(2026, 12, 10)
    ok_fina = _fina(netprofit_yoy=20.0)
    bad_fina = _fina(netprofit_yoy=-5.0)

    assert stocks_api._classify_long_monitor_action(
        entry_date=t, target_date=t, state="S4", adj_close=11.0, ma20=10.5, ma60=10.0,
        rps120=85.0, latest_fina=ok_fina,
    )[0] == "NEW"
    assert stocks_api._classify_long_monitor_action(
        entry_date=prev, target_date=t, state="S5", adj_close=11.0, ma20=10.5, ma60=10.0,
        rps120=88.0, latest_fina=ok_fina,
    )[0] == "HOLD"
    assert stocks_api._classify_long_monitor_action(
        entry_date=prev, target_date=t, state="S4", adj_close=10.2, ma20=10.5, ma60=10.0,
        rps120=80.0, latest_fina=ok_fina,
    )[0] == "WARN"
    assert stocks_api._classify_long_monitor_action(
        entry_date=prev, target_date=t, state="S6", adj_close=11.0, ma20=10.5, ma60=10.0,
        rps120=80.0, latest_fina=ok_fina,
    )[0] == "EXIT"
    assert stocks_api._classify_long_monitor_action(
        entry_date=prev, target_date=t, state="S4", adj_close=9.8, ma20=10.5, ma60=10.0,
        rps120=80.0, latest_fina=ok_fina,
    )[0] == "EXIT"
    assert stocks_api._classify_long_monitor_action(
        entry_date=prev, target_date=t, state="S4", adj_close=11.0, ma20=10.5, ma60=10.0,
        rps120=80.0, latest_fina=bad_fina,
    )[0] == "EXIT"
