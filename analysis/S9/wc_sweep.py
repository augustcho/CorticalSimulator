import numpy as np
import wilson_cowan as w
import time
def calc(dt,tau,seed):
 def inputs():
  rng=np.random.default_rng(seed)
  onset=np.rint(rng.uniform(.1,.4,398)*400)*2.5
  omega=2*np.pi*rng.uniform(8,12,(398,1))/1000
  phi=rng.uniform(0,2*np.pi,(398,1))
  noise=rng.normal(0,.1,(398,40))
  return onset,omega,phi,noise
 w.prescribed_inputs=inputs
 w.WARM_SEED=seed+10
 w.TAU_E=tau;w.TAU_I=tau*2
 t=time.monotonic()
 amp,ph=w.simulate(dt)
 diff=lambda v:v[:,0]-v[:,1]
 print(seed,dt,tau,round(time.monotonic()-t,2),np.argmin(diff(ph)),diff(ph).min(),flush=True)
 np.savez(f'wc{seed}_{tau}_{dt}.npz',amp=amp,phase=ph)
for seed in [4110,9302]:
 for tau in [10,2,1,.5,.25]:
  calc(.125,tau,seed)
