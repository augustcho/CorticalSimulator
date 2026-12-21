import matplotlib.pyplot as plt, numpy as np,csv
from matplotlib.ticker import MultipleLocator
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.right':False,'axes.spines.top':False,'axes.edgecolor':'#8d9aa3','axes.labelcolor':'#1a303e','xtick.color':'#425463','ytick.color':'#425463','text.color':'#172e3c','pdf.fonttype':42})
rows=list(csv.DictReader(open('curves.csv')))
fig,ax=plt.subplots(3,2,figsize=(11,11.2))
fig.subplots_adjust(left=.088,bottom=.143,right=.973,top=.86,hspace=.61,wspace=.21)
styles={'CS':('#172e3c','-',2.5,'Cortical Simulator'),'WC':('#818a99','--',1.8,'WC  ·  10 / 20 ms'),'WCfast':('#007e70','-',2.3,'WC  ·  1 / 2 ms'),'orig':('#818a99','--',1.5,'HNN  ·  20 ms jitter'),'tight':('#a473b3',':',1.9,'HNN  ·  5 ms jitter'),'g3.5p0.6':('#8d53a1','--',1.6,'3.5  /  0.60 µS'),'g5p0.06':('#3185ab','-',1.7,'5  /  0.06 µS'),'g5p0.6':('#c34d22','-',2.1,'5  /  0.60 µS')}
fig.text(.039,.955,'Cortical excitability across the alpha cycle',weight='bold',fontsize=20)
for x,txt in zip((.089,.574),('Simulation 1   /   Alpha amplitude','Simulation 2   /   Alpha phase')):fig.text(x,.925,txt,fontsize=13,weight='bold',color='#405767')
for j,keys in enumerate([['CS','WC','WCfast'],['CS','orig','tight','g5p0.6'],['CS','g5p0.06','g5p0.6','g3.5p0.6']]):
 for i,z in enumerate(ax[j]):
  z.set_axisbelow(True);z.grid(axis='y',c='#e7ebee',lw=.75)
  z.set_ylim(-.04,1.04);z.set_yticks([0,.25,.5,.75,1],['0','0.25','0.50','0.75','1'])
  if i:
   z.axvspan(-180/21,180/21,color='#e4eef8',lw=0)
   z.axvline(0,color='#8ea9c2',lw=1)
   z.set_xticks([-180,-90,0,90,180],['−180°','−90°','0°','90°','180°']);z.set_xlim(-180,180)
   z.set_xlabel('Alpha phase')
  else:
   z.set_xlim(47,203);z.set_xticks(range(50,201,25));z.set_xlabel('Alpha amplitude setting (A)');z.set_ylabel('Normalized response')
  z.text(-.137,.95,'ABCDEF'[j*2+i],transform=z.transAxes,fontsize=15,weight='bold')
  for k in keys:
   c,ls,lw,name=styles[k]
   x,y=np.array([(float(r['x']),float(r['normalized'])) for r in rows if r['model']==k and int(r['simulation'])==1+i]).T
   z.plot(x,y,color=c,ls=ls,lw=lw,label=('HNN  ·  direct inhibition' if k=='g5p0.6' and j==1 else name),marker='o' if k!='CS' else None,ms=3.6 if len(y)<=21 else 2,clip_on=False)
  if not i:
   z.legend(loc='lower left',bbox_to_anchor=(0,1.036),borderaxespad=0,frameon=False,ncol=len(keys),columnspacing=1.65,handlelength=3,fontsize=10)
fig.text(.04,.052,'Each curve is scaled to its own range. Shading marks the 0° bin (±8.57°). No curves were phase-shifted.',fontsize=10)
fig.text(.04,.03,'0° marks peak inhibitory input for CS, WC and direct HNN, and the fitted dipole peak for both jitter conditions.',fontsize=10)
fig.text(.04,.074,'E–F   HNN labels give sensory gain / peak somatic conductance at A = 200. C–D use 5 / 0.60 µS for direct inhibition.',fontsize=10)
for ext in ['pdf','png']:fig.savefig('comparison.'+ext,dpi=190)
fig.savefig('preview.png',dpi=105)
