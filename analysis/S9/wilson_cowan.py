"""Run a driven Wilson–Cowan-type patch and compare the three patch models."""
import argparse
import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.special import expit

LEVELS = np.arange(50, 201, 5)
EDGES = np.linspace(-np.pi, np.pi, 22)
CENTERS = np.degrees((EDGES[:-1] + EDGES[1:]) / 2)
TRIALS = 398
STIMULUS_SAMPLES = 40
SAMPLE_MS = 2.5
W_EE, W_EI, W_IE, W_II = 1.5, 2., 1.5, .5
TAU_E, TAU_I = 10., 20.


def rhs(e, i, p, q):
    sigma_e = expit(4. * (W_EE * e - W_EI * i + p - 1.))
    sigma_i = expit(4. * (W_IE * e - W_II * i + q - 1.))
    return (-e + (1. - e) * sigma_e) / TAU_E, (-i + (1. - i) * sigma_i) / TAU_I


def rk4(e, i, p, q, q_mid, q_end, dt):
    k1, l1 = rhs(e, i, p, q)
    k2, l2 = rhs(e + dt*k1/2, i + dt*l1/2, p, q_mid)
    k3, l3 = rhs(e + dt*k2/2, i + dt*l2/2, p, q_mid)
    k4, l4 = rhs(e + dt*k3, i + dt*l3, p, q_end)
    return e + dt*(k1 + 2*k2 + 2*k3 + k4)/6, i + dt*(l1 + 2*l2 + 2*l3 + l4)/6


def prescribed_inputs():
    rng = np.random.default_rng(4110)
    onset = np.rint(rng.uniform(.1, .4, TRIALS) * 400) * SAMPLE_MS
    omega = 2 * np.pi * rng.uniform(8., 12., (TRIALS, 1)) / 1000.
    phase = rng.uniform(0., 2 * np.pi, (TRIALS, 1))
    noise = rng.normal(0., .1, (TRIALS, STIMULUS_SAMPLES))
    return onset, omega, phase, noise


def simulate(dt):
    onset, omega, phase, noise = prescribed_inputs()
    # Axes are alpha amplitude, trial, stimulus/control.
    shape = (len(LEVELS), TRIALS, 2)
    e, i = np.zeros(shape), np.zeros(shape)
    drive_scale = LEVELS[:, None, None] / 200.
    sample_substeps = round(SAMPLE_MS / dt)
    values = np.empty(shape + (STIMULUS_SAMPLES,))
    bins = np.empty((TRIALS, STIMULUS_SAMPLES), dtype=int)
    # The full response window is simulated with 300 ms of matched background first.
    warmup_noise = np.random.default_rng(WARM_SEED).normal(0., .1, (TRIALS, 120))
    for sample in range(-120, STIMULUS_SAMPLES):
        t = (onset + sample*SAMPLE_MS)[:, None]
        angle = t*omega + phase
        if sample >= 0:
            bins[:, sample] = np.searchsorted(EDGES, np.angle(np.exp(1j*angle[:, 0])), side='right') - 1
            values[..., sample] = e
            p = np.stack((1. + noise[:, sample], noise[:, sample]), axis=-1)[None, ...]
        else:
            p = warmup_noise[None, :, sample, None]
        for substep in range(sample_substeps):
            theta = angle + omega * (substep * dt)
            q, q_mid, q_end = [drive_scale * (1. + np.cos(theta + frac*omega*dt))
                               for frac in (0., .5, 1.)]
            e, i = rk4(e, i, p, q, q_mid, q_end, dt)
    assert np.all((values >= 0) & (values <= 1))
    assert (bins >= 0).all() and (bins < 21).all()
    amp = values.mean(axis=(1, 3))
    phase_rates = np.array([values.transpose(0, 2, 1, 3)[:, :, bins == j].mean(axis=(0, 2))
                            for j in range(21)])
    return amp, phase_rates


def add_wilson_cowan(rows, amp, phase):
    for simulation, axis, values in ((1, LEVELS, amp), (2, CENTERS, phase)):
        rows.extend({'simulation': str(simulation), 'x': str(x), 'model': 'Wilson–Cowan',
                     'response': str(stim - control), 'response_unit': 'activity fraction',
                     'stim_hz_per_cell': '', 'control_hz_per_cell': '', 'seed_min': '', 'seed_max': '',
                     'stim_activity_fraction': str(stim), 'control_activity_fraction': str(control)}
                    for x, (stim, control) in zip(axis, values))


def plot(rows, output):
    plt.rcParams.update({'font.size': 11, 'font.family': 'DejaVu Sans',
                         'axes.spines.top': False, 'axes.spines.right': False})
    models = [('Cortical Simulator', '#234C81', 'Mean |output| (model units)'),
              ('Wilson–Cowan', '#22745D', 'Δ excitatory activity (fraction)'),
              ('HNN', '#AE4C28', 'Δ firing (Hz per pyramidal cell)')]
    fig, axes = plt.subplots(3, 2, figsize=(10.8, 9.1), sharex='col')
    fig.subplots_adjust(left=.15, right=.97, bottom=.14, top=.83, wspace=.18, hspace=.38)
    fig.text(.15, .955, 'Alpha modulation in three cortical patch models', fontsize=20, weight='bold')
    fig.text(.15, .915, 'Simulation 1–2 · Single-patch responses during a 100 ms stimulus', fontsize=11)
    for i, (model, color, ylabel) in enumerate(models):
        for j in range(2):
            ax = axes[i, j]
            data = [row for row in rows if row['model'] == model and row['simulation'] == str(j+1)]
            x = np.array([float(row['x']) for row in data])
            y = np.array([float(row['response']) for row in data])
            if model == 'HNN':
                ax.fill_between(x, [float(row['seed_min']) for row in data],
                                [float(row['seed_max']) for row in data],
                                alpha=.15, color=color, linewidth=0)
            ax.plot(x, y, color=color, lw=2, marker='o', ms=3, markevery=3 if j==0 and model!='HNN' else 1)
            if np.min(y) < 0:
                ax.axhline(0., color='#909090', lw=.8, ls=':')
            if j == 1:
                ax.axvline(0., color='#909090', lw=.8, ls=':')
            ax.grid(axis='y', color='#E2E8EE', linewidth=.7)
            ax.set_axisbelow(True)
            if j == 0:
                ax.set_ylabel(ylabel, color=color, fontsize=10, labelpad=10)
                ax.set_title(model, loc='left', color=color, weight='bold', fontsize=11)
            ax.tick_params(axis='y', labelsize=9)
    axes[0,0].text(.0, 1.25, 'A   Alpha amplitude', transform=axes[0,0].transAxes, fontsize=12, weight='bold')
    axes[0,1].text(.0, 1.25, 'B   Alpha phase', transform=axes[0,1].transAxes, fontsize=12, weight='bold')
    axes[-1,0].set(xlabel='Manuscript α amplitude A', xticks=np.arange(50,201,25))
    axes[-1,1].set(xlabel='α phase during stimulus (°)', xticks=[-180,-90,0,90,180], xlim=(-180,180))
    fig.text(.15,.066,'Wilson–Cowan and HNN subtract matched no-stimulus activity. HNN shading shows the range across three seeds.',fontsize=9)
    fig.text(.15,.039,'Phase is referenced to the imposed oscillatory input in the first two models and to the background dipole in HNN.',fontsize=9)
    fig.savefig(output, dpi=210, facecolor='white')
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, default=Path.cwd())
    args = parser.parse_args()
    with args.input.open(newline='') as handle:
        reader = csv.DictReader(handle)
        rows, fields = list(reader), reader.fieldnames
    amp, phase = simulate(.25)
    fine_amp, fine_phase = simulate(.125)
    max_delta = max(np.max(np.abs((a[:,0]-a[:,1])-(b[:,0]-b[:,1])))
                    for a,b in ((amp,fine_amp),(phase,fine_phase)))
    assert max_delta < 1e-5, max_delta
    add_wilson_cowan(rows, fine_amp, fine_phase)
    with (args.output / 'three_model_simulation_1_2.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields+['stim_activity_fraction','control_activity_fraction'])
        writer.writeheader()
        writer.writerows(rows)
    plot(rows, args.output / 'three_model_simulation_1_2.png')
    print('Maximum change at dt 0.25 vs 0.125 ms:', max_delta)
    print('Wilson–Cowan A=50/100/150/200 [stimulus, control, delta]')
    print(np.c_[fine_amp, fine_amp[:, 0] - fine_amp[:, 1]][::10])
    by_phase = fine_phase[:, 0] - fine_phase[:, 1]
    print('Wilson–Cowan phase center and response:', np.c_[CENTERS, by_phase])


if __name__ == '__main__':
    main()
