# v3 backtest scorecard

Walk-forward: train on seasons before S, test on S. Development: 2017-2025. Frozen holdout: 2026 (2025-26). About 15 variants have been tried, so the bar for a real effect is p < 0.0033, not 0.05.

## v3 ATS leans (|residual| ≥ 1.0 pt), break-even 52.4%

| Set | Leans | Hit rate | 95% range | ROI at -110 | p (beats break-even) |
|---|---|---|---|---|---|
| Development 2017-25 | 1172 | 53.7% | 50.8–56.5% | +2.5% | 0.197 |
| Holdout 2025-26 | 61 | 52.5% | 40.2–64.5% | +0.1% | 0.547 |
| All 2017-26 | 1233 | 53.6% | 50.8–56.4% | +2.3% | 0.202 |

By season:

| Season | Leans | Hit rate | 95% range | ROI at -110 | p |
|---|---|---|---|---|---|
| 2017 | 210 | 54.8% | 48.0–61.3% | +4.5% | 0.267 |
| 2018 | 170 | 50.6% | 43.1–58.0% | -3.4% | 0.707 |
| 2019 | 89 | 52.8% | 42.5–62.8% | +0.8% | 0.511 |
| 2020 | 40 | 50.0% | 35.2–64.8% | -4.5% | 0.678 |
| 2021 | 93 | 51.6% | 41.6–61.5% | -1.5% | 0.600 |
| 2022 | 100 | 62.0% | 52.2–70.9% | +18.4% | 0.033 |
| 2023 | 125 | 53.6% | 44.9–62.1% | +2.3% | 0.428 |
| 2024 | 151 | 53.6% | 45.7–61.4% | +2.4% | 0.410 |
| 2025 | 194 | 53.1% | 46.1–60.0% | +1.4% | 0.450 |
| 2026 (holdout) | 61 | 52.5% | 40.2–64.5% | +0.1% | 0.547 |

At the backtest rate (53.6%), proving the edge at the usual 5% level with 80% power takes about 10,215 leans (we have 1,233).

## Early-season rule (either team < 15 games played)

| Set | Leans | Hit rate | 95% range | ROI at -110 | p |
|---|---|---|---|---|---|
| Early, development | 169 | 59.2% | 51.6–66.3% | +13.0% | 0.045 |
| Early, holdout | 18 | 44.4% | 24.6–66.3% | -15.2% | 0.819 |
| Later, development | 1003 | 52.7% | 49.6–55.8% | +0.7% | 0.422 |
| Later, holdout | 43 | 55.8% | 41.1–69.6% | +6.6% | 0.384 |

The early-season rule was found by looking at all of 2017-26, so the holdout row is not a clean test. The clean test is live: 2026-27 picks (see daily/scorecard.md) and the start of 2027-28.

## v3 winner vs the market (no-vig moneyline)

| Set | Games | v3 log loss | Market log loss | Difference (v3 - market) | 95% range | v3 Brier | Market Brier |
|---|---|---|---|---|---|---|---|
| Development | 10210 | 0.6047 | 0.6012 | +0.0035 | +0.0012 to +0.0061 | 0.2085 | 0.2073 |
| Holdout | 540 | 0.6178 | 0.6172 | +0.0006 | -0.0036 to +0.0052 | 0.2146 | 0.2144 |

Games where v3 and the market pick different winners: 147 of 10750; v3 won 73 (49.7%, 95% range 41.7–57.6%). If v3 isn't clearly above 50% here, its winner picks add nothing beyond the favorite.

## Calibration (development seasons)

**v3 winner (favorite's probability)** (n=10210)

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.55 | 1118 | 52.8% | 52.3% | 49.4–55.2% |
| 0.55-0.60 | 1680 | 57.6% | 57.4% | 55.0–59.7% |
| 0.60-0.65 | 1796 | 62.5% | 62.0% | 59.7–64.2% |
| 0.65-0.70 | 1627 | 67.5% | 67.4% | 65.0–69.6% |
| 0.70-0.75 | 1460 | 72.5% | 72.1% | 69.8–74.4% |
| 0.75-0.80 | 1156 | 77.5% | 78.2% | 75.7–80.5% |
| 0.80-0.85 | 829 | 82.3% | 82.4% | 79.6–84.8% |
| 0.85-0.90 | 423 | 87.1% | 90.1% | 86.9–92.6% |
| 0.90-1.00 | 121 | 92.2% | 94.2% | 88.5–97.2% |

**v3 ATS cover probability** (n=10050)

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.52 | 6593 | 50.9% | 50.1% | 48.9–51.3% |
| 0.52-0.54 | 2981 | 52.8% | 52.2% | 50.4–54.0% |
| 0.54-0.56 | 447 | 54.6% | 51.0% | 46.4–55.6% |
| 0.56-0.58 | 29 | 56.3% | 55.2% | 37.5–71.6% |

