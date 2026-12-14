import diagram as d
from diagram import g, init, ink, muted, rect, txt, v
from reportlab.lib.utils import simpleSplit

init(
    "Sesije_Projektovanja",
    (620, 865),
    "Sesije projektovanja • Kvalitet vazduha u Srbiji i Austriji",
)


def para(x, y, t, w, size=11, color=ink, face="R", step=15):
    for l in simpleSplit(t, face, size, w):
        txt(x, y, l, size, color, face, maxw=w + 0.1)
        y += step
    return y


def header(n, title, label, lead):
    txt(
        38,
        35,
        "ASVSP    /    KT2      •      ILIJA KALINIĆ     E9 7/2023",
        9,
        muted,
        "B",
    )
    txt(582, 35, label, 9, g, "B", "right")
    txt(38, 78, title, 24, ink, "B", maxw=550)
    para(38, 105, lead, 544, 11.5, muted, step=16)
    rect(38, 817, 544, 1, "#CDDAE0")
    txt(38, 838, "Analiza i praćenje kvaliteta vazduha u Srbiji i Austriji", 9, muted)
    txt(582, 838, str(n) + "   /   6", 9, muted, "B", "right")


def table(n, title, lead, rows, note, tag="UPITNIK", decision=False):
    header(n, title, tag, lead)
    y = 150
    rect(38, y, 544, 28, "#EAF2F5", None, 4)
    txt(
        49,
        y + 18,
        "ODLUKA I RAZLOG" if decision else "PITANJE I ODGOVOR",
        9.5,
        ink,
        "B",
    )
    txt(
        333,
        y + 18,
        "VEZA SA UPITNIKOM" if decision else "POSLEDICA PO ARHITEKTURU",
        9.5,
        ink,
        "B",
    )
    y += 28
    heights = []
    for code, q, a, r in rows:
        heights.append(
            max(
                len(simpleSplit(q, "B", 11, 494)) * 15
                + max(
                    len(simpleSplit(a, "R", 10.7, 263)),
                    len(simpleSplit(r, "R", 10.7, 238)),
                )
                * 14.6
                + 19,
                63,
            )
        )
    extra = (737 - y - sum(heights)) / len(rows)
    print(n, "space", extra)
    for (code, q, a, r), h in zip(rows, heights):
        y0 = y
        txt(48, y + 17, code, 10.8, g if n < 5 else v, "B")
        y = para(84, y + 17, q, 494, 11, ink, "B")
        end = max(
            para(49, y + 3, a, 263, 10.7, ink, step=14.6),
            para(333, y + 3, r, 238, 10.7, muted, step=14.6),
        )
        y = y0 + h + extra
        if end - 10 > y:
            print("overflow", code, end, y)
        rect(38, y, 544, 0.7, "#C9D9DF")
    rect(38, 749, 544, 55, "#EEF6F1", None, 5)
    if para(49, 767, note, 517, 10.3, g, step=14) > 819:
        print("long note")
    d.c.showPage()


table(
    1,
    "Okvir projekta",
    "Analitičar priprema izveštaj o česticama PM₁₀ i PM₂.₅. Koordinator tokom smene bira lokacije za proveru u Srbiji i Austriji.",
    [
        (
            "A1",
            "Da li je potreban oblak?",
            "Sistem se pokreće na jednom računaru. Internet je potreban za preuzimanje javnih podataka i instalaciju.",
            "Servisi dele lokalnu mrežu. Skladište ostaje na računaru, a izveštaji su dostupni u pregledaču.",
        ),
        (
            "A2",
            "Da li gradimo novi sistem ili prenosimo postojeći?",
            "Sistem je nov. Iz KT1 postoje spisak datoteka i skripta za snimanje očitavanja sa senzora.",
            "Zadržavamo izvorne formate i popis datoteka. Za neprekidno praćenje dodajemo trajnu evidenciju primljenih ID-jeva.",
        ),
        (
            "A3",
            "Koja znanja su potrebna za realizaciju?",
            "Na projektu radi jedan student. Na vežbama se koriste Python, SQL, kontejneri i obrada podataka u više particija.",
            "Za istorijske podatke i tok biramo isti programski jezik i isti sistem obrade.",
        ),
        (
            "A4",
            "Koliki je budžet?",
            "Za studentski projekat polazim od toga da nema budžeta za licence i iznajmljivanje infrastrukture.",
            "Koristimo javne izvore i postojeći računar. Za odbranu je dovoljna po jedna instanca svakog servisa.",
        ),
        (
            "A5",
            "Koji je rok i šta mora biti spremno?",
            "Predaja KT2 je 19. decembra 2026. do 07:00. Potrebni su dorađena KT1 prezentacija, dijagram i upitnik sa obrazloženjima.",
            "Za odbranu pripremamo pokretanje kontejnera i primer od ulaznih datoteka do odgovora B01. Preostale analize pripadaju KT3.",
        ),
        (
            "A6",
            "Da li su prihvatljivi spoljni alati i probne verzije?",
            "Alati otvorenog koda su prihvatljivi. Nijedna analiza ne zavisi od funkcije dostupne samo u probnoj verziji.",
            "Verzije slika i biblioteka navodimo u projektu. Odbrana ne zahteva nalog kod dobavljača usluge.",
        ),
    ],
    "Upitnik prati predavanje 01, Uvod u ASVSP, slajdove 110 do 116. Odgovori opisuju projekat i radne pretpostavke. Odluke D1 do D9 nalaze se u dodatku na stranama 5 i 6.",
    "UPITNIK    /    1 OD 4",
)
table(
    2,
    "Podaci i ritam pristizanja",
    "Primarni skup je cela arhiva EEA E1a za oba polutanta. Period 2024. i 2025. koristimo za vremenska poređenja između gradova i za istorijske profile.",
    [
        (
            "B1",
            "Da li su svi podaci tabelarni?",
            "EEA čuva merenja u Parquet datotekama. NASA POWER daje satne nizove u JSON-u. Sensor.Community šalje JSON sa promenljivom listom očitavanja.",
            "Jezero čuva podatke iz sva tri izvora. U zoni transformacija izjednačavamo jedinice i vreme, a vrednosti senzora izdvajamo po oznaci.",
        ),
        (
            "B2",
            "Koliko prostora traži istorija?",
            "EEA ima 401 datoteku, 19 963 427 redova i 341,6 MB. Srbija sama daje 12,0 MB za PM. NASA POWER za šest gradova dodaje oko 7,7 MB.",
            "Zadržavamo Austriju za poređenje sa Srbijom. Uslov od preko 300 MB ispunjava sama EEA arhiva. Sirove i izvedene podatke čuvamo odvojeno.",
        ),
        (
            "B3",
            "Kako podaci pristižu u toku rada?",
            "API čitamo na 60 s. Nove zapise emitujemo u grupama na 20 s dok ih ima. U noćnom uzorku razmak između PM merenja po lokaciji bio je tipično 146 s.",
            "Odvajamo preuzimanje, slanje i obradu. Jednominutni interval obrade može da protekne bez novog merenja sa pojedine lokacije.",
        ),
        (
            "B4",
            "Koliko podataka pristiže dnevno?",
            "Za 12 h i 41 min imamo 85 877 zapisa iz Srbije i 129 129 iz Austrije. Ukupno 103,6 MB daje procenu od 196 MB dnevno.",
            "Za sedam dana toka računamo oko 1,37 GB pre dodatnih kopija i rezultata. Arhivu EEA preuzimamo jednom.",
        ),
        (
            "B5",
            "Gde su izvori, a gde se podaci obrađuju?",
            "Sva tri izvora su dostupna preko javnih HTTPS servisa. Izračunavanja se izvršavaju lokalno.",
            "Čuvamo ulazne datoteke. Mesečni izveštaj može se ponoviti i kada servis za preuzimanje nije dostupan.",
        ),
        (
            "B6",
            "Šta može otežati prenos podataka?",
            "Preuzimanje više stotina datoteka može da se prekine. Uzastopni odgovori senzorskog API-ja sadrže iste zapise.",
            "Preuzimanje se nastavlja od datoteka koje nedostaju. Razlikujemo ID merenja, ID senzora i ID lokacije. Samo prvi služi za uklanjanje duplikata.",
        ),
    ],
    "Procena dnevnog obima zavisi od broja aktivnih senzora. Izmerene veličine koristimo u decimalnim MB. Broj datoteka EEA odgovara broju oznaka Samplingpoint, a ne broju fizičkih stanica.",
    "UPITNIK    /    2 OD 4",
)
table(
    3,
    "Kako korisnici čitaju rezultate",
    "Analitičar poredi parove gradova po mesecima. Koordinator proverava poslednji sat sa dovoljno merenja, a za brze promene koristi kraće prozore.",
    [
        (
            "C1",
            "Da li su potrebne kontrolne table ili direktni upiti?",
            "Korisnici žele gotov pregled po gradu i lokaciji. Direktni upiti služe autoru za proveru rezultata na odbrani.",
            "Izveštaji čitaju male tabele s rezultatima. Originalne datoteke ostaju dostupne za proveru računanja.",
        ),
        (
            "C2",
            "Koje obrade su paketne, a koje interaktivne?",
            "Pitanja B01 do B10 zahtevaju istoriju. R01 do R05 koriste nova očitavanja. Za R01 i R03 treba i istorijski profil.",
            "Unapred računamo 90. percentil PM₂.₅ po gradu, mesecu i lokalnom satu. Obrada toka ga čita kao malu referentnu tabelu.",
        ),
        (
            "C3",
            "Koliko brzo korisnik mora da vidi promenu?",
            "Nema ugovorenog roka odziva. Za koordinatora je cilj osvežavanje jednom u minutu. Analitičar može sačekati završetak paketne obrade.",
            "Sat određujemo po vremenu merenja. Nepotpun tekući sat ostaje vidljiv, ali ga izostavljamo iz rangiranja odstupanja.",
        ),
        (
            "C4",
            "Da li je potrebno predviđanje ili mašinsko učenje?",
            "Pitanja traže poređenje izmerenih vrednosti, trajanje pojava i otkrivanje prekida. Ne prognoziramo koncentracije.",
            "Dovoljni su spajanje, percentili, rangiranje, pomeranje redova i agregacije po vremenskim prozorima.",
        ),
        (
            "C5",
            "Koliko korisnika pristupa sistemu istovremeno?",
            "Za demonstraciju su očekivana dva korisnika. Nema zahteva za velikim brojem istovremenih pristupa.",
            "Jedna baza i jedna kontrolna tabla pokrivaju ovaj obim. Nema posebnih kopija baze za čitanje.",
        ),
        (
            "C6",
            "Koja znanja imaju korisnici i šta mogu sami da menjaju?",
            "Korisnici tumače merenja, bez potrebe da pišu SQL. Uz svaku vrednost treba da vide jedinicu, period i potpunost podataka.",
            "Prikazujemo broj sati ili očitavanja i odvajamo nedostajuće vrednosti od nule. Korisnički prikaz ima pravo čitanja rezultata.",
        ),
    ],
    "Za KT3 su predviđeni prikaz mesečnih razlika između gradova za B01, raspodela trajanja epizoda B06 i prikaz odnosa PM₂.₅ i PM₁₀ po vlažnosti B08. KT2 prikazuje tabele sa proverljivim vrednostima.",
    "UPITNIK    /    3 OD 4",
)
table(
    4,
    "Ograničenja i rizici",
    "Najviše utiču obim primarnog skupa, različit ritam izvora i zahtev da trenutna merenja dobiju istorijski kontekst. Ove odluke slede iz odgovora B2, B3 i C2.",
    [
        (
            "E1",
            "Kako se sistem oporavlja posle otkaza?",
            "Nisu propisani ciljevi za vreme oporavka ni prihvatljiv gubitak podataka. Projekat se izvodi na jednom računaru.",
            "Čuvamo radno stanje i ulaz na trajnom disku. Ponovljen upis ažurira isti rezultat. Otkaz celog diska zahteva ponovno preuzimanje i može dovesti do gubitka toka.",
        ),
        (
            "E2",
            "Da li je potreban rad 24 sata dnevno?",
            "Za studentsku odbranu dovoljan je rad tokom demonstracije. Tok može biti zaustavljen između proba.",
            "Posle ponovnog pokretanja čitamo sačuvane poruke. Tokom dužeg prekida propuštena očitavanja mogu nestati iz petominutnog odgovora API-ja.",
        ),
        (
            "E3",
            "Postoje li ograničenja pristupa i mesta čuvanja?",
            "Koristimo javne podatke. Za poređenje nam trebaju približne koordinate senzora. Imena vlasnika i kućne adrese nam nisu potrebni.",
            "U prikazu ostaju ID lokacije i područje. Servisi komuniciraju u zasebnoj mreži. Kontrolna tabla i pregled jezera dostupni su na lokalnom računaru.",
        ),
        (
            "E4",
            "Kako se usaglašavaju šifarnici?",
            "Oznaka mernog mesta EEA i ID građanskog senzora pripadaju različitim mrežama. Raspoloživa je proverena veza za odabrane gradove.",
            "Vodimo dve male tabele za merna mesta i centre gradova. Spajamo profile po gradu i vremenu. Senzorima izvan područja ostavljamo praznu referencu.",
        ),
        (
            "E5",
            "Šta danas najviše ugrožava tačnost i brzinu?",
            "Nedostaju pojedina merenja. Satne oznake EEA koriste stalni UTC+1. Građanski senzori rade različitim ritmom. Male datoteke se brzo gomilaju.",
            "Za spajanje koristimo UTC i proveru pokrivenosti. Čuvamo grupu očitavanja po poruci. Za višemesečni rad treba objediniti male datoteke po danu.",
        ),
    ],
    "Otvorena pitanja za KT3. Sa asistentom proveriti izbor analitičkih pragova i period čuvanja toka. Sa koordinatorom proveriti da li područje poluprečnika 15 km odgovara potrebama praćenja.",
    "UPITNIK    /    4 OD 4",
)
table(
    5,
    "Od ulaznih datoteka do izveštaja",
    "Dodatak povezuje oznake sa dijagrama sa odgovorima iz upitnika. Paketni deo priprema mesečni izveštaj i istorijski profil koji koristi obrada toka.",
    [
        (
            "D1",
            "Docker Compose na jednom računaru",
            "Compose pokreće servise u zasebnoj mreži. Proverava spremnost zavisnosti i daje trajne diskove jezeru, bazi, redu poruka i sakupljaču.",
            "A1, A3, A4, A5, A6, C5, E1. Na odbrani treba ponoviti pokretanje bez ručnog podešavanja svakog servisa. Jedan računar ograničava dostupnost i kapacitet.",
        ),
        (
            "D2",
            "HDFS sa tri zone",
            "NameNode vodi evidenciju datoteka, a DataNode čuva blokove. Posao lake-init priprema direktorijume. Raw čuva izvor, Silver očišćena merenja, Curated rezultate. Stanje obrade toka je odvojeno.",
            "B1, B2, B4, B5, E1, E5. Izvorni JSON i Parquet treba ponovo čitati pri promeni analize. Jedan DataNode ima jednu kopiju podataka. Trajni disk omogućava restart, bez zaštite od kvara diska.",
        ),
        (
            "D3",
            "Apache Airflow određuje redosled poslova",
            "DAG air_quality najpre učitava 401 datoteku EEA i šest nizova NASA POWER (ingest_raw). Zatim pokreće Spark (build_reports) i proverava rezultate (verify_reports).",
            "A2, A3, B5, B6, C2. Airflow na jednom računaru čuva istoriju izvršavanja u SQLite-u. Ponavlja neuspešan korak. Prva obrada toka čeka potvrdu da je profil spreman.",
        ),
        (
            "D4",
            "Spark SQL za paralelnu obradu i vremenske prozore",
            "Dve lokalne izvršne niti obrađuju particije. EEA vreme prevodimo u UTC. Za svaki grad i sat računamo medijane PM i dodajemo temperaturu, vlažnost, vetar i padavine iz reanalize MERRA-2.",
            "B1, B2, C2, C4, E4, E5. B01 uparuje gradove iz dve zemlje u istom satu uz razlike do 2 °C i 1 m/s. Računamo srednju razliku za mesece sa bar 24 para sati.",
        ),
    ],
    "Primer provere. Za Beograd je u januaru 2024. bilo 680 upotrebljivih sati. Prosek PM₂.₅ iznosio je 35,1 µg/m³. U februaru je prosek za 694 sata iznosio 31,3 µg/m³.",
    "DODATAK    /    1 OD 2",
    True,
)
table(
    6,
    "Od senzora do kontrolne table",
    "Tok pokriva obe zemlje. Dok se istorija obrađuje, poruke sa senzora mogu da se prikupljaju i čuvaju. Poređenje počinje kada je istorijska tabela spremna.",
    [
        (
            "D5",
            "Python i SQLite pamte primljena merenja",
            "Producer čita API za RS i AT jednom u minutu. SQLite pamti jedinstveni ID i čuva neposlate zapise. Kada ih ima, sakupljač ih šalje u tri grupe na 20 s.",
            "A2, B3, B6, E2. Petominutni odgovori se preklapaju. Isti ID ubrajamo jednom. Ritam slanja grupa ne određuje koliko često fizički senzor meri.",
        ),
        (
            "D6",
            "Kafka i potrošač archive razdvajaju prijem i upis",
            "Jedan broker čuva poruke teme sc.rs-at tokom 24 sata. Potrošač upisuje svaku grupu u HDFS kao JSONL i tek onda potvrđuje poziciju u temi.",
            "B3, B4, B6, E1, E2. Posle kratkog prekida potrošač može da nastavi. Ponovljena poruka ima isto ime datoteke pa se već sačuvana grupa preskače.",
        ),
        (
            "D7",
            "Spark Structured Streaming pridružuje istorijski profil",
            "Svakog minuta obrađuje nove datoteke prema vremenu merenja. U satnom prozoru računa PM za lokaciju. Na HDFS čuva stanje i napredak. Dozvoljeno kašnjenje je deset minuta.",
            "B3, C2, C3, E4, E5. R01 i R03 koriste P90 za grad u istoj zemlji do 15 km od lokacije, za isti mesec i lokalni sat. Tražimo 30 sati iz 2024–2025. Zadržavamo lokacije bez profila.",
        ),
        (
            "D8",
            "PostgreSQL čuva rezultate za prikaz",
            "Tabela comparison čuva mesečne razlike za par gradova, a monthly proseke po gradu. U tabeli live ključ čine zemlja, lokacija i sat u UTC.",
            "C1, C3, C5, E1. Kontrolna tabla brzo čita gotove rezultate. Primarni ključ sprečava da ponovni upis posle prekida udvostruči redove.",
        ),
        (
            "D9",
            "Grafana prikazuje mesečne i tekuće rezultate",
            "Analitičar vidi razlike PM₁₀ i PM₂.₅ i broj uparenih sati. Koordinator vidi zemlju, lokaciju, očitavanja i istorijski P90. Grafana koristi nalog sa pravom čitanja.",
            "C1, C3, C6, E3. Za uporediv sat tražimo merenje u svakoj od četiri četvrtine sata. Razliku prikazujemo tek deset minuta po završetku sata i samo ako postoji referenca.",
        ),
    ],
    "Za R03 pratimo udeo lokacija iznad P90 u dva uzastopna sata po gradu. P90 je prag za pregled merenja. Različiti instrumenti i prostorni obuhvat ograničavaju tumačenje razlike.",
    "DODATAK    /    2 OD 2",
    True,
)
d.c.save()
