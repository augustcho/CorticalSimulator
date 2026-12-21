import base as b
import numpy as np, time, sys
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
def job(g):
 k,a,s,i=g
 p=Path(f'raw/{k}_{a}_{s}_{i}.npz')
 if p.exists():return 'exists'
 tic=time.monotonic()
 rng=np.random.default_rng(4110+s)
 f=rng.uniform(8,12);T=1000/f;shift=rng.uniform(0,T)
 ts=300+np.arange(6)*T/6;noise=rng.normal(0,10,(6,5))
 start=ts[i] if i>=0 else None
 stop=np.ceil(ts[-1]+101.)
 if k in ['orig','tight']:
  d=b.run_trial(a,s,f,T,shift,stop,start,noise[i],20. if k=='orig' else 5.,record_gaba=i<0,split_pyramidal=True)
 else:
  from tuned import run
  d=run(k,a,s,f,T,shift,stop,start,noise[i])
 np.savez_compressed(p,**d,f=f,ts=ts,noise=noise,shift=shift)
 return (str(p),round(time.monotonic()-tic,2),len(d['spikes']))
if __name__=='__main__':
 todo=[(k,a,int(s),i) for k in sys.argv[2].split(',') for s in sys.argv[3].split(',') for i in [-1,0,1,2,3,4,5] for a in b.LEVELS]
 with ProcessPoolExecutor(int(sys.argv[1])) as pool:
  jobs=[pool.submit(job,g) for g in todo]
  for j,x in enumerate(as_completed(jobs)):print(j+1,len(todo),x.result(),flush=True)
