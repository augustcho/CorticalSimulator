from pathlib import Path
import re,pypdfium2 as p,sys
from PIL import Image,ImageDraw
names=re.findall(r'^\\includegraphics.*?\]\{(.*?)\}',Path('../src/main.tex').read_text(),re.M);names.insert(17,'phase_sensitivity.pdf')
ids=[str(i+1) if i<12 else 'S'+str(i-11) for i in range(20)]
if __name__=='__main__':
 out=Image.new('RGB',(1320,1320),'#d5dee6')
 for i,(n,id) in enumerate(zip(names,ids)):
  f=Path('panel'+id+'.pdf') if len(sys.argv)>1 else Path('../src',n)
  if not f.exists():continue
  page=p.PdfDocument(f)[0];w,h=page.get_size();im=page.render(scale=min(321/w,253/h)).to_pil()
  x=i%4*330;y=i//4*264;out.paste(im,(x+(330-im.width)//2,y+(264-im.height)//2));print(id,round(w),round(h),n)
 out.save('sheet.png')
