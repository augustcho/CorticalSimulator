"""NumPy/SciPy translation of the local MATLAB Simulation 1–2 and cortex.compute."""
from pathlib import Path

import numpy as np
from scipy.signal import butter, filtfilt, hilbert
from scipy.special import expit

ROOT = Path(__file__).resolve().parent
LEVELS = np.arange(50, 201, 5)
EDGES = np.linspace(-np.pi, np.pi, 21)
TIMES = np.linspace(0, 800, 400 * 800)


def stimulus(seed, additive_noise):
    rng = np.random.default_rng(seed)
    shape = (400, 800)
    noise = np.zeros(shape)
    on = np.zeros(shape, dtype=bool)
    for trial in range(1, 399):
        start = int(np.floor(0.4 * rng.uniform(100, 400) + .5)) - 1
        noise[trial] = 10 * abs(rng.standard_normal(shape[1]))
        on[trial, start:start + 41] = True
    if additive_noise:
        noise[on] += 100
    else:
        noise[on] = 100
    return rng, noise.ravel(), on.ravel()


def response(excitatory, inhibitory):
    difference = excitatory - inhibitory
    return np.where((excitatory > 0) & (difference > 0),
                    excitatory * expit(difference), 0.)


def run(additive_noise):
    rng, ex, on = stimulus(4111 if additive_noise else 4110, additive_noise)
    filter_b, filter_a = butter(4, [8, 12], fs=400, btype='bandpass')
    counts = np.zeros(20, dtype=int)
    sums = np.zeros(20)
    means = []
    for level in LEVELS:
        hz = rng.uniform(8, 12)
        offset = rng.uniform(-np.pi, np.pi) / hz
        inhibition = level * (np.cos(2 * np.pi * hz * (TIMES + offset)) + 1.) / 2.
        output = response(ex[on], inhibition[on])
        means.append(output.mean())
        if additive_noise:
            # MATLAB uses a 3*(max(len(a),len(b))-1) reflection padding length.
            phase = np.angle(hilbert(filtfilt(filter_b, filter_a, inhibition - 1., padlen=24)))[on]
            counts += np.histogram(phase, EDGES)[0]
            sums += np.histogram(phase, EDGES, weights=output)[0]
    assert (counts > 0).all() if additive_noise else np.all(np.diff(means) < 5)
    return np.asarray(means), sums / np.maximum(counts, 1), counts


if __name__ == '__main__':
    amplitude, _, _ = run(False)
    _, phase, n = run(True)
    assert n.sum() == len(LEVELS) * 398 * 41
    np.savez(ROOT / 'original.npz', level=LEVELS, amplitude=amplitude, phase=phase,
             phase_centers=(EDGES[1:] + EDGES[:-1]) / 2, phase_n=n)
    print(f'Amplitude: {amplitude[0]:.4f} to {amplitude[-1]:.4f}; phase samples: {n.sum()}')
