"""Correct the delay label in the original Figure 4 vector illustration."""
from io import BytesIO
from pathlib import Path
import sys

from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

root = Path(__file__).resolve().parents[1]
original = PdfReader(Path(sys.argv[1]).expanduser()).pages[5]["/Resources"]["/XObject"]["/Im4"]
width, height = map(float, original["/BBox"][2:4])
assert (width, height) == (879.671, 742.588)

original_label = (
    "BT\n1 0 0 rg\n/TT0 1 Tf\n20.0098 0 0 20.004 193.8711 193.1465 Tm\n"
    "(10ms = f\\(Distance\\))Tj\nET\n"
)
source = original.get_data().decode("latin-1")
assert source.count(original_label) == 1
source = source.replace(original_label, "")

writer = PdfWriter()
page = writer.add_blank_page(width=width, height=height)
form = DecodedStreamObject()
form.set_data(source.encode("latin-1"))
for key, value in original.items():
    if key not in {"/Length", "/Filter", "/DecodeParms"}:
        form[NameObject(key)] = value.clone(writer)
page[NameObject("/Resources")] = DictionaryObject({
    NameObject("/XObject"): DictionaryObject({NameObject("/OriginalFigure"): writer._add_object(form)})
})
contents = DecodedStreamObject()
contents.set_data(b"q /OriginalFigure Do Q\n")
page.replace_contents(contents)

layer = BytesIO()
pdfmetrics.registerFont(TTFont("FigureArial", "/System/Library/Fonts/Supplemental/Arial.ttf"))
draw = Canvas(layer, pagesize=(width, height), initialFontName="FigureArial")
draw.setFillColor(HexColor("#FF0000"))
draw.setFont("FigureArial", 20.0)
draw.drawString(193.8711, 193.1465, "Fixed 10 ms delay")
draw.save()
layer.seek(0)
page.merge_page(PdfReader(layer).pages[0])
writer.write(root / "outputs" / "figure4_revision" / "figure4_fixed_delay.pdf")
