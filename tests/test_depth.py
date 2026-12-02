"""The registered extensions (D-037 to D-039) on synthetic data with a known answer."""

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
_spec = importlib.util.spec_from_file_location("depth", ROOT / "scripts" / "depth_tests.py")
depth = importlib.util.module_from_spec(_spec)
sys.modules["depth"] = depth
_spec.loader.exec_module(depth)

from fai.husid import shortest_window, shortest_window_bounds, w50_bounds  # noqa: E402


# --- the W50 window's location (D-038 code note) ----------------------------------------------

def _days(n_days=400, n=390, seed=1):
    """Energy profiles of every kind: gamma noise, bursts, single spikes, flat, gaps."""
    rng = np.random.default_rng(seed)
    rows = []
    for k in range(n_days):
        e = rng.gamma(0.5 + 3 * rng.random(), size=n)
        if k % 3 == 0:                                   # a burst somewhere
            s = rng.integers(0, n - 30)
            e[s:s + rng.integers(1, 30)] *= rng.uniform(5, 200)
        if k % 7 == 0:
            e[rng.integers(0, n, size=20)] = np.nan       # missing minutes
        rows.append(e)
    rows.append(np.ones(n))                               # flat
    spike = np.zeros(n)
    spike[100] = 1.0
    rows.append(spike)                                    # one-minute spike
    rows.append(np.zeros(n))                              # no energy
    return np.array(rows)


def test_bounds_length_is_exactly_w50_on_every_day():
    for a2 in _days():
        s, e, length = shortest_window_bounds(a2)
        w = shortest_window(a2)
        if np.isnan(w):
            assert np.isnan(length) and np.isnan(s)
            continue
        assert length == w                                # same arithmetic, bit for bit
        assert e - s == pytest.approx(length, abs=1e-12)  # the window found is the shortest
        assert float(s).is_integer() and 0 <= s < a2.size


def test_bounds_on_known_shapes():
    n = 390
    spike = np.zeros(n)
    spike[100] = 1.0
    assert shortest_window_bounds(spike) == (100.0, 100.5, 0.5)
    s, e, length = shortest_window_bounds(np.ones(n))
    assert length == pytest.approx(195.0)                 # flat: every start ties, up to
    assert 0 <= s <= 195                                  # rounding, so any start is valid
    burst = np.ones(n)
    burst[250:260] = 100.0                                # 1000 of 1380 units in 250-259
    s, e, _ = shortest_window_bounds(burst)
    assert 250 <= s < e <= 260


def test_w50_bounds_frame_matches_rows():
    A = pd.DataFrame(np.sqrt(_days(50)[:, :]), index=pd.bdate_range("2020-01-01", periods=53))
    b = w50_bounds(A)
    for i, a2 in enumerate(A.to_numpy() ** 2):
        np.testing.assert_equal(b.iloc[i].to_numpy(), np.array(shortest_window_bounds(a2)))


# --- thinness (D-038) ------------------------------------------------------------------------

def _matrices():
    idx = pd.bdate_range("2020-01-01", periods=3)
    n = 390
    A = pd.DataFrame(0.01, index=idx, columns=range(n))
    A.iloc[0, 200] = 10.0                                 # burst in minute 200
    A.iloc[1, 2] = 10.0                                   # burst in minute 2, before Pi exists
    A.iloc[2, 50:53] = 10.0                               # three-minute burst, 50-52
    Pi = pd.DataFrame(np.tile(np.linspace(0.0, 1.0, n), (3, 1)), index=idx, columns=range(n))
    Pi.iloc[:, :5] = np.nan                               # fewer than 5 valid minutes
    Pi_own = Pi.copy()
    Pi_own.iloc[:, :5] = 0.3
    return A, Pi, Pi_own


def test_thinness_reads_pi_at_the_window_start():
    A, Pi, Pi_own = _matrices()
    th = depth.thinness_from_matrices(A, Pi, Pi_own)
    assert th["w50_start"].tolist() == [200.0, 2.0, 50.0]
    assert th["L_a"].iloc[0] == pytest.approx(1 - Pi.iloc[0, 200])
    assert np.isnan(th["L_a"].iloc[1])                    # no L: dropped and counted
    # (b) averages the minutes the window overlaps
    s, e = th["w50_start"].iloc[2], th["w50_end"].iloc[2]
    mins = range(int(s), int(np.ceil(e)))
    assert th["L_b"].iloc[2] == pytest.approx(1 - Pi_own.iloc[2, list(mins)].mean())
    assert th["L_b"].iloc[1] == pytest.approx(0.7)        # own-minute Pi exists early


# --- D-038 regressions, stop rule and the W50 check --------------------------------------------

def _d038_frame(effect=0.0, seed=3, n=3800, drop_share=0.02):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2010-01-04", periods=n)
    d = pd.DataFrame(index=idx)
    d["rv"] = np.exp(-9 + 0.8 * rng.standard_normal(n))
    d["rv_decile"] = pd.qcut(d["rv"], 10, labels=False)
    d["fomc"] = rng.random(n) < 0.03
    d["w50"] = np.exp(4 + 0.5 * rng.standard_normal(n))
    d["d5_75"] = d["w50"] * np.exp(0.4 * rng.standard_normal(n))
    d["ln_w50"], d["ln_d5_75"] = np.log(d["w50"]), np.log(d["d5_75"])
    for c in ["L_a", "L_a_t5", "L_b"]:
        d[c] = rng.random(n)
    d.loc[rng.random(n) < drop_share, "L_a"] = np.nan
    lz = (d["L_a"] - 0.5) / np.sqrt(1 / 12)
    d[depth.VR] = 1 + effect * d["ln_w50"] * lz.fillna(0) + 0.2 * rng.standard_normal(n)
    d[depth.VR60] = 1 + 0.2 * rng.standard_normal(n)
    return d


def test_d038_finds_a_planted_interaction_and_not_a_missing_one():
    v = depth.d038_verdicts(depth.d038(_d038_frame(effect=0.02)))
    assert v["(a)"]["verdict"] == "supported"
    assert v["VR*(60/10)"]["verdict"] == "no detectable difference"
    assert v["a_b_disagree"]                              # (b) is pure noise here
    rows = depth.d038(_d038_frame(effect=0.0))
    t = rows.loc[(rows["spec"] == "(a) thinness going in") & (rows["x"] == "interaction"), "t"]
    assert abs(float(t.iloc[0])) < 3


def test_d038_stop_rule():
    assert not depth.d038_drops(_d038_frame(drop_share=0.05))["stop"]
    dr = depth.d038_drops(_d038_frame(drop_share=0.30))
    assert dr["stop"] and dr["share"] > 0.2


def test_d038_table_cells():
    t = depth.d038_table(_d038_frame())
    assert set(t["row"]) == {"concentrated", "spread out", "FOMC days"}
    assert (t["n"] > 0).all()


def test_d038_sample_refuses_a_rebuild_that_moves_w50(monkeypatch):
    d = _d038_frame()
    d["in_tests"] = True
    d["t5"] = 12.0                               # the daily table carries t5 too (husid_times)
    th = pd.DataFrame({"w50": d["w50"], "w50_start": 0.0, "w50_end": 1.0, "t5": 12.0,
                       "L_a": 0.5, "L_a_t5": 0.5, "L_b": 0.5}, index=d.index)
    monkeypatch.setattr(depth.h1_tests, "test_sample", lambda daily: daily.copy())
    daily = d.drop(columns=["L_a", "L_a_t5", "L_b"])
    out = depth.d038_sample(daily, th)                                # matches: fine
    assert {"L_a", "w50_start", "t5"} <= set(out.columns)
    bad = th.copy()
    bad.loc[bad.index[10], "w50"] += 0.5
    with pytest.raises(ValueError, match="w50"):
        depth.d038_sample(daily, bad)
    bad = th.copy()
    bad.loc[bad.index[10], "t5"] += 0.5
    with pytest.raises(ValueError, match="t5"):
        depth.d038_sample(daily, bad)


# --- D-037 ----------------------------------------------------------------------------------

def _d037_frame(beta_early=-0.02, beta_late=-0.02, seed=5):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2010-01-04", "2025-12-31")
    n = idx.size
    d = pd.DataFrame(index=idx)
    d["ln_rv"] = -9 + 0.8 * rng.standard_normal(n)
    d["r"] = 0.01 * rng.standard_normal(n)
    d["r_neg"] = np.minimum(d["r"], 0)
    d["ln_w50"] = 4 + 0.5 * rng.standard_normal(n)
    d["ln_d5_75"] = d["ln_w50"] + 0.3 * rng.standard_normal(n)
    d["ln_vix_lag"] = np.log(18) + 0.3 * rng.standard_normal(n)
    d["dlnvix_lag"] = 0.06 * rng.standard_normal(n)
    d["ln_rq_ratio"] = rng.standard_normal(n)
    d["fomc"] = rng.random(n) < 0.03
    d["fomc_f"] = d["fomc"].astype(float)
    d["in_tests"] = True
    beta = np.where(idx < pd.Timestamp("2019-01-01"), beta_early, beta_late)
    d["dlnvix"] = (beta * d["ln_w50"] - 3 * d["r"] - 0.05 * (d["ln_vix_lag"] - np.log(18))
                   + 0.05 * rng.standard_normal(n))
    return d


def test_d037_supported_when_both_halves_have_it():
    v = depth.d037_verdicts(depth.d037(depth.d037_sample(_d037_frame())))
    assert v["W50"]["verdict"] == "supported"
    assert v["W50"]["p_both"] == max(v["W50"]["p_2010_2018"], v["W50"]["p_2019_2025"])


def test_d037_one_period_and_null():
    v = depth.d037_verdicts(depth.d037(depth.d037_sample(_d037_frame(beta_late=-0.004))))
    assert v["W50"]["verdict"] in {"one period only", "supported"}
    assert v["W50"]["coef_2019_2025"] > v["W50"]["coef_2010_2018"]
    v0 = depth.d037_verdicts(depth.d037(depth.d037_sample(_d037_frame(0.0, 0.0))))
    assert v0["W50"]["verdict"] in {"not supported", "one period only"}


def test_d037_lags_run_over_spy_sessions():
    idx = pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"])
    daily = pd.DataFrame({"rv": 1e-4, "w50": 30.0, "d5_75": 60.0, "rq_ratio": 2.0,
                          "in_tests": True, "fomc": False, "half_day": False}, index=idx)
    close = pd.Series([100.0, 101.0, 100.5], index=idx)
    vix_close = pd.Series([12.0, 13.0, 14.0, 15.0],             # a VIX value on Sat Jan 4
                          index=pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-04",
                                                "2020-01-06"]))
    f = depth.d037_frame(daily, close, vix_close, None)
    assert f.loc["2020-01-06", "ln_vix_lag"] == pytest.approx(np.log(13.0))
    assert f.loc["2020-01-06", "dlnvix"] == pytest.approx(np.log(15 / 13))
    assert f.loc["2020-01-06", "dlnvix_lag"] == pytest.approx(np.log(13 / 12))


def test_d037_fomc_compare_groups():
    t = depth.d037_fomc_compare(depth.d037_sample(_d037_frame()))
    assert t["n"].sum() == len(depth.d037_sample(_d037_frame()))


# --- D-039 ----------------------------------------------------------------------------------

def test_d039_null_stays_null():
    d = _d038_frame(effect=0.0)
    rows = depth.d039(d)
    assert depth.d039_verdict(rows) == "holds (stays a null)"
    assert set(rows["spec"]) == {"registered H1b", "+ ln RV"}
