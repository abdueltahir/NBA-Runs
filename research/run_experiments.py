import sys
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research"))
import harness as H

D = pd.read_parquet(ROOT / "v3" / "v3_games.parquet")
F = pd.read_parquet(ROOT / "research" / "extra_feats.parquet").drop_duplicates(["Date", "Home", "Away"])
D = D.merge(F, on=["Date", "Home", "Away"], how="left")
D["d_rest_c"] = D.d_rest.clip(-3, 3)
FORM = ["d_form10", "d_form_ewm", "d_ats10", "d_form_minus_season"]
TRAVEL = ["d_rest_c", "h_three_in_four", "a_three_in_four", "d_g_last7", "a_travel_km", "h_travel_km",
          "a_km7", "a_tz_shift", "a_tz_east", "a_at_altitude", "a_road_trip_len", "d_home_after_trip"]
for c in FORM + TRAVEL:
    D[c] = D[c].fillna(0.0)
D["early"] = D.gp_min < 15
BASE = H.v3.FEATS

def run(name, feats, alpha=200.0, thr=1.0, mask=None, r=None):
    if r is None:
        r = H.fit_predict(D, feats, alpha)
    g = H.grade(D, r, thr, mask)
    return r, g

def equal_volume(r, n_target):
    """thr that gives the same number of leans as the baseline (fair comparison when residual scale changes)."""
    te = D.loc[r.index]; ok = ~te.home_cover.isna()
    a = np.sort(np.abs(r[ok].values))[::-1]
    return a[n_target - 1]

rows = []
r0, g0 = run("baseline", BASE)
rows.append({**H.summary("Baseline v3 (|r|>=1.0)", g0), "p_vs_baseline": np.nan})
N0 = g0["n"]

def add(name, r, g):
    rows.append({**H.summary(name, g), "p_vs_baseline": round(H.paired_boot(g0["won"], g["won"]), 3)})

# ---- 1. thresholds ----
for t in (1.25, 1.5):
    g = H.grade(D, r0, t); add(f"Threshold |r|>={t}", r0, g)
# out-of-sample threshold choice: pick best thr on 2017-21, apply to 2022-26
early_s = D.loc[r0.index].season <= 2021
best = None
for t in np.arange(0.8, 1.81, 0.1):
    g = H.grade(D, r0[early_s], t)
    if g["n"] >= 30 and (best is None or g["roi"] > best[1]):
        best = (round(t, 1), g["roi"], g["n"])
g_late_base = H.grade(D, r0[~early_s], 1.0)
g_late = H.grade(D, r0[~early_s], best[0])
rows.append({**H.summary(f"Thr picked on 2017-21 ({best[0]}), tested 2022-26", g_late), "p_vs_baseline": np.nan})
rows.append({**H.summary("  baseline 1.0 on 2022-26 only", g_late_base), "p_vs_baseline": np.nan})

# ---- 2. current-season weighting (K, RHO) ----
import model as v3
grid = []
for K in (4, 8, 12, 20, 30):
    for RHO in (0.4, 0.65, 0.8):
        v3.K, v3.RHO = float(K), RHO
        Dk = v3.build().merge(D[["Date", "Home", "Away"]], on=["Date", "Home", "Away"])
        rk = H.fit_predict(Dk, BASE)
        gk = H.grade(Dk, rk, 1.0)
        thr_eq = np.sort(np.abs(rk[~Dk.loc[rk.index].home_cover.isna()].values))[::-1][N0 - 1]
        ge = H.grade(Dk, rk, thr_eq)
        mae = float(np.abs(Dk.loc[rk.index].resid - rk).mean())
        grid.append(dict(K=K, RHO=RHO, n=gk["n"], ats=round(gk["ats"] * 100, 1), roi=round(gk["roi"] * 100, 1),
                         ats_eqvol=round(ge["ats"] * 100, 1), mae=round(mae, 4)))
v3.K, v3.RHO = 12.0, 0.65
v3.build()  # restore production parquet
G = pd.DataFrame(grid)

# ---- 3/4. form and travel/rest features ----
for name, feats in [("+ recent form", BASE + FORM), ("+ travel/rest", BASE + TRAVEL), ("+ form + travel/rest", BASE + FORM + TRAVEL)]:
    r, g = run(name, feats)
    add(name + " (|r|>=1.0)", r, g)
    t_eq = equal_volume(r, N0)
    add(name + f" (same volume, |r|>={t_eq:.2f})", r, H.grade(D, r, t_eq))
    mae0 = float(np.abs(D.loc[r0.index].resid - r0).mean()); mae = float(np.abs(D.loc[r.index].resid - r).mean())
    print(f"{name}: MAE of residual {mae:.4f} vs baseline {mae0:.4f}")

# early-season only: form features
r, g = run("form", BASE + FORM)
add("+ recent form, early season only (GP<15)", r, H.grade(D, r, 1.0, D.early))
add("  baseline, early season only (GP<15)", r0, H.grade(D, r0, 1.0, D.early))
add("  baseline, GP>=15 only", r0, H.grade(D, r0, 1.0, ~D.early))

pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 60)
R = pd.DataFrame(rows)
print(R.to_string(index=False))
print("\nK/RHO grid (walk-forward 2017-26):\n", G.to_string(index=False))
R.to_csv(ROOT / "research" / "results.csv", index=False); G.to_csv(ROOT / "research" / "k_rho_grid.csv", index=False)
