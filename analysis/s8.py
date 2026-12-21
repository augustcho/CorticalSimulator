from pathlib import Path
import csv

import matplotlib.pyplot as plt
import numpy as np
from scipy.io import loadmat

out = Path(__file__).resolve().parent
data = out/'data'
saved = loadmat(out / 'delay_curve_similarity.mat', simplify_cells=True)
delays = saved['delay_ms']
assert np.array_equal(delays, [5, 7.5, 10, 12.5, 15])
assert saved['validation'].max() < 1e-8


def paper(name):
    return loadmat(data / f'{name}.mat', simplify_cells=True)


def z(value):
    x = np.asarray(value, dtype=float)
    return (x - x.mean()) / x.std(ddof=1)


def mean_series(response_times, n):
    if n == 1:
        response_times = response_times[None]
    assert response_times.shape[0] == n
    hits = np.isfinite(response_times)
    count = hits.sum(axis=-1)
    rt = np.divide(np.nansum(response_times, axis=-1), count,
                   out=np.full(count.shape, np.nan), where=count != 0)
    return np.mean(rt, axis=0), np.mean(hits, axis=(0, 3)) * 100


(_, rr3), (rt4, _), (rt9, _), (rt11, rr11) = [
    mean_series(y, n) for y, n in zip(saved['rt_ms'], (1, 100, 30, 1), strict=True)
]
_,rr3=mean_series(np.load("sweep3.npy"),100)
rt11,rr11=mean_series(np.load("sweep11.npy"),100)
r7,a7=mean_series(np.load("sweep7.npy"),100)
keep = np.isin(saved['intensity_levels'], np.arange(75,101,5))
assert (a7[:,2]>50).all()
assert np.array_equal(saved['intensity_levels'][keep], np.arange(75, 101, 5))
x_intensity = z(saved['intensity_levels'][keep])
auditory_visual = np.arange(3)

vandijk = paper('vanDijk2008')['hit_rates']
surwillo = paper('surwillo1961')
ulrich = paper('Urich1998_v2')
hildreth = paper('Hildreth1973')
raab = paper('Raab1962')
nozza = paper('Nozza1987')
giard = paper('giard1999RR')['RR']

intensity_rt = []
for label, file in [('Cattell 1886', 'cattel1886'), ('Vaughan 1966', 'vaughan1966_4d'), ('Pins 1996', 'Pins1996')]:
    sample = paper(file)
    response = sample['RT']
    if response.ndim > 1:
        response = response.mean(axis=1)
    intensity_rt.append((label, z(sample['stim_intensity']), response))

rt11[0,:]-=42.5
panels = [
    ('Alpha power and RR', '7A', z(np.arange(100., 151., 5.)**2), rr3,
     [('van Dijk 2008', z(np.arange(len(vandijk))), vandijk)]),
    ('Alpha frequency and RT', '7B', np.arange(8, 14), rt4,
     [('Surwillo 1961 fit', surwillo['fit_X'], surwillo['fit_Y'])]),
    ('Intensity and RT', '8A', x_intensity, r7, intensity_rt),
    ('Intensity and RR', '8B', x_intensity, a7,
     [('Nozza 1987', z(nozza['stim_intensity']), nozza['RR'])]),
    ('Duration and RT', '8C', np.array([5,12.5,22.5,32.5,42.5,50]), rt9,
     [('Ulrich 1998', ulrich['duration_timex'], ulrich['RT']),
      ('Hildreth 1973', 2**np.arange(8), hildreth['RT']),
      ('Raab 1962', raab['duration_timex'], raab['RT'])]),
    ('Modality and RT', '8E', auditory_visual, rt11,
     [('Molholm 2002', auditory_visual, paper('molholm2002')['RT'][::-1]),
      ('Senkowski 2011', auditory_visual, paper('Senkowski2011')['RT'])]),
    ('Modality and RR', '8F', auditory_visual, rr11,
     [('Giard 1999 A', auditory_visual, giard[:, 0]),
      ('Giard 1999 B', auditory_visual, giard[:, 1])]),
]

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'font.size': 9.5, 'axes.spines.top': False,
    'axes.spines.right': False, 'axes.labelcolor': '#293342',
    'xtick.color': '#293342', 'ytick.color': '#293342', 'pdf.fonttype': 42,
})
fig = plt.figure(figsize=(12, 5.65), layout='constrained')
grid = fig.add_gridspec(2, 8)
axes = [fig.add_subplot(grid[0, start:start+2]) for start in (0, 2, 4, 6)]
axes.extend(fig.add_subplot(grid[1, start:start+2]) for start in (1, 3, 5))
colors = ['#28618b', '#a44723', '#387954']
markers = ['o', 's', '^']
rows=[]
for index, (ax, (title, panel, model_x, model_y, references)) in enumerate(zip(axes, panels)):
    assert model_y.shape == (len(model_x), 5)
    ax.axvline(10, lw=1.05, color='#b6bbc3', ls='--', zorder=0)
    for (name, emp_x, emp_y), color, marker in zip(references, colors, markers):
        order = np.argsort(emp_x)
        emp_x, emp_y = np.array(emp_x)[order], np.array(emp_y)[order]
        eligible = (model_x >= emp_x.min()-1e-10) & (model_x <= emp_x.max()+1e-10)
        if np.count_nonzero(eligible) >= 3:
            comparison_x = model_x[eligible]
            comparison_y = np.interp(comparison_x, emp_x, emp_y)
            model_aligned = model_y[eligible]
            grid = 'model'
        else:
            eligible = (emp_x >= model_x.min()) & (emp_x <= model_x.max())
            comparison_x, comparison_y = emp_x[eligible], emp_y[eligible]
            model_aligned = np.column_stack([
                np.interp(comparison_x, model_x, curve) for curve in model_y.T
            ])
            grid = 'empirical'
        assert len(comparison_x) >= 3
        coefficients = []
        for delay, model in zip(delays, model_aligned.T, strict=True):
            coefficient = (np.corrcoef(model, comparison_y)[0,1]
                           if np.all(np.isfinite(model)) and model.std()>0 and comparison_y.std()>0
                           else np.nan)
            coefficients.append(float(coefficient))
            rows.append([panel, title, name, delay, len(comparison_x), grid, coefficient,
                         ' '.join(f'{x:.8g}' for x in comparison_x)])
        ax.plot(delays, coefficients, marker=marker, color=color, markersize=4, lw=1.65,
                label=f'{name} ({len(comparison_x)} points)')
    ax.set_title(title, loc='left', fontsize=10.5, fontweight='bold', pad=8)
    ax.text(-.16, 1.07, chr(65+index), transform=ax.transAxes, fontsize=13, fontweight='bold')
    ax.set_ylim(.585, 1.025)
    ax.set_yticks([.6, .7, .8, .9, 1])

    ax.set_xticks(delays, labels=['5','7.5','10','12.5','15'])
    ax.set_xlim(4.3,15.7)
    ax.tick_params(labelbottom=True)
    if index in (0, 4):
        ax.set_ylabel('Pearson r')
    if index >= 4:
        ax.set_xlabel('Interpatch delay (ms)')
    ax.legend(loc='lower right' if index==5 else 'lower left', fontsize=6.8 if index==5 else 7.7, frameon=False, handlelength=1.6)

with (out/'delay_empirical_correlations.csv').open('w',newline='') as stream:
    writer=csv.writer(stream)
    writer.writerow(['main_panel','measure','empirical_reference','delay_ms','comparison_points',
                     'grid','pearson_r','comparison_coordinates'])
    writer.writerows(rows)
fig.savefig(out/'src/aligned_delay.pdf', bbox_inches='tight', pad_inches=.10)
fig.savefig(out/'delay_empirical_correlations.png', dpi=205, bbox_inches='tight', pad_inches=.10)
for start in range(0,len(rows),5):
    a=rows[start:start+5]
    r=np.array([q[6] for q in a])
    print(a[0][0],a[0][2],a[0][4],a[0][5], np.round(r,3).tolist(), 'range',round(np.nanmax(r)-np.nanmin(r),3))

R=np.array([row[6] for row in rows]).reshape(13,5)
print('range and maximum span',R.min(),R.max(),np.ptp(R,axis=1).max())
