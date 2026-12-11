"""Research harness: walk-forward ATS evaluation of v3 variants (does not touch production code).

Protocol: for each test season S in 2017..2026, fit on seasons < S, predict S.
Lean = |predicted residual| >= thr. ATS graded at -110, pushes dropped.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import binomtest
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "v3"))
import model as v3  # noqa: E402

TEST_SEASONS = list(range(2017, 2027))
BE = 110 / 210  # 52.38%


def fit_predict(D, feats, alpha=200.0, seasons=TEST_SEASONS, train_filter=None):
    out = []
    for S in seasons:
        tr, te = D[D.season < S], D[D.season == S]
        if train_filter is not None:
            tr = tr[train_filter(tr)]
        m = make_pipeline(StandardScaler(), Ridge(alpha=alpha))
        m.fit(tr[feats].values, tr.resid.values)
        out.append(pd.Series(m.predict(te[feats].values), index=te.index))
    return pd.concat(out)


def grade(D, r, thr=1.0, mask=None):
    te = D.loc[r.index]
    c = te.home_cover.values
    pick = ~np.isnan(c) & (np.abs(r.values) >= thr)
    if mask is not None:
        pick &= mask.loc[r.index].values
    won = (r.values[pick] > 0) == (c[pick] == 1)
    n, w = int(pick.sum()), int(won.sum())
    roi = (w * 100 / 110 - (n - w)) / n if n else np.nan
    p_be = binomtest(w, n, BE, alternative="greater").pvalue if n else np.nan
    return dict(n=n, w=w, ats=w / n if n else np.nan, roi=roi, p_vs_breakeven=p_be,
                won=pd.Series(won, index=te.index[pick]))


def summary(name, g):
    return dict(variant=name, n=g["n"], ats=round(g["ats"] * 100, 1), roi=round(g["roi"] * 100, 1),
                p_vs_breakeven=round(g["p_vs_breakeven"], 3))


def paired_boot(base_won, new_won, B=5000, seed=0):
    """Bootstrap the difference in per-bet ROI (new - base), resampling games (season-blocked not needed for iid games)."""
    rng = np.random.default_rng(seed)
    idx = base_won.index.union(new_won.index)
    pb = pd.Series(np.nan, index=idx); pb[base_won.index] = np.where(base_won, 100 / 110, -1)
    pn = pd.Series(np.nan, index=idx); pn[new_won.index] = np.where(new_won, 100 / 110, -1)
    a, b = pb.values, pn.values
    diffs = []
    for _ in range(B):
        s = rng.integers(0, len(idx), len(idx))
        diffs.append(np.nanmean(b[s]) - np.nanmean(a[s]))
    diffs = np.array(diffs)
    return float(np.mean(diffs <= 0))  # one-sided p that new is not better
