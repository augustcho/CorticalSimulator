from pathlib import Path
import re,subprocess
from pypdf import PdfReader,PdfWriter
from pypdf.generic import DecodedStreamObject,NameObject
for k in ['S1','S2','S3','S5','S6','S7','S8']:
 f=Path(f'src/final{k}.pdf')
 src=Path(f'base{k}.pdf') if k in ['S2','S3'] else f
 if not src.exists() and k in ("S1","S2","S3"): continue
 tmp=Path('src/temp.pdf')
 if k in ('S1','S2','S3'):
  doc=PdfReader(src);pg=doc.pages[0];r=pg['/Resources']['/XObject'];old=r['/Source'];obj=DecodedStreamObject()
  for key,val in old.items():
   if key not in ('/Filter','/DecodeParms','/Length'):obj[key]=val
  obj.set_data(re.sub(rb'\((Cortical Simulator|CS|Haegens 2011|Potes 2014|Schalk 2017|Ulrich 1998|Raab 1962|Hildreth 1973|Molholm 2002|Senkowski 2011|Giard 1999[AB])\)Tj',b'()Tj',old.get_data()))
  r[NameObject('/Source')]=obj;writer=PdfWriter();writer.add_page(pg);writer.write(tmp)
 else:tmp.write_bytes(src.read_bytes())
 subprocess.run(['pdftocairo','-pdf',str(tmp),str(f)],check=True)
 tmp.unlink()
