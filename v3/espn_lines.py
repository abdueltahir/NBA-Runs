"""Opening/closing lines and final scores from ESPN's public scoreboard API.

usage:
  python v3/espn_lines.py <date>                    fetch site.api.espn.com for <date> (YYYY-MM-DD, US date)
  python v3/espn_lines.py <date> <scoreboard.json>  parse a scoreboard response saved by hand (e.g. from the browser)

Writes daily/<date>/lines.json  [{game, away, home, state, away_pts, home_pts, provider,
                                  open_home_spread, close_home_spread, open_total, close_total,
                                  open_home_ml, open_away_ml, close_home_ml, close_away_ml, fetched_at}]
and, once every game is final, daily/<date>/results.json in the format v3/ledger.py grade reads
(an existing results.json is left alone).

Spread sign follows the ledger: home_spread < 0 means the home team is favored.
"close" is ESPN's closing number (DraftKings); finished games drop odds from the scoreboard, so those
come from the game summary's pickcenter. For games not started yet "close" is the current line,
so a pre-tip run gives "latest seen" and the morning-after run overwrites it with the true close.
Runs daily in GitHub Actions (.github/workflows/lines.yml), which can reach ESPN.
"""
import json, re, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "v3"))
from teams import ABBR  # noqa: E402

URL = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard?dates={}"
SUMMARY = "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event={}"
ALIAS = {"LA Clippers": "Los Angeles Clippers", "LA Lakers": "Los Angeles Lakers"}


def num(x):
    """'-5.5' / '+3' / 'o228.5' / 'u228.5' / 'PK' / 'EVEN' / -5.5 -> float (None if missing)."""
    if x is None:
        return None
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).strip().lower()
    if s in ("pk", "pick", "even", "ev"):
        return 0.0 if s.startswith("p") else 100.0
    m = re.search(r"[-+]?\d+(\.\d+)?", s)
    return float(m.group(0)) if m else None


def dig(d, *path):
    for k in path:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def team_name(c):
    n = dig(c, "team", "displayName") or ""
    return ALIAS.get(n, n)


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "nba-runs/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def summary_odds(event_id):
    """Finished games drop odds from the scoreboard; the game summary's pickcenter keeps open + close."""
    try:
        return (get(SUMMARY.format(event_id)).get("pickcenter") or [{}])[0]
    except Exception as e:  # network or schema problem: leave the lines empty rather than fail the run
        print(f"summary {event_id}: {e}", file=sys.stderr)
        return {}


def parse(sb, fetched_at, fetch_missing=True):
    out = []
    for ev in sb.get("events", []):
        comp = (ev.get("competitions") or [{}])[0]
        cs = {c.get("homeAway"): c for c in comp.get("competitors", [])}
        if "home" not in cs or "away" not in cs:
            continue
        home, away = team_name(cs["home"]), team_name(cs["away"])
        if home not in ABBR or away not in ABBR:
            print(f"skip unknown team: {away} @ {home}", file=sys.stderr)
            continue
        state = dig(comp, "status", "type", "state") or dig(ev, "status", "type", "state") or ""
        o = (comp.get("odds") or [{}])[0]
        if not o and fetch_missing and ev.get("id"):
            o = summary_odds(ev["id"])
        cur_spread = num(o.get("spread"))
        row = dict(game=f"{ABBR[away]}@{ABBR[home]}", away=away, home=home, state=state,
                   away_pts=None, home_pts=None, provider=dig(o, "provider", "name"),
                   open_home_spread=num(dig(o, "pointSpread", "home", "open", "line")),
                   close_home_spread=num(dig(o, "pointSpread", "home", "close", "line")),
                   open_total=num(dig(o, "total", "over", "open", "line")),
                   close_total=num(dig(o, "total", "over", "close", "line")),
                   open_home_ml=num(dig(o, "moneyline", "home", "open", "odds")),
                   open_away_ml=num(dig(o, "moneyline", "away", "open", "odds")),
                   close_home_ml=num(dig(o, "moneyline", "home", "close", "odds")),
                   close_away_ml=num(dig(o, "moneyline", "away", "close", "odds")),
                   fetched_at=fetched_at)
        # fallbacks for responses without the open/close blocks
        if row["close_home_spread"] is None and cur_spread is not None:
            row["close_home_spread"] = cur_spread
        if row["close_total"] is None:
            row["close_total"] = num(o.get("overUnder"))
        if row["close_home_ml"] is None:
            row["close_home_ml"] = num(dig(o, "homeTeamOdds", "moneyLine"))
            row["close_away_ml"] = num(dig(o, "awayTeamOdds", "moneyLine"))
        if state == "post":
            row["away_pts"], row["home_pts"] = int(num(cs["away"].get("score"))), int(num(cs["home"].get("score")))
        out.append(row)
    return out


def main(day, path=None):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ")
    sb = json.loads(Path(path).read_text()) if path else get(URL.format(day.replace("-", "")))
    rows = parse(sb, now)
    if not rows:
        print(f"{day}: no games")
        return
    d = ROOT / "daily" / day
    d.mkdir(parents=True, exist_ok=True)
    old = {r["game"]: r for r in json.loads((d / "lines.json").read_text())} if (d / "lines.json").exists() else {}
    for r in rows:   # keep the earliest opening number we've seen
        prev = old.get(r["game"], {})
        for k in ("open_home_spread", "open_total", "open_home_ml", "open_away_ml"):
            if prev.get(k) is not None:
                r[k] = prev[k]
    (d / "lines.json").write_text(json.dumps(rows, indent=1))
    print(f"{day}: {len(rows)} games -> {d / 'lines.json'}")
    res = d / "results.json"
    if all(r["state"] == "post" for r in rows) and not res.exists():
        res.write_text(json.dumps([dict(away=r["away"], home=r["home"], away_pts=r["away_pts"],
                                        home_pts=r["home_pts"]) for r in rows], indent=1))
        print(f"{day}: finals -> {res}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
