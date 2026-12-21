import numpy as np,json,csv
from pathlib import Path
A=np.arange(50,201,25)
cs=json.load(open('cortical_reference_matlab.json'))
X=np.array(cs['power']['amplitude'])
P=np.degrees(cs['phase']['radians'])
edges=np.linspace(-np.pi,np.pi,22)
models={'CS':tuple(np.array(cs[k]['output']) for k in ['power','phase'])}
def norm(y):
 return (y-y.min())/np.ptp(y)
def wc(seed,tau,dt=.125):
 with np.load(f'wc{seed}_{tau}_{dt}.npz') as d:return tuple(d[k][:,0]-d[k][:,1] for k in ('amp','phase'))
def hnn(key,ss=range(3),archive=False,field='spikes'):
 counts=np.zeros((3,21))
 rates=[]
 inactive=0
 for a in A:
  rr=[]
  for s in ss:
   if (key=='tight' and not Path('raw/tight_50_0_-1.npz').exists()) or archive:
    j=5 if key=='tight' else 20
    folder=Path('jitter') if j==5 else Path('../../work/phase_adjustment/hnn_raw')
    with np.load(folder/f'A{a}_seed{s}_jitter{j}.npz') as d:
     bg=d['bg_spikes'];st=[d[f'stim_spikes_{i}'] for i in range(6)]
     f=float(d['frequency_hz']);ts=d['onsets'];t=d['bg_times'];dip=d['bg_dipole'];gg=d['bg_gabaa_conductance_uS']+d['bg_gabab_conductance_uS']
   else:
    with np.load(f'raw/{key}_{a}_{s}_-1.npz') as d:
     bg=d[field];f=float(d['f']);ts=d['ts'];t=d['times'] if 'times' in d else None
     if key=='orig':dip=d['dipole'];gg=d['gabaa_conductance_uS']+d['gabab_conductance_uS']
     else:
      phi=-2*np.pi*f*float(d['origin'])/1000
      assert np.isclose(d['g'].max(),.6*a/200) if key=='direct' else np.isclose(d['peak'],float(key.split('p')[1])*a/200)
    st=[]
    for i in range(6):
     with np.load(f'raw/{key}_{a}_{s}_{i}.npz') as d:st.append(d[field])
   if key in ['orig','tight']:
    ok=(t>=300-2000/f)&(t<300)
    u=t[ok]*2*np.pi*f/1000
    b=np.linalg.lstsq(np.c_[np.ones(len(u)),np.cos(u),np.sin(u)],dip[ok],rcond=None)[0]
    phi=np.arctan2(-b[2],b[1])
    inactive+=int(gg.max()<1e-10)
   def hist(z):return np.histogram(np.angle(np.exp(1j*(2*np.pi*f*z/1000+phi))),edges)[0]
   for onset,sp in zip(ts,st):
    win=lambda z:z[(z>=onset)&(z<onset+100)]
    n=200 if field=='spikes' else 100
    pair=[win(sp),win(bg)]
    rr.append([len(x)/(.1*n) for x in pair])
    counts[:2]+=np.array([hist(x) for x in pair])
    counts[2]+=hist(onset+.025*(np.arange(4000)+.5))*(.025*n/1000)
  rates.append(np.mean(rr,axis=0))
 r=np.array(rates);p=counts[:2]/counts[2]
 if len(ss)==3 and not archive:
  np.savetxt(f'{key}_{field}_rates.csv',np.c_[A,r],delimiter=',',header='A,stim_Hz,control_Hz')
  np.savetxt(f'{key}_{field}_phase.csv',np.c_[P,p.T,counts.T],delimiter=',',header='phase_deg,stim_Hz,control_Hz,stim_count,control_count,cell_seconds')
  print(key,'inactive native GABA controls',inactive if key in ['orig','tight'] else 'NA')
 return r[:,0]-r[:,1],p[0]-p[1]
def summary(name,m):
 a,p=m
 r=[np.corrcoef(a,np.interp(X if len(a)==31 else A,X,models['CS'][0]))[0,1],np.corrcoef(p,models['CS'][1])[0,1]]
 print(name,'A50,200',a[[0,-1]].round(4),'rA,rP',np.round(r,4),'min deg',P[p==p.min()].round(2),'P0,min',np.round([p[10],p.min()],5))
if __name__=='__main__':
 for seed in (4110,9302):
  for tau in (10,2,1,.5,.25):summary(f'{seed} {tau}',wc(seed,tau))
 models.update(WC=wc(4110,10),WCfast=wc(4110,1))
 for k in ('orig','tight','g5p0.06','g5p0.6','g3.5p0.6'):
  models[k]=hnn(k)
  for s in range(3):summary(f'{k} seed {s}',hnn(k,[s]))
 for k in ['g5p0.06','g5p0.6','g3.5p0.6']:
  for layer in ['L2_pyramidal_spikes','L5_pyramidal_spikes']:summary(k+' '+layer,hnn(k,field=layer))
 with open('curves.csv','w') as file:
  out=csv.writer(file);out.writerow(['model','simulation','x','raw','normalized'])
  for name,m in models.items():
   summary(name,m)
   for i,y in enumerate(m):
    x=P if i else X if len(y)==31 else A
    out.writerows((name,i+1,*row) for row in zip(x,y,norm(y)))
