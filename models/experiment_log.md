# Experiment log

On 27 November 2026 the original EDA, experiment and paper figure scripts were run from reproduction/code using the package virtual environment. The main run completed with seed 42, four leave-one-event-out folds, scikit-learn 1.9.1, XGBoost 3.2.0 and LightGBM 4.7.0. The new predictions differ at byte level from the bundled predictions. Use reproduction/results for the rerun and its environment metadata.

The nested run completed using the same data and interpreter. Its copy refits both event models inside each inner fold and uses branch-specific event predictions for shrinkage and gating. Output is in reproduction/nested_results. The interval code in both full-model runs remains the original exploratory diagnostic.

validate_splits.py completed using fixed alpha-1 standardized Ridge and a training mean. It ran random row, district-grouped, event-grouped and forward-in-time validation and disjoint event fit/calibration/test allocations. Outputs are in reproduction/validation_results. The grouped and forward benchmarks can be rerun with the same interpreter.

From the package directory run the following in PowerShell.

~~~
.\.venv\Scripts\python.exe models/reproduction/code/flood_eda.py
.\.venv\Scripts\python.exe models/reproduction/code/flood_experiments.py
.\.venv\Scripts\python.exe models/reproduction/code/paper_figures.py
.\.venv\Scripts\python.exe models/reproduction/code/flood_experiments_nested.py
.\.venv\Scripts\python.exe models/validate_splits.py
~~~
