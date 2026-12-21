"""Build the short ntfy phone report (daily/<date>/report.txt) from the ledger.

usage: python v3/report.py <date> [daily/ledger.json] > daily/<date>/report.txt
Run after the ledger is assembled. Prints a draft: title, tonight's picks, models ranked by
hit rate against their baseline (season record + last night), and last night's misses.
Edit the output only to add a short note (an injury that changes a pick, a skipped team);
keep every line short and keep the whole report under ~700 characters.
"""
import json, re, sys
from datetime import date as D, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "v3"))
from stats import wilson  # noqa: E402
MIN_N = 20   # below this a record is listed last as "small sample", not ranked


SHORT = {"Shai Gilgeous-Alexander": "SGA", "Giannis Antetokounmpo": "Giannis"}


def last(name):  # "Victor Wembanyama (SAS)" -> "Wembanyama"
    full = name.rsplit(" (", 1)[0]
    if full in SHORT:
        return SHORT[full]
    n = full.split()
    return n[-1] if n[-1] not in ("Jr.", "Sr.", "II", "III", "IV") else n[-2]


def wl(rs):
    h = sum(r["outcome"] in ("hit",) for r in rs)
    m = sum(r["outcome"] in ("miss", "close") for r in rs)
    return h, m


def rate(h, m): return 100 * h / (h + m) if h + m else 0.0


def categories(rows):
    """Active models only. Each: (label, rows, baseline %, baseline label).
    v3 winner is not ranked (2026-12-21): the backtest shows it is slightly worse than the market's odds,
    so it is reported as a market check only (see winner_check)."""
    by = lambda f: [r for r in rows if f(r)]
    v3ats = by(lambda r: r["model"] == "v3" and r["market"] == "ats")
    mkt = by(lambda r: r["model"] == "market" and r["market"] == "winner")
    mh, mm = wl(mkt)
    return [
        ("Top perf PICK", by(lambda r: r["model"] == "top_perf_v2" and r.get("tier") == "PICK"), 80, "target"),
        ("Top perf lean", by(lambda r: r["model"] == "top_perf_v2" and r.get("tier") == "lean"), 76, "backtest"),
        ("v3 ATS lean", v3ats, 52.4, "break-even"),
        ("Judgment ATS", by(lambda r: r["model"] == "judgment" and r["market"] == "ats"), 52.4, "break-even"),
    ]


def winner_check(rows):
    """One line: how often v3 picks a different winner than the market, and how those games went."""
    mk = {(r["date"], r["game"]): r["pick"] for r in rows if r["model"] == "market" and r["market"] == "winner"
          and r["outcome"] in ("hit", "miss")}
    v3 = [r for r in rows if r["model"] == "v3" and r["market"] == "winner" and (r["date"], r["game"]) in mk
          and r["outcome"] in ("hit", "miss")]
    if not v3:
        return ""
    dis = [r for r in v3 if r["pick"] != mk[(r["date"], r["game"])]]
    h, m = wl(dis)
    return f"  v3 winner check: differs from market in {len(dis)}/{len(v3)}" + (f", {h}-{m}" if dis else "")


def main(day, ledger=None):
    ledger = Path(ledger or ROOT / "daily" / "ledger.json")
    rows = json.loads(ledger.read_text())["rows"]
    today = [r for r in rows if r["date"] == day]
    prev = max((r["date"] for r in rows if r["date"] < day), default=None)
    yest = [r for r in rows if r["date"] == prev]
    graded = [r for r in rows if r["date"] < day]
    games_p = ROOT / "daily" / day / "games.json"
    games = json.loads(games_p.read_text()) if games_p.exists() else []

    # tonight
    picks = [r for r in today if r["model"] == "top_perf_v2" and r.get("tier") == "PICK"]
    plays = [r for r in today if r["model"] == "judgment" and r["market"] == "ats"]
    leans = [r for r in today if r["model"] == "v3" and r["market"] == "ats"]
    spread = ("PLAY " + ", ".join(r["pick"] for r in plays)) if plays else "pass"
    title = f"NBA {int(day[5:7])}/{int(day[8:])}: " + (
        ("PICKs " + ", ".join(last(r["pick"]) for r in picks)) if picks else "No PICKs") + f". Spreads: {spread}."

    out = [title, "TONIGHT"]
    tip = f", first tip {games[0]['tip']}" if games and games[0].get("tip") else ""
    n_games = len({r["game"] for r in today if r["market"] == "winner"})
    out.append(f"{n_games} games{tip}")
    for r in picks:
        team = r["pick"].rsplit("(", 1)[1].rstrip(")")
        a, h = r["game"].split("@")
        opp = f"@{h}" if team == a else f"vs {a}"
        gap = re.search(r"gap ([\d.]+)", r["note"])
        out.append(f"- {last(r['pick'])} {team} {opp} (gap {gap.group(1) if gap else '?'})")
    passed = [l["pick"] for l in leans if not any(p["game"] == l["game"] for p in plays)]
    out.append(f"Spreads: {spread}" + (f" (passed v3 lean {', '.join(passed)})" if passed else ""))

    # models, ranked
    out.append("")
    out.append("MODELS (season, 95% range | last night)")
    cats = []
    for label, rs, base, blabel in categories(graded):
        h, m = wl(rs)
        lh, lm = wl([r for r in rs if r["date"] == prev])
        p = rate(h, m)
        cats.append((h + m >= MIN_N, p - base, label, h, m, p, base, blabel, lh, lm))
    cats.sort(key=lambda c: (not c[0], -c[5]))
    rank = 0
    for ok, edge, label, h, m, p, base, blabel, lh, lm in cats:
        lo, hi = wilson(h, h + m)
        # ✅ only when the whole 95% range clears the baseline; ↑ = ahead but could still be luck
        mark = "✅" if 100 * lo > base else "↑" if edge >= 1 else "➖" if edge > -1 else "⚠️"
        if ok:
            rank += 1; pre = f"{rank}."
        else:
            pre = "•"; mark = "(small sample)"
        ln = f"{lh}-{lm}" if lh + lm else "-"
        rng = f" ({100 * lo:.0f}-{100 * hi:.0f})" if ok else ""
        out.append(f"{pre} {label} {h}-{m} {p:.0f}%{rng} {mark} vs {base:.3g}% {blabel} | {ln}")
    # judgment passes: did skipping v3 leans dodge losses?
    jp = {r["game"] for r in graded if r["model"] == "judgment" and r["market"] == "ats_pass"}
    pv = [r for r in graded if r["model"] == "v3" and r["market"] == "ats" and r["game"] in jp
          and r["outcome"] in ("hit", "miss")]
    ph, pm = wl(pv)
    if ph + pm:
        out.append(f"  Leans judgment passed: {ph}-{pm} ATS (" + (
            f"passing cost {ph - pm} net wins)" if ph > pm else f"passing saved {pm - ph} net losses)"))

    # v3 winner: a check against the market, not a model
    wc = winner_check(graded)
    if wc:
        out.append(wc)

    # closing line value: did the line move our way after we logged the pick?
    import scorecard  # lazy: scorecard imports categories() from this module
    v = [scorecard.clv(r, c["close_home_spread"]) for r in graded
         if r["model"] == "v3" and r["market"] == "ats" and r.get("line") is not None
         for c in [scorecard.closing(r)] if c and c.get("close_home_spread") is not None]
    if v:
        out.append(f"  CLV v3 leans: {sum(v) / len(v):+.1f} pts avg, beat close {sum(x > 0 for x in v)}/{len(v)}")

    # last night's misses
    miss = [r for r in yest if r["outcome"] in ("miss", "close") and r["model"] in ("top_perf_v2", "v3", "judgment")
            and not (r["model"] == "v3" and r["market"] == "winner")]
    if miss:
        out.append("")
        out.append(f"MISSES {int(prev[5:7])}/{int(prev[8:])}")
        for r in miss:
            why = re.search(r"\b(luck|process)\b", r["grade"])
            what = last(r["pick"]) + (" " + r.get("tier", "") if r["model"] == "top_perf_v2" else " ATS") \
                if r["model"] == "top_perf_v2" else r["pick"] + " ATS"
            close = re.search(r"by ([\d.]+)", r["grade"]) if r["outcome"] == "close" else None
            extra = f", by {close.group(1)}" if close else ""
            out.append(f"- {what}: {why.group(1) if why else '?'}{extra}")
    print("\n".join(out))


if __name__ == "__main__":
    main(*sys.argv[1:])
