from pathlib import Path
import numpy as np
from scipy.io import loadmat
def read(p):return loadmat(p,simplify_cells=True)
root=Path('wc_behavior/matlab_native')
d=read('reviewer2_delay_sensitivity/delay_curve_similarity.mat')
assert d['delay_ms'][2]==10
r3,r4,_,r11=[x[...,2,:] for x in d['rt_ms']]
a=read(root/'simulation_7_8_native.mat')['results']
b=root/'all_same_patches/inputs'
t=read(b/'sim10_rep001.mat')
g=np.stack([read(f)['rt'][:,:,0] for f in sorted(b.glob('sim13_rep*.mat'))])
print(g.shape,t['rt'].shape,t['levels'],np.nanmean(g,2).mean(0),np.isfinite(g).mean((0,2)),np.nanmean(r11,1),np.nanmean(r4,2).mean(0),np.isfinite(r3).sum(1))
np.savez_compressed('JNE_figures/data/model.npz',r3=r3,r4=r4,r11=r11,g=g,rt=t['rt'][:,:,0],levels=t['levels'],**a)
