# NBA model scorecard (graded through 2026-12-26)

Live picks only: every pick was logged before tip, so these are true out-of-sample results. "95% range" is where the true hit rate plausibly sits; a model is only *proven* when the whole range is above its baseline. 2025-26 (season 2026) is the frozen backtest holdout; live 2026-27 picks are fully out of sample.

## Models vs baseline

| Model | Record | Hit rate | 95% range | Baseline | p (beats baseline) | Verdict | Picks to prove |
|---|---|---|---|---|---|---|---|
| Top perf PICK | 66-10 | 86.8% | 77.4%–92.7% | 80% target | 0.084 | above, not proven | ~190 total |
| Top perf lean | 60-19 | 75.9% | 65.5%–84.0% | 76% backtest | 0.565 | not above | - |
| v3 ATS lean | 27-20 | 57.4% | 43.3%–70.5% | 52.4% break-even | 0.293 | above, not proven | ~602 total |
| Judgment ATS | 5-0 | 100.0% | 56.6%–100.0% | 52.4% break-even | 0.040 | proven above | done |
| v3 ATS early (GP<15) | 7-8 | 46.7% | 24.8%–69.9% | 52.4% break-even | 0.759 | not above | - |
| v3 winner (market check only) | 210-112 | 65.2% | 59.9%–70.2% | 64.9% market | 0.479 | above, not proven | edge too small to prove |

## v3 winner vs the market

Same 322 games. Lower is better.

| Probability source | Brier | Log loss |
|---|---|---|
| v3 | 0.2176 | 0.6247 |
| Market (spread-implied) | 0.2173 | 0.6237 |
| v3, games with moneylines (n=33) | 0.1781 | 0.5390 |
| Market no-vig moneyline (same games) | 0.1824 | 0.5468 |

When v3 picks a different winner than the market: 1-0 (100.0%, 95% range 20.7%–100.0%). This is the only place v3 winner can add anything; the market favorite wins the rest.

## Closing line value (ATS)

CLV = points between the line we logged and the closing line, from our side. Consistently positive CLV is the fastest sign of a real edge (hundreds of picks instead of thousands).

- v3 ATS lean: 9 picks, average CLV +0.11 pts, 95% range -0.94 to +1.17; beat the close 4, matched 2, worse 3.
- Judgment ATS: 2 picks, average CLV +1.00 pts, 95% range +1.00 to +1.00; beat the close 2, matched 0, worse 0.

## Early-season rule

Rule (registered 2026-12-21, not to be changed mid-season): a v3 ATS lean taken while either team has played fewer than 15 games. Backtest 2017-26: 57.8% on 187. Baseline: 52.4% break-even.

- Early (GP<15): 7-8 (46.7%, 95% range 24.8%–69.9%)
- Rest of season: 20-12 (62.5%, 95% range 45.3%–77.1%)

Games-played source: date estimate 20, logged 9, teams.csv 23. The 2026-27 early window ended in late November; the next real test is the start of 2027-28.

## Calibration

Do the probabilities mean what they say? Each row should have actual ≈ predicted.

**Top performer (PICK + lean)** (n=155): Brier 0.151, log loss 0.479

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.70-0.75 | 79 | 72.0% | 75.9% | 65.5%–84.0% |
| 0.80-0.85 | 21 | 80.0% | 90.5% | 71.1%–97.3% |
| 0.85-0.90 | 55 | 86.0% | 85.5% | 73.8%–92.4% |

**v3 winner** (n=322): Brier 0.218, log loss 0.625

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.55 | 34 | 53.4% | 52.9% | 36.7%–68.5% |
| 0.55-0.60 | 46 | 57.6% | 43.5% | 30.2%–57.8% |
| 0.60-0.65 | 70 | 62.4% | 64.3% | 52.6%–74.5% |
| 0.65-0.70 | 45 | 67.2% | 75.6% | 61.3%–85.8% |
| 0.70-0.75 | 46 | 72.4% | 65.2% | 50.8%–77.3% |
| 0.75-0.80 | 41 | 77.3% | 70.7% | 55.5%–82.4% |
| 0.80-0.85 | 26 | 82.4% | 84.6% | 66.5%–93.8% |
| 0.85-0.90 | 12 | 87.2% | 83.3% | 55.2%–95.3% |
| 0.90-1.00 | 2 | 90.3% | 100.0% | 34.2%–100.0% |

**v3 ATS cover** (n=47): Brier 0.244, log loss 0.682

| Predicted | n | Avg predicted | Actual | 95% range |
|---|---|---|---|---|
| 0.50-0.55 | 40 | 53.7% | 52.5% | 37.5%–67.1% |
| 0.55-0.60 | 7 | 56.0% | 85.7% | 48.7%–97.4% |

