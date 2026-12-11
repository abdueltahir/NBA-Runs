# v3 improvement backtests (research only)

Nothing here is used by the daily run. Reproduce from the repo root after the RUNBOOK restore steps:

    python v2/build_dataset.py && python v3/model.py
    python research/features.py          # form, rest/schedule, travel features
    python research/run_experiments.py   # walk-forward 2017-26, prints results.csv + k_rho_grid.csv

Protocol: train on seasons < S, test on S, for S = 2017..2026. Lean = |predicted residual| >= 1.0,
graded at -110, pushes dropped. Baseline reproduces 1,233 leans, 53.6%, +2.3% ROI.
