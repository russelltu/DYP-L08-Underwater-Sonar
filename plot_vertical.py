from pathlib import Path
import csv
import matplotlib.pyplot as plt
from src import l08

root = Path(__file__).resolve().parent
with (root / "data/raw/vertical_30s.csv").open() as f:
    rows = list(csv.DictReader(f))
times = [float(r["time"]) - float(rows[0]["time"]) for r in rows]
frames = [l08.decode(bytes.fromhex(r["rx"])) for r in rows]
fig, axes = plt.subplots(2, 1, sharex=True, figsize=(10, 5), layout="constrained")
fig.suptitle("Pool floor  /  Vertical run   ·   298 valid first echoes in 300 requests", weight="bold")
for ax, index, title, color in zip(axes, [0, 3], ["Distance (mm)", "Amplitude (mV)"], ["#006887", "#a54716"]):
    y = [v[index] if v and 50 <= v[0] <= 8000 else float("nan") for v in frames]
    ax.plot(times, y, ".-", lw=0.9, ms=3, color=color)
    ax.set_ylabel(title)
    ax.grid(alpha=.18)
    ax.spines[["top", "right"]].set_visible(False)
axes[1].set_xlabel("Elapsed time (s)")
fig.savefig(root / "docs/vertical.png", dpi=160)
