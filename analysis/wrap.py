from pathlib import Path
import re
sources={'6':'src/fig6_v2.pdf','7':'src/fig7_v2.pdf','8':'src/fig8_v2.pdf','S1':'s1base.pdf','S5':'src/fixed_input.pdf','S6':'phase_sensitivity.pdf','S7':'interpatch_delay_sensitivity.pdf','S8':'src/aligned_delay.pdf'}
from io import BytesIO
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as col
from pypdf import PdfReader,PdfWriter
from pypdf.generic import NameObject as N,NumberObject as Num,DictionaryObject as Dict,DecodedStreamObject as Stream,ArrayObject
import math
base=Path(Path('fontdir').read_text().strip())
for k,t in [('R',''),('B','-Bold')]:fm.registerFont(TTFont(k,str(base/('DejaVuSans'+t+'.ttf'))))
ink='#152635';blue='#075DA9';red='#BD3544';orange='#D25021';purple='#8447A7';green='#00816B';gold='#B48014';grey='#536575';pale='#DFE6EC';white='#FFFFFF'
def rgb(c):return ' '.join('%.5f'%(i/255) for i in bytes.fromhex(c[1:]))
def recolor(a):
 a=a.replace(b"Potes 2009",b"Potes 2014")
 colors={(0,0,0):ink,(.149,.149,.149):ink,(0,.447,.741):blue,(0,.443,.737):blue,(0,.439,.753):blue,(.851,.325,.098):orange,(.757,.153,.176):red,(.4,.176,.569):purple,(0,.408,.216):green,(.494,.184,.557):purple,(.929,.694,.125):gold,(.137,.298,.506):blue,(.133,.455,.365):green,(.682,.298,.157):orange,(.188,.294,.471):blue,(.761,.392,.157):orange,(.086,.475,.435):green,(.141,.349,.522):blue,(.157,.38,.545):blue,(.643,.278,.137):orange,(.89,.906,.922):pale,(.922,.282,.247):red,(.102,.102,.749):blue}
 if ID!='2':colors[1,0,0]=red
 def swap(m):
  key=tuple(round(float(x),3) for x in m[1].split())
  return (rgb(colors[key]).encode()+b' '+m[2]) if key in colors else m[0]
 return re.sub(rb'(?<![.\d])([.\d]+ +[.\d]+ +[.\d]+) ([rR][gG])\b',swap,a)
def start(id,h):
 global ID,H,c,buf,pg,W0,H0,doc
 ID=str(id);H=h;buf=BytesIO();c=Canvas(buf,pagesize=(516,H));doc=PdfReader(sources[ID]);pg=doc.pages[0];W0=float(pg.mediabox.width);H0=float(pg.mediabox.height)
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
 p1.compress_content_streams();w.write('src/final'+ID+'.pdf')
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
for n in (6,7):
 start(n,[220,384,662][n-6]);crop(0,0,W0,H0,0,0,516);finish()
for id in (['S1'] if Path('s1base.pdf').exists() else []):
 start(id,338)
 for j in range(2):
  for i,s in enumerate((['Low intensity','Medium intensity','High intensity'] if id=='S1' else ['S = 50','S = 80','S = 100'])):head(4+172*i,15+168*j,chr(65+3*j+i),s)
  lo,hi=([(60,463),(527,945)] if id=='S1' else [(53,450),(513,910)])[j]
  crop(0,lo,W0,hi,0,23+168*j,516,140)
  if id=='S1':
   x,y,w,h=[(98,25,68,40),(107,191,59,30)][j]
   entries=[('Cortical Simulator',blue),('Haegens 2011',orange)]+([('Schalk 2017',gold)] if j else [('Potes 2014',gold),('Schalk 2017',purple)])
  else:
   x,y,w,h=[(108,26,62,32),(41,192,62,33)][j]
   entries=[('Cortical Simulator',blue)]+([('Giard 1999 A',orange),('Giard 1999 B',gold)] if j else [('Molholm 2002',orange),('Senkowski 2011',gold)])
  box(x,y,w,h)
  for z,(label,k) in enumerate(entries):
   yy=y+6+7.8*z;line(x+1,yy-2,x+10,yy-2,k,1.4 if z==0 else .9);text(x+12,yy,label,5.8,k=ink,a='left')
 finish()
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
