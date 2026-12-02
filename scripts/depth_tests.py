#!/usr/bin/env python
"""Registered extensions (D-037 to D-039), written after the v1 results and before this code.

Each test is run as DECISIONS.md fixes it; how each outcome is read is fixed in
``paper/interpretation_table.md`` (Registered extensions). Both print versions are run, as
for H1 and H2: flagged prints removed (primary) and kept.

D-037  Same-day VIX. d ln VIX_d on ln W50_d with ln RV_d, r_d, min(r_d, 0), d ln VIX_{d-1}
       and ln VIX_{d-1} (the VIX terms lagged one SPY session, because today's VIX level
       contains the outcome). Prediction: beta < 0. The main test leaves FOMC days out and
       decides; the version with FOMC days in and an FOMC dummy is reported. "Supported"
       needs beta < 0 at p < 5% in 2010-2018 AND, separately, in 2019-2025. Secondary: the
       ln RQ ratio added. Exploratory: FOMC days against equally concentrated other days.
D-038  Liquidity vs information. VR** on ln W50, thinness L (standardized) and ln W50 x L,
       RV-decile fixed effects, FOMC days out. Prediction: interaction > 0. Deciding L (a):
       1 - Pi at the minute the W50 window starts (Pi = the Amihud percentile behind FAI_w:
       the 30 minutes before that minute, against the same minute of the prior 60 sessions).
       Alongside: (b) price impact inside the burst, the mean over the window of
       1 - (each minute's own Amihud percentile); the same regression with VR*(60/10); a
       2x2 table. D5-75 version: L taken at t5. Stop rule: if more than a fifth of the
       sample has no L, only the count is reported.
D-039  Robustness line: H1b with ln RV added as a continuous control inside the deciles.

D-037 and D-038 give one verdict each; the raw p decides and Holm over the two grades the
evidence. D-037's p for "both halves" is the larger of the two halves' p-values (an
intersection-union test: both must pass, so the weaker one is the evidence).

Needs the measures stage for both print versions (as for h1/h2) and the VIX file:

    python scripts/depth_tests.py

Writes ``reports/depth_results.md`` and ``reports/depth_results.csv``.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import h1_tests  # noqa: E402
import h2_tests  # noqa: E402
from fai import config, vix  # noqa: E402
from fai.husid import husid_times, w50_bounds  # noqa: E402
from fai.inference import fe_ols, holm  # noqa: E402

ALPHA = 0.05
MAX_DROP_SHARE = 0.20                    # D-038 stop rule
VR, VR60 = h1_tests.PRIMARY_VR, "vr_skip_60"
PRIMARY_RUN, RUNS = h2_tests.PRIMARY_RUN, h2_tests.RUNS
HALVES = [("2010-2018", config.IN_SAMPLE), ("2019-2025", config.OUT_OF_SAMPLE)]
FULL = ("2010-2025", (config.IN_SAMPLE[0], config.OUT_OF_SAMPLE[1]))
D037_Y = "dlnvix"
D037_CONTROLS = ["ln_rv", "r", "r_neg", "dlnvix_lag", "ln_vix_lag"]
D037_REQUIRED = [D037_Y, *D037_CONTROLS, "ln_w50", "ln_d5_75"]
LABELS = {"ln_w50": "ln W50", "ln_d5_75": "ln D5-75", "ln_rq_ratio": "ln RQ ratio",
          "fomc_f": "FOMC dummy", "ln_rv": "ln RV", VR: "VR**", VR60: "VR*(60/10)"}


def _period(d: pd.DataFrame, span: tuple[str, str]) -> pd.DataFrame:
    return d.loc[(d.index >= pd.Timestamp(span[0])) & (d.index <= pd.Timestamp(span[1]))]


def _row(res: pd.DataFrame, x: str, **info) -> dict:
    r = res.loc[x]
    return {**info, "x": x, "coef": float(r["coef"]), "se": float(r["se"]), "t": float(r["t"]),
            "p": float(r["p"]), "n": int(r["n"]), "lag": int(r["lag"])}


# --- D-037: same-day VIX ----------------------------------------------------------------

def d037_frame(daily, close, vix_close, dividends) -> pd.DataFrame:
    """The H2 variables (vix.h2_frame: D-034 dividends, D-035 calendar) plus the lagged
    VIX terms and the ln RQ ratio. Lags run over SPY sessions, so d ln VIX_{d-1} is the
    previous session's change and ln VIX_{d-1} its close."""
    f = vix.h2_frame(daily, close, vix_close, dividends).sort_index()
    f["dlnvix_lag"] = f["dlnvix"].shift(1)
    f["ln_vix_lag"] = f["ln_vix"].shift(1)
    if "rq_ratio" in daily.columns:
        with np.errstate(divide="ignore", invalid="ignore"):
            f["ln_rq_ratio"] = np.log(daily["rq_ratio"].astype(float)).reindex(f.index)
    f["fomc_f"] = f["fomc"].astype(float)
    return f.replace([np.inf, -np.inf], np.nan)


def d037_sample(f: pd.DataFrame) -> pd.DataFrame:
    """Test days 2010-2025 (in_tests), in time order, complete for every D-037 variable."""
    missing = sorted(set(D037_REQUIRED) - set(f.columns))
    if missing:
        raise ValueError(f"D-037 frame lacks {missing}")
    d = _period(f, FULL[1])
    d = d.loc[d["in_tests"].astype(bool)]
    return d.dropna(subset=D037_REQUIRED).copy()


def d037(d: pd.DataFrame) -> pd.DataFrame:
    """Every D-037 regression: main (FOMC out), FOMC in with a dummy, RQ ratio added."""
    rows = []
    main = d.loc[~d["fomc"].astype(bool)]
    specs = [("main (FOMC days out)", main, []),
             ("FOMC days in, FOMC dummy", d, ["fomc_f"]),
             ("secondary: + ln RQ ratio", main, ["ln_rq_ratio"])]
    for spec, data, extra in specs:
        if extra and extra[0] not in data.columns:
            continue
        for m in ["ln_w50", "ln_d5_75"]:
            for period, span in [*HALVES, FULL]:
                s = _period(data, span)
                res = vix.nw_ols(s, D037_Y, [m, *extra, *D037_CONTROLS])
                rows.append(_row(res, m, test="D-037", spec=spec, period=period,
                                 role="W50" if m == "ln_w50" else "D5-75"))
                for e in extra:
                    rows.append(_row(res, e, test="D-037", spec=spec, period=period,
                                     role=f"with {LABELS[m]}"))
    return pd.DataFrame(rows)


def d037_verdict(rows: pd.DataFrame, x: str = "ln_w50") -> dict:
    """The registered pass rule, read from the main test's two halves."""
    main = rows.loc[(rows["spec"] == "main (FOMC days out)") & (rows["x"] == x)]
    a = main.loc[main["period"] == HALVES[0][0]].iloc[0]
    b = main.loc[main["period"] == HALVES[1][0]].iloc[0]
    neg = lambda r: r["coef"] < 0 and r["p"] < ALPHA
    pos = lambda r: r["coef"] > 0 and r["p"] < ALPHA
    if neg(a) and neg(b):
        verdict = "supported"
    elif (neg(a) and b["coef"] < 0) or (neg(b) and a["coef"] < 0):
        verdict = "one period only"
    elif pos(a) or pos(b):
        verdict = "opposite sign (beta > 0)"
    else:
        verdict = "not supported"
    return {"verdict": verdict, "p_both": float(max(a["p"], b["p"])),
            "coef_2010_2018": float(a["coef"]), "p_2010_2018": float(a["p"]),
            "coef_2019_2025": float(b["coef"]), "p_2019_2025": float(b["p"])}


def d037_verdicts(rows: pd.DataFrame) -> dict:
    w, r = d037_verdict(rows, "ln_w50"), d037_verdict(rows, "ln_d5_75")
    fragile = w["verdict"] == "supported" and r["verdict"] != "supported"
    return {"W50": w, "D5-75": r, "fragile": fragile}


def d037_fomc_compare(d: pd.DataFrame) -> pd.DataFrame:
    """Exploratory (named in D-037): do FOMC days and equally concentrated other days
    move VIX differently? Days are grouped by W50's percentile within their RV decile
    (FOMC days in); the residual is what is left of d ln VIX after the controls (one OLS
    on all these days). Means with plain standard errors, not a test."""
    d = d.copy()
    d["rv_decile"] = pd.qcut(d["ln_rv"], 10, labels=False)
    q = d.groupby("rv_decile")["ln_w50"].rank(pct=True)
    coef = vix.ols_fit(d, D037_Y, D037_CONTROLS)
    d["resid"] = d[D037_Y] - vix.predict(coef, d)
    fomc = d["fomc"].astype(bool)
    groups = {"FOMC days": fomc, "other days, W50 in the shortest third of its RV decile":
              ~fomc & (q <= 1 / 3), "other days, the rest": ~fomc & (q > 1 / 3)}
    rows = []
    for name, mask in groups.items():
        s = d.loc[mask]
        n = len(s)
        rows.append({"group": name, "n": n, "mean_dlnvix": s[D037_Y].mean(),
                     "mean_resid": s["resid"].mean(),
                     "se_resid": s["resid"].std(ddof=1) / np.sqrt(n) if n > 1 else np.nan})
    return pd.DataFrame(rows)


# --- D-038: thinness x concentration ------------------------------------------------------

def thinness_from_matrices(A: pd.DataFrame, Pi: pd.DataFrame,
                           Pi_own: pd.DataFrame) -> pd.DataFrame:
    """Per day: the W50 window, L (a) at its start, L (a) at t5 (D5-75 version) and L (b).

    ``A`` is the deseasonalized signal (day x minute). ``Pi`` is the trailing Amihud
    percentile (high = more liquid than usual) and ``Pi_own`` the same minute's own Amihud
    percentile, both day x minute on A's columns. L = 1 - Pi, so high = thin. A window that
    starts where Pi is missing (the first few minutes, before Pi has 5 valid minutes) gives
    no L (a) for that day.
    """
    b = w50_bounds(A)
    t5 = husid_times(A)["t5"]
    P, Po = Pi.reindex_like(A).to_numpy(float), Pi_own.reindex_like(A).to_numpy(float)
    n_min = A.shape[1]
    la, la5, lb = (np.full(len(A), np.nan) for _ in range(3))
    for i, (s, e, t) in enumerate(zip(b["w50_start"], b["w50_end"], t5)):
        if np.isfinite(s):
            la[i] = 1.0 - P[i, int(s)]
            w = Po[i, int(s):min(int(np.ceil(e)), n_min)]   # minutes overlapping [s, e)
            if np.isfinite(w).any():
                lb[i] = 1.0 - np.nanmean(w)
        if np.isfinite(t):
            la5[i] = 1.0 - P[i, min(int(np.floor(t)), n_min - 1)]
    return b.assign(t5=t5, L_a=la, L_a_t5=la5, L_b=lb)


def thinness(symbol: str, tag: str, daily: pd.DataFrame) -> pd.DataFrame:
    """Rebuild the deseasonalized signal and both percentiles from the minutes, exactly as
    the measures stage does (scripts/run_all.py: seasonal profile without half-days; Pi's
    reference without half-days and outage days), and measure thinness for every day."""
    from fai.liquidity import amihud, amihud_minute, liquidity_percentile
    from fai.seasonality import deseasonalize, seasonal_variance, to_matrix
    minutes = pd.read_parquet(config.PROCESSED / f"{symbol}_minutes{tag}.parquet")
    sessions = pd.read_parquet(config.PROCESSED / "sessions.parquet")
    R, G = to_matrix(minutes, "r"), to_matrix(minutes, "gap")
    C, V = to_matrix(minutes, "close"), to_matrix(minutes, "volume")
    half_days = sessions.index[sessions["half_day"]]
    Rt = deseasonalize(R, G, seasonal_variance(R, G, exclude=half_days))
    exclude = daily.index[daily["half_day"].astype(bool) | daily["outage"].astype(bool)]
    Pi = liquidity_percentile(amihud(R, C, V, G), exclude=exclude)
    Pi_own = liquidity_percentile(amihud_minute(R, C, V, G), exclude=exclude)
    days = h1_tests.test_sample(daily).index
    return thinness_from_matrices(Rt.loc[days], Pi.loc[days], Pi_own.loc[days])


def d038_sample(daily: pd.DataFrame, th: pd.DataFrame) -> pd.DataFrame:
    """The H1 sample (h1_tests.test_sample) with thinness. Checks first that the rebuild
    gives exactly the frozen W50 (and t5) on every day: if not, the rebuild differs from
    the measures stage and nothing below would be the registered test."""
    d = h1_tests.test_sample(daily)
    t = th.reindex(d.index)
    shared = [c for c in t.columns if c in d.columns]          # w50, and t5 when present
    for c in shared:
        gap = (t[c] - d[c]).abs()
        if not (gap.fillna(0) < 1e-9).all() or t[c].isna().ne(d[c].isna()).any():
            raise ValueError(f"rebuilt {c} differs from the daily table on "
                             f"{int((gap > 1e-9).sum())} days: rerun the measures stage "
                             "before D-038")
    d = d.join(t.drop(columns=shared))
    d["ln_w50"], d["ln_d5_75"] = np.log(d["w50"]), np.log(d["d5_75"])
    return d


def d038_drops(d: pd.DataFrame) -> dict:
    """The stop-rule count, on the regression sample (FOMC days out)."""
    base = d.loc[~d["fomc"]]
    n_no_l = int(base["L_a"].isna().sum())
    share = n_no_l / len(base) if len(base) else np.nan
    return {"n": int(len(base)), "n_no_L": n_no_l, "share": share,
            "stop": bool(share > MAX_DROP_SHARE)}


def _z(x: pd.Series) -> pd.Series:
    return (x - x.mean()) / x.std(ddof=1)


D038_SPECS = [  # (spec, L column, measure, outcome, role)
    ("(a) thinness going in", "L_a", "ln_w50", VR, "deciding"),
    ("(a) at t5, D5-75 version", "L_a_t5", "ln_d5_75", VR, "robustness rule"),
    ("(b) price impact inside the burst", "L_b", "ln_w50", VR, "alongside"),
    ("(a) with VR*(60/10)", "L_a", "ln_w50", VR60, "alongside"),
]


def d038(d: pd.DataFrame) -> pd.DataFrame:
    """VR on ln W50 (or ln D5-75), standardized L and their product, RV-decile FE."""
    base = d.loc[~d["fomc"]]
    rows = []
    for spec, lcol, m, y, role in D038_SPECS:
        s = base.dropna(subset=[lcol, m, y])
        lz = _z(s[lcol])
        res = fe_ols(s[y], {m: s[m], "L": lz, "interaction": s[m] * lz}, s["rv_decile"])
        for x in [m, "L", "interaction"]:
            rows.append(_row(res, x, test="D-038", spec=spec, y=LABELS[y], role=role))
    return pd.DataFrame(rows)


def d038_verdicts(rows: pd.DataFrame) -> dict:
    def one(spec):
        r = rows.loc[(rows["spec"] == spec) & (rows["x"] == "interaction")].iloc[0]
        if r["p"] < ALPHA:
            v = "supported" if r["coef"] > 0 else "opposite sign (interaction < 0)"
        else:
            v = "no detectable difference"
        return {"verdict": v, "coef": float(r["coef"]), "p": float(r["p"])}
    a, a575, b, a60 = (one(s[0]) for s in D038_SPECS)
    return {"(a)": a, "D5-75": a575, "(b)": b, "VR*(60/10)": a60,
            "fragile": a["verdict"] == "supported" and a575["verdict"] != "supported",
            "a_b_disagree": a["verdict"] != b["verdict"]}


def d038_correlations(d: pd.DataFrame) -> dict:
    """Reported before any regression: how much of each L is concentration again."""
    base = d.loc[~d["fomc"]]
    return {c: float(base[[c, "ln_w50"]].dropna().corr().iloc[0, 1]) for c in ["L_a", "L_b"]}


def d038_table(d: pd.DataFrame) -> pd.DataFrame:
    """Descriptive 2x2: mean VR** for concentrated (W50 in the shortest third of its RV
    decile) vs spread out (longest third), by thin (L in the top third) vs liquid (bottom
    third); middle thirds are left out. FOMC days are their own row, split by the same L
    cutoffs. Cutoffs come from the non-FOMC days."""
    base = d.loc[~d["fomc"]].dropna(subset=["L_a", VR]).copy()
    q = base.groupby("rv_decile")["w50"].rank(pct=True)
    lo, hi = base["L_a"].quantile([1 / 3, 2 / 3])
    fomc = d.loc[d["fomc"]].dropna(subset=["L_a", VR])
    rows = []
    for row_name, data, keep in [("concentrated", base, q <= 1 / 3),
                                 ("spread out", base, q > 2 / 3),
                                 ("FOMC days", fomc, pd.Series(True, index=fomc.index))]:
        for col, lmask in [("liquid before the burst", data["L_a"] <= lo),
                           ("thin before the burst", data["L_a"] > hi)]:
            s = data.loc[keep & lmask, VR]
            rows.append({"row": row_name, "column": col, "mean_vr": s.mean(), "n": int(s.size)})
    return pd.DataFrame(rows)


# --- D-039: ln RV inside the deciles -----------------------------------------------------

def d039(d: pd.DataFrame) -> pd.DataFrame:
    base = d.loc[~d["fomc"]]
    ln_rv = np.log(base["rv"])
    rows = []
    for m in ["w50", "d5_75"]:
        x = f"ln_{m}"
        reg = fe_ols(base[VR], {x: np.log(base[m])}, base["rv_decile"])
        new = fe_ols(base[VR], {x: np.log(base[m]), "ln_rv": ln_rv}, base["rv_decile"])
        rows.append(_row(reg, x, test="D-039", spec="registered H1b"))
        rows.append(_row(new, x, test="D-039", spec="+ ln RV"))
        rows.append(_row(new, "ln_rv", test="D-039", spec="+ ln RV"))
    return pd.DataFrame(rows)


def d039_verdict(rows: pd.DataFrame, x: str = "ln_w50") -> str:
    reg = rows.loc[(rows["spec"] == "registered H1b") & (rows["x"] == x)].iloc[0]
    new = rows.loc[(rows["spec"] == "+ ln RV") & (rows["x"] == x)].iloc[0]
    sig_reg, sig_new = reg["p"] < ALPHA, new["p"] < ALPHA
    if not sig_reg and not sig_new:
        return "holds (stays a null)"
    if sig_reg and sig_new and np.sign(reg["coef"]) == np.sign(new["coef"]):
        return "holds"
    return "changes"


# --- run and report --------------------------------------------------------------------------

def run(daily, close, vix_close, dividends, th) -> dict:
    s37 = d037_sample(d037_frame(daily, close, vix_close, dividends))
    r37 = d037(s37)
    out = {"d037": r37, "d037_verdicts": d037_verdicts(r37),
           "d037_fomc": d037_fomc_compare(s37), "n037": len(s37)}
    s38 = d038_sample(daily, th)
    out["d038_drops"] = drops = d038_drops(s38)
    out["d039"] = r39 = d039(s38)
    out["d039_verdict"] = {"W50": d039_verdict(r39), "D5-75": d039_verdict(r39, "ln_d5_75")}
    if drops["stop"]:                                   # D-038 stop rule: count only
        out["d038"] = None
        out["holm"] = None
        return out
    out["d038_corr"] = d038_correlations(s38)
    out["d038"] = r38 = d038(s38)
    out["d038_verdicts"] = v38 = d038_verdicts(r38)
    out["d038_table"] = d038_table(s38)
    p = [out["d037_verdicts"]["W50"]["p_both"], v38["(a)"]["p"]]
    out["holm"] = dict(zip(["D-037", "D-038"], holm(p)))
    return out


def _fmt(x, nd=4):
    return "" if pd.isna(x) else f"{x:.{nd}f}"


def _reg_table(df: pd.DataFrame, cols: list[str]) -> list[str]:
    lines = ["| " + " | ".join(cols + ["x", "coef", "se", "t", "p", "n", "lag"]) + " |",
             "|" + "---|" * (len(cols) + 7)]
    for _, r in df.iterrows():
        lab = LABELS.get(r["x"], r["x"])
        lines.append("| " + " | ".join([str(r[c]) for c in cols] + [
            lab, _fmt(r["coef"]), _fmt(r["se"]), _fmt(r["t"], 2), _fmt(r["p"], 3),
            str(r["n"]), str(r["lag"])]) + " |")
    return lines


def section(name: str, res: dict) -> list[str]:
    v37 = res["d037_verdicts"]
    L = [f"## {name}", "", "### D-037: same-day VIX", "",
         f"Days used: {res['n037']} (FOMC days in; the main test leaves them out).", "",
         f"**Verdict (W50): {v37['W50']['verdict']}.** 2010-2018: beta "
         f"{_fmt(v37['W50']['coef_2010_2018'])}, p {_fmt(v37['W50']['p_2010_2018'], 3)}; "
         f"2019-2025: beta {_fmt(v37['W50']['coef_2019_2025'])}, "
         f"p {_fmt(v37['W50']['p_2019_2025'], 3)}. D5-75: {v37['D5-75']['verdict']}"
         + (" (fragile under the robustness rule)." if v37["fragile"] else "."), ""]
    L += _reg_table(res["d037"], ["spec", "period", "role"]) + [""]
    L += ["Exploratory: FOMC days against equally concentrated other days (FOMC days in).", "",
          "| group | n | mean d ln VIX | mean residual | se |", "|---|---|---|---|---|"]
    for _, r in res["d037_fomc"].iterrows():
        L.append(f"| {r['group']} | {r['n']} | {_fmt(r['mean_dlnvix'])} | "
                 f"{_fmt(r['mean_resid'])} | {_fmt(r['se_resid'])} |")
    dr = res["d038_drops"]
    L += ["", "### D-038: thinness x concentration", "",
          f"Stop-rule count (FOMC days out): {dr['n_no_L']} of {dr['n']} days have no L "
          f"({dr['share']:.1%}; the rule stops above {MAX_DROP_SHARE:.0%}).", ""]
    if res["d038"] is None:
        L += ["**Stopped under D-038: no regression is reported until a fix is agreed and "
              "logged.**", ""]
    else:
        c, v38 = res["d038_corr"], res["d038_verdicts"]
        L += [f"Correlation with ln W50, before any regression: L (a) {c['L_a']:.3f}; "
              f"L (b) {c['L_b']:.3f}.", "",
              f"**Verdict ((a), deciding): {v38['(a)']['verdict']}** (interaction "
              f"{_fmt(v38['(a)']['coef'])}, p {_fmt(v38['(a)']['p'], 3)}). D5-75: "
              f"{v38['D5-75']['verdict']}"
              + (" (fragile under the robustness rule)" if v38["fragile"] else "")
              + f". (b): {v38['(b)']['verdict']}"
              + (" ((a) decides)." if v38["a_b_disagree"] else ".")
              + f" VR*(60/10): {v38['VR*(60/10)']['verdict']}.", ""]
        L += _reg_table(res["d038"], ["spec", "y", "role"]) + [""]
        L += ["2x2 (descriptive): mean VR**, middle thirds left out.", "",
              "| | liquid before the burst | thin before the burst |", "|---|---|---|"]
        t = res["d038_table"]
        for row in ["concentrated", "spread out", "FOMC days"]:
            cells = [t.loc[(t["row"] == row) & (t["column"] == col)].iloc[0]
                     for col in ["liquid before the burst", "thin before the burst"]]
            L.append(f"| {row} | " + " | ".join(f"{_fmt(x['mean_vr'], 3)} (n {x['n']})"
                                                for x in cells) + " |")
        h = res["holm"]
        L += ["", f"Holm over the two verdicts: D-037 {h['D-037']:.3f}, D-038 {h['D-038']:.3f}."]
    L += ["", "### D-039: ln RV inside the deciles (robustness line)", "",
          f"W50: {res['d039_verdict']['W50']}. D5-75: {res['d039_verdict']['D5-75']}.", ""]
    L += _reg_table(res["d039"], ["spec"]) + [""]
    return L


def main(symbol: str = "SPY") -> None:
    results = {}
    for name, tag in RUNS:
        if not (config.PROCESSED / f"{symbol}_daily{tag}.parquet").exists():
            if tag == "_nospikes":
                sys.exit("SPY_daily_nospikes.parquet is missing. Run once:\n"
                         "    python scripts/run_all.py --stages clean,measures --drop-spikes")
            continue
        daily, close, vix_close, div = h2_tests.load_inputs(symbol, tag)
        results[name] = run(daily, close, vix_close, div, thinness(symbol, tag, daily))
    lines = ["# Registered extensions (D-037 to D-039)", "",
             "Written by `scripts/depth_tests.py`. Registered after the v1 results were seen, "
             "before this code was written or run (DECISIONS.md D-037 to D-039, pushed as "
             "28d03bd). How each outcome is read: `paper/interpretation_table.md`, "
             "Registered extensions.", ""]
    rows = []
    for name, res in results.items():
        lines += section(name, res)
        for part in ["d037", "d038", "d039"]:
            if res.get(part) is not None:
                rows.append(res[part].assign(block=part, run=name))
    config.REPORTS.mkdir(parents=True, exist_ok=True)
    out = config.REPORTS / "depth_results.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    pd.concat(rows, ignore_index=True).to_csv(config.REPORTS / "depth_results.csv", index=False)
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main(*sys.argv[1:])
