# NBA model scorecard (graded through 2026-12-23)

Live picks only: every pick was logged before tip, so these are true out-of-sample results. "95% range" is where the true hit rate plausibly sits; a model is only *proven* when the whole range is above its baseline. 2025-26 (season 2026) is the frozen backtest holdout; live 2026-27 picks are fully out of sample.

## Models vs baseline

| Model | Record | Hit rate | 95% range | Baseline | p (beats baseline) | Verdict | Picks to prove |
|---|---|---|---|---|---|---|---|
| Top perf PICK | 64-10 | 86.5% | 76.9%–92.5% | 80% target | 0.102 | above, not proven | ~213 total |
| Top perf lean | 59-19 | 75.6% | 65.1%–83.8% | 76% backtest | 0.590 | not above | - |
| v3 ATS lean | 27-19 | 58.7% | 44.3%–71.7% | 52.4% break-even | 0.240 | above, not proven | ~386 total |
| Judgment ATS | 5-0 | 100.0% | 56.6%–100.0% | 52.4% break-even | 0.040 | proven above | done |
| v3 ATS early (GP<15) | 7-8 | 46.7% | 24.8%–69.9% | 52.4% break-even | 0.759 | not above | - |
| v3 winner (market check only) | 204-111 | 64.8% | 59.3%–69.8% | 64.4% market | 0.479 | above, not proven | edge too small to prove |

## v3 winner vs the market

Same 315 games. Lower is better.

| Probability source | Brier | Log loss |
|---|---|---|
| v3 | 0.2186 | 0.6268 |
| Market (spread-implied) | 0.2182 | 0.6255 |
| v3, games with moneylines (n=26) | 0.1796 | 0.5411 |
| Market no-vig moneyline (same games) | 0.1823 | 0.5452 |

When v3 picks a different winner than the market: 1-0 (100.0%, 95% range 20.7%–100.0%). This is the only place v3 winner can add anything; the market favorite wins the rest.

## Closing line value (ATS)

CLV = points between the line we logged and the closing line, from our side. Consistently positive CLV is the fastest sign of a real edge (hundreds of picks instead of thousands).

- v3 ATS lean: 4 picks, average CLV -0.50 pts, 95% range -1.77 to +0.77; beat the close 1, matched 1, worse 2.
- Judgment ATS: 1 picks, average CLV +1.00 pts; beat the close 1, matched 0, worse 0.

## Early-season rule

Rule (registered 2026-12-21, not to be changed mid-season): a v3 ATS lean taken while either team has played fewer than 15 games. Backtest 2017-26: 57.8% on 187. Baseline: 52.4% break-even.

- Early (GP<15): 7-8 (46.7%, 95% range 24.8%–69.9%)
- Rest of season: 20-11 (64.5%, 95% range 46.9%–78.9%)

Games-played source: date estimate 20, logged 4, teams.csv 23. The 2026-27 early window ended in late November; the next real test is the start of 2027-28.

## Calibration

Do the probabilities mean what they say? Each row should have actual ≈ predicted.

**Top performer (PICK + lean)** (n=152): Brier 0.153, log loss 0.484

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.70-0.75 | 78 | 72.0% | 75.6% | 65.1%–83.8% |
| 0.80-0.85 | 21 | 80.0% | 90.5% | 71.1%–97.3% |
| 0.85-0.90 | 53 | 86.0% | 84.9% | 72.9%–92.1% |

**v3 winner** (n=315): Brier 0.219, log loss 0.627

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.55 | 34 | 53.4% | 52.9% | 36.7%–68.5% |
| 0.55-0.60 | 44 | 57.6% | 40.9% | 27.7%–55.6% |
| 0.60-0.65 | 66 | 62.4% | 63.6% | 51.6%–74.2% |
| 0.65-0.70 | 45 | 67.2% | 75.6% | 61.3%–85.8% |
| 0.70-0.75 | 46 | 72.4% | 65.2% | 50.8%–77.3% |
| 0.75-0.80 | 40 | 77.3% | 70.0% | 54.6%–81.9% |
| 0.80-0.85 | 26 | 82.4% | 84.6% | 66.5%–93.8% |
| 0.85-0.90 | 12 | 87.2% | 83.3% | 55.2%–95.3% |
| 0.90-1.00 | 2 | 90.3% | 100.0% | 34.2%–100.0% |

**v3 ATS cover** (n=46): Brier 0.243, log loss 0.680

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.55 | 39 | 53.7% | 53.8% | 38.6%–68.4% |
| 0.55-0.60 | 7 | 56.0% | 85.7% | 48.7%–97.4% |

