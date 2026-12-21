"""Backtest scorecard with a frozen holdout season.

usage: python v3/backtest_scorecard.py   (after v2/build_dataset.py and v3/model.py)
       -> prints markdown and writes v3/backtest_scorecard.md

Protocol
  - Walk-forward: for each season S, fit on seasons < S and predict S (no future data).
  - Development seasons 2017-25 are where ideas get tested. 2025-26 (season 2026) is the HOLDOUT:
    report it, never tune on it. A change ships only if it wins on 2017-25 first and then holds up here.
  - Multiple testing: about 15 variants have been tried (research/v3-backtests). With that many tries,
    a single p < 0.05 is expected by luck; treat p < 0.05/15 = 0.0033 as the bar for "real".
Sections: ATS leans (with confidence ranges, by season), the early-season rule, v3 winner vs the
no-vig moneyline market (paired bootstrap of the log-loss difference), calibration.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "v3"))
import model as v3  # noqa: E402
import stats as S  # noqa: E402

N_VARIANTS_TRIED = 15
LEAN = v3.LEAN_PTS


def walk_forward(D):
    out = []
    for s in v3.DEV_SEASONS + [v3.HOLDOUT_SEASON]:
        tr, te = D[D.season < s], D[D.season == s]
        m, sig = v3.fit(tr)
        r = m.predict(te[v3.FEATS].values)
        t = te.copy()
        t["r"], t["sigma"] = r, sig
        out.append(t)
    P = pd.concat(out)
    from scipy.stats import norm
    P["p_win"] = norm.cdf((P.spread + P.r) / P.sigma)
    P["p_cov"] = norm.cdf(P.r / P.sigma)
    P["split"] = np.where(P.season == v3.HOLDOUT_SEASON, "holdout", "dev")
    return P


def ats_line(label, d):
    n, h = len(d), int(d.won.sum())
    if n == 0:
        return f"| {label} | 0 | - | - | - | - |"
    lo, hi = S.wilson(h, n)
    roi = (h * 100 / 110 - (n - h)) / n
    return (f"| {label} | {n} | {100 * h / n:.1f}% | {100 * lo:.1f}–{100 * hi:.1f}% | {100 * roi:+.1f}% | "
            f"{S.p_above(h, n, S.BREAK_EVEN):.3f} |")


def boot_diff(y, pa, pb, B=2000, seed=0):
    """Mean log-loss difference (a - b) and its 95% bootstrap range; < 0 means a is better."""
    eps = 1e-4
    la = -(y * np.log(np.clip(pa, eps, 1 - eps)) + (1 - y) * np.log(np.clip(1 - pa, eps, 1 - eps)))
    lb = -(y * np.log(np.clip(pb, eps, 1 - eps)) + (1 - y) * np.log(np.clip(1 - pb, eps, 1 - eps)))
    d = la - lb
    rng = np.random.default_rng(seed)
    bs = np.array([d[rng.integers(0, len(d), len(d))].mean() for _ in range(B)])
    return d.mean(), np.percentile(bs, [2.5, 97.5])


def main():
    D = pd.read_parquet(ROOT / "v3" / "v3_games.parquet")
    P = walk_forward(D)
    md = ["# v3 backtest scorecard", "",
          f"Walk-forward: train on seasons before S, test on S. Development: {v3.DEV_SEASONS[0]}-{v3.DEV_SEASONS[-1]}. "
          f"Frozen holdout: {v3.HOLDOUT_SEASON} (2025-26). About {N_VARIANTS_TRIED} variants have been tried, so the "
          f"bar for a real effect is p < {0.05 / N_VARIANTS_TRIED:.4f}, not 0.05.", ""]

    # ---- ATS ----
    A = P[~P.home_cover.isna() & (P.r.abs() >= LEAN)].copy()
    A["won"] = (A.r > 0) == (A.home_cover == 1)
    A["early"] = A.gp_min < 15
    md += ["## v3 ATS leans (|residual| ≥ 1.0 pt), break-even 52.4%", "",
           "| Set | Leans | Hit rate | 95% range | ROI at -110 | p (beats break-even) |", "|---|---|---|---|---|---|",
           ats_line("Development 2017-25", A[A.split == "dev"]),
           ats_line("Holdout 2025-26", A[A.split == "holdout"]),
           ats_line("All 2017-26", A), ""]
    md += ["By season:", "", "| Season | Leans | Hit rate | 95% range | ROI at -110 | p |", "|---|---|---|---|---|---|"]
    for s, d in A.groupby("season"):
        md.append(ats_line(str(s) + (" (holdout)" if s == v3.HOLDOUT_SEASON else ""), d))
    allh, alln = int(A.won.sum()), len(A)
    need = S.n_needed(allh / alln, S.BREAK_EVEN)
    md += ["", f"At the backtest rate ({100 * allh / alln:.1f}%), proving the edge at the usual 5% level with 80% power "
           f"takes about {need:,} leans" + (f" (we have {alln:,})." if need else "."), ""]

    # ---- early-season rule ----
    md += ["## Early-season rule (either team < 15 games played)", "",
           "| Set | Leans | Hit rate | 95% range | ROI at -110 | p |", "|---|---|---|---|---|---|",
           ats_line("Early, development", A[(A.split == "dev") & A.early]),
           ats_line("Early, holdout", A[(A.split == "holdout") & A.early]),
           ats_line("Later, development", A[(A.split == "dev") & ~A.early]),
           ats_line("Later, holdout", A[(A.split == "holdout") & ~A.early]), "",
           "The early-season rule was found by looking at all of 2017-26, so the holdout row is not a clean test. "
           "The clean test is live: 2026-27 picks (see daily/scorecard.md) and the start of 2027-28.", ""]

    # ---- winner vs market ----
    md += ["## v3 winner vs the market (no-vig moneyline)", "",
           "| Set | Games | v3 log loss | Market log loss | Difference (v3 - market) | 95% range | v3 Brier | Market Brier |",
           "|---|---|---|---|---|---|---|---|"]
    for label, d in (("Development", P[P.split == "dev"]), ("Holdout", P[P.split == "holdout"])):
        y = d.home_win.values.astype(float)
        diff, (lo, hi) = boot_diff(y, d.p_win.values, d.mkt_home_p.values)
        md.append(f"| {label} | {len(d)} | {S.log_loss(list(d.p_win), list(y)):.4f} | "
                  f"{S.log_loss(list(d.mkt_home_p), list(y)):.4f} | {diff:+.4f} | {lo:+.4f} to {hi:+.4f} | "
                  f"{S.brier(list(d.p_win), list(y)):.4f} | {S.brier(list(d.mkt_home_p), list(y)):.4f} |")
    dis = P[(P.p_win > .5) != (P.mkt_home_p > .5)]
    h = int(((dis.p_win > .5) == (dis.home_win == 1)).sum())
    lo, hi = S.wilson(h, len(dis))
    md += ["", f"Games where v3 and the market pick different winners: {len(dis)} of {len(P)}; v3 won {h} "
           f"({100 * h / max(len(dis), 1):.1f}%, 95% range {100 * lo:.1f}–{100 * hi:.1f}%). "
           "If v3 isn't clearly above 50% here, its winner picks add nothing beyond the favorite.", ""]

    # ---- calibration ----
    md += ["## Calibration (development seasons)", ""]
    dev = P[P.split == "dev"]
    fav_p = np.maximum(dev.p_win, 1 - dev.p_win)
    fav_y = np.where(dev.p_win >= .5, dev.home_win, 1 - dev.home_win)
    cov = dev[~dev.home_cover.isna()]
    side_p = np.maximum(cov.p_cov, 1 - cov.p_cov)
    side_y = np.where(cov.p_cov >= .5, cov.home_cover, 1 - cov.home_cover)
    for label, p, y, edges in (("v3 winner (favorite's probability)", fav_p, fav_y, None),
                               ("v3 ATS cover probability", side_p, side_y, (0.5, 0.52, 0.54, 0.56, 0.58, 0.6, 1.0001))):
        cal = S.calibration(list(p), list(y), edges) if edges else S.calibration(list(p), list(y))
        md += [f"**{label}** (n={len(y)})", "", "| Predicted | n | Avg predicted | Actual | 95% range |", "|---|---|---|---|---|"]
        md += [f"| {c['bucket']} | {c['n']} | {100 * c['predicted']:.1f}% | {100 * c['actual']:.1f}% | "
               f"{100 * c['ci'][0]:.1f}–{100 * c['ci'][1]:.1f}% |" for c in cal]
        md.append("")
    text = "\n".join(md) + "\n"
    (ROOT / "v3" / "backtest_scorecard.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
