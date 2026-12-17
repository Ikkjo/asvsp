"""Generate the plain design questionnaire from the editable Serbian text."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle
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
    style = ParagraphStyle("plain", fontName="DejaVu", fontSize=11.5, leading=15)
    for i, page in enumerate(pages):
        pdf.setFont("DejaVu", 11.5)
        y = 824
        if i < 4:
            blocks = page.split("\n\n")
            if i == 0:
                for block in blocks[:2]:
                    for line in simpleSplit(block, "DejaVu", 11.5, 544):
                        pdf.drawString(38, y, line)
                        y -= 16
                    y -= 10
                blocks = blocks[2:]
            note = blocks.pop() if i == 3 else ""
            rows = [["Pitanje", "Odgovor"]]
            for block in blocks:
                question, answer = block.split("\n")
                rows.append([Paragraph(question, style), Paragraph(answer, style)])
            table = Table(rows, colWidths=[165, 379])
            table.setStyle(TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#BBBBBB")),
                ("FONT", (0, 0), (-1, -1), "DejaVu", 11.5, 15),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]))
            y -= table.wrap(544, y)[1]
            if y < 30:
                raise ValueError(f"Table overflow on page {i + 1}")
            table.drawOn(pdf, 38, y)
            y -= 24
            page = note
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
