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


def box(x, y, w, h, title, lines, role, tag=None):
    color, fill, radius = {
        "source": (muted, sl, 0),
        "step": (g, "#EDF7F1", 0),
        "store": (v, "#F5F0F9", 0),
        "service": (b, "#EDF4FC", 15),
        "users": (muted, "#FFFFFF", 7),
    }[role]
    rect(x, y, w, h, fill, color, radius)
    if role == "store":
        rect(x + 5, y + 5, w - 10, h - 10, None, color)
    txt(x + 14, y + 26, title, 15 if len(title) >= 16 else 16, color, "B", maxw=w - 26)
    for i, line in enumerate(lines):
        txt(x + 14, y + 50 + i * 19, line, 13.5, ink, maxw=w - 25)
    if tag:
        txt(x + 14, y + h - 13, tag, 11.5, color, "B", maxw=w - 23)


if __name__ == "__main__":
    init(
        "Dijagram_Arhitekture",
        (1440, 870),
        "Dijagram arhitekture • Kvalitet vazduha u Srbiji i Austriji",
    )
    txt(
        42,
        40,
        "ASVSP    /    KT2                                      ILIJA KALINIĆ     •     E9 7/2023",
        14,
        muted,
        "B",
    )
    txt(1398, 40, "DIJAGRAM ARHITEKTURE", 14, muted, "B", "right")
    txt(
        42, 85, "Analiza i praćenje kvaliteta vazduha u Srbiji i Austriji", 32, ink, "B"
    )
    rect(42, 111, 1356, 54, sl, None, 6)
    txt(58, 144, "Docker Compose", 16, ink, "B")
    txt(
        304,
        144,
        "Jedan računar   /   HDFS čuva podatke   /   NameNode vodi popis, DataNode čuva blokove   /   lake-init priprema zone",
        15,
        muted,
    )
    txt(43, 206, "PAKETNA OBRADA     /     SRBIJA I AUSTRIJA", 15, g, "B")
    txt(
        1396, 206, "Analitičar za kvalitet vazduha", 14, g, "B", "right"
    )
    for i, (x, w, t, ls, role, tag) in enumerate(
        [
            (
                42,
                188,
                "Izvori",
                ["EEA E1a · Parquet", "NASA POWER · JSON", "MERRA-2 · 6 gradova"],
                "source",
                "Spoljni izvori · HTTPS",
            ),
            (
                263,
                180,
                "Python",
                ["Preuzima arhivu", "i proverava format", "ulaznih datoteka."],
                "step",
                "Korak · učitavanje",
            ),
            (
                476,
                173,
                "Raw",
                ["Merenja čestica", "i vremenski podaci", "u izvornom obliku."],
                "store",
                "Skladište · HDFS",
            ),
            (
                682,
                188,
                "Spark SQL",
                ["Provera kvaliteta,", "prelazak na UTC,", "spoj po gradu i satu."],
                "step",
                "Korak · obrada",
            ),
            (
                903,
                202,
                "Silver",
                [
                    "Validna merenja po zemlji",
                    "i satni podaci po gradu",
                    "u formatu Parquet.",
                ],
                "store",
                "Skladište · HDFS",
            ),
            (
                1138,
                260,
                "Curated",
                [
                    "Mesečne razlike između gradova",
                    "i istorijski 90. percentil PM₂.₅",
                    "po gradu, mesecu i satu.",
                ],
                "store",
                "Skladište · HDFS",
            ),
        ]
    ):
        box(x, 222, w, 130, t, ls, role, tag)
        if i:
            arrow([(x - 33, 287), (x, 287)], g)
    rect(263, 381, 606, 60, "#EDF4FC", b, 15)
    txt(280, 406, "Servis · Apache Airflow upravlja redosledom obrade", 14, b, "B")
    txt(
        280,
        428,
        "Preuzimanje podataka   →   izračunavanje izveštaja   →   provera rezultata",
        13,
        muted,
    )
    for x in [352, 776]:
        arrow([(x, 381), (x, 352)], muted, True)
    arrow([(1176, 352), (1176, 423), (1004, 423), (1004, 516)], v)
    txt(1018, 410, "Istorijski profil", 14, v, "B")
    txt(1018, 449, "Zemlja, grad, mesec i sat", 13, v)
    arrow([(1294, 352), (1294, 516)], g)
    txt(1306, 440, "Razlike", 14, g, "B")
    txt(42, 498, "OBRADA TOKA     /     SRBIJA I AUSTRIJA", 15, b, "B")
    for i, (x, w, t, ls, role, tag) in enumerate(
        [
            (
                42,
                188,
                "Sensor.Community",
                ["Srbija i Austrija", "JSON · poslednjih 5 min", "Odgovori se preklapaju."],
                "source",
                "Spoljni izvor · HTTPS",
            ),
            (
                263,
                180,
                "Python + SQLite",
                [
                    "Čita na 60 s. SQLite",
                    "pamti ID-jeve. Šalje",
                    "nove grupe na 20 s.",
                ],
                "service",
                "Servis · sakupljač",
            ),
            (
                476,
                173,
                "Kafka",
                ["Čuva poruke 24 sata", "ako upis u jezero", "kasni ili se prekine."],
                "service",
                "Servis · tema sc.rs-at",
            ),
            (
                682,
                188,
                "Arhiviranje",
                ["Potrošač upisuje JSONL", "u HDFS Raw i potom", "potvrđuje prijem."],
                "service",
                "Servis · potrošač",
            ),
            (
                903,
                202,
                "Spark · obrada toka",
                [
                    "Čita Raw na 60 s.",
                    "Grupiše po lokaciji i satu",
                    "i dodaje istorijski profil.",
                ],
                "step",
                "Korak · obrada toka",
            ),
            (
                1138,
                260,
                "PostgreSQL",
                [
                    "Mesečni izveštaji i satni rezultati",
                    "po lokaciji. Ponovljen upis",
                    "ažurira odgovarajući red.",
                ],
                "store",
                "Baza rezultata",
            ),
        ]
    ):
        box(x, 516, w, 130, t, ls, role, tag)
        if i:
            arrow([(x - 33, 581), (x, 581)], b)
    arrow([(1268, 646), (1268, 683)], v)
    box(
        1138,
        683,
        260,
        100,
        "Grafana",
        ["Čita rezultate SQL upitima."],
        "service",
        "Servis · kontrolna tabla",
    )
    arrow([(1138, 733), (1105, 733)], v)
    box(
        682,
        683,
        423,
        100,
        "Korisnici",
        [
            "Analitičar poredi gradove pri sličnom vremenu.",
            "Koordinator bira lokacije za proveru.",
        ],
        "users",
    )
    txt(43, 693, "Kako se bira lokacija za proveru?", 14, b, "B")
    txt(
        43,
        723,
        "Satni prosek PM₂.₅ poredimo sa istorijskim 90. percentilom za isti",
        15,
        ink,
    )
    txt(43, 746, "grad, mesec i sat. Van kruga od 15 km prikazujemo samo merenja.", 15, ink)
    txt(
        43,
        780,
        "Spark Structured Streaming čuva stanje na HDFS-u radi nastavka posle prekida.",
        14,
        muted,
    )
    rect(42, 808, 1356, 1, "#C4D3DA")
    arrow([(44, 837), (88, 837)], muted)
    txt(102, 842, "Tok podataka", 13, muted)
    arrow([(268, 837), (312, 837)], muted, True)
    txt(326, 842, "Pokretanje posla", 13, muted)
    for x, role, label, color, fill in [
        (524, "source", "Spoljni izvor", muted, sl),
        (712, "service", "Servis", b, "#EDF4FC"),
        (878, "step", "Korak obrade", g, "#EDF7F1"),
        (1080, "store", "Skladište ili baza podataka", v, "#F5F0F9"),
    ]:
        rect(x, 826, 34, 22, fill, color, 9 if role == "service" else 0)
        if role == "store":
            rect(x + 4, 830, 26, 14, None, color)
        txt(x + 44, 842, label, 13, color, "B")
    c.save()
