"""Extend the original Figure 1 vector art embedded in the earlier manuscript."""
from io import BytesIO
from pathlib import Path
import sys

from pypdf import PdfReader, PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
from reportlab.lib.colors import HexColor, black, white
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

root = Path(__file__).resolve().parents[1]
source = Path(sys.argv[1]).expanduser()
output = root / "outputs" / "figure1_revision" / "figure1_original_extended.pdf"
original = PdfReader(source).pages[2]["/Resources"]["/XObject"]["/Im1"]
width, height = map(float, original["/BBox"][2:4])
assert (width, height) == (711, 784.333)

# The original axis, legend, circles, and lettering remain as vector paths.
# Replace the two callouts and broaden the red legend to cover circuit models.
stream = original.get_data().decode("latin-1")
for item in (
    "q\n/GS0 gs\n0 TL/Fm0 Do\nQ\n",
    "q\n/GS1 gs\n0 TL/Fm1 Do\nQ\n",
    "30.6192 0 0 30.6192 327.46 689.918 Tm\n(Optimal Model)Tj\n",
    "30.6192 0 0 30.6192 461.9966 476.833 Tm\n(Cortical)Tj\n-0.417 -1.2 Td\n(Simulator)Tj\n",
    "23.5532 0 0 24.1054 454.4043 71.583 Tm\n(Biophysical)Tj\n-0 -1.2 Td\n(Model)Tj\n",
):
    assert stream.count(item) == 1
    stream = stream.replace(item, "")

writer = PdfWriter()
page = writer.add_blank_page(width=width, height=height)
form = DecodedStreamObject()
form.set_data(stream.encode("latin-1"))
for key, val in original.items():
    if key not in {"/Length", "/Filter", "/DecodeParms"}:
        form[NameObject(key)] = val.clone(writer)
page[NameObject("/Resources")] = DictionaryObject({
    NameObject("/XObject"): DictionaryObject({
        NameObject("/OriginalFigure"): writer._add_object(form)
    })
})
contents = DecodedStreamObject()
contents.set_data(b"q /OriginalFigure Do Q\n")
page.replace_contents(contents)

ink = black
red = HexColor("#C00000")
gray = HexColor("#60636A")
pink = HexColor("#FDDAE5")
lavender = HexColor("#E1D3EB")
layer = BytesIO()
pdfmetrics.registerFont(TTFont("FigureArial", "/System/Library/Fonts/Supplemental/Arial.ttf"))
draw = Canvas(layer, pagesize=(width, height), initialFontName="FigureArial")

def text(x, baseline, label, size, color=ink, font="FigureArial"):
    draw.setFillColor(color)
    draw.setFont(font, size)
    draw.drawCentredString(x, height - baseline, label)

def marker(x, y, radius, year, labels, font_size=20):
    draw.setStrokeColor(red)
    draw.setFillColor(white)
    draw.setLineWidth(3)
    draw.circle(x, height - y, radius, stroke=1, fill=1)
    text(x, y - radius + 22, year, 15)
    baseline = y + 12 if len(labels) == 1 else y + 3
    for row in labels:
        text(x, baseline, row, font_size)
        baseline += font_size + 1

draw.setFillColor(pink)
draw.roundRect(183.6, height - 136.5, 479.5, 100.2, 13, stroke=0, fill=1)
text(366, 93, "Multiple cognitive tasks", 29)
marker(607, 86, 41, "2012", ["Spaun"], 23)

draw.setFillColor(lavender)
draw.roundRect(421, height - 438, 240, 101, 19, stroke=0, fill=1)
text(541, 379, "Cortical Simulator", 26)
text(541, 409, "Simple sensory tasks", 20)

marker(345, 328, 47.5, "2002", ["Spiking", "choice"], 21)
marker(590, 534.5, 49, "2018", ["Multi-area", "network"], 18.8)

draw.setStrokeColor(gray)
draw.setLineWidth(1.25)
draw.line(211, height - 482, 281, height - 482)
for endpoint in (211, 281):
    draw.line(endpoint, height - 482, endpoint, height - 487)
text(265, 454, "Single-neuron scale", 15, gray)
text(532, 712, "Neural or", 23.5)
text(532, 741, "circuit model", 23.5)

draw.setStrokeColor(red)
draw.setLineWidth(1.45)
draw.line(345.5, height - 526, 345.5, height - 495)
draw.setFillColor(white)
draw.setLineWidth(2.3)
draw.circle(345.5, height - 534.5, 5.6, fill=1, stroke=1)
text(345.5, 475, "HNN", 20)
text(345.5, 493, "MEG/EEG", 14, gray)
draw.save()

layer.seek(0)
page.merge_page(PdfReader(layer).pages[0])
writer.write(output)
assert output.is_file()
