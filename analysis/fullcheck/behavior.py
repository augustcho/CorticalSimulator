"""Independent time-domain replay of first responses, with the same time grid as MATLAB."""
from pathlib import Path
import numpy as np, scipy.io as sio, json, sys
from scipy.special import expit
root=Path('..')
def shift(x,d):
    z=np.zeros_like(x);z[d:]=x[:-d];return z
def gate(x,q):
    out=np.zeros_like(x);active=x>q
    out[active]=x[active]*expit(x[active]-q[active]);return out
def run(x,t,h,p,A,v,a):
    # Step forward over the complete waveform. Sum both incoming paths at patch 7.
    def path(y,nodes):
        for j in nodes:
            if j not in (0,3):y=shift(y,10 if j==12 else 4)
            ix=np.flatnonzero(y)
            d=y[ix]-.5*A[j]*(1+np.cos(2*np.pi*h[j]*t[ix]+p[j]))
            y[ix]=y[ix]*expit(d)*(d>0)
        return y
    signal=np.zeros_like(x)
    if v:signal+=path(shift(x,v),range(3))
    if a:signal+=path(shift(x,a),range(3,6))
    return path(signal,range(6,13))
def rt(z):
    return np.where(z.any(1),2.5*(1+z.argmax(1)),np.nan)
def unequal(a,b):
    assert a.shape==b.shape
    return int(np.count_nonzero(~((a==b)|(np.isnan(a)&np.isnan(b)))))
events=np.load('../data/events.npz')['latencies']
results={}
for i in ([int(x) for x in sys.argv[1:]] or [3,4,5,6,7,9,10,11,13]):
    data=sio.loadmat('../task%d.mat'%i)
    ref=data['rt'] if i!=10 else sio.loadmat('../sim10.mat')['rt']; levels=data['levels'].flatten()
    trial=np.full_like(ref,np.nan);control=trial.copy();selected=trial.copy()
    for r in range(len(ref)):
        inputs=sio.loadmat(f'inputs/s{i}_{r+1}.mat')
        on=inputs['on'].ravel().astype(int)-1
        bg=np.zeros((len(on)+2,800));bg[1:-1,:len(inputs['noise'])]=inputs['noise'].T
        bg=bg.ravel(); t=np.linspace(0,len(bg)/400,len(bg))
        window=on[:,None]+np.arange(1,400)
        for k,lev in enumerate(levels):
            j=0 if i==9 else k
            h=inputs['hz'][j];p=np.broadcast_to(inputs['phi'][j],(13,))
            A=np.full(13,100.)
            if i==3:A[:]=lev
            if i in (5,6):A[:3]=lev;A[3:]=50
            if i==13:A[3:6]=300
            v,a=24,0
            if i==11:v,a=[(24,0),(0,7),(7,7),(24,7)][k]
            if i==13 and k:v,a=0,24
            length=int(lev/2.5) if i==9 else 40 if i==7 else 41
            pulse=float(lev) if i in (7,10) else 80 if i==11 else 100
            x=bg.copy(); ix=on[:,None]+np.arange(length)
            if i in (5,6,7):x[ix]+=pulse
            else:x[ix]=pulse
            stim=run(x,t,h,p,A,v,a)[window]>0
            if i!=9 or k==0:noise=run(bg,t,h,p,A,v,a)[window]>0
            trial[r,k]=rt(stim);control[r,k]=rt(noise)
            if i==9:selected[r,k]=rt(stim & ~noise)
    out=dict(trials=ref.size,stim_mismatch=unequal(trial,ref),control_mismatch=unequal(control[:len(data['control'])],data['control']))
    if i==10:
        out.update(primary=unequal(trial[:1],data['rt']),noise_rates=unequal(np.isfinite(control).mean(-1),sio.loadmat('../sim10.mat')['fa']))
    if i==9:out.update(first_events=unequal(trial,events[:,0]),filtered_events=unequal(selected,events[:,1]))
    if i in (4,10,13):out['plot_mismatch']=unequal(trial[0] if i==10 else trial.squeeze(),np.load('../data/model.npz')[{4:'r4',10:'rt',13:'g'}[i]])
    np.savez_compressed('out%d.npz'%i,rt=trial,control=control)
    print(i,out,flush=True);results[i]=out
    Path(f'check{i}.json').write_text(json.dumps(out,indent=2))
