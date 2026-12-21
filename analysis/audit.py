from scipy.io import loadmat
import numpy as np,csv,re
from pathlib import Path
T=Path('layout.tex').read_text()
def file(n,rows):
 with open(n+'.csv','w',newline='') as f:csv.writer(f).writerows(rows)
def read(i):return loadmat('task%d.mat'%i)
def measure(r):
 n=np.isfinite(r).sum(-1)
 return n*100/r.shape[-1],np.nansum(r,-1)/np.where(n,n,np.nan)
def numbers(s):return [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',s)]
obs={};diff=[];counts=[['sim','level','runs','n','hits','false','rate','noise']]
for line in T.splitlines():
 if not re.match(r'^\d+ & ',line):continue
 t=line.split('\\')[0].strip().split(' & ')
 for j in range(0,12,4):obs[(int(t[j]),t[j+1])]=list(map(float,t[j+2:j+4]))
runs={};profile={}
for i in [3,4,5,6,7,9,10,11,13]:
 d=read(i);R=d['rt'];C=d['control'];runs[i]=R;profile[i]=measure(R)
 for j,x in enumerate(d['levels'].ravel()):
  k={11:['V','A','Lead','Sync'],13:['Con','Inc']}.get(i,[])
  lab=k[j] if k else '%g'%x
  n=R[:,j].size;h,g=[np.isfinite(m[:,j]).sum() for m in [R,C]]
  rates=[100*h/n,100*g/n];counts.append([i,lab,len(R),n,h,g,*rates])
assert len(obs)==len(counts)-1==198
file('noise',counts)
# Reproduce historical sequence of 30-run bootstrap draws, including intervening contrasts.
q=np.random.default_rng(391);old={}
for k in ['7A','8A','8B','8D','11V','11A','12V','12A','6A','6B']:
 ix=q.integers(0,30,(100000,30))
 if k not in ['8D','6A','6B']:continue
 if k=='8D':
  d=loadmat('sim10.mat');v=[]
  for rates,rt in zip(*measure(d['rt'])):
   x=d['levels'].ravel()[rates>50].astype(float);y=rt[rates>50]
   a,b=np.where(~np.eye(len(x),dtype=bool));w=abs(x[a]-x[b])/x[b];v.append(.1*(w@abs(y[a]-y[b]))/(w@w))
  v=np.array(v)
 else:
  d=loadmat('single.mat');a=d['amplitude'];b=d['phase']
  v=a[:,0]-a[:,-1] if k=='6A' else (b[:,0]+b[:,-1]-b[:,9]-b[:,10])/2
 old[k]=[v.mean(),*np.quantile(v[ix].mean(1),[.025,.975]),sum(v>0),30]
W=np.random.default_rng(639025).multinomial(100,[.01]*100,100000)
def ci(v):
 assert np.isfinite(v).all()
 return np.array([np.mean(v,0),*np.percentile(W@v/100,[2.5,97.5],axis=0)])
def check(name,vals,expected):
 if len(vals)!=len(expected) or not np.allclose(vals,expected,rtol=0,atol=.0050001):diff.append((name,vals,expected))
rr,rt=profile[7];V,A,L,S=profile[11][1].T;v,a,l,s=profile[11][0].T
def contrasts(k):
 return [profile[3][0][:,10]-profile[3][0][:,20],rt[:,k]-rt[:,-1],rr[:,-1]-rr[:,k],V-42.5-L,A-L,l-v,l-a,V-S,A-S,s-v,s-a]
lines=[line for line in T.splitlines() if re.search(r'/[13]0+ \\\\',line)]
assert len(lines)==14,len(lines)
records=[];updated=T
data={(i,l):(a,b) for i,l,_,_,_,_,a,b in counts[1:]}
for line in T.splitlines():
 if not re.match(r'^\d+ & ',line): continue
 t=line.split('\\')[0].strip().split(' & ')
 for j in range(0,12,4):
  ra,rb=data[int(t[j]),t[j+1]];t[j+2:j+4]=[f'{ra:.2f}',f'{rb:.2f}']
 updated=updated.replace(line,' & '.join(t)+r' \\')
for j,line in enumerate(lines):
 name,rest=line.split(' & ',1)
 if j<3:vals=old[name[:2]]
 else:
  val=contrasts(15)[j-3];vals=[*ci(val),sum(val>0),100]
 records.append([name,*vals])
 fmt=f"{name.replace('70 minus','75 minus').replace('minus 70','minus 75')} & {vals[0]:.2f} & [{vals[1]:.2f}, {vals[2]:.2f}] & {vals[3]}/{vals[4]}"+r' \\'
 updated=updated.replace(line,fmt);print(fmt)
for name,x,y in zip(['V','A','Lead from A','V aligned','Sync','Lead from V'],[V,A,L,V-42.5,S,L+42.5],[v,a,l,v,s,l]):
 line=next(t for t in T.splitlines() if t.startswith(name+' & '));vals=[*ci(x),*ci(y)]
 records.append([name,*vals])
 updated=updated.replace(chr(10)+line, chr(10)+name+' & %.2f [%.2f, %.2f] & %.2f [%.2f, %.2f]'%tuple(vals)+r' \\')
# Pool jointly detected trials; draw paired runs using the Table S3 weights.
aud,sync=loadmat('task11.mat')['rt'][:,[1,3],:].transpose(1,0,2)
joint=np.isfinite(aud)&np.isfinite(sync)
extra=np.isfinite(sync)&~np.isfinite(aud)
n=joint.sum(axis=1)
delta=np.where(joint,aud-sync,0.).sum(axis=1)
assert n.min()>0
est=delta.sum()/n.sum()
lo,hi=np.percentile((W@delta)/(W@n),[2.5,97.5])
aa,ss=aud[joint],sync[joint]
print('Joint',n.sum(),aa.mean(),ss.mean(),est,lo,hi,'sync longer/equal/shorter',[(int(i.sum()),100*i.mean()) for i in (ss>aa,ss==aa,ss<aa)],'sync only',extra.sum(),sync[extra].mean(),'aud only',np.sum(np.isfinite(aud)&~joint),'equal run mean',(delta/n).mean())
name=f'RT, A minus Sync, pooled joint trials (ms)'
records.insert(14,[name,est,lo,hi,int((delta>0).sum()),len(n)])
row=rf'\shortstack[l]{{Pooled joint trials (n = {n.sum():,})\\A {aa.mean():.2f} vs. Sync {ss.mean():.2f}}} & {est:.2f} & [{lo:.2f}, {hi:.2f}] & {(delta>0).sum()}/{len(n)} \\'
marker=next(i for i in updated.splitlines() if i.startswith('RT, A minus Sync (ms)'))
updated=updated.replace(marker,marker+'\n'+row)
file('summary_S3',records)
for i in [3,7,11]:
 out=[['level','RR','low','high','RT','low','high']]
 for j,lvl in enumerate(read(i)['levels'].flatten()):
  rate,lat=profile[i]
  out.append([lvl,*ci(rate[:,j]),*(ci(lat[:,j]) if np.isfinite(lat[:,j]).all() else ['']*3)])
 file('points'+str(i),out)
print('independent',100*(1-(1-v.mean()/100)*(1-a.mean()/100)))
print('sync comparisons',ci(V-S),ci(A-S))
print('intensity',ci(rt[:,[15,20]]),ci(rr[:,[15,20]]))
print('power',ci(profile[3][0][:,[10,20]]))
Path('src/jne_checks.tex').write_text(updated)
