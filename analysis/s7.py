from pathlib import Path
import csv

import matplotlib.pyplot as plt
import numpy as np
from scipy.io import loadmat

out = Path(__file__).resolve().parent
saved = loadmat(out / 'delay_sensitivity.mat', simplify_cells=True)
delays = saved['delay_ms']
assert list(delays) == [5, 7.5, 10, 12.5, 15]
assert saved['validation'].max() < 1e-8

rates = []
latencies = []
for expected_runs, response_times in zip((1, 100, 30, 10), saved['rt_ms'], strict=True):
    if expected_runs == 1:
        expected_runs=100;response_times=np.load("sweep3.npy")[:,[0,-1]]
    assert response_times.shape == (expected_runs, 2, 5, 100)
    hits = np.isfinite(response_times)
    if expected_runs!=100 or len(rates)>0:assert hits.any(axis=-1).all()
    rates.append(hits.mean(axis=-1) * 100)
    latencies.append(np.nanmean(response_times, axis=-1) if len(rates)>1 else None)

panels = [
    ('Alpha amplitude', 'Response-rate decrease (pp)', rates[0][:, 0] - rates[0][:, 1]),
    ('Alpha frequency', 'RT shortening (ms)', latencies[1][:, 0] - latencies[1][:, 1]),
    ('Stimulus duration', 'RT shortening (ms)', latencies[2][:, 0] - latencies[2][:, 1]),
    ('Stimulus congruency', 'RT increase (ms)', latencies[3][:, 1] - latencies[3][:, 0]),
    ('Stimulus congruency', 'Response-rate decrease (pp)', rates[3][:, 0] - rates[3][:, 1]),
    ('Congruent trials', 'Mean RT (ms)', latencies[3][:, 0]),
]
plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 10,
    'axes.spines.top': False, 'axes.spines.right': False,
    'axes.labelcolor': '#293342', 'xtick.color': '#293342', 'ytick.color': '#293342',
    'pdf.fonttype': 42, 'ps.fonttype': 42,
})
fig, axes = plt.subplots(2, 3, figsize=(10.25, 5.7), layout='constrained')
rng = np.random.default_rng(281126)
records = []
for idx, (ax, (title, label, values)) in enumerate(zip(axes.flat, panels, strict=True)):
    n = len(values)
    avg = values.mean(axis=0)
    low = high = np.full(5, np.nan)
    if n > 1:
        indices = rng.integers(0, n, size=(100_000, n))
        low, high = np.percentile(values[indices].mean(axis=1), [2.5, 97.5], axis=0)
    if idx==0:
        from figure_stats import ci
        avg,low,high=ci(values)
    color = '#245985' if idx < 5 else '#4A5866'
    ax.axvline(10, color='#aaadb2', ls='--', lw=1.1, zorder=0)
    if n > 1:
        ax.errorbar(delays, avg, yerr=np.array([avg-low, high-avg]), color=color,
                    lw=1.8, marker='o', markersize=4, capsize=2.6)
    else:
        ax.plot(delays, avg, 'o-', color=color, lw=1.8, markersize=4)
    ax.set_title(title, fontsize=11.5, fontweight='bold', color='#202b35', pad=8)
    ax.text(-.15, 1.08, chr(65+idx), transform=ax.transAxes, fontsize=15,
            fontweight='bold', color='#202b35')
    ax.set_ylabel(label)
    ax.set_xticks(delays, labels=['5', '7.5', '10', '12.5', '15'])
    ax.set_xlim(4.2, 15.8)
    if idx < 5:
        ax.set_ylim(0, [105, 5, 108, 46, 77][idx])
    else:
        ax.set_ylim(120, 228)
    if idx >= 3:
        ax.set_xlabel('Interpatch delay (ms)')
    for j, delay in enumerate(delays):
        records.append([chr(65+idx), title, label, delay, n, avg[j], low[j], high[j]])

fig.savefig(out/'interpatch_delay_sensitivity.pdf', bbox_inches='tight', pad_inches=.14)
fig.savefig(out/'interpatch_delay_sensitivity.png', dpi=210, bbox_inches='tight', pad_inches=.14)
with (out/'delay_summary.csv').open('w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['panel','comparison','measure','delay_ms','runs','estimate','ci_low','ci_high'])
    writer.writerows(records)
for panel in sorted({r[0] for r in records}):
    rows=[r for r in records if r[0]==panel]
    print(panel, rows[0][1], [round(r[5], 2) for r in rows])
