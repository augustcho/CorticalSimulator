"""Paired HNN jitter experiment with actual pyramidal GABA current recording.

No basket clamp is added. Only alpha burst jitter changes (20 -> 5 ms).
All synaptic parameters, input seeds, stimulus packets and dt remain fixed.
"""
import argparse
import contextlib
import json
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np
from neuron import h
from hnn_core import network_builder, read_network_configuration, simulate_dipole

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / 'alpha_template.json'
DT = .025
LEVELS = tuple(range(50, 201, 25))
SEEDS = (0, 1, 2)
PYR = ('L2_pyramidal', 'L5_pyramidal')
WEIGHTS = {'L2_basket': .002, 'L2_pyramidal': .0011,
           'L5_basket': .001, 'L5_pyramidal': .001}
DELAYS = {'L2_basket': .1, 'L2_pyramidal': .1,
          'L5_basket': 1., 'L5_pyramidal': 1.}
_original_create = network_builder.NetworkBuilder._create_cells_and_drives
_record_gaba = False
_recorded_builder = None


def create_with_gaba(builder, *args, **kwargs):
    global _recorded_builder
    _original_create(builder, *args, **kwargs)
    if not _record_gaba:
        return
    builder.gaba_records = []
    for cell in builder._cells:
        if builder.net.gid_to_type(cell.gid) not in PYR:
            continue
        for name, syn in cell._nrn_synapses.items():
            receptor = name.rsplit('_', 1)[-1]
            if receptor not in ('gabaa', 'gabab'):
                continue
            iv = h.Vector().record(syn._ref_i)
            gv = h.Vector().record(syn._ref_g)
            builder.gaba_records.append((cell.gid, name, receptor, iv, gv))
    assert builder.gaba_records, 'No pyramidal GABA synapses found'
    _recorded_builder = builder


network_builder.NetworkBuilder._create_cells_and_drives = create_with_gaba


def run_trial(amplitude, seed, frequency, period, shift, tstop, onset, noise, jitter,
              *, record_gaba=True, split_pyramidal=False):
    global _record_gaba, _recorded_builder
    _record_gaba = record_gaba and onset is None
    _recorded_builder = None
    net = read_network_configuration(TEMPLATE)
    net.clear_drives()
    for name, location, start, event_seed in (
        ('alpha_prox', 'proximal', 50. + shift + period / 2., 274 + 1000 * seed),
        ('alpha_dist', 'distal', 50. + shift, 284 + 1000 * seed),
    ):
        delays = {'L2_pyramidal': .1, 'L5_pyramidal': 1.} if location == 'proximal' else dict.fromkeys(PYR, 5.)
        net.add_bursty_drive(name, tstart=start, tstop=tstop, location=location,
                            burst_rate=frequency, burst_std=jitter, numspikes=2,
                            spike_isi=10., n_drive_cells=10,
                            weights_ampa=dict.fromkeys(PYR, 5.4e-5 * amplitude / 100.),
                            synaptic_delays=delays, event_seed=event_seed)
    if onset is not None:
        for packet, perturbation in enumerate(noise):
            gain = 2.2 * max(0., 100. + perturbation) / 100.
            net.add_evoked_drive(f'stim_{packet}', mu=onset + 2. + 20. * packet,
                                 sigma=.7, numspikes=1, location='proximal',
                                 weights_ampa={cell: w * gain for cell, w in WEIGHTS.items()},
                                 synaptic_delays=DELAYS, event_seed=544 + 1000 * seed + 41 * packet)
    with open('/dev/null', 'w') as sink, contextlib.redirect_stdout(sink):
        dipole, = simulate_dipole(net, tstop=tstop, dt=DT, verbose=False)
    types = np.asarray(net.cell_response.spike_types[0])
    spikes = np.asarray(net.cell_response.spike_times[0])
    pyr = spikes[np.isin(types, PYR)]
    basket = spikes[np.isin(types, ('L2_basket', 'L5_basket'))]
    n_pyr = sum(len(net.gid_ranges[k]) for k in PYR)
    data = dict(times=np.asarray(dipole.times), dipole=np.asarray(dipole.data['agg']),
                spikes=pyr, basket_spikes=basket, n_pyr=n_pyr)
    if split_pyramidal:
        for layer in PYR:
            data[layer + '_spikes'] = spikes[types == layer]
            data[layer + '_count'] = len(net.gid_ranges[layer])
    if _record_gaba:
        records = _recorded_builder.gaba_records
        data['n_gaba_synapses'] = len(records)
        for receptor in ('gabaa', 'gabab'):
            current = np.zeros(len(dipole.times))
            conductance = np.zeros_like(current)
            count = 0
            for gid, name, rec, iv, gv in records:
                if rec == receptor:
                    assert len(iv) == len(current) == len(gv)
                    current += iv.as_numpy()
                    conductance += gv.as_numpy()
                    count += 1
            data[receptor + '_current_nA'] = current / n_pyr
            data[receptor + '_conductance_uS'] = conductance / n_pyr
            data[receptor + '_synapse_count'] = count
        data['gaba_current_nA'] = data['gabaa_current_nA'] + data['gabab_current_nA']
        # NEURON 8.2 Vector recordings stop when their vectors are released.
        # Do not call record_remove (not provided by that NEURON version).
        _recorded_builder.gaba_records = []
        _recorded_builder = None
    return data


def simulate_group(group, directory, backgrounds_only=False):
    amplitude, seed, jitter = group
    target = directory / f'A{amplitude}_seed{seed}_jitter{jitter:g}.npz'
    if target.exists():
        with np.load(target) as old:
            if backgrounds_only or 'stim_spikes_5' in old:
                return {'group': group, 'cached': True}
    started = time.monotonic()
    rng = np.random.default_rng(4110 + seed)
    frequency = rng.uniform(8., 12.)
    period = 1000. / frequency
    shift = rng.uniform(0., period)
    onsets = 300. + np.arange(6) * period / 6
    noises = rng.normal(0., 10., (6, 5))
    tstop = np.ceil(onsets[-1] + 101.)
    args = (amplitude, seed, frequency, period, shift, tstop)
    background = run_trial(*args, None, None, jitter)
    data = {f'bg_{k}': v for k, v in background.items()}
    data.update(amplitude=amplitude, seed=seed, jitter_ms=jitter, frequency_hz=frequency,
                drive_shift_ms=shift, onsets=onsets, packet_noise=noises, dt_ms=DT)
    if not backgrounds_only:
        for idx, (onset, noise) in enumerate(zip(onsets, noises)):
            trial = run_trial(*args, onset, noise, jitter)
            data[f'stim_spikes_{idx}'] = trial['spikes']
            data[f'stim_basket_spikes_{idx}'] = trial['basket_spikes']
    np.savez_compressed(target, **data)
    return dict(group=group, seconds=time.monotonic()-started,
                gaba_max=float(np.max(background['gaba_current_nA'])),
                gaba_synapses=int(background['n_gaba_synapses']))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--pilot', action='store_true')
    parser.add_argument('--after-seed0-extra', action='store_true')
    parser.add_argument('--after-low-extra', action='store_true')
    args = parser.parse_args()
    directory = ROOT / ('pilot' if args.pilot else 'hnn_extra_low' if args.after_low_extra else 'hnn_extra' if args.after_seed0_extra else 'hnn_raw')
    directory.mkdir(exist_ok=True)
    groups = [(a, s, j) for j in (20., 5.) for s in SEEDS for a in LEVELS]
    if args.pilot:
        groups = [(a, 0, j) for j in (20., 5.) for a in (100, 200)]
    elif args.after_seed0_extra:
        groups = [(a,0,5.) for a in LEVELS]
    elif args.after_low_extra:
        groups = [(a,s,5.) for s in (1,2) for a in (50,75,100,125)]
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = {pool.submit(simulate_group, g, directory, args.pilot): g for g in groups}
        for future in as_completed(jobs):
            print(json.dumps(future.result()), flush=True)


if __name__ == '__main__':
    main()
