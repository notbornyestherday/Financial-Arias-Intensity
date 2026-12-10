"""Tests for scripts/release_days.py (D-015, run under D-040)."""

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
_spec = importlib.util.spec_from_file_location("rel", ROOT / "scripts" / "release_days.py")
rel = importlib.util.module_from_spec(_spec)
sys.modules["rel"] = rel
_spec.loader.exec_module(rel)


def _daily(seed=0, mask=False):
    """Business days 2009-06 to 2025-12 with the columns h1_tests.test_sample reads.

    Every 25th day (offset 3) is an FOMC day and every 10th (offset 3) a release day, so
    some release days are FOMC days too. With ``mask``,
    other days reverse more when concentrated (VR** rises with ln W50, the H1b effect),
    while release days are concentrated and do not reverse (VR** high, W50 short), which
    hides the effect in the full sample: the case D-015 was written for.
    """
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2009-06-01", "2025-12-31")
    n = idx.size
    release = np.zeros(n, bool)
    release[3::10] = True
    fomc = np.zeros(n, bool)
    fomc[3::25] = True   # every other FOMC day is also a release day
    ln_w50 = 4.0 + 0.5 * rng.standard_normal(n)
    if mask:
        ln_w50[release] -= 1.0
    vr2 = 1 + 0.2 * rng.standard_normal(n)
    if mask:
        vr2[~release] += 0.08 * (ln_w50[~release] - 4.0)
        vr2[release] += 0.25
    d = pd.DataFrame(index=idx)
    d["rv"] = np.exp(-9 + 0.8 * rng.standard_normal(n))
    d["in_tests"] = True
    d["fomc"] = fomc
    d["macro_release"] = release
    d["vr_skip2"] = vr2
    for c in ["vr", "vr_skip", "vr_skip_60"]:
        d[c] = vr2 + 0.05 * rng.standard_normal(n)
    d["w50"] = np.exp(ln_w50)
    d["d5_75"] = np.exp(ln_w50 + 0.4 + 0.05 * rng.standard_normal(n))
    d["d5_95"] = np.exp(ln_w50 + 0.8 + 0.05 * rng.standard_normal(n))
    return d, pd.DatetimeIndex(idx[release])


def _row(rows, spec, x):
    m = (rows["spec"] == spec) & (rows["x"] == x)
    assert m.sum() == 1, (spec, x)
    return rows.loc[m].iloc[0]


def test_leaves_out_exactly_the_release_days_that_are_not_fomc_days():
    daily, days = _daily(seed=1)
    d1 = rel.sample(daily)
    rows, info = rel.release_days_h1b(d1, days)
    in_test = d1.index.isin(days)
    also_fomc = int((in_test & d1["fomc"].to_numpy()).sum())
    assert also_fomc > 0
    assert info["release_days_test_days"] == int(in_test.sum())
    assert info["release_days_also_fomc"] == also_fomc
    assert info["release_days_dropped"] == int(in_test.sum()) - also_fomc
    for x in ["ln_w50", "ln_d5_75"]:
        reg, alt = _row(rows, rel.SPEC_REG, x), _row(rows, rel.SPEC_ALT, x)
        assert reg["n"] - alt["n"] == info["release_days_dropped"]
    assert info["n_registered"] - info["n_without_release_days"] == info["release_days_dropped"]


def test_registered_row_reproduces_h1_tests_exactly():
    daily, days = _daily(seed=2)
    d1 = rel.sample(daily)
    rows, _ = rel.release_days_h1b(d1, days)
    h1 = rel.h1_tests.h1b(d1)
    for x, lab in [("ln_w50", "ln W50"), ("ln_d5_75", "ln D5-75")]:
        ref = h1.query("y == 'vr_skip2' and x == @lab").iloc[0]
        got = _row(rows, rel.SPEC_REG, x)
        assert np.isclose(got["coef"], ref["coef"]) and np.isclose(got["se"], ref["se"])


def test_deciles_are_not_recut():
    """The release-days fit uses each day's decile from the registered sample."""
    daily, days = _daily(seed=3)
    d1 = rel.sample(daily)
    rows, _ = rel.release_days_h1b(d1, days)
    keep = ~d1["fomc"] & ~d1.index.isin(days)
    base = d1.loc[keep]
    ref = rel.fe_ols(base[rel.VR], {"ln_w50": base["ln_w50"]}, base["rv_decile"])
    assert np.isclose(_row(rows, rel.SPEC_ALT, "ln_w50")["coef"], ref.loc["ln_w50", "coef"])


def test_a_masked_reversal_effect_shows_once_release_days_are_out():
    daily, days = _daily(seed=4, mask=True)
    rows, _ = rel.release_days_h1b(rel.sample(daily), days)
    reg, alt = _row(rows, rel.SPEC_REG, "ln_w50"), _row(rows, rel.SPEC_ALT, "ln_w50")
    assert alt["coef"] > reg["coef"]
    assert alt["p"] < 0.05 and alt["coef"] > 0
    assert rel.reading(rows).startswith("b becomes significantly positive")


def test_no_effect_reads_as_near_zero():
    daily, days = _daily(seed=5)
    rows, _ = rel.release_days_h1b(rel.sample(daily), days)
    assert (rows.loc[rows["spec"] == rel.SPEC_ALT, "p"] >= 0.05).all()
    assert rel.reading(rows) == "b stays near zero (not significant)"


def test_flag_mismatch_stops_before_fitting():
    daily, days = _daily(seed=6)
    d1 = rel.sample(daily)
    d1.iloc[50, d1.columns.get_loc("macro_release")] = not d1["macro_release"].iloc[50]
    with pytest.raises(ValueError, match="disagree on 1 test days"):
        rel.release_days_h1b(d1, days)


def test_missing_flag_column_stops():
    daily, days = _daily(seed=7)
    d1 = rel.sample(daily).drop(columns="macro_release")
    with pytest.raises(ValueError, match="lacks macro_release"):
        rel.release_days_h1b(d1, days)


@pytest.mark.parametrize("w, d, expected", [
    ((0.02, 0.01), (0.03, 0.01), "b becomes significantly positive, and D5-75 agrees"),
    ((0.02, 0.01), (0.03, 0.40), "b significantly positive with W50 only (fragile)"),
    ((0.02, 0.01), (-0.03, 0.01), "b significantly positive with W50 only (fragile)"),
    ((-0.02, 0.01), (0.00, 0.90), "b becomes significantly negative"),
    ((0.00, 0.60), (0.03, 0.01), "b stays near zero with W50; significantly positive with D5-75 only"),
    ((0.00, 0.60), (0.00, 0.70), "b stays near zero (not significant)"),
])
def test_reading_follows_the_rows(w, d, expected):
    rows = pd.DataFrame([
        {"spec": rel.SPEC_ALT, "x": "ln_w50", "coef": w[0], "p": w[1]},
        {"spec": rel.SPEC_ALT, "x": "ln_d5_75", "coef": d[0], "p": d[1]},
        {"spec": rel.SPEC_REG, "x": "ln_w50", "coef": 0.0, "p": 0.5},
    ])
    assert rel.reading(rows) == expected


def test_report_renders_counts_and_reading():
    daily, days = _daily(seed=8)
    rows, info = rel.release_days_h1b(rel.sample(daily), days, days[:5])
    text = "\n".join(rel.section("Primary: flagged prints removed", rows, info))
    for s in ["release days listed", "also FOMC days", "Reading (D-040 rows)",
              rel.SPEC_ALT, "ln D5-75", "ambiguous"]:
        assert s in text
