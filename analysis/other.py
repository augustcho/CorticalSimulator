"""Weak-input response sweep."""
from pathlib import Path
import csv

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

OUT = Path(__file__).resolve().parent
with (OUT / "weak_alpha_response_equation.csv").open() as stream:
    rows = list(csv.DictReader(stream))

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "pdf.fonttype": 42,
                     "axes.spines.top": False, "axes.spines.right": False})
fig, axes = plt.subplots(1, 2, figsize=(9.9, 4.7), gridspec_kw={"width_ratios": [1, 1.31]})
fig.subplots_adjust(left=.083, right=.977, bottom=.225, top=.745, wspace=.30)
ink = "#152b3c"
axes[0].set_title("A   Inverted-U relationship", loc="left", weight="bold", color=ink)
x = np.linspace(0, 1, 151)
y = .24 + .57 * (1 - (2*x-1)**2)
axes[0].plot(x, y, color="#8e4061", linewidth=2.6)
axes[0].scatter([.5], [.81], color="#8e4061", s=27, zorder=4)
axes[0].annotate("Highest detection at\nintermediate α", (.5, .81), xytext=(.52, .93), ha="left",
                 fontsize=8.6, color="#8e4061")
axes[0].set(xlim=(-.015, 1.03), ylim=(0, 1.08), xticks=[0, .5, 1],
            xticklabels=["Low", "Intermediate", "High"], yticks=[],
            ylabel="Detection probability", xlabel="Prestimulus α")

axes[1].set_title("B   Cortical Simulator", loc="left", weight="bold", color=ink)
colors = ("#9fbfcd", "#79a9bd", "#5695ae", "#2d809a", "#24647f", "#143b58")
for strength, color in zip((10, 20, 30, 40, 60, 100), colors):
    series = [r for r in rows if int(r["stimulus_intensity"]) == strength]
    assert len(series) == 21 and all(int(r["trials"]) == 100 for r in series)
    amplitude = [int(r["alpha_amplitude"]) for r in series]
    rates = [100*int(r["native_threshold_hits"])/int(r["trials"]) for r in series]
    assert all(a >= b for a, b in zip(rates, rates[1:]))
    axes[1].plot(amplitude, rates, "-o", color=color, lw=1.55, ms=2.9, label=f"{strength}")
axes[1].set(xlim=(0, 200), ylim=(-4, 105), xticks=[0, 50, 100, 150, 200],
            ylabel="Model detection rate (%)", xlabel="Inhibitory α amplitude (model units)")
axes[1].legend(title="Stimulus intensity (model units)", ncol=2, fontsize=8, title_fontsize=8,
               loc="upper right", bbox_to_anchor=(1, .96), frameon=False)
axes[1].grid(axis="y", color="#e3e9ee", linewidth=.7)
axes[1].set_axisbelow(True)

fig.text(.083, .932, "Can intermediate α improve detection?", size=20, weight="bold", color=ink)
fig.text(.083, .867, "A fixed-input check of the model",
         size=10.1, color="#536575")
fig.text(.083, .08, "A  Schematic of a relationship reported for weak tactile stimuli by Linkenkaer-Hansen et al. (2004).",
         size=8.3, color="#425365")
fig.text(.083, .041, "B  100 trial schedules per setting. Background, α phase, frequency and readout threshold held fixed.",
         size=8.3, color="#425365")
for fmt in ("png", "pdf"):
    fig.savefig(Path("src") / f"fixed_input.{fmt}", dpi=240)
