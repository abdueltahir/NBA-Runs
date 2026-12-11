"""Extra pre-game features for research: recent form, rest/schedule density, travel.

Built from the full schedule in dataset.sqlite (every game row, home/away) plus margins
from the v2 odds join. Everything is computed from games strictly BEFORE the game date.
"""
import math, sqlite3
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# arena lat, lon, utc offset (standard time), altitude flag
ARENA = {
 "Atlanta Hawks": (33.757, -84.396, -5), "Boston Celtics": (42.366, -71.062, -5),
 "Brooklyn Nets": (40.683, -73.976, -5), "Charlotte Hornets": (35.225, -80.839, -5),
 "Chicago Bulls": (41.881, -87.674, -6), "Cleveland Cavaliers": (41.496, -81.688, -5),
 "Dallas Mavericks": (32.790, -96.810, -6), "Denver Nuggets": (39.749, -105.008, -7),
 "Detroit Pistons": (42.341, -83.055, -5), "Golden State Warriors": (37.768, -122.388, -8),
 "Houston Rockets": (29.751, -95.362, -6), "Indiana Pacers": (39.764, -86.155, -5),
 "LA Clippers": (34.043, -118.267, -8), "Los Angeles Lakers": (34.043, -118.267, -8),
 "Memphis Grizzlies": (35.138, -90.051, -6), "Miami Heat": (25.781, -80.188, -5),
 "Milwaukee Bucks": (43.045, -87.917, -6), "Minnesota Timberwolves": (44.979, -93.276, -6),
 "New Orleans Pelicans": (29.949, -90.082, -6), "New York Knicks": (40.751, -73.993, -5),
 "Oklahoma City Thunder": (35.463, -97.515, -6), "Orlando Magic": (28.539, -81.384, -5),
 "Philadelphia 76ers": (39.901, -75.172, -5), "Phoenix Suns": (33.446, -112.071, -7),
 "Portland Trail Blazers": (45.532, -122.667, -8), "Sacramento Kings": (38.580, -121.500, -8),
 "San Antonio Spurs": (29.427, -98.438, -6), "Toronto Raptors": (43.643, -79.379, -5),
 "Utah Jazz": (40.768, -111.901, -7), "Washington Wizards": (38.898, -77.021, -5),
}
ALIAS = {"Charlotte Bobcats": "Charlotte Hornets", "New Orleans Hornets": "New Orleans Pelicans",
         "Los Angeles Clippers": "LA Clippers"}
ALTITUDE = {"Denver Nuggets", "Utah Jazz"}


def km(a, b):
    la1, lo1, _ = ARENA[a]; la2, lo2, _ = ARENA[b]
    p = math.pi / 180
    h = math.sin((la2 - la1) * p / 2) ** 2 + math.cos(la1 * p) * math.cos(la2 * p) * math.sin((lo2 - lo1) * p / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def schedule():
    con = sqlite3.connect(ROOT / "Data" / "dataset.sqlite")
    g = pd.read_sql('select Date, TEAM_NAME as Home, "TEAM_NAME.1" as Away from "dataset_2012-26"', con)
    g["Date"] = pd.to_datetime(g.Date, errors="coerce").dt.normalize()
    g = g.dropna().drop_duplicates(["Date", "Home", "Away"])
    v2 = pd.read_parquet(ROOT / "v2" / "v2_games.parquet")[["Date", "Home", "Away", "margin", "spread"]]
    g = g.merge(v2, on=["Date", "Home", "Away"], how="left")
    g["season"] = np.where(g.Date.dt.month >= 8, g.Date.dt.year + 1, g.Date.dt.year)
    return g


def team_log(g):
    h = pd.DataFrame({"Date": g.Date, "season": g.season, "team": g.Home, "opp": g.Away, "home": 1,
                      "venue": g.Home, "m": g.margin, "ats": g.margin - g.spread})
    a = pd.DataFrame({"Date": g.Date, "season": g.season, "team": g.Away, "opp": g.Home, "home": 0,
                      "venue": g.Home, "m": -g.margin, "ats": -(g.margin - g.spread)})
    L = pd.concat([h, a]).sort_values(["team", "Date"]).reset_index(drop=True)
    L["vk"] = L.venue.map(lambda t: ALIAS.get(t, t))
    grp = L.groupby(["team", "season"])
    # ---- form (prior games only) ----
    sh_m = grp.m.shift(1); sh_a = grp.ats.shift(1)
    L["_m"], L["_a"] = sh_m, sh_a
    g2 = L.groupby(["team", "season"])
    L["form10"] = g2._m.transform(lambda s: s.rolling(10, min_periods=3).mean())
    L["form_ewm"] = g2._m.transform(lambda s: s.ewm(halflife=5, min_periods=3).mean())
    L["ats10"] = g2._a.transform(lambda s: s.rolling(10, min_periods=3).mean())
    L["season_m"] = g2._m.transform(lambda s: s.expanding(min_periods=3).mean())
    L["form_minus_season"] = L.form10 - L.season_m   # hot/cold vs own average
    # ---- schedule density ----
    prev_date = grp.Date.shift(1)
    L["rest"] = (L.Date - prev_date).dt.days.clip(upper=7).fillna(7) - 1   # days off
    def in_window(s, days):
        t = s.values.astype("datetime64[D]").astype(int)
        return pd.Series([((t[:i] >= t[i] - days)).sum() for i in range(len(t))], index=s.index)
    L["g_last4"] = grp.Date.transform(lambda s: in_window(s, 3))   # games in previous 3 days
    L["g_last7"] = grp.Date.transform(lambda s: in_window(s, 6))
    L["three_in_four"] = (L.g_last4 >= 2).astype(int)
    # ---- travel ----
    prev_venue = grp.vk.shift(1)
    L["travel_km"] = [km(p, v) if isinstance(p, str) else 0.0 for p, v in zip(prev_venue, L.vk)]
    L["tz_shift"] = [abs(ARENA[v][2] - ARENA[p][2]) if isinstance(p, str) else 0 for p, v in zip(prev_venue, L.vk)]
    L["tz_east"] = [(ARENA[v][2] - ARENA[p][2]) if isinstance(p, str) else 0 for p, v in zip(prev_venue, L.vk)]  # + = moved east
    # km travelled in the last 7 days (sum over prior legs)
    L["leg"] = L.travel_km
    L["km7"] = 0.0
    for (t, s), idx in grp.groups.items():
        d = L.loc[idx, "Date"].values.astype("datetime64[D]").astype(int); k = L.loc[idx, "leg"].values
        L.loc[idx, "km7"] = [k[(d > d[i] - 7) & (d <= d[i])].sum() for i in range(len(d))]
    # road trip / home stand length (consecutive games of same type including this one)
    run = []
    for (t, s), idx in grp.groups.items():
        hv = L.loc[idx, "home"].values; c = 0; out = []
        for i, x in enumerate(hv):
            c = c + 1 if i > 0 and hv[i - 1] == x else 1
            out.append(c)
        run += list(zip(idx, out))
    L.loc[[i for i, _ in run], "streak"] = [c for _, c in run]
    L["road_trip_len"] = np.where(L.home == 0, L.streak, 0)
    L["home_after_trip"] = ((L.home == 1) & (L.streak == 1) & (grp.home.shift(1) == 0)).astype(int)
    L["at_altitude"] = ((L.home == 0) & L.vk.isin(ALTITUDE)).astype(int)
    return L


COLS = ["form10", "form_ewm", "ats10", "form_minus_season", "rest", "g_last4", "g_last7", "three_in_four",
        "travel_km", "tz_shift", "tz_east", "km7", "road_trip_len", "home_after_trip", "at_altitude"]


def game_features():
    g = schedule(); L = team_log(g)
    h = L[L.home == 1].set_index(["Date", "team"])[COLS].add_prefix("h_")
    a = L[L.home == 0].set_index(["Date", "team"])[COLS].add_prefix("a_")
    out = g[["Date", "Home", "Away"]].join(h, on=["Date", "Home"]).join(a, on=["Date", "Away"])
    for c in COLS:
        out[f"d_{c}"] = out[f"h_{c}"] - out[f"a_{c}"]
    return out


if __name__ == "__main__":
    F = game_features()
    F.to_parquet(ROOT / "research" / "extra_feats.parquet")
    print(F.shape); print(F.describe().T[["mean", "std", "min", "max"]].round(2).to_string())
