import time,numpy as np,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor,as_completed
from neuron import h,load_mechanisms,coreneuron
from hnn_core import network_builder,read_network_configuration
from base import PYR,TEMPLATE,WEIGHTS,DELAYS,LEVELS,DT,ROOT
def run(args):
 a,s,i,gain,peak=args
 name=f'g{gain:g}p{peak:g}'
 p=Path(f'raw/{name}_{a}_{s}_{i}.npz')
 if p.exists(): return 'cached'
 t=time.monotonic()
 rng=np.random.default_rng(4110+s)
 f=rng.uniform(8,12);T=1000/f;shift=rng.uniform(0,T)
 ts=300+np.arange(6)*T/6;noise=rng.normal(0,10,(6,5))
 start=ts[i];stop=np.ceil((ts[-1] if i<0 else start)+101.)
 offset=200.
 origin=50+shift
 if not hasattr(h,'RampedAlphaInhibition'):
  path=ROOT/'core_spikes'
  if not (path/'arm64').exists() and not (path/'x86_64').exists():path=ROOT.parents[1]/'work/hnn_schematic/core_spikes'
  assert load_mechanisms(str(path))
 h.CVode().cache_efficient(1)
 h.nrnunit_use_legacy(0)
 coreneuron.enable=True
 coreneuron.verbose=0
 net=read_network_configuration(TEMPLATE)
 net.clear_drives()
 if i>=0:
  for packet,eps in enumerate(noise[i]):
   wgt=gain*max(0.,100.+eps)/100.
   net.add_evoked_drive(f'stim_{packet}',mu=start-offset+2+20*packet,sigma=.7,numspikes=1,location='proximal',
    weights_ampa={cell:w*wgt for cell,w in WEIGHTS.items()},synaptic_delays=DELAYS,event_seed=544+1000*s+41*packet)
 for data in net.cell_types.values():data['cell_metadata']['measure_dipole']=False
 net._params.update(record_vsec=False,record_isec=False,record_ca=False)
 net._verbose=False
 net._instantiate_drives(tstop=stop-offset,n_trials=1)
 orig=network_builder.NetworkBuilder._create_cells_and_drives
 def build(builder,*args,**kwargs):
  orig(builder,*args,**kwargs)
  builder._alpha_mechanisms=[]
  for cell in builder._cells:
   if builder.net.gid_to_type(cell.gid) not in PYR:continue
   syn=h.RampedAlphaInhibition(cell._nrn_sections['soma'](.5))
   syn.gmin=syn.gmax=peak*a/200
   syn.e=-80
   syn.origin=origin-offset
   syn.omega=2*np.pi*f/1000
   builder._alpha_mechanisms.append(syn)
  assert len(builder._alpha_mechanisms)==200
 network_builder.NetworkBuilder._create_cells_and_drives=build
 try:d=network_builder._simulate_single_trial(net,tstop=stop-offset,dt=DT,trial_idx=0)
 finally:network_builder.NetworkBuilder._create_cells_and_drives=orig
 times=np.asarray(d['spike_times'])+offset
 gids=np.asarray(d['spike_gids'])
 cells={l+'_spikes':times[(gids>=net.gid_ranges[l].start)&(gids<net.gid_ranges[l].stop)] for l in PYR}
 spikes=np.sort(np.concatenate(list(cells.values())))
 np.savez_compressed(p,f=f,ts=ts,shift=shift,peak=peak*a/200,origin=origin,spikes=spikes,**cells)
 return (str(p),len(spikes),round(time.monotonic()-t,1))
if __name__=='__main__':
 jobs=[(a,s,i,g,float(sys.argv[3])) for g in map(float,sys.argv[2].split(',')) for s in range(3) for i in [-1,0,1,2,3,4,5] for a in LEVELS if len(sys.argv)<5 or s==0 and i in [0,3] and a in [50,200]]
 with ProcessPoolExecutor(int(sys.argv[1])) as pool:
  for j,q in enumerate(as_completed([pool.submit(run,r) for r in jobs])):print(j+1,len(jobs),q.result(),flush=True)
