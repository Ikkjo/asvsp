"""Generate the plain design questionnaire from the editable Serbian text."""

from pathlib import Path

from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas


def main():
    pdfmetrics.registerFont(
        TTFont("DejaVu", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    )
    source = Path(__file__).with_name("sesije.txt").read_text(encoding="utf-8")
    pages = source.strip().split("\n---\n")
    pdf = Canvas("predaja/Sesije_Projektovanja.pdf", pagesize=(620, 865), invariant=1)
    pdf.setTitle("Sesije projektovanja arhitekture")
    pdf.setAuthor("Ilija Kalinić, E9 7/2023")
    for page in pages:
        pdf.setFont("DejaVu", 11.5)
        y = 824
        for paragraph in page.splitlines():
            if not paragraph:
                y -= 14
            for line in simpleSplit(paragraph, "DejaVu", 11.5, 544):
                if y < 30:
                    raise ValueError(f"Page overflow at {line}")
                pdf.drawString(38, y, line)
                y -= 16
        pdf.showPage()
    pdf.save()


if __name__ == "__main__":
    main()
