"""밸류에이션 기준 표시 테스트: 실제 기준 거래일을 보여주고 "월말"을 단정하지 않는다."""

from __future__ import annotations

import pytest

from quantpublisher.automation.stock_metrics import compute_stock_metrics
from quantpublisher.database.models import FinancialMetric
from quantpublisher.report import MetricsBasis
from quantpublisher.report.markdown import _basis_cell, _valuation_basis


@pytest.mark.parametrize(
    ("basis", "expected"),
    [
        (MetricsBasis(valuation_month="2026-12", valuation_date="2026-12-07"), "2026-12-07"),
        (MetricsBasis(valuation_month="2026-07"), "2026-07"),  # 거래일이 없으면 월만
        (MetricsBasis(), "N/A"),
    ],
)
def test_valuation_basis_shows_trade_date_then_month_and_never_month_end(
    basis: MetricsBasis, expected: str
) -> None:
    label = _valuation_basis(basis)

    assert label == expected
    assert "월말" not in label


def test_basis_cell_appends_note_to_valuation_date() -> None:
    assert _basis_cell(7.22, "2026-12-07", "종가/PER") == "2026-12-07, 종가/PER"
    assert _basis_cell(None, "2026-12-07") == "-"


def test_compute_stock_metrics_carries_trade_date_of_latest_valuation() -> None:
    valuation = FinancialMetric(
        stock_code="005930",
        year_month="2026-12",
        trade_date="2026-12-07",
        close_price=186100.0,
        per=7.22,
        pbr=1.88,
    )

    _, basis = compute_stock_metrics([], valuation)

    assert basis.valuation_month == "2026-12"
    assert basis.valuation_date == "2026-12-07"
    assert compute_stock_metrics([], None)[1].valuation_date is None
