@echo off
REM Reproduce the complete experiment pipeline from scratch (Windows).
cd /d "%~dp0"

echo === Step 1/3: EDA + proposal figures (code\flood_eda.py) ===
python code\flood_eda.py || goto :err

echo === Step 2/3: Full experiments, LOEO validation, conformal intervals ===
python code\flood_experiments.py || goto :err

echo === Step 3/3: Paper figures from results ===
python code\paper_figures.py || goto :err

echo Done. See eda_figures\ and results\ for outputs.
goto :eof

:err
echo FAILED - check the error message above.
exit /b 1
