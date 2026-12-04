from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

submission = Path(__file__).parent / "submission"
with (submission / "tables/loeo_comparison.csv").open(encoding="utf-8-sig") as source:
    rows = list(csv.DictReader(source))
figure, axes = plt.subplots(1, 2, figsize=(8, 3.3), layout="constrained", sharey=True)
for axis, outcome, title in zip(
    axes, ("houses_mae_log", "fatalities_mae_log"), ("Houses damaged", "Fatalities")
):
    axis.barh([row["model"] for row in rows], [float(row[outcome]) for row in rows],
              color=["#597987"] * 4 + ["#ad7053"] * 2)
    axis.set_title(title)
    axis.set_xlabel("Held-out MAE on log(1 + count)")
    axis.grid(axis="x", alpha=0.2)
    axis.set_axisbelow(True)
axes[0].invert_yaxis()
for suffix in ("png", "pdf"):
    figure.savefig(submission / "figures" / f"loeo_model_comparison.{suffix}", dpi=300)
