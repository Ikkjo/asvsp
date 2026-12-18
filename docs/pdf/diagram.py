from math import atan2, cos, sin

from reportlab.lib.colors import HexColor as col
from reportlab.pdfbase import pdfmetrics as font
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

for n, s in [("R", ""), ("B", "-Bold")]:
    font.registerFont(
        TTFont(n, "/usr/share/fonts/truetype/dejavu/DejaVuSans" + s + ".ttf")
    )
ink = "#142F3E"
muted = "#435D6C"
g = "#176042"
b = "#154F94"
v = "#69438C"
sl = "#EDF3F6"


def init(file, size, title):
    global W, H, c
    W, H = size
    c = Canvas("predaja/" + file + ".pdf", pagesize=size, invariant=1)
    c.setTitle(title)
    c.setAuthor("Ilija Kalinić · E9 7/2023")


def txt(x, y, t, s=14, color=ink, f="R", align="left", maxw=0):
    c.setFont(f, s)
    c.setFillColor(col(color))
    w = font.stringWidth(t, f, s)
    if maxw and w > maxw:
        print("overflow", t, w, maxw)
    {"left": c.drawString, "center": c.drawCentredString, "right": c.drawRightString}[
        align
    ](x, H - y, t)


def rect(x, y, w, h, fill=None, line=None, r=0):
    c.setLineWidth(1)
    if line:
        c.setStrokeColor(col(line))
    if fill:
        c.setFillColor(col(fill))
    c.roundRect(x, H - y - h, w, h, r, stroke=int(bool(line)), fill=int(bool(fill)))


def arrow(points, color=muted, dash=False):
    c.saveState()
    c.setLineWidth(2)
    c.setStrokeColor(col(color))
    c.setFillColor(col(color))
    if dash:
        c.setDash(6, 4)
    p = c.beginPath()
    p.moveTo(points[0][0], H - points[0][1])
    for x, y in points[1:]:
        p.lineTo(x, H - y)
    c.drawPath(p)
    x1, y1 = points[-2]
    a = atan2(y - y1, x - x1)
    p = c.beginPath()
    p.moveTo(x, H - y)
    for ang in [a - 0.44, a + 0.44]:
        p.lineTo(x - 10 * cos(ang), H - y + 10 * sin(ang))
    p.close()
    c.drawPath(p, fill=1, stroke=0)
    c.restoreState()


def box(x, y, w, h, title, lines, role):
    color, fill, radius = styles[role]
    rect(x, y, w, h, fill, color, radius)
    if role == "store":
        rect(x + 5, y + 5, w - 10, h - 10, None, color)
    top = y + (h - 25 * len(lines)) / 2 + 6
    txt(x + 15, top, title, 16, color, "B", maxw=w - 27)
    for i, line in enumerate(lines):
        size = min(14, (w - 26) / font.stringWidth(line, "R", 1))
        txt(x + 15, top + 26 + i * 22, line, size, ink, maxw=w - 26)


styles = {
    "source": (muted, sl, 0),
    "step": (g, "#EDF7F1", 0),
    "store": (v, "#F5F0F9", 0),
    "service": (b, "#EDF4FC", 16),
    "users": (muted, "#FFFFFF", 7),
}


if __name__ == "__main__":
    title = "Analiza i praćenje kvaliteta vazduha u Srbiji i Austriji"
    init("Dijagram_Arhitekture", (1440, 870), title)
    txt(42, 65, title, 32, ink, "B")
    rect(42, 94, 1356, 1, "#C4D3DA")
    batch_columns = [
        (42, 201),
        (261, 145),
        (424, 134),
        (576, 196),
        (790, 200),
        (1008, 200),
        (1226, 172),
    ]
    stream_columns = [
        (42, 201),
        (265, 178),
        (465, 125),
        (612, 166),
        (800, 141),
        (963, 200),
        (1198, 200),
    ]
    batch = [
        ("source", "EEA i NASA POWER", ["Merenja čestica", "Vremenski uslovi"]),
        ("step", "Python", ["Preuzimanje", "Provera formata"]),
        ("store", "HDFS · Raw", ["Parquet i JSON"]),
        ("step", "Spark SQL", ["Provera merenja", "Spajanje po gradu i satu"]),
        ("store", "HDFS · Silver", ["Proverena merenja", "Satni podaci po gradovima"]),
        ("step", "Spark SQL", ["Mesečne agregacije", "Računanje 90. percentila"]),
        ("store", "HDFS · Curated", ["Mesečni izveštaji", "Istorijski profil PM₂.₅"]),
    ]
    stream = [
        ("source", "Sensor.Community", ["JSON · poslednjih 5 min"]),
        (
            "service",
            "Python + SQLite",
            ["Preuzimanje na 60 s", "Slanje na 20 s"],
        ),
        ("service", "Kafka", ["Tema sc.rs-at"]),
        ("service", "Kafka potrošač", ["Upis merenja", "Potvrda prijema"]),
        ("store", "HDFS · Raw", ["JSONL"]),
        ("step", "Spark", ["Structured Streaming", "Satni prosek PM₂.₅"]),
        ("store", "PostgreSQL", ["Mesečni izveštaji", "Satni rezultati"]),
    ]
    for y, heading, columns, row in [
        (158, "Paketna obrada", batch_columns, batch),
        (479, "Obrada toka", stream_columns, stream),
    ]:
        txt(42, y - 23, heading, 20, ink, "B")
        previous = None
        for (x, w), (role, name, lines) in zip(columns, row, strict=True):
            box(x, y, w, 114, name, lines, role)
            if previous is not None:
                arrow([(previous, y + 57), (x, y + 57)])
            previous = x + w
    box(
        261,
        317,
        511,
        78,
        "Apache Airflow",
        ["Učitavanje   →   obrada   →   provera rezultata"],
        "service",
    )
    for x in (333.5, 674):
        arrow([(x, 317), (x, 272)], muted, True)
    arrow([(1254, 272), (1254, 354), (1063, 354), (1063, 479)])
    txt(1076, 340, "Istorijski profil", 15, muted)
    arrow([(1359, 272), (1359, 479)])
    txt(1254, 402, "Izveštaji", 15, muted)
    arrow([(1298, 593), (1298, 656)])
    box(963, 656, 435, 85, "Grafana", ["SQL upiti · osvežavanje na 60 s"], "service")
    arrow([(963, 698), (928, 698)])
    box(
        499,
        656,
        429,
        85,
        "Korisnici",
        ["Analitičar za kvalitet vazduha i koordinator monitoringa"],
        "users",
    )
    rect(42, 786, 1356, 1, "#C4D3DA")
    arrow([(44, 825), (88, 825)])
    txt(102, 830, "Tok podataka", 14, muted)
    arrow([(260, 825), (304, 825)], muted, True)
    txt(318, 830, "Pokretanje posla", 14, muted)
    for x, role, label in [
        (524, "source", "Spoljni izvor"),
        (712, "service", "Servis"),
        (878, "step", "Korak obrade"),
        (1080, "store", "Skladište ili baza podataka"),
    ]:
        color, fill, radius = styles[role]
        rect(x, 814, 34, 22, fill, color, min(radius, 9))
        if role == "store":
            rect(x + 4, 818, 26, 14, None, color)
        txt(x + 44, 830, label, 14, color, "B")
    c.save()
