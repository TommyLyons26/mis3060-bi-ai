"""Tests for wildcat/metrics.py.

Each test calls the metrics module directly (not the app) and checks a number
against values I already verified: the ICE 13 Checkpoint 2b output and my
Assignment 6 reconciliation (hw06/reports/measure_reconciliation.csv).

Run from the hw08 folder:  pytest -q
"""

import math

import pytest

from wildcat.data import load_tables, build_monthly
from wildcat import metrics

CENT = 0.01  # dollar values must match to the cent


@pytest.fixture(scope="module")
def monthly():
    """The monthly summary table, built once for all tests."""
    return build_monthly(load_tables())


@pytest.fixture(scope="module")
def year_2024(monthly):
    """All tiers and regions, 2024 only."""
    return monthly[monthly["year"] == 2024]


# --- ICE 13 Checkpoint 2b (2024, all tiers and regions) ---------------------

def test_ending_aum_2024(year_2024):
    # Checkpoint 2b: $12.73B; Assignment 6: 12,729,572,078.86
    assert metrics.ending_aum(year_2024) == pytest.approx(12_729_572_078.86, abs=CENT)
    assert metrics.money(metrics.ending_aum(year_2024)) == "$12.73B"


def test_total_fees_2024(year_2024):
    # Checkpoint 2b: $48.7M
    assert metrics.money(metrics.total_fees(year_2024)) == "$48.7M"


def test_net_flows_2024(year_2024):
    # Checkpoint 2b: $77.5M; Assignment 6: 77,513,055.26
    assert metrics.net_flows(year_2024) == pytest.approx(77_513_055.26, abs=CENT)
    assert metrics.money(metrics.net_flows(year_2024)) == "$77.5M"


def test_effective_fee_rate_2024(year_2024):
    # Checkpoint 2b: 45.5 bps
    assert round(metrics.effective_fee_rate_bps(year_2024), 1) == 45.5


# --- 2024 growth split (Assignment 6) ----------------------------------------

def test_growth_split_2024(monthly):
    split = metrics.growth_split(monthly, 2024)
    assert split["ending_aum_ly"] == pytest.approx(10_644_971_737.00, abs=CENT)
    assert split["market_change"] == pytest.approx(2_007_087_286.60, abs=CENT)
    assert split["organic_growth_rate"] == pytest.approx(0.007281659095, abs=1e-9)
    # The two parts add back up to the year's AUM change.
    change = split["ending_aum"] - split["ending_aum_ly"]
    assert split["net_flows"] + split["market_change"] == pytest.approx(change, abs=CENT)


# --- One segment: UHNW clients, 2024 (Assignment 6) --------------------------

def test_uhnw_segment_2024(year_2024):
    uhnw = year_2024[year_2024["client_tier"] == "UHNW"]
    assert metrics.ending_aum(uhnw) == pytest.approx(9_647_598_426.64, abs=CENT)
    assert metrics.ending_clients(uhnw) == 244
    assert metrics.fee_yield_bps(uhnw) == pytest.approx(36.142212849, abs=1e-6)


# --- Trap: Ending AUM is a balance, not the sum of monthly AUM ---------------

def test_ending_aum_is_not_sum_of_months(year_2024):
    naive_sum = year_2024["ending_aum"].sum()  # adds all 12 month-ends together
    assert naive_sum == pytest.approx(135_459_843_783.73, abs=CENT)  # Assignment 6 "AUM (naive SUM)"
    assert metrics.ending_aum(year_2024) != pytest.approx(naive_sum)
    # Only December 2024 counts.
    december = year_2024[year_2024["month"] == year_2024["month"].max()]
    assert metrics.ending_aum(year_2024) == pytest.approx(december["ending_aum"].sum(), abs=CENT)


# --- First year: 2020 has no prior year --------------------------------------

def test_first_year_has_no_prior_year(monthly):
    split = metrics.growth_split(monthly, 2020)
    # A missing prior year must come back blank (NaN), not 0.
    for key in ["ending_aum_ly", "aum_yoy_pct", "market_change", "organic_growth_rate"]:
        assert math.isnan(split[key]), key
    # 2020's own balance is still there (Assignment 6: 8,130,190,789.37).
    assert split["ending_aum"] == pytest.approx(8_130_190_789.37, abs=CENT)
