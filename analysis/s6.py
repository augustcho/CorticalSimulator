"""Plot the MATLAB phase sensitivity and retain its trial-matched contrasts."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

out = Path(__file__).resolve().parent
conditions = ("Aligned", "Independent", "Downstream lag")
amplitudes = (50, 100, 150, 200)
rt = np.full((4, 3, 20, 100), np.nan)
hit = np.zeros(rt.shape, dtype=bool)
native_rt = rt.copy()
control_hit = hit.copy()
frequency = rt.copy()
visual_phase = rt.copy()
seen = set()
with (out / "phase_trials_controlled.csv").open() as handle:
    for row in csv.DictReader(handle):
        key = (amplitudes.index(int(row["amplitude"])), conditions.index(row["phase_condition"]),
               int(row["batch"])-1, int(row["trial"])-1)
        assert key not in seen
        seen.add(key)
        rt[key] = float(row["stimulus_rt_ms"])
        hit[key] = row["stimulus_hit"].lower() in {"1", "true"}
        native_rt[key] = float(row["rt_ms"])
        control_hit[key] = row["control_hit"].lower() in {"1", "true"}
        frequency[key] = float(row["frequency_hz"])
        visual_phase[key] = float(row["visual_phase_rad"])
assert len(seen) == rt.size and np.array_equal(hit, np.isfinite(rt))
assert ((rt[hit] >= 165) & (rt[hit] <= 265)).all()
assert np.all(frequency == frequency[:1, :1])
assert np.all(visual_phase == visual_phase[:1, :1])
print("Native-code hits earlier than stimulus propagation:", (native_rt < 165).sum(axis=(-2, -1)))
draw = np.random.default_rng(31224).integers(0, rt.shape[-2], (10000, rt.shape[-2]))

def estimate(values):
    finite = np.isfinite(values)
    batch_sum = np.nansum(values, axis=-1)
    batch_count = finite.sum(axis=-1)
    if not batch_count.sum():
        return (np.nan, np.nan, np.nan)
    with np.errstate(invalid="ignore", divide="ignore"):
        samples = batch_sum[draw].sum(axis=-1) / batch_count[draw].sum(axis=-1)
    return (float(batch_sum.sum() / batch_count.sum()), *np.nanpercentile(samples, [2.5, 97.5]))

metrics = np.zeros((2, len(conditions), len(amplitudes), 3))
with (out / "phase_summary.csv").open("w", newline="") as handle:
    writer = csv.writer(handle)
    writer.writerow(["amplitude", "condition", "hits", "trials", "response_pct",
                     "response_ci_low", "response_ci_high", "rt_ms", "rt_ci_low", "rt_ci_high",
                     "delta_response_pp", "delta_response_ci_low", "delta_response_ci_high",
                     "shared_hits_with_aligned", "delta_shared_rt_ms",
                     "delta_shared_rt_ci_low", "delta_shared_rt_ci_high",
                     "native_response_pct", "native_rt_ms", "native_early_hits", "control_window_hits"])
    for a, amplitude in enumerate(amplitudes):
        for c, condition in enumerate(conditions):
            h = hit[a, c]
            r = rt[a, c]
            response = estimate(100*h)
            latency = estimate(r)
            response_difference = estimate(100*(h.astype(float)-hit[a, 0]))
            shared = h & hit[a, 0]
            latency_difference = estimate(r-rt[a, 0])
            metrics[0, c, a] = response
            metrics[1, c, a] = latency
            writer.writerow([amplitude, condition, h.sum(), h.size, *response, *latency,
                             *response_difference, shared.sum(), *latency_difference,
                             100*np.isfinite(native_rt[a, c]).mean(), estimate(native_rt[a, c])[0],
                             (native_rt[a, c] < 165).sum(), control_hit[a, c].sum()])

plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "pdf.fonttype": 42, "axes.labelpad": 5})
fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.05))
colors = ("#304B78", "#C26428", "#16796F")
markers = ("o", "s", "^")
for i, ax in enumerate(axes):
    ax.set_ylabel(("Response rate (%)", "Mean reaction time (ms)")[i])
    ax.set_xticks(amplitudes)
    ax.set_xlim(42, 208)
    ax.grid(axis="y", color="#e5e7eb", linewidth=.7)
    ax.set_axisbelow(True)
    ax.text(-.14, 1.035, "AB"[i], transform=ax.transAxes, weight="bold", fontsize=15)
    for c, condition in enumerate(conditions):
        center, low, high = metrics[i, c].T
        ax.errorbar(np.array(amplitudes) + (c-1)*2, center, yerr=np.maximum(0, [center-low,high-center]),
                    color=colors[c], marker=markers[c], markersize=4.5, capsize=2.1,
                    linewidth=1.4, label=condition)
axes[0].set_ylim(-3, 103)
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, ncol=3, loc="upper center", bbox_to_anchor=(.51, .995), frameon=False)
fig.supxlabel("Inhibitory α amplitude (simulation units)", y=.04, fontsize=10)
fig.subplots_adjust(left=.13, right=.97, bottom=.19, top=.80, wspace=.49)
for extension in ("pdf", "png"):
    fig.savefig(out / f"phase_sensitivity.{extension}", dpi=250)
