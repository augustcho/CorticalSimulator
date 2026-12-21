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
pdf=PdfPages('Figures_6-7.pdf')
def read(n):return loadmat('data/'+n+'.mat',simplify_cells=True)
def center(x):return x-np.mean(x)
def z(x):return center(np.array(x,float))/np.std(np.array(x,float),ddof=1)
def se(x):return np.nanstd(x,-1,ddof=1)/np.sqrt(np.isfinite(x).sum(-1))
def page(n,titles):
 global fig,num
 num=n
 height,top,bottom,gap={6:(3.05,.63,.48,0),7:(5.32,.62,.46,1.09),8:(9.18,.76,.29,1.14)}[n]
 fig=plt.figure(figsize=(7.16,height))
 rows=len(titles)//2;h=(height-top-bottom-(rows-1)*gap)/rows
 axes=[]
 for i,title in enumerate(titles):
  l=.59+3.57*(i%2);y=height-top-(i//2)*(gap+h)
  a=fig.add_axes([l/7.16,(y-h)/height,2.86/7.16,h/height])
  a.grid(axis='y',lw=.48,color='#DFE6EC')
  yt=(y+top-.20)/height
  fig.text((l-.55)/7.16,yt,chr(65+i),fontsize=12.8,weight='bold',va='center')
  fig.text((l-.30)/7.16,yt,title,fontsize=9.5,weight='bold',va='center')
  a.key=[];axes.append(a)
 return axes
def curve(a,x,y,k,name,err=None,style=None,mark='auto',size=3.7):
 c=colors[k];m=['o','o','s','^','s'][k] if mark=='auto' else mark
 kw=dict(color=c,lw=1.85 if k==0 else 1.08,ls=style or ['-','-','--','-.','--'][k],marker=m,ms=size,mec='white' if not k else c,mew=.55 if not k else .85,mfc=c if not k else 'white')
 a.errorbar(x,y,yerr=None if err is None else np.asarray(err,float),elinewidth=.95 if not k else .8,capsize=2.2,capthick=.9,zorder=6-k,**kw)
 a.key.append(Line2D([],[],label=name,**kw))
def save():
 for i,a in enumerate(fig.axes):
  if not a.key:continue
  a.legend(handles=a.key,loc='upper left',bbox_to_anchor=(-.113,1+(.36 if num==8 else .286)/a.get_position().height/fig.get_figheight()),borderaxespad=0,borderpad=0,frameon=False,ncol=3 if len(a.key)!=4 else 2,fontsize=6.75,handlelength=1.65,columnspacing=1.25,handletextpad=.48,labelspacing=.4)
 fig.canvas.draw()
 for ax in fig.axes:
  for obj in [ax.get_legend(),ax.xaxis.label,ax.yaxis.label]:
   if obj:
    b=obj.get_window_extent().transformed(fig.transFigure.inverted())
    if b.x0<0 or b.y0<0 or b.x1>1 or b.y1>1:print('bounds',num,b)
 pdf.savefig(fig)
 fig.savefig(f'src/fig{num}_v2.pdf')
 fig.savefig(f'preview_{num}.png',dpi=155)
 plt.close(fig)
cs='Cortical Simulator'
a,b=page(6,['Inhibitory amplitude','Inhibitory phase'])
s=read('simulation_1')['result'];t=read('simulation_2')['result'];p=read('Schalk2017')
raw=read('Haegens2011NFphase')['Haegens2011NFphase']
hp=np.roll(raw,3-raw.argmin()); hp=np.r_[z(hp),z(hp)[0]]
x=t['pbin_idx'][:20]+np.pi/20;v=t['phase_bin_avg'][:20];hx=np.linspace(-np.pi,np.pi,7)
for ax,X,Y,U,V,q in [(a,z(s['alpha_level']),s['alpha_bin_avg'],z(np.arange(5)),read('Haegens2011NFavg')['Haegens2011NF'],'Power'),(b,x,v,hx,hp,'Phase')]:
 curve(ax,X,z(Y),0,cs,mark='')
 curve(ax,U,V if ax is b else z(V),1,'Haegens 2011')
 curve(ax,z(p['SchalkPowerX']) if ax is a else p['SchalkPhaseX'],z(p['Schalk'+q+'Y']),2,'Schalk 2017',mark='')
 ax.set(ylim=(-1.85,1.9),yticks=np.arange(-1.5,1.6,.5),ylabel='Output (z score)')
a.set(xlabel='Amplitude (z score)',xticks=[-1.5,-1,-.5,0,.5,1,1.5,2])
b.set(xlabel='Phase (rad)',xticks=np.linspace(-np.pi,np.pi,5),xticklabels=['−π','−π/2','0','π/2','π'])
save()
d=np.load('data/model.npz')
a,b,c,e=page(7,['Alpha power and response rate','Alpha frequency and reaction time','Phase at high alpha power','Phase at low alpha power'])
from figure_stats import profile,ci as bounds
def show(ax,X,Y,normalize=False,mark="auto"):
 m,lo,hi=bounds(Y)
 curve(ax,X,z(m) if normalize else m,0,cs,np.maximum(0,np.array([m-lo,hi-m]))/(m.std(ddof=1) if normalize else 1),style="none" if mark=="o" else "-",mark=mark)
show(a,z(np.arange(100.,151.,5.)**2),profile[3][0][:,10:21],True)
curve(a,z(np.arange(4)),z(read('vanDijk2008')['hit_rates']),1,'van Dijk 2008')
a.set(xlabel='Alpha power (z score)',ylabel='Response rate (z score)',xticks=[-1.5,-1,-.5,0,.5,1,1.5],ylim=(-1.8,1.85))
rt=np.nanmean(d['r4'],2);m=rt.mean(0)
ci=np.percentile(np.random.default_rng(13).multinomial(100,np.full(100,.01),100000)@rt/100,[2.5,97.5],axis=0)
curve(b,np.arange(8,14),z(m),0,cs,np.abs(ci-m)/m.std(ddof=1))
u=read('surwillo1961')
curve(b,u['fit_X'],z(u['fit_Y']),1,'Surwillo fit',mark='')
for age in ['old','young']:b.scatter(1000/u['alpha_period_'+age],z(u['reaction_time_'+age]),s=6,color=orange,alpha=.65,edgecolors='none')
b.key.append(Line2D([],[],ls='none',marker='o',ms=2.8,color=orange,label='Surwillo data'))
b.set(xlabel='Alpha frequency (Hz)',ylabel='Reaction time (z score)',xticks=np.arange(8,14))
for j,ax in enumerate([c,e]):
 counts=np.load(f'data/phase{j}.npz')['counts'];hits,tot=counts[:,:,0],counts[:,:,1]
 y=np.nanmean(np.divide(100*hits,tot,where=tot>0,out=np.full_like(hits,np.nan)),(0,1))
 halves=np.stack([y[5:15],np.roll(y,5)[:10]])
 print('phase',halves.mean(1))
 emp=read('mathewson2009');key=['high_alpha','low_alpha'][j]
 rates=np.divide(100*hits,tot,where=tot>0,out=np.full_like(hits,np.nan))
 weights=np.random.default_rng(13+j).multinomial(100,np.full(100,.01),100000)
 means=(weights@np.nansum(rates,1))/(weights@np.isfinite(rates).sum(1).astype(float))
 delta=np.roll(means,5,axis=1)[:,:10].mean(1)-means[:,5:15].mean(1)
 obs=center(halves.mean(1));ci=np.percentile(np.c_[-delta,delta]/2,[2.5,97.5],axis=0)
 np.savetxt(f'phase{j}_CI.csv',np.vstack([obs,ci]),delimiter=',',header='peak,trough (rows: estimate,lower,upper)')
 print('CI',ci)
 curve(ax,np.arange(2)-.026,obs,0,cs,abs(ci-obs))
 curve(ax,np.arange(2)+.026,center(emp[key]),1,'Mathewson 2009',emp[key+'_max']-emp[key])
 ax.set(xlim=(-.36,1.36),ylim=(-4.5,5.8),xticks=[0,1],xticklabels=['Peak','Trough'],xlabel='Inhibitory phase',ylabel='Centered hit rate (pp)')
save()
pdf.close()
