"""Live scorecard: how sure can we be that each model beats its baseline?

usage: python v3/scorecard.py [daily/ledger.json]   -> prints markdown, writes daily/scorecard.md + daily/scorecard.json

For every active model: record, hit rate with a 95% confidence interval, one-sided p-value against
its baseline, and how many more picks it would take to prove the current rate (80% power).
Also:
  - calibration: predicted vs actual hit rate by probability bucket (Brier score, log loss)
  - v3 winner vs the market on the same games: Brier/log loss against the spread-implied
    probability and against no-vig moneyline odds, and the record when v3 disagrees with the market
  - closing line value (CLV) for ATS picks: points gained between the logged line and the close
    (needs daily/<date>/lines.json from v3/espn_lines.py)
  - the pre-registered early-season rule (v3 ATS leans while either team has < 15 games played)

Dependency-free (no pandas) so it also runs in GitHub Actions.
"""
import csv, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "v3"))
import stats as S  # noqa: E402
from teams import ABBR  # noqa: E402
from report import categories  # noqa: E402

NAME = {v: k for k, v in ABBR.items()}
EARLY_GP = 15
# Before daily teams.csv files exist (first one: 2026-11-28, min GP 17) we estimate the date the
# last team reached 15 games played from the league's ~3.5 games/week pace.
EARLY_END_EST = {"2027": "2026-11-24"}
HOLDOUT_NOTE = "2025-26 (season 2026) is the frozen backtest holdout; live 2026-27 picks are fully out of sample."


def season_of(day):
    y, m = int(day[:4]), int(day[5:7])
    return str(y + 1 if m >= 8 else y)


def graded(rs):
    return [r for r in rs if r["outcome"] in ("hit", "miss", "close")]


def hits(rs):
    return sum(r["outcome"] == "hit" for r in rs)


# ---------- per-day side files ----------
_cache = {}


def day_file(day, name):
    key = (day, name)
    if key not in _cache:
        p = ROOT / "daily" / day / name
        if not p.exists():
            _cache[key] = None
        elif name.endswith(".json"):
            _cache[key] = json.loads(p.read_text())
        else:
            with p.open(newline="") as f:
                _cache[key] = list(csv.DictReader(f))
    return _cache[key]


def gp_min(r):
    """Games played by the less-experienced team at pick time (row -> predictions.csv -> teams.csv -> date)."""
    if r.get("gp_min") is not None:
        return int(r["gp_min"]), "logged"
    a, h = r["game"].split("@")
    for p in day_file(r["date"], "predictions.csv") or []:
        if p.get("away") == NAME.get(a) and p.get("home") == NAME.get(h) and p.get("gp_min"):
            return int(float(p["gp_min"])), "predictions"
    t = {x["TEAM"]: x for x in day_file(r["date"], "teams.csv") or []}
    if NAME.get(a) in t and NAME.get(h) in t:
        return int(min(float(t[NAME[a]]["GP"]), float(t[NAME[h]]["GP"]))), "teams.csv"
    end = EARLY_END_EST.get(season_of(r["date"]))
    if end:
        return (0 if r["date"] < end else EARLY_GP), "date estimate"
    return None, "unknown"


def closing(r):
    for x in day_file(r["date"], "lines.json") or []:
        if x["game"] == r["game"]:
            return x
    return None


def pick_ml(r):
    """Moneylines at pick time: games.json home_ml/away_ml, else parsed from the notes ('ML -290/+235')."""
    a, h = r["game"].split("@")
    for g in day_file(r["date"], "games.json") or []:
        if g.get("away") != NAME.get(a) or g.get("home") != NAME.get(h):
            continue
        if g.get("home_ml") is not None and g.get("away_ml") is not None:
            return float(g["home_ml"]), float(g["away_ml"])
        m = re.search(r"ML ([-+]\d+)\s*/\s*([-+]\d+)", g.get("notes", ""))
        if m:
            x, y = float(m.group(1)), float(m.group(2))
            # notes list the favorite's price first or the home price first depending on the source;
            # the spread tells us who is favored, and the favorite has the lower (more negative) price
            home_fav = g.get("home_spread", 0) < 0
            fav, dog = min(x, y), max(x, y)
            return (fav, dog) if home_fav else (dog, fav)
    return None


def home_prob(r):
    a, h = r["game"].split("@")
    return r["prob"] if r["pick"] == h else 1 - r["prob"]


def home_won(r):
    a, h = r["game"].split("@")
    won = r["pick"] if r["outcome"] == "hit" else (a if r["pick"] == h else h)
    return 1 if won == h else 0


def clv(r, close_spread):
    """Points of line value: + means the logged number was better than the close."""
    a, h = r["game"].split("@")
    side = r["pick"].split()[0]
    return (r["line"] - close_spread) if side == h else (close_spread - r["line"])


# ---------- sections ----------
def fmt_pct(x):
    return f"{100 * x:.1f}%"


def model_table(rows):
    out, js = [], []
    out.append("| Model | Record | Hit rate | 95% range | Baseline | p (beats baseline) | Verdict | Picks to prove |")
    out.append("|---|---|---|---|---|---|---|---|")
    cats = categories(rows)
    early, late = early_split(rows)
    cats.append(("v3 ATS early (GP<15)", early, 52.4, "break-even"))
    mk = [r for r in rows if r["model"] == "market" and r["market"] == "winner"]
    mh = hits(graded(mk))
    cats.append(("v3 winner (market check only)", [r for r in rows if r["model"] == "v3" and r["market"] == "winner"],
                 100 * mh / max(len(graded(mk)), 1), "market"))
    for label, rs, base, blabel in cats:
        g = graded(rs)
        n, h = len(g), hits(g)
        if n == 0:
            continue
        p0 = base / 100
        lo, hi = S.wilson(h, n)
        p = S.p_above(h, n, p0)
        rate = h / n
        verdict = "proven above" if lo > p0 else "above, not proven" if rate > p0 else "not above"
        need = S.n_needed(rate, p0) if rate - p0 >= 0.01 else None
        if lo > p0:
            more = "done"
        elif rate <= p0:
            more = "-"
        elif need is None or need > 5000:
            more = "edge too small to prove"
        elif need <= n:
            more = "a few more"
        else:
            more = f"~{need:,} total"
        out.append(f"| {label} | {h}-{n - h} | {fmt_pct(rate)} | {fmt_pct(lo)}–{fmt_pct(hi)} | {base:.3g}% {blabel} | "
                   f"{p:.3f} | {verdict} | {more} |")
        js.append(dict(model=label, hits=h, n=n, rate=rate, ci=[lo, hi], baseline=p0, baseline_label=blabel,
                       p_value=p, verdict=verdict, picks_needed=need))
    return out, js


def early_split(rows):
    early, late = [], []
    for r in rows:
        if r["model"] == "v3" and r["market"] == "ats":
            g, _ = gp_min(r)
            if g is not None:
                (early if g < EARLY_GP else late).append(r)
    return early, late


def calibration_section(rows):
    out, js = [], {}
    groups = [
        ("Top performer (PICK + lean)", [r for r in rows if r["model"] == "top_perf_v2" and r.get("tier") in ("PICK", "lean")]),
        ("v3 winner", [r for r in rows if r["model"] == "v3" and r["market"] == "winner"]),
        ("v3 ATS cover", [r for r in rows if r["model"] == "v3" and r["market"] == "ats"]),
    ]
    for label, rs in groups:
        g = [r for r in graded(rs) if r.get("prob") is not None]
        if not g:
            continue
        probs = [r["prob"] for r in g]
        ys = [1 if r["outcome"] == "hit" else 0 for r in g]
        b, ll = S.brier(probs, ys), S.log_loss(probs, ys)
        out.append(f"**{label}** (n={len(g)}): Brier {b:.3f}, log loss {ll:.3f}")
        out.append("")
        out.append("| Predicted | n | Avg predicted | Actual | 95% range |")
        out.append("|---|---|---|---|---|")
        cal = S.calibration(probs, ys)
        for c in cal:
            out.append(f"| {c['bucket']} | {c['n']} | {fmt_pct(c['predicted'])} | {fmt_pct(c['actual'])} | "
                       f"{fmt_pct(c['ci'][0])}–{fmt_pct(c['ci'][1])} |")
        out.append("")
        js[label] = dict(n=len(g), brier=b, log_loss=ll, buckets=cal)
    return out, js


def winner_vs_market(rows):
    v3 = {(r["date"], r["game"]): r for r in graded(rows) if r["model"] == "v3" and r["market"] == "winner"}
    mk = {(r["date"], r["game"]): r for r in graded(rows) if r["model"] == "market" and r["market"] == "winner"}
    keys = sorted(set(v3) & set(mk))
    if not keys:
        return [], {}
    y = [home_won(v3[k]) for k in keys]
    pv = [home_prob(v3[k]) for k in keys]
    pm = [home_prob(mk[k]) for k in keys]
    out = [f"Same {len(keys)} games. Lower is better.", "",
           "| Probability source | Brier | Log loss |", "|---|---|---|",
           f"| v3 | {S.brier(pv, y):.4f} | {S.log_loss(pv, y):.4f} |",
           f"| Market (spread-implied) | {S.brier(pm, y):.4f} | {S.log_loss(pm, y):.4f} |"]
    js = dict(n=len(keys), v3=dict(brier=S.brier(pv, y), log_loss=S.log_loss(pv, y)),
              market_spread=dict(brier=S.brier(pm, y), log_loss=S.log_loss(pm, y)))
    # no-vig moneyline (pick time, else close) where we have prices
    ml = []
    for k, yy, p in zip(keys, y, pv):
        r = v3[k]
        m = pick_ml(r)
        src = "pick"
        if m is None:
            c = closing(r)
            if c and c.get("close_home_ml") is not None and c.get("close_away_ml") is not None:
                m, src = (c["close_home_ml"], c["close_away_ml"]), "close"
        if m:
            ml.append((yy, p, S.no_vig(*m)))
    if ml:
        yy = [a for a, _, _ in ml]; p3 = [b for _, b, _ in ml]; pn = [c for _, _, c in ml]
        out.append(f"| v3, games with moneylines (n={len(ml)}) | {S.brier(p3, yy):.4f} | {S.log_loss(p3, yy):.4f} |")
        out.append(f"| Market no-vig moneyline (same games) | {S.brier(pn, yy):.4f} | {S.log_loss(pn, yy):.4f} |")
        js["no_vig"] = dict(n=len(ml), v3=dict(brier=S.brier(p3, yy), log_loss=S.log_loss(p3, yy)),
                            market=dict(brier=S.brier(pn, yy), log_loss=S.log_loss(pn, yy)))
    dis = [k for k in keys if v3[k]["pick"] != mk[k]["pick"]]
    h = hits([v3[k] for k in dis])
    out.append("")
    if dis:
        lo, hi = S.wilson(h, len(dis))
        out.append(f"When v3 picks a different winner than the market: {h}-{len(dis) - h} "
                   f"({fmt_pct(h / len(dis))}, 95% range {fmt_pct(lo)}–{fmt_pct(hi)}). "
                   "This is the only place v3 winner can add anything; the market favorite wins the rest.")
    else:
        out.append("v3 has picked the same winner as the market in every game, so its winner record "
                   "is the market's record and shows no skill of its own.")
    js["disagreements"] = dict(n=len(dis), hits=h)
    return out, js


def clv_section(rows):
    out, js = [], {}
    for label, f in (("v3 ATS lean", lambda r: r["model"] == "v3" and r["market"] == "ats"),
                     ("Judgment ATS", lambda r: r["model"] == "judgment" and r["market"] == "ats")):
        vals = []
        for r in rows:
            if not f(r) or r.get("line") is None:
                continue
            c = closing(r)
            if c and c.get("close_home_spread") is not None:
                vals.append(clv(r, c["close_home_spread"]))
        if not vals:
            out.append(f"- {label}: no closing lines yet (they start with v3/espn_lines.py runs).")
            continue
        m, (lo, hi) = S.mean_ci(vals)
        beat = sum(v > 0 for v in vals); same = sum(v == 0 for v in vals)
        rng = f", 95% range {lo:+.2f} to {hi:+.2f}" if lo is not None else ""
        out.append(f"- {label}: {len(vals)} picks, average CLV {m:+.2f} pts{rng}; beat the close {beat}, "
                   f"matched {same}, worse {len(vals) - beat - same}.")
        js[label] = dict(n=len(vals), mean=m, ci=[lo, hi], beat=beat, same=same)
    return out, js


def early_section(rows):
    early, late = early_split(rows)
    out = ["Rule (registered 2026-12-21, not to be changed mid-season): a v3 ATS lean taken while either team "
           "has played fewer than 15 games. Backtest 2017-26: 57.8% on 187. Baseline: 52.4% break-even.", ""]
    js = {}
    for label, rs in (("Early (GP<15)", early), ("Rest of season", late)):
        g = graded(rs)
        if not g:
            out.append(f"- {label}: no graded leans")
            continue
        h, n = hits(g), len(g)
        lo, hi = S.wilson(h, n)
        out.append(f"- {label}: {h}-{n - h} ({fmt_pct(h / n)}, 95% range {fmt_pct(lo)}–{fmt_pct(hi)})")
        js[label] = dict(hits=h, n=n)
    srcs = {}
    for r in early + late:
        srcs[gp_min(r)[1]] = srcs.get(gp_min(r)[1], 0) + 1
    out.append("")
    out.append("Games-played source: " + ", ".join(f"{k} {v}" for k, v in sorted(srcs.items())) +
               ". The 2026-27 early window ended in late November; the next real test is the start of 2027-28.")
    return out, js


def build(ledger=None):
    ledger = Path(ledger or ROOT / "daily" / "ledger.json")
    rows = json.loads(ledger.read_text())["rows"]
    last = max((r["date"] for r in rows if r["outcome"] != "pending"), default="")
    md = [f"# NBA model scorecard (graded through {last})", "",
          "Live picks only: every pick was logged before tip, so these are true out-of-sample results. "
          "\"95% range\" is where the true hit rate plausibly sits; a model is only *proven* when the whole range "
          "is above its baseline. " + HOLDOUT_NOTE, "", "## Models vs baseline", ""]
    js = {"through": last}
    t, js["models"] = model_table(rows); md += t
    md += ["", "## v3 winner vs the market", ""]
    t, js["winner_vs_market"] = winner_vs_market(rows); md += t
    md += ["", "## Closing line value (ATS)", "",
           "CLV = points between the line we logged and the closing line, from our side. Consistently positive CLV "
           "is the fastest sign of a real edge (hundreds of picks instead of thousands).", ""]
    t, js["clv"] = clv_section(rows); md += t
    md += ["", "## Early-season rule", ""]
    t, js["early_rule"] = early_section(rows); md += t
    md += ["", "## Calibration", "", "Do the probabilities mean what they say? Each row should have actual ≈ predicted.", ""]
    t, js["calibration"] = calibration_section(rows); md += t
    return "\n".join(md) + "\n", js


def main(ledger=None):
    md, js = build(ledger)
    (ROOT / "daily" / "scorecard.md").write_text(md)
    (ROOT / "daily" / "scorecard.json").write_text(json.dumps(js, indent=1, default=float))
    print(md)


if __name__ == "__main__":
    main(*sys.argv[1:2])
