import numpy as np
from scipy.io import loadmat
from scipy.special import expit
for i in [3,7,11]:
 d=loadmat(f'inputs{i}.mat');a=loadmat(f'kit/task{i}.mat');R=a['rt'];levels=a['levels'].flatten()
 out=np.full((*R.shape[:2],5,100),np.nan)
 time=np.linspace(0,204,81600)
 for r in range(100):
  on=d['onsets'][r].astype(int)-1
  x=np.zeros(81600);x.reshape(-1,800)[1:-1,:400]=d['noise'][r].T
  for k,level in enumerate(levels):
   f=d['freq'][r,k];p=d['phase'][r,k];A=float(level if i==3 else 100)
   y=x.copy();idx=on[:,None]+np.arange(40 if i==7 else 41)
   if i==7:y[idx]+=level
   else:y[idx]=80 if i==11 else 100
   # A single pulse sample has one possible arrival in these three protocols.
   for delta in (4,2,3,5,6):
    if delta!=4 and ((i==11 and k==3) or (i==3 and not 100<=level<=150) or (i==7 and level<75)):continue
    aff=7 if i==11 and k else 24
    delay=aff+8*delta+10
    def route(signal):
     ix=on[:,None]+np.arange(1,400)-delay
     val=signal[ix].flatten();ix=ix.ravel()
     def path(nodes,v,t):
      for j in nodes:
       q=A*(1+np.cos(2*np.pi*f[j]*time[t]+p[j]))/2
       v=np.where(v>q,v*expit(v-q),0);t=t+delta
      return v
     t=ix+aff
     if i==11 and k==3:
      v=path(range(3),signal[ix-17],t)+path(range(3,6),val,t)
     elif i==11 and k==2:
      v=path(range(3),val,t)+path(range(3,6),val,t)
     else:v=path(range(3,6) if i==11 and k==1 else range(3),val,t)
     mask=v>0;z=np.zeros(len(v));tt=t[mask]+3*delta
     b=path(range(6,12),v[mask],tt);z[mask]=path([12],b,tt+5*delta+10)
     m=z.reshape(100,399)>0
     return np.where(m.any(1),(m.argmax(1)+1)*2.5,np.nan)
    out[r,k,delta-2]=route(y)
    if delta==4:
     assert np.array_equal(out[r,k,2],R[r,k],equal_nan=True),(i,r,k)
     assert np.array_equal(route(x),a['control'][r,k],equal_nan=True),(i,r,k,'ctrl')
  if r%20==0:print(i,r,flush=True)
 sel={3:slice(10,21),7:slice(15,None),11:slice(0,3)}[i]
 np.save(f'kit/sweep{i}.npy',out[:,sel]);print('verified',i,flush=True)
