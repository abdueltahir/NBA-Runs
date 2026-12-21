# NBA model scorecard (graded through 2026-12-19)

Live picks only: every pick was logged before tip, so these are true out-of-sample results. "95% range" is where the true hit rate plausibly sits; a model is only *proven* when the whole range is above its baseline. 2025-26 (season 2026) is the frozen backtest holdout; live 2026-27 picks are fully out of sample.

## Models vs baseline

| Model | Record | Hit rate | 95% range | Baseline | p (beats baseline) | Verdict | Picks to prove |
|---|---|---|---|---|---|---|---|
| Top perf PICK | 53-9 | 85.5% | 74.7%–92.2% | 80% target | 0.180 | above, not proven | ~303 total |
| Top perf lean | 58-18 | 76.3% | 65.6%–84.5% | 76% backtest | 0.537 | above, not proven | edge too small to prove |
| v3 winner | 187-106 | 63.8% | 58.2%–69.1% | 63.5% market | 0.478 | above, not proven | edge too small to prove |
| v3 ATS lean | 24-18 | 57.1% | 42.2%–70.9% | 52.4% break-even | 0.323 | above, not proven | ~682 total |
| Judgment ATS | 4-0 | 100.0% | 51.0%–100.0% | 52.4% break-even | 0.075 | above, not proven | a few more |
| v3 ATS early (GP<15) | 7-8 | 46.7% | 24.8%–69.9% | 52.4% break-even | 0.759 | not above | - |

## v3 winner vs the market

Same 293 games. Lower is better.

| Probability source | Brier | Log loss |
|---|---|---|
| v3 | 0.2223 | 0.6350 |
| Market (spread-implied) | 0.2217 | 0.6332 |
| v3, games with moneylines (n=4) | 0.2378 | 0.6693 |
| Market no-vig moneyline (same games) | 0.2183 | 0.6264 |

When v3 picks a different winner than the market: 1-0 (100.0%, 95% range 20.7%–100.0%). This is the only place v3 winner can add anything; the market favorite wins the rest.

## Closing line value (ATS)

CLV = points between the line we logged and the closing line, from our side. Consistently positive CLV is the fastest sign of a real edge (hundreds of picks instead of thousands).

- v3 ATS lean: 1 picks, average CLV +1.00 pts; beat the close 1, matched 0, worse 0.
- Judgment ATS: no closing lines yet (they start with v3/espn_lines.py runs).

## Early-season rule

Rule (registered 2026-12-21, not to be changed mid-season): a v3 ATS lean taken while either team has played fewer than 15 games. Backtest 2017-26: 57.8% on 187. Baseline: 52.4% break-even.

- Early (GP<15): 7-8 (46.7%, 95% range 24.8%–69.9%)
- Rest of season: 17-10 (63.0%, 95% range 44.2%–78.5%)

Games-played source: date estimate 20, teams.csv 23. The 2026-27 early window ended in late November; the next real test is the start of 2027-28.

## Calibration

Do the probabilities mean what they say? Each row should have actual ≈ predicted.

**Top performer (PICK + lean)** (n=138): Brier 0.157, log loss 0.494

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.70-0.75 | 76 | 72.0% | 76.3% | 65.6%–84.5% |
| 0.80-0.85 | 19 | 80.0% | 89.5% | 68.6%–97.1% |
| 0.85-0.90 | 43 | 86.0% | 83.7% | 70.0%–91.9% |

**v3 winner** (n=293): Brier 0.222, log loss 0.635

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.55 | 30 | 53.4% | 53.3% | 36.1%–69.8% |
| 0.55-0.60 | 41 | 57.6% | 39.0% | 25.7%–54.3% |
| 0.60-0.65 | 64 | 62.4% | 62.5% | 50.3%–73.3% |
| 0.65-0.70 | 43 | 67.2% | 76.7% | 62.3%–86.8% |
| 0.70-0.75 | 41 | 72.4% | 61.0% | 45.7%–74.3% |
| 0.75-0.80 | 37 | 77.3% | 70.3% | 54.2%–82.5% |
| 0.80-0.85 | 23 | 82.5% | 82.6% | 62.9%–93.0% |
| 0.85-0.90 | 12 | 87.2% | 83.3% | 55.2%–95.3% |
| 0.90-1.00 | 2 | 90.3% | 100.0% | 34.2%–100.0% |

**v3 ATS cover** (n=42): Brier 0.245, log loss 0.683

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.55 | 36 | 53.7% | 52.8% | 37.0%–68.0% |
| 0.55-0.60 | 6 | 55.9% | 83.3% | 43.6%–97.0% |

