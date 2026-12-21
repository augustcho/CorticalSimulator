from pathlib import Path
import pypdf as pp
for i in [3,4]:
 p=pp.PdfReader(f'src/supp{i}.pdf').pages[0]
 b=p.get_contents().get_data().replace(b'A=',b'S=')
 st=pp.generic.DecodedStreamObject();st.set_data(b);p[pp.generic.NameObject('/Contents')]=st
 w=pp.PdfWriter();w.add_page(p);w.write(f'src/intensity{i}.pdf')
 print([x for x in p.extract_text().splitlines() if 'S=' in x])
Path('src/interpatch.tex').write_text(Path('src/phase_sensitivity.tex').read_text().replace('the decision threshold','the output threshold'))
