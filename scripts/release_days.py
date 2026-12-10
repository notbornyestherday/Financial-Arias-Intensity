#!/usr/bin/env python
"""D-015, run under D-040: H1b without the ISM 10:00 release days (exploratory).

D-015 (2026-10-09, decided before any H1 result) named an exploratory version of H1b that
also leaves out the ISM Manufacturing and ISM Services release days. It was not run with H1
or in the robustness run; D-040 records that and fixes how it is run and read, before this
script runs on data (interpretation rows in ``paper/interpretation_table.md``).

The registered H1b sample (``h1_tests.test_sample``, FOMC days out) is fitted as registered,
then with every date in ``ref/macro_dates.csv`` also left out: VR** on ln W50 (how it is
read) and on ln D5-75 (robustness rule), RV-decile fixed effects, Newey-West with the
registered lag. The RV deciles are not re-cut: each day keeps the decile it has in the
registered sample, as in the Fed Chair version (D-025 a), so the only change is which days
are in.

The release flag is built from the file and checked against the daily table's
``macro_release`` column (written by run_all.py from the same file); if they disagree on any
test day, the script stops before fitting anything.

Both runs, as for H1: flagged prints removed (primary) and kept.

    python scripts/release_days.py

Writes ``reports/release_days_results.md`` and ``reports/release_days_results.csv``.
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
from fai import config  # noqa: E402
from fai.inference import fe_ols  # noqa: E402
from fai.sessions import load_macro_dates  # noqa: E402

ALPHA = 0.05
VR = h1_tests.PRIMARY_VR                           # VR** (D-024)
RUNS = [("Primary: flagged prints removed", "_nospikes"), ("Flagged prints kept", "")]
SPEC_REG = "registered (FOMC days out)"
SPEC_ALT = "FOMC and ISM release days out (D-015)"
XS = {"ln_w50": "decides how it is read", "ln_d5_75": "robustness rule"}
LABELS = {"ln_w50": "ln W50", "ln_d5_75": "ln D5-75"}


def sample(daily: pd.DataFrame) -> pd.DataFrame:
    """The registered H1 sample with ln W50 and ln D5-75."""
    d = h1_tests.test_sample(daily)
    d["ln_w50"] = np.log(d[h1_tests.PRIMARY_M])
    d["ln_d5_75"] = np.log(d[h1_tests.ROBUST_M])
    return d


def release_flag(d1: pd.DataFrame, release_days: pd.DatetimeIndex) -> pd.Series:
    """True on ISM release days, built from the file and checked against the daily table."""
    flag = pd.Series(d1.index.isin(release_days), index=d1.index)
    if "macro_release" not in d1.columns:
        raise ValueError("daily table lacks macro_release: rerun the measures stage "
                         "(python scripts/run_all.py --stages measures, and with --drop-spikes)")
    stored = d1["macro_release"].astype(bool).to_numpy()
    bad = d1.index[flag.to_numpy() != stored]
    if len(bad):
        raise ValueError(f"ref/macro_dates.csv and the daily table's macro_release flag "
                         f"disagree on {len(bad)} test days (first {bad[0].date()}): rerun the "
                         "measures stage for both print versions before this check")
    return flag


def _row(res: pd.DataFrame, x: str, spec: str) -> dict:
    r = res.loc[x]
    return {"test": "H1b", "part": "D-015", "spec": spec, "x": x, "role": XS[x],
            "coef": r["coef"], "se": r["se"], "t": r["t"], "p": r["p"], "n": int(r["n"]),
            "lag": int(r["lag"])}


def release_days_h1b(d1: pd.DataFrame, release_days: pd.DatetimeIndex,
                     uncertain_days: pd.DatetimeIndex | None = None
                     ) -> tuple[pd.DataFrame, dict]:
    """H1b as registered and with the release days also out, for ln W50 and ln D5-75."""
    rel = release_flag(d1, release_days)
    fomc = d1["fomc"].astype(bool)
    reg = d1.loc[~fomc]
    alt = d1.loc[~fomc & ~rel]
    rows = []
    for x in XS:
        for spec, base in [(SPEC_REG, reg), (SPEC_ALT, alt)]:
            res = fe_ols(base[VR], {x: base[x]}, base["rv_decile"])
            rows.append(_row(res, x, spec))
    listed = release_days[(release_days >= h1_tests.TEST_YEARS[0])
                          & (release_days <= h1_tests.TEST_YEARS[1])]
    unc = pd.DatetimeIndex([]) if uncertain_days is None else uncertain_days
    info = {"release_days_listed_2010_2025": int(listed.nunique()),
            "release_days_test_days": int(rel.sum()),
            "release_days_also_fomc": int((rel & fomc).sum()),
            "release_days_dropped": int((rel & ~fomc).sum()),
            "dropped_from_ambiguous_months": int((rel & ~fomc & d1.index.isin(unc)).sum()),
            "n_registered": int(len(reg)), "n_without_release_days": int(len(alt))}
    return pd.DataFrame(rows), info


def reading(rows: pd.DataFrame) -> str:
    """The interpretation-table row the result falls in (D-040), stated mechanically."""
    alt = rows.loc[rows["spec"] == SPEC_ALT].set_index("x")
    w, d = alt.loc["ln_w50"], alt.loc["ln_d5_75"]
    w_sig, d_sig = w["p"] < ALPHA, d["p"] < ALPHA
    if w_sig and w["coef"] > 0:
        if d_sig and d["coef"] > 0:
            return "b becomes significantly positive, and D5-75 agrees"
        return "b significantly positive with W50 only (fragile)"
    if w_sig and w["coef"] < 0:
        return "b becomes significantly negative"
    if d_sig and d["coef"] > 0:
        return "b stays near zero with W50; significantly positive with D5-75 only"
    return "b stays near zero (not significant)"


def section(name: str, rows: pd.DataFrame, info: dict) -> list[str]:
    lines = [f"## {name}", "",
             f"{info['release_days_listed_2010_2025']} release days listed for 2010-2025; "
             f"{info['release_days_test_days']} are H1 test days, of which "
             f"{info['release_days_also_fomc']} are also FOMC days (already out). "
             f"{info['release_days_dropped']} days dropped "
             f"({info['dropped_from_ambiguous_months']} from months where ISM's rule is "
             f"ambiguous and both candidate days are listed): n "
             f"{info['n_registered']:,} -> {info['n_without_release_days']:,}.", "",
             f"**Reading (D-040 rows): {reading(rows)}.**", "",
             "| spec | x | role | b | se | t | p | n | lag |",
             "|---|---|---|---|---|---|---|---|---|"]
    for r in rows.itertuples():
        lines.append(f"| {r.spec} | {LABELS[r.x]} | {r.role} | {r.coef:+.4f} | {r.se:.4f} | "
                     f"{r.t:+.2f} | {r.p:.3f} | {r.n} | {r.lag} |")
    return lines + [""]


def main(symbol: str = "SPY") -> None:
    macro = load_macro_dates()
    if macro.empty:
        sys.exit("ref/macro_dates.csv is missing or empty (D-015, D-017)")
    days = pd.DatetimeIndex(macro.index.unique())
    certain = macro["certain"].astype(str).str.lower().eq("true")
    uncertain = pd.DatetimeIndex(macro.index[~certain].unique())
    lines = ["# H1b without the ISM release days (D-015, run under D-040; exploratory)", "",
             "Written by `scripts/release_days.py`. Declared in D-015 before any H1 result; "
             "not run until D-040. Reported next to the registered H1b and the Fed Chair "
             "version (D-025 a), never instead; outside the Holm family. How each outcome is "
             "read was written before the run (`paper/interpretation_table.md`).", ""]
    out_rows = []
    for name, tag in RUNS:
        path = config.PROCESSED / f"{symbol}_daily{tag}.parquet"
        if not path.exists():
            if tag == "_nospikes":
                sys.exit("SPY_daily_nospikes.parquet is missing. Run once:\n"
                         "    python scripts/run_all.py --stages clean,measures --drop-spikes")
            continue
        d1 = sample(pd.read_parquet(path))
        rows, info = release_days_h1b(d1, days, uncertain)
        lines += section(name, rows, info)
        out_rows.append(rows.assign(run=name))
    config.REPORTS.mkdir(parents=True, exist_ok=True)
    out = config.REPORTS / "release_days_results.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    pd.concat(out_rows, ignore_index=True).to_csv(
        config.REPORTS / "release_days_results.csv", index=False)
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main(*sys.argv[1:])
