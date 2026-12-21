from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)
import numpy as np
from scipy.io import loadmat
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from scipy.interpolate import interp1d
ink='#152635';blue='#075DA9';orange='#D25021';violet='#8447A7';gold='#AC7406';green='#00816B'
colors=[blue,orange,violet,gold,green]
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'axes.labelcolor':ink,'text.color':ink,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#73818C','axes.linewidth':.55,'xtick.color':'#374859','ytick.color':'#374859','xtick.labelsize':7.4,'ytick.labelsize':7.4,'xtick.major.size':2.6,'ytick.major.size':2.6,'xtick.major.width':.55,'ytick.major.width':.55,'pdf.fonttype':42,'svg.fonttype':'none','lines.solid_capstyle':'round','axes.axisbelow':True})
def read(n):return loadmat('data/'+n+'.mat',simplify_cells=True)
def center(x):return x-np.mean(x)
def z(x):return center(np.array(x,float))/np.std(np.array(x,float),ddof=1)
def se(x):return np.nanstd(x,-1,ddof=1)/np.sqrt(np.isfinite(x).sum(-1))
def curve(a,x,y,k,name,err=None,style=None,mark='auto',size=3.7):
 c=colors[k];m=['o','o','s','^','s'][k] if mark=='auto' else mark
 kw=dict(color=c,lw=1.85 if k==0 else 1.08,ls=style or ['-','-','--','-.','--'][k],marker=m,ms=size,mec='white' if not k else c,mew=.55 if not k else .85,mfc=c if not k else 'white')
 a.errorbar(x,y,yerr=None if err is None else np.asarray(err,float),elinewidth=.95 if not k else .8,capsize=2.2,capthick=.9,zorder=6-k,**kw)
 a.key.append(Line2D([],[],label=name,**kw))

cs='Cortical Simulator'
d=np.load('data/model.npz')
mpl.rcParams.update({'font.size':8,'axes.labelsize':8,'xtick.labelsize':7.3,'ytick.labelsize':7.3})
W,H=9.6,7.72
fig=plt.figure(figsize=(W,H))
axes=[]
for i,title in enumerate(['Intensity and RT','Intensity and response rate','Duration and RT','Weber fraction and RT difference','Modality and RT','Modality and response rate','Congruency and RT','Congruency and response rate']):
 x=.6+3.2*(i%3);y=H-.71-2.57*(i//3)
 fig.text((x-.57)/W,(y+.54)/H,chr(65+i),fontsize=13,weight='bold',va='center')
 fig.text((x-.31)/W,(y+.54)/H,title,fontsize=9.75,weight='bold',va='center')
 ax=fig.add_axes([x/W,(y-1.42)/H,2.45/W,1.42/H])
 ax.key=[];axes.append(ax);ax.grid(axis='y',lw=.48,color='#DFE6EC')
a,b,c,f,e,q,g,h=axes
profile={}
for n in (7,11):
 r=loadmat('task%d.mat'%n)['rt']
 count=np.isfinite(r).sum(2)
 profile[n]=100*count/r.shape[-1],np.nansum(r,2)/np.where(count,count,np.nan)
weights=np.random.default_rng(639025).multinomial(100,[.01]*100,100000)
def bounds(v):return np.mean(v,0),*np.percentile(weights@v/100,[2.5,97.5],axis=0)
def show(ax,X,Y,normalize=False,mark="auto"):
 m,lo,hi=bounds(Y)
 curve(ax,X,z(m) if normalize else m,0,cs,np.maximum(0,np.array([m-lo,hi-m]))/(m.std(ddof=1) if normalize else 1),style="none" if mark=="o" else "-",mark=mark)
rates,lat=profile[7];keep=rates.mean(0)>50
X=z(np.arange(0,101,5)[keep]);assert np.array_equal(np.flatnonzero(keep),np.arange(15,21))
show(a,X,lat[:,keep])
for k,(file,name) in enumerate([('cattel1886','Cattell 1886'),('vaughan1966_4d','Vaughan 1966'),('Pins1996','Pins 1996')],1):
 u=read(file);y=u['RT']
 curve(a,z(u['stim_intensity']),y.mean(1) if y.ndim>1 else y,k,name,u['RT_std'].mean(1) if k==1 else None,mark='o' if k==1 else '')
show(b,X,rates[:,keep])
u=read('Nozza1987');curve(b,z(u['stim_intensity']),u['RR']*100,1,'Nozza 1987')
for ax in (a,b):ax.set(xlim=(-1.8,1.85),xticks=np.arange(-1.5,1.6,.5),xlabel='Intensity (z score)')
a.set(ylabel='Reaction time (ms)',ylim=(120,320))
b.set(ylabel='Response rate (%)',ylim=(46,105))
for j,r in enumerate(np.load('data/events.npz')['latencies'].transpose(1,0,2,3)):
 m=np.nanmean(r,2)
 curve(c,[5,12.5,22.5,32.5,42.5,50],m.mean(0),[0,4][j],['First response','Control screened'][j],se(m.T),style=["--","-"][j])
for k,(file,name) in enumerate([('Urich1998_v2','Ulrich 1998'),('Hildreth1973','Hildreth 1973'),('Raab1962','Raab 1962')],1):
 u=read(file);curve(c,2**np.arange(8) if k==2 else u['duration_timex'],u['RT'],k,name,mark='')
c.set(xlim=(0,52),ylim=(140,370),xticks=np.arange(0,51,10),xlabel='Duration (ms)',ylabel='Reaction time (ms)')
valid=np.isfinite(d['rt']).mean(1)>.5
x=d['levels'][valid].astype(float);y=np.nanmean(d['rt'][valid],1)
w=np.abs(x[:,None]-x)/x;delta=np.abs(y[:,None]-y);mask=w>0
w=w[mask];delta=delta[mask];slope=(w@delta)/(w@w)
print(len(w),slope)
assert len(w)==210 and abs(slope-217.303)<.01
f.scatter(w,delta,s=6,color=blue,alpha=.65,linewidths=0)
f.key.append(Line2D([],[],marker='o',ls='none',color=blue,ms=3,label='Intensity pairs'))
curve(f,[0,w.max()],[0,w.max()*slope],2,'Fit through origin',mark='')
f.set(xlim=(0,.17),ylim=(-1.3,41),xticks=[0,.05,.10,.15],xlabel='Weber fraction',ylabel='|ΔRT| (ms)')
rates,lat=profile[11];aligned=lat.copy();aligned[:,0]-=42.5

def trans(y,std):
 b=y[...,:3]
 return (y-b.mean(axis=-1,keepdims=True))/(b.std(axis=-1,ddof=1,keepdims=True) if std else 1)
for ax,v,standard in [(e,aligned,False),(q,rates,True)]:
 m=trans(v.mean(0),standard)
 lo,hi=np.percentile(trans(weights@v/100,standard),[2.5,97.5],axis=0)
 print(m,lo,hi)
 ax.axhline(0,color='#a9bac9',lw=.7)
 ax.axvline(2.5,color='#a9bac9',lw=.75,ls=':')
 curve(ax,np.arange(4),m,0,cs,np.array([m-lo,hi-m]),style='none',size=5)
 for j,(file,name,order) in enumerate([('molholm2002','Molholm 2002',-1),('Senkowski2011','Senkowski 2011',1)],1):
  yy=read(file)['RT'][::order] if ax is e else read('giard1999RR')['RR'][:,j-1]
  curve(ax,np.arange(3)+[-.105,.105][j-1],trans(yy,standard),j,name if ax is e else 'Giard 1999 '+['A','B'][j-1],style='none',size=4.2)
 ax.set(xlim=(-.38,3.38),xticks=range(4),xticklabels=['Visual','Auditory','Combined\n(lead)','Combined\n(sync)'])
e.set(ylabel='Centered RT (ms)',ylim=(-43,35))
q.set(ylabel='Response rate (z score)',ylim=(-1.3,1.4))
L=6.49
def table(x,y,t,bold=False,color=ink,sz=8,align='left'):
 fig.text((L+x)/W,y/H,t,ha=align,va='center',weight='bold' if bold else 'normal',color=color,fontsize=sz)
table(0,2.39,'Cortical Simulator',True,blue,9.75)
table(0,2.16,'Modality',True);table(2.08,2.16,'RT (ms)',True,align='right');table(2.94,2.16,'Rate (%)',True,align='right')
for j,(name,u,v) in enumerate(zip(['Visual (aligned)','Visual (onset)','Auditory','Combined (lead)','Combined (sync)'],np.insert(aligned.mean(0),1,lat.mean(0)[0]),rates.mean(0)[[0,0,1,2,3]])):
 y=1.905-.246*j
 table(0,y,name);table(2.08,y,f'{u:.2f}',align='right');table(2.94,y,f'{v:.2f}',align='right')
for j in range(6):
 y=(2.035-.246*j)/H
 fig.add_artist(Line2D([L/W,(L+2.94)/W],[y,y],transform=fig.transFigure,lw=.6,color='#d7e1eb'))
table(0,.53,'Lead: visual onset precedes auditory onset by 42.5 ms.',sz=7.1)
table(0,.36,'Sync: simultaneous physical onsets.',sz=7.1)
r=d['g'];rates=np.isfinite(r).mean(2)*100;x=np.arange(2)
curve(g,x-.026,center(np.nanmean(r,2).mean(0)),0,cs,se(r).mean(0))
curve(h,x-.026,center(rates.mean(0)),0,cs,rates.std(0,ddof=1))
for ax,file,key,name,mult in [(g,'Molholm2004','RT','Molholm 2004',1),(h,'Guttman2005','RR','Guttman 2005',100)]:
 u=read(file);curve(ax,x+.026,center(u[key])*mult,1,name,u[key+'_std']*mult)
 ax.set(xticks=x,xticklabels=['Congruent','Incongruent'],xlim=(-.35,1.35))
g.set(ylabel='Centered RT (ms)',ylim=(-155,155))
h.set(ylabel='Centered rate (pp)',ylim=(-45,45))

for i,ax in enumerate(axes):
 x=.6+3.2*(i%3);y=H-.71-2.57*(i//3)
 if i==2:ax.key=[ax.key[j] for j in [0,1,2,3,4]]
 fig.legend(handles=ax.key,bbox_to_anchor=((x-.32)/W,(y+.365)/H),loc='upper left',borderaxespad=0,borderpad=0,frameon=False,ncol=3 if i==2 else 2,fontsize=6.4 if i==2 else 6.9,handlelength=1.45,columnspacing=2.75 if i==8 else .95,handletextpad=.42,labelspacing=.3)
fig.canvas.draw()
for obj in fig.legends:
 rect=obj.get_window_extent()
 assert rect.x1 < fig.bbox.x1
fig.savefig('src/final8.pdf')
fig.savefig('Figure8_merged.png',dpi=155)
