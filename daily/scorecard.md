# NBA model scorecard (graded through 2026-12-28)

Live picks only: every pick was logged before tip, so these are true out-of-sample results. "95% range" is where the true hit rate plausibly sits; a model is only *proven* when the whole range is above its baseline. 2025-26 (season 2026) is the frozen backtest holdout; live 2026-27 picks are fully out of sample.

## Models vs baseline

| Model | Record | Hit rate | 95% range | Baseline | p (beats baseline) | Verdict | Picks to prove |
|---|---|---|---|---|---|---|---|
| Top perf PICK | 66-12 | 84.6% | 75.0%–91.0% | 80% target | 0.192 | above, not proven | ~435 total |
| Top perf lean | 62-20 | 75.6% | 65.3%–83.6% | 76% backtest | 0.592 | not above | - |
| v3 ATS lean | 30-22 | 57.7% | 44.2%–70.1% | 52.4% break-even | 0.267 | above, not proven | ~547 total |
| Judgment ATS | 5-1 | 83.3% | 43.6%–97.0% | 52.4% break-even | 0.134 | above, not proven | ~14 total |
| v3 ATS early (GP<15) | 7-8 | 46.7% | 24.8%–69.9% | 52.4% break-even | 0.759 | not above | - |
| v3 winner (market check only) | 222-115 | 65.9% | 60.7%–70.7% | 65.6% market | 0.480 | above, not proven | edge too small to prove |

## v3 winner vs the market

Same 337 games. Lower is better.

| Probability source | Brier | Log loss |
|---|---|---|
| v3 | 0.2155 | 0.6200 |
| Market (spread-implied) | 0.2152 | 0.6192 |
| v3, games with moneylines (n=48) | 0.1755 | 0.5328 |
| Market no-vig moneyline (same games) | 0.1793 | 0.5408 |

When v3 picks a different winner than the market: 1-0 (100.0%, 95% range 20.7%–100.0%). This is the only place v3 winner can add anything; the market favorite wins the rest.

## Closing line value (ATS)

CLV = points between the line we logged and the closing line, from our side. Consistently positive CLV is the fastest sign of a real edge (hundreds of picks instead of thousands).

- v3 ATS lean: 11 picks, average CLV -0.09 pts, 95% range -1.02 to +0.84; beat the close 4, matched 3, worse 4.
- Judgment ATS: 4 picks, average CLV +0.00 pts, 95% range -1.39 to +1.39; beat the close 2, matched 1, worse 1.

## Early-season rule

Rule (registered 2026-12-21, not to be changed mid-season): a v3 ATS lean taken while either team has played fewer than 15 games. Backtest 2017-26: 57.8% on 187. Baseline: 52.4% break-even.

- Early (GP<15): 7-8 (46.7%, 95% range 24.8%–69.9%)
- Rest of season: 23-14 (62.2%, 95% range 46.1%–75.9%)

Games-played source: date estimate 20, logged 11, teams.csv 23. The 2026-27 early window ended in late November; the next real test is the start of 2027-28.

## Calibration

Do the probabilities mean what they say? Each row should have actual ≈ predicted.

**Top performer (PICK + lean)** (n=160): Brier 0.159, log loss 0.498

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.70-0.75 | 82 | 72.0% | 75.6% | 65.3%–83.6% |
| 0.80-0.85 | 22 | 80.0% | 86.4% | 66.7%–95.3% |
| 0.85-0.90 | 56 | 86.0% | 83.9% | 72.2%–91.3% |

**v3 winner** (n=337): Brier 0.215, log loss 0.620

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.55 | 37 | 53.3% | 54.1% | 38.4%–69.0% |
| 0.55-0.60 | 47 | 57.7% | 44.7% | 31.4%–58.8% |
| 0.60-0.65 | 72 | 62.4% | 65.3% | 53.8%–75.2% |
| 0.65-0.70 | 46 | 67.3% | 73.9% | 59.7%–84.4% |
| 0.70-0.75 | 49 | 72.5% | 67.3% | 53.4%–78.8% |
| 0.75-0.80 | 44 | 77.3% | 70.5% | 55.8%–81.8% |
| 0.80-0.85 | 28 | 82.3% | 85.7% | 68.5%–94.3% |
| 0.85-0.90 | 12 | 87.2% | 83.3% | 55.2%–95.3% |
| 0.90-1.00 | 2 | 90.3% | 100.0% | 34.2%–100.0% |

**v3 ATS cover** (n=52): Brier 0.244, log loss 0.681

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.55 | 43 | 53.7% | 53.5% | 38.9%–67.5% |
| 0.55-0.60 | 9 | 55.8% | 77.8% | 45.3%–93.7% |

