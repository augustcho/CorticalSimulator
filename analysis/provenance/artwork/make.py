from see import *
from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as col
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject as N,NumberObject as Num,DictionaryObject as Dict,DecodedStreamObject as Stream,ArrayObject
import math
base=next(Path('../../../work/hnn-env').rglob('DejaVuSans.ttf')).parent
for k,t in [('R',''),('B','-Bold')]:fm.registerFont(TTFont(k,str(base/('DejaVuSans'+t+'.ttf'))))
ink='#152635';blue='#075DA9';red='#BD3544';orange='#D25021';purple='#8447A7';green='#00816B';gold='#B48014';grey='#536575';pale='#DFE6EC';white='#FFFFFF'
def rgb(c):return ' '.join('%.5f'%(i/255) for i in bytes.fromhex(c[1:]))
def recolor(a):
 colors={(0,0,0):ink,(.149,.149,.149):ink,(0,.447,.741):blue,(0,.443,.737):blue,(0,.439,.753):blue,(.851,.325,.098):orange,(.757,.153,.176):red,(.4,.176,.569):purple,(0,.408,.216):green,(.494,.184,.557):purple,(.929,.694,.125):gold,(.137,.298,.506):blue,(.133,.455,.365):green,(.682,.298,.157):orange,(.188,.294,.471):blue,(.761,.392,.157):orange,(.086,.475,.435):green,(.141,.349,.522):blue,(.157,.38,.545):blue,(.643,.278,.137):orange,(.89,.906,.922):pale,(.922,.282,.247):red,(.102,.102,.749):blue}
 if ID!='2':colors[1,0,0]=red
 def swap(m):
  key=tuple(round(float(x),3) for x in m[1].split())
  return (rgb(colors[key]).encode()+b' '+m[2]) if key in colors else m[0]
 return re.sub(rb'(?<![.\d])([.\d]+ +[.\d]+ +[.\d]+) ([rR][gG])\b',swap,a)
def start(id,h):
 global ID,H,c,buf,pg,W0,H0,doc
 ID=str(id);H=h;buf=BytesIO();c=Canvas(buf,pagesize=(516,H));doc=PdfReader('../src/'+names[ids.index(ID)]);pg=doc.pages[0];W0=float(pg.mediabox.width);H0=float(pg.mediabox.height)
def crop(x,y,u,v,X,Y,w,h=None):
 sx=w/(u-x);sy=h/(v-y) if h else sx
 c.addLiteral(f'q {X} {H-Y-(v-y)*sy} {w} {(v-y)*sy} re W n {sx} 0 0 {sy} {X-x*sx} {H-Y-(H0-y)*sy} cm /Source Do Q')
def finish():
 c.save();p0=PdfReader(BytesIO(buf.getvalue())).pages[0];w=PdfWriter();p1=w.add_page(p0)
 if b'/Source Do' in p1.get_contents().get_data():
  def form(ob):
   s=Stream();s.set_data(recolor(ob.get_contents().get_data() if hasattr(ob,'get_contents') else ob.get_data()))
   s[N('/Type')]=N('/XObject');s[N('/Subtype')]=N('/Form');s[N('/BBox')]=ob.get('/BBox',pg.mediabox)
   if '/Matrix' in ob:s[N('/Matrix')]=ob['/Matrix']
   if '/Group' in ob:s[N('/Group')]=ob['/Group']
   if '/Resources' not in ob:return s
   r=ob['/Resources'];s[N('/Resources')]=r
   if '/XObject' in r:
    for k,v in list(r['/XObject'].items()):
     if v.get_object()['/Subtype']=='/Form':r['/XObject'][k]=form(v.get_object())
   return s
  r=p1['/Resources'];r[N('/XObject')]=Dict({N('/Source'):w._add_object(form(pg).clone(w))})
 p1.compress_content_streams();w.write('panel'+ID+'.pdf')
def text(x,y,s,size=9,k=ink,b=False,a='center',ang=0):
 c.saveState();c.translate(x,H-y);c.rotate(ang);c.setFillColor(col(k));c.setFont('B' if b else 'R',size);getattr(c,{'center':'drawCentredString','left':'drawString','right':'drawRightString'}[a])(0,0,s);c.restoreState()
def head(x,y,l,t):text(x,y,l,13,ink,True,'left');text(x+19,y-.6,t,9.5,ink,True,'left')
def line(x,y,u,v,k=grey,w=1,d=None):
 c.saveState();c.setStrokeColor(col(k));c.setLineWidth(w)
 if d:c.setDash(d)
 c.line(x,H-y,u,H-v);c.restoreState()
def arrow(x,y,u,v,k=grey,w=1):
 line(x,y,u,v,k,w);theta=math.atan2(v-y,u-x)
 for t in [-.51,.51]:line(u,v,u-5*math.cos(theta+t),v-5*math.sin(theta+t),k,w)
def box(x,y,w,h,fill=white,edge=None,r=0):
 c.setFillColor(col(fill));c.setLineWidth(.8);c.setStrokeColor(col(edge or fill));c.roundRect(x,H-y-h,w,h,r,stroke=int(edge!=None),fill=1)
def dot(x,y,r,k,fill=white):
 c.setLineWidth(1.35);c.setStrokeColor(col(k));c.setFillColor(col(fill));c.circle(x,H-y,r,stroke=1,fill=1)
def legend(items,y):
 widths=[fm.stringWidth(t,'R',8)+38 for t,k in items];x=(516-sum(widths)+15)/2
 for (t,k),w in zip(items,widths):line(x,y-3,x+17,y-3,k,1.7);text(x+22,y,t,8,ink,False,'left');x+=w
start(1,385)
arrow(59,312,59,13,blue,1.2);arrow(59,312,505,312,red,1.2)
text(15,166,'Behavioral complexity',10,blue,True,ang=90)
text(52,21,'Complex',8,grey,a='right');text(52,310,'Simple',8,grey,a='right')
text(63,328,'Small',8,grey,a='left');text(501,328,'Large',8,grey,a='right');text(278,328,'Scale of neural activity',10,red,True)
box(137,12,351,63,'#FBECEF',r=6);text(156,47,'Multiple cognitive tasks',11,ink,True,'left')
box(309,129,179,57,'#F0EAF6',r=5);text(399,153,'Cortical Simulator',11,purple,True);text(399,171,'Simple sensory tasks',9)
for x,y,year,t,k in [(96,155,2000,'DDM',blue),(96,209,1954,'Fitts’s law',blue),(96,263,1834,'Weber’s|law',blue),(160,280,1907,'IFM',red),(219,280,1952,'HH',red),(327,280,1972,'NMM',red),(445,280,2018,'Multi-area|network',red),(247,156,2002,'Spiking|choice',red),(445,43,2012,'Spaun',red)]:
 dot(x,y,25,k);text(x,y-6,str(year),7,grey)
 for j,s in enumerate(t.split('|')):text(x,y+(5 if '|' in t else 8)+9*j,s,7 if len(s)>7 else 9,ink,True)
line(160,249,219,249);line(160,249,160,253);line(219,249,219,253);text(189,243,'Single-neuron scale',7.5,grey)
dot(273,280,3,red,red);line(273,274,273,248);text(273,230,'HNN',9,ink,True);text(273,241,'MEG/EEG',7,grey)
line(59,346,505,346,pale)
for x,k,s in [(119,blue,'Behavioral model'),(297,red,'Neural or circuit model')]:dot(x,363,6,k);text(x+13,366,s,9,ink,False,'left')
finish()
start(2,258);crop(0,0,W0,H0,0,20,516);box(6,22,29,27);box(248,22,23,27)
head(4,15,'A','Firing rate and broadband power');head(253,15,'B','Motor and auditory recordings');finish()
start(3,277);crop(0,91,545,636,0,24,249);crop(558,0,1156,153,255,22,260);box(254,22,17,27);box(0,215,39,42);text(19,233,'Broadband',6.4);text(19,242,'power',7.2)
crop(557,235,1156,636,266,111,239)
head(4,15,'A','Rhythmic gating of firing');head(258,15,'B','Broadband and α activity');head(258,103,'C','Propagation through the network');finish()
start(4,428)
head(4,15,'A','Excitation and inhibition');head(265,15,'B','Task-related suppression')
for x,y,source,label,amp in [(5,32,0,'Cortical|patch',''),(266,32,404,'Task-irrelevant|patch','200'),(266,144,404,'Task-relevant|patch','50')]:
 dy=208 if amp=='50' else 0
 box(x+173,y,72,90,'#F2F6F9',pale,4)
 for j,t in enumerate(label.split('|')):text(x+209,y+41+12*j,t,7.4,ink,True)
 for j,(t,k,(v,u)) in enumerate(zip(['Excitation','Inhibition'+('  (A = '+amp+')' if amp else ''),'Output'],[red,blue,ink],[(100,127),(153,190),(217,248)])):
  Y=y+j*32;text(x,Y+4,t,8.3,k,True,'left')
  x0=x+29;b0=Y+20
  if j==1:
   height=4 if amp=="50" else 16
   pts=[(x0+z/4,b0-height*(1-math.cos(2*math.pi*(z/4-5.5)/21))/2) for z in range(501)]
   for (a,d),(e,f) in zip(pts,pts[1:]):line(a,d,e,f,k,.92)
  else:
   ranges=([(42,84)] if not amp else [(92,98)]) if j==0 else ([(42,53),(63,74)] if not amp else ([(92,98)] if amp=='50' else []))
   end=0
   for l,r in ranges:
    if j==2:box(x0+l-1,b0-12,r-l+2,14,'#FBE4E6')
    for a,d,e,f in [(end,0,l,0),(l,0,l,10),(l,10,r,10),(r,10,r,0)]:line(x0+a,b0-d,x0+e,b0-f,k,1.1)
    end=r
   line(x0+end,b0,x0+125,b0,k,1.1)
  if j==2:arrow(x+171,Y+14,x+157,Y+14,k)
  else:arrow(x+157,Y+14,x+171,Y+14,k)
for a in [42,53,63,74]:
 line(34+a,53,34+a,65,red,.45,[1,2]);line(34+a,86,34+a,104,red,.45,[1,2])
line(138,126,159,126,ink);text(148,136,'100 ms',7.5)
c.saveState();c.translate(0,-101)
head(4,160,'C','Transmission between patches')
for j,x in enumerate([5,266]):
 dy=[0,204][j]
 box(x+173,185,72,93,'#F2F6F9',pale,4);text(x+209,235,['Patch 1','Patch 2'][j],9,ink,True)
 for m,(lo,hi,k,t) in enumerate([(354,399,red,'Excitation'),(419,458,blue,'Inhibition'),(469,518,ink,'Output')]):
  Y=184+m*33;text(x,Y,t,8.3,k,True,'left');crop(96,lo+dy,293,hi+dy,x+29,Y+3,125,22)
  if m==2:arrow(x+171,Y+14,x+157,Y+14,k)
  else:arrow(x+157,Y+14,x+171,Y+14,k)
line(74,279,74,307,ink,.7,[2,2]);line(90,286,90,307,red,.7,[2,2])
arrow(74,301,90,301,red);text(100,304,'10 ms delay',9,red,True,'left')
line(214,278,214,301,red);line(214,301,259,301,red);line(259,301,259,199,red);arrow(259,199,287,199,red)
c.restoreState()
finish()
def network(x,top,step,both=False,full=False):
 r=step*.36;gap=step*1.62
 y=lambda i:top+step*(9-i)
 line(x,y(9),x,y(4))
 if both:
  for xx in [x-gap,x+gap]:line(x,y(4),xx,y(3));line(xx,y(3),xx,y(1))
 else:line(x,y(4),x,y(1))
 for j in range(1,10):
  for xx,n,k in ([(x-gap,j,blue),(x+gap,j+3,red)] if both and j<=3 else [(x,j+(3 if both else 0),[blue,purple,green][(j-1)//3])]):
   dot(xx,y(j),r,k);text(xx,y(j)+2.6,str(n),min(r*1.07,9),ink,True)
 for j,k,t in [(8,green,'Motor'),(5,purple,'Association'),(2,blue,'Visual')]:
  if not full and j in [5,8]:
   text(x+step*.96,y(j)-1,t,6.8,k,True,ang=90);continue
  text(x+(gap+step*.7 if both and j==2 else step*.75),y(j)+3,t,8,k,True,'left') if j!=2 or not both else text(x-gap-step*.61,y(j),'Visual',8,blue,True,ang=90)
 if both:text(x+gap+step*.86,y(2),'Auditory',8,red,True,ang=90)
start(5,355)
head(5,15,'A','Cortical network');head(254,15,'B','Sensory detection task')
network(96,79,25,True,True);box(88,33,16,16,ink);text(96,44,'13',8,white,True);arrow(96,69,96,50);text(117,44,'Decision node',9,ink,True,'left');text(106,62,'25 ms',8,grey,a='left')
text(117,82,'Patch 12',8,grey,a='left');text(70,158,'10 ms per link',8,grey,ang=90)
for x,k,t,v in [(55.5,blue,'Visual','60 ms'),(136.5,red,'Auditory','17.5 ms')]:
 arrow(x,316,x,290,k);text(x+5,308,v,8,k,a='left');text(x,332,t+' input',8,k,True)
line(228,30,228,334,pale)
arrow(260,97,504,97,ink,1.4)
for x,t in [(275,'0 s'),(485,'1 s')]:line(x,90,x,104,ink);text(x,119,t,9)
text(380,52,'Response window',9,ink,True);line(275,65,485,65,grey);line(275,65,275,71);line(485,65,485,71)
line(412,78,412,139,grey,1,[2,2]);arrow(275,80,410,80,green);text(343,77,'Reaction time',8,green)
for x,t,k in [(275,'Stimulus',ink),(412,'Button press',green)]:text(x,154,t,9,k,True)
for j,(k,t) in enumerate([(blue,'Visual'),(red,'Auditory')]):
 Y=199+62*j;box(250,Y-25,95,49,'#F4F7F9',pale,4);text(305,Y+3,t,9,k,True)
 if not j:
  c.setStrokeColor(col(k));c.ellipse(255,H-Y-6,277,H-Y+6);dot(266,Y,3,k,k)
 else:
  for l,z in enumerate([4,9,6,10,4]):line(258+l*4,Y-z,258+l*4,Y+z,k,1.6)
 arrow(347,Y,381,230,grey)
box(387,205,112,50,'#EAF5F2',None,5);text(443,227,'First response',9,green,True);text(443,241,'at node 13',9,green)
text(300,312,'Visual, auditory or combined',8,grey)
finish()
for n in (6,7,8):
 start(n,[220,384,662][n-6]);crop(0,0,W0,H0,0,0,516);finish()
start(9,454)
for j,t in enumerate(['Amplitude sweep','Phase dependence']):text(134+254*j,12,t,9,grey,True)
for i,(y,v,s) in enumerate([(40,190,'Cortical Simulator (ungated variant)'),(203,356,'Wilson–Cowan'),(369,547,'HNN')]):
 Y=33+136*i
 for j in range(2):head(3+256*j,Y,chr(65+i*2+j),s)
 crop(0,y,684,v,0,Y+3,516)
finish()
for id in ['10','11','12','S4']:
 start(id,289)
 head(3,15,'A','Pathway')
 if id=='10':
  for j,s in enumerate(['High intensity','Medium intensity','Low intensity']):head(103+j*139,15,chr(66+j),s)
  crop(233,44,1248,483,101,33,410,192)
  crop(233,491,1248,531,101,232,410,16)
  for a,b in [(314,552),(667,938),(1041,1253)]:box(101+(a-233)*410/1015,232,(b-a)*410/1015,13)

  box(75,230,26,22);box(133,235,66,10);box(285,235,66,10);box(429,235,84,10)
  top,step=40,21.55
 if id=='11':
  head(103,15,'B','Oscillatory power');head(313,15,'C','Oscillatory frequency')
  for j,s in enumerate(['Low','High','7 Hz','15 Hz']):text([148,248,360,462][j],32,s,8.5,grey,True)
  crop(201,49,1337,566,101,37,412,211);top,step=53,20.6
 if id=='12':
  head(114,15,'B','Stimulus modality');head(303,15,'C','Congruency')
  crop(349,77,1326,494,114,39,398,200)
  for x,t in zip([143,203,263,360,460],['Visual','Auditory','Visual + auditory','Visual · congruent','Auditory · incongruent']):text(x,30,t,7.2,grey,True)
  top,step=50,16.35
 if id=='S4':
  for j,s in enumerate(['S = 50','S = 80','S = 100']):head(120+j*134,15,chr(66+j),s)
  crop(515,56,1784,846,114,28,398,219);top,step=40,16.8
 both=id in ('12','S4')
 network(47 if both else 14,top,step,both)
 for j in range(12 if both else 9):text(105 if both else 93,top+j*step+2.5,str((12 if both else 9)-j),7.5,grey,True)
 arrow(82 if not both else 95,top+7*step,82 if not both else 95,top+step,green)
 line(5,258,511,258,pale,.75)
 legend([('Stimulus',red),('Inhibitory input',blue),('Excitatory output',orange)],278)
 finish()
for id in ['S1','S3']:
 start(id,338)
 for j in range(2):
  for i,s in enumerate((['Low intensity','Medium intensity','High intensity'] if id=='S1' else ['S = 50','S = 80','S = 100'])):head(4+172*i,15+168*j,chr(65+3*j+i),s)
  lo,hi=([(60,463),(527,945)] if id=='S1' else [(53,450),(513,910)])[j]
  crop(0,lo,W0,hi,0,23+168*j,516,140)
  if id=='S1':
   x,y,w,h=[(98,25,68,40),(107,191,59,30)][j]
   entries=[('Cortical Simulator',blue),('Haegens 2011',orange)]+([('Schalk 2017',gold)] if j else [('Potes 2009',gold),('Schalk 2017',purple)])
  else:
   x,y,w,h=[(108,26,62,32),(41,192,62,33)][j]
   entries=[('Cortical Simulator',blue)]+([('Giard 1999 A',orange),('Giard 1999 B',gold)] if j else [('Molholm 2002',orange),('Senkowski 2011',gold)])
  box(x,y,w,h)
  for z,(label,k) in enumerate(entries):
   yy=y+6+7.8*z;line(x+1,yy-2,x+10,yy-2,k,1.4 if z==0 else .9);text(x+12,yy,label,5.8,k=ink,a='left')
 finish()
start('S2',342)
for x,y,l,t in [(4,15,'A','With noise'),(4,176,'B','Without noise'),(200,15,'C','With noise'),(365,15,'D','Without noise')]:head(x,y,l,t)
crop(0,47,541,451,0,22,189,136);crop(0,508,541,915,0,183,189,136);crop(550,64,1465,850,194,22,322,286)
box(70,21,116,4);box(70,182,116,4);box(112,26,69,36)
for j,(t,k) in enumerate([('Cortical Simulator',blue),('Ulrich 1998',orange),('Hildreth 1973',gold),('Raab 1962',purple)]):
 line(114,31+j*8,124,31+j*8,k,1.4 if j==0 else .9);text(126,33+j*8,t,6,ink,a='left')
legend([('Stimulus',red),('Inhibitory input',blue),('Excitatory output',orange)],335);finish()
start('S5',225);text(5,16,'Can intermediate α improve detection?',12,ink,True,'left');text(511,16,'A fixed-input check of the model',8.5,grey,False,'right')
head(5,41,'A','Inverted-U relationship');head(263,41,'B','Cortical Simulator')
crop(26,85,712,296,0,50,516);finish()
start('S6',212);head(5,16,'A','Response rate');head(269,16,'B','Mean reaction time');crop(0,41,540,220,0,45,516,165);crop(0,1,540,24,0,21,516);finish()
start('S7',316)
for i,t in enumerate(['Alpha amplitude','Alpha frequency','Stimulus duration','Stimulus congruency','Stimulus congruency','Congruent trials']):head(3+171*(i%3),15+151*(i//3),chr(65+i),t)
crop(0,30,752,202,0,22,516);crop(0,228,752,425,0,173,516);finish()
start('S8',326)
for i,t in enumerate(['Alpha power and RR','Frequency and RT','Intensity and RT','Intensity and RR','Duration and RT','Modality and RT','Modality and RR']):
 x=3+(i%4)*128.5+(64 if i>=4 else 0)
 text(x,15+154*(i//4),chr(65+i),12,ink,True,'left');text(x+14,14+154*(i//4),t,8.7,ink,True,'left')
crop(0,24,W0,198,0,22,516,123);crop(0,224,W0,H0,0,176,516,139);finish()
