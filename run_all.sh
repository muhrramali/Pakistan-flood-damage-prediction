#!/usr/bin/env bash
# Reproduce the complete experiment pipeline from scratch.
# Usage:  bash run_all.sh
set -e
cd "$(dirname "$0")"

echo "=== Step 1/3: EDA + proposal figures  (code/flood_eda.py) ==="
python code/flood_eda.py

echo "=== Step 2/3: Full experiments, LOEO validation, conformal intervals  (code/flood_experiments.py) ==="
python code/flood_experiments.py

echo "=== Step 3/3: Paper figures from results  (code/paper_figures.py) ==="
python code/paper_figures.py

echo "Done. Outputs:"
echo "  eda_figures/   - 4 EDA charts (proposal Fig. 1-4)"
echo "  results/       - results.json, oof_predictions.csv, run_log.txt"
echo "  results/figs/  - 4 journal figures (paper Fig. 1-4)"
