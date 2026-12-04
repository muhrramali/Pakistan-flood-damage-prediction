# Research workspace audit

The code package contains four CSV inputs, three research scripts, existing JSON metrics and out-of-fold predictions, proposal and paper figures, a Streamlit demo, and a demo Joblib model. The parent folder holds an abstract and proposal in Markdown and DOCX. Git history is unavailable from the package directory.

The Windows runner calls EDA, experiments, and figure generation. The main experiment evaluates two count targets using leave-one-event-out (LOEO) folds and seed 42. It fits event-level and district-relative Ridge branches, smoothed geographic encodings, a gate, and flat baselines. This is a two-level predictive decomposition. It does not estimate mixed-model random effects or variance components.

The original runner writes to bundled output paths. Reproduce from a copy inside the writable models directory to preserve original code, data and outputs. The package virtual environment is the first interpreter to try.

The stored interval code calibrates on residuals from other outer folds. Models for those folds can have seen the outer test event outcomes. Treat its coverage as exploratory. For an independent check, reserve entire calibration events and keep the outer test event outside all fitting and calibration. Four events cannot support a finite distribution-free 90% interval calibrated at the event level.

Verify row provenance, event and district counts, predictor availability, feature descriptions and historical results before making manuscript claims. Duration is computed but absent from the main script's feature lists. Flooded area and administrative impact may be observed only during or after the event.

ICENTE lists 30 November 2026 as the final full-text deadline and asks for the official template, double-blind review and an iThenticate report. The supplied DOCX uses a structured author block and numbered references. It is a formatting reference. The attached master prompt is the authorized research task.
