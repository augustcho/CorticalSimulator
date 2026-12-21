"""Compare model readouts to the archived tables and plot inputs."""
from pathlib import Path
import numpy as np, scipy.io as sio, json
def mat(f):return sio.loadmat(f,simplify_cells=True)
def check(a,b):
    assert np.array_equal(a,b,equal_nan=True)
def delta(a,b):
    assert a.shape==b.shape
    x=float(np.max(np.abs(a-b)))
    assert x<1e-10, x
    return x
single=mat('singlecheck.mat')
old=mat('../single.mat')
log={}
for i,x,k,j,sd in [(1,'amp','amplitude','alpha_bin','asd'),(2,'ph','phase','phase_bin','psd')]:
    a=mat(f'../data/simulation_{i}.mat')['result']
    v=single[x]; assert v.shape==(30,31 if i==1 else 20)
    n=v.shape[1]
    log[i]=dict(runs=30,means=v.size,max_abs_mean_error=delta(v,old[k]),
                figure6_error=delta(v[0],a[j+'_avg'][:n]),
                figure6_sd_error=delta(single[sd],a[j+'_std'][:n]))
    if i==2:check(single['pnum'],a['phase_bin_num'][:20])
    print(i,log[i])
total=0;primary=0
for i in [3,4,5,6,7,9,10,11,13]:
    rec=json.loads(Path(f'check{i}.json').read_text())
    assert all(v==0 for k,v in rec.items() if k!='trials'),rec
    d=sio.loadmat(f'../task{i}.mat'); n=d['rt'].shape[0]
    z=np.load(f'out{i}.npz');y=z['rt'];ctrl=z['control']
    check(y[:n],d['rt']);check(ctrl[:n],d['control'])
    if i==10:
        a=sio.loadmat('../sim10.mat')
        check(y,a['rt']);check(np.isfinite(ctrl).mean(2),a['fa'])
        rec['extra_control_rates']=a['fa'][1:].size
    if i in (5,6):
        deg=mat(f'deg{i}.mat')['deg']
        bins=np.floor((deg+180)/18)
        counts=np.load(f'../data/phase{i-5}.npz')['counts']
        for k,valid in enumerate([np.isfinite(y),True]):
            check(np.stack([((bins==j)&valid).sum(-1) for j in range(20)],-1),counts[:,:,k])
        rec['phase_count_cells']=counts.size
    if i==9:check(ctrl,np.broadcast_to(ctrl[:,:1],ctrl.shape))
    assert y.size==rec['trials']
    rec['stimulus_shape']=list(y.shape)
    rec['control_entries']=d['control'].size
    log[i]=rec;print(i,rec);total+=y.size;primary+=d['rt'].size
print('Stimulus trials',total,'including Table S2',primary,'and Table S3 additional Weber trials',total-primary)
print('Table S2 control comparisons',primary,'including six uses of the same control for duration')
Path('results.json').write_text(json.dumps(log,indent=2)+'\n')
# Rebuild S2 and S3 with the publication's estimator applied to the new outputs.
import sys,subprocess,tempfile,shutil,csv
with tempfile.TemporaryDirectory() as work:
    tmp=Path(work)
    (tmp/'src').mkdir()
    for f in ['audit.py','layout.tex']:shutil.copy('../'+f,tmp/f)
    for i in (3,4,5,6,7,9,10,11,13):
        data=sio.loadmat('../task%d.mat'%i);out=np.load(f'out{i}.npz')
        n=data['rt'].shape[0]
        sio.savemat(tmp/f'task{i}.mat',dict(rt=out['rt'][:n],control=out['control'][:n],levels=data['levels']))
        if i==10:sio.savemat(tmp/'sim10.mat',dict(rt=out['rt'],levels=data['levels']))
    sio.savemat(tmp/'single.mat',dict(amplitude=single['amp'],phase=single['ph']))
    subprocess.run([sys.executable,'audit.py'],cwd=tmp,check=True,stdout=subprocess.DEVNULL)
    for f in ['noise.csv','summary_S3.csv']:
        def rows(path):
            with path.open() as h:return list(csv.reader(h))
        a,b=rows(tmp/f),rows(Path('../reference_tables')/f)
        assert len(a)==len(b)
        for x,y in zip(a,b):
            assert len(x)==len(y)
            for u,v in zip(x,y):
                if u!=v:assert abs(float(u)-float(v))<1e-10
        print(f,'all rows agree',len(a))
    shutil.copy(tmp/'src/jne_checks.tex','recomputed.tex')
