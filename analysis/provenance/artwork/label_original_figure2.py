"""Retain the original Figure 2 and make room for an auditory y-axis label."""
from io import BytesIO
from pathlib import Path
import sys

from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DecodedStreamObject, DictionaryObject, FloatObject, NameObject
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

root = Path(__file__).resolve().parents[1]
source = PdfReader(Path(sys.argv[1]).expanduser())
original = source.pages[3]["/Resources"]["/XObject"]["/Im2"]
original_width, height = map(float, original["/BBox"][2:4])
assert (original_width, height) == (923.667, 467)

# Move only the lower graph operators. The original data paths and all other panels stay intact.
stream = original.get_data().decode("latin-1")
shift = 62
width = original_width + shift
auditory_axis = (
    "535.785 158.687 -32.815 32.815 re\nf\n"
    "0.149 G\n3 w 1 j 2 J \nq 1 0 0 1 707.6572 54.2852 cm"
)
assert stream.count(auditory_axis) == 1
stream = stream.replace(
    auditory_axis,
    "535.785 158.687 -32.815 32.815 re\nf\nQ\n"
    f"q\n1 0 0 1 {shift} 0 cm\nq\n0 467 923.667 -467 re\nW n\n"
    "0.149 G\n3 w 1 j 2 J \nq 1 0 0 1 707.6572 54.2852 cm",
)
section_title = "BT\n27.5 0 0 27.5 701.9077 427.9951 Tm"
assert stream.count(section_title) == 1
stream = stream.replace(section_title, "Q\n" + section_title)
legend = "q\n0 467 923.667 -467 re\nW n\n1 g\n908.724 155.838 -114.503 -37.479 re"
assert stream.count(legend) == 1
stream = stream.replace(legend, f"q\n1 0 0 1 {shift} 0 cm\n" + legend)
xlabel = "(Time \\(ms\\))Tj\nET\n"
assert stream.count(xlabel) == 1
stream = stream.replace(xlabel, xlabel + "Q\n")

writer = PdfWriter()
page = writer.add_blank_page(width=width, height=height)
form = DecodedStreamObject()
form.set_data(stream.encode("latin-1"))
for key, value in original.items():
    if key not in {"/Length", "/Filter", "/DecodeParms", "/BBox"}:
        form[NameObject(key)] = value.clone(writer)
form[NameObject("/BBox")] = ArrayObject([FloatObject(v) for v in (0, 0, width, height)])
page[NameObject("/Resources")] = DictionaryObject({
    NameObject("/XObject"): DictionaryObject({NameObject("/OriginalFigure"): writer._add_object(form)})
})
contents = DecodedStreamObject()
contents.set_data(b"q /OriginalFigure Do Q\n")
page.replace_contents(contents)

layer = BytesIO()
pdfmetrics.registerFont(TTFont("FigureArial", "/System/Library/Fonts/Supplemental/Arial.ttf"))
draw = Canvas(layer, pagesize=(width, height), initialFontName="FigureArial")
draw.setStrokeColor(HexColor("#262626"))
draw.setLineWidth(2.2)
draw.line(707.6572 + shift, 54.2852, 707.6572 + shift, 186.0)
draw.translate(750.0, 121.5)
draw.rotate(90)
draw.setFillColor(HexColor("#262626"))
draw.setFont("FigureArial", 14.8)
draw.drawCentredString(0, 3, "Normalized broadband")
draw.drawCentredString(0, -14, "gamma power")
draw.save()

layer.seek(0)
page.merge_page(PdfReader(layer).pages[0])
writer.write(root / "outputs" / "figure2_revision" / "figure2_auditory_axis.pdf")
