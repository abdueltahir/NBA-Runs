# NBA model scorecard (graded through 2026-12-20)

Live picks only: every pick was logged before tip, so these are true out-of-sample results. "95% range" is where the true hit rate plausibly sits; a model is only *proven* when the whole range is above its baseline. 2025-26 (season 2026) is the frozen backtest holdout; live 2026-27 picks are fully out of sample.

## Models vs baseline

| Model | Record | Hit rate | 95% range | Baseline | p (beats baseline) | Verdict | Picks to prove |
|---|---|---|---|---|---|---|---|
| Top perf PICK | 57-9 | 86.4% | 76.1%–92.7% | 80% target | 0.125 | above, not proven | ~222 total |
| Top perf lean | 58-18 | 76.3% | 65.6%–84.5% | 76% backtest | 0.537 | above, not proven | edge too small to prove |
| v3 ATS lean | 25-18 | 58.1% | 43.3%–71.6% | 52.4% break-even | 0.275 | above, not proven | ~465 total |
| Judgment ATS | 4-0 | 100.0% | 51.0%–100.0% | 52.4% break-even | 0.075 | above, not proven | a few more |
| v3 ATS early (GP<15) | 7-8 | 46.7% | 24.8%–69.9% | 52.4% break-even | 0.759 | not above | - |
| v3 winner (market check only) | 194-106 | 64.7% | 59.1%–69.9% | 64.3% market | 0.478 | above, not proven | edge too small to prove |

## v3 winner vs the market

Same 300 games. Lower is better.

| Probability source | Brier | Log loss |
|---|---|---|
| v3 | 0.2195 | 0.6289 |
| Market (spread-implied) | 0.2189 | 0.6271 |
| v3, games with moneylines (n=11) | 0.1511 | 0.4802 |
| Market no-vig moneyline (same games) | 0.1523 | 0.4825 |

When v3 picks a different winner than the market: 1-0 (100.0%, 95% range 20.7%–100.0%). This is the only place v3 winner can add anything; the market favorite wins the rest.

## Closing line value (ATS)

CLV = points between the line we logged and the closing line, from our side. Consistently positive CLV is the fastest sign of a real edge (hundreds of picks instead of thousands).

- v3 ATS lean: 3 picks, average CLV -0.67 pts, 95% range -2.40 to +1.06; beat the close 1, matched 0, worse 2.
- Judgment ATS: 1 picks, average CLV +1.00 pts; beat the close 1, matched 0, worse 0.

## Early-season rule

Rule (registered 2026-12-21, not to be changed mid-season): a v3 ATS lean taken while either team has played fewer than 15 games. Backtest 2017-26: 57.8% on 187. Baseline: 52.4% break-even.

- Early (GP<15): 7-8 (46.7%, 95% range 24.8%–69.9%)
- Rest of season: 18-10 (64.3%, 95% range 45.8%–79.3%)

Games-played source: date estimate 20, logged 3, teams.csv 23. The 2026-27 early window ended in late November; the next real test is the start of 2027-28.

## Calibration

Do the probabilities mean what they say? Each row should have actual ≈ predicted.

**Top performer (PICK + lean)** (n=142): Brier 0.154, log loss 0.484

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.70-0.75 | 76 | 72.0% | 76.3% | 65.6%–84.5% |
| 0.80-0.85 | 19 | 80.0% | 89.5% | 68.6%–97.1% |
| 0.85-0.90 | 47 | 86.0% | 85.1% | 72.3%–92.6% |

**v3 winner** (n=300): Brier 0.220, log loss 0.629

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.55 | 31 | 53.4% | 54.8% | 37.8%–70.8% |
| 0.55-0.60 | 41 | 57.6% | 39.0% | 25.7%–54.3% |
| 0.60-0.65 | 66 | 62.4% | 63.6% | 51.6%–74.2% |
| 0.65-0.70 | 43 | 67.2% | 76.7% | 62.3%–86.8% |
| 0.70-0.75 | 43 | 72.4% | 62.8% | 47.9%–75.6% |
| 0.75-0.80 | 38 | 77.3% | 71.1% | 55.2%–83.0% |
| 0.80-0.85 | 24 | 82.5% | 83.3% | 64.1%–93.3% |
| 0.85-0.90 | 12 | 87.2% | 83.3% | 55.2%–95.3% |
| 0.90-1.00 | 2 | 90.3% | 100.0% | 34.2%–100.0% |

**v3 ATS cover** (n=43): Brier 0.244, log loss 0.682

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.55 | 37 | 53.7% | 54.1% | 38.4%–69.0% |
| 0.55-0.60 | 6 | 55.9% | 83.3% | 43.6%–97.0% |

