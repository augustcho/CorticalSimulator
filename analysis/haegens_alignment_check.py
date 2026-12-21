from pathlib import Path
import numpy as np,sys
from scipy.io import loadmat
d=Path(sys.argv[1] if len(sys.argv)>1 else 'data')
def get(n):return loadmat(d/(n+'.mat'),simplify_cells=True)
s=get('simulation_2')['result'];x=s['pbin_idx'][:20]+np.pi/20;y=s['phase_bin_avg'][:20]
h=get('Haegens2011NFphase')['Haegens2011NFphase'];p=get('Schalk2017')
X=np.linspace(-np.pi,np.pi,7)[:-1]
def r(a,b):return np.corrcoef(a,b)[0,1]
res=[]
for k in range(6):
 a=np.roll(h,k)
 res.append([k,np.argmin(a)==3,r(y,np.interp(x,X,a,period=2*np.pi)),r(a,np.interp(X,x,y,period=2*np.pi))])
print(res)
rs=r(y,np.interp(x,p['SchalkPhaseX'],p['SchalkPhaseY']))
print('Schalk',rs)
np.savetxt('alignment.csv',res,delimiter=',',header='right_shift,aligned,r20,r6',comments='')
