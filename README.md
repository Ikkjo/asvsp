# Analiza i praćenje kvaliteta vazduha u Srbiji i Austriji

ASVSP · Ilija Kalinić · E9 7/2023

Analitičar poredi koncentracije PM₁₀ i PM₂.₅ u Srbiji i Austriji. Koordinator prati građanske senzore na otvorenom u obe zemlje i bira lokacije za proveru.

## KT2

- [Dorađena prezentacija KT1](predaja/Prezentacija_KT1.pdf)
- [Dijagram arhitekture](predaja/Dijagram_Arhitekture.pdf)
- [Upitnik i obrazloženja arhitektonskih odluka](predaja/Sesije_Projektovanja.pdf)
- [Priprema za odbranu](docs/odbrana.md) i [pravila za 15 analiza](docs/analize.md)
- [Provera svih 15 pitanja sa primerima iz arhive i noćnog uzorka](docs/provera-kt1.md)

## Pokretanje

Potreban je Docker sa dodatkom Compose koji podržava `start_interval`. Na Linuxu pokrenuti iz korena projekta. Pre prvog pokretanja obezbediti pristup internetu i nekoliko GB slobodnog prostora za slike, arhivu i rezultate.

```bash
bash scripts/kt2.sh up
bash scripts/kt2.sh status
```

Prvo pokretanje može potrajati nekoliko minuta. U [Apache Airflow-u](http://localhost:18080) otvoriti DAG [air_quality](dags/air_quality.py). Pokreće se automatski pri prvoj instalaciji. Na kontrolnoj tabli treba da se vide tri uspešna zadatka.

1. `ingest_raw` preuzima datoteke koje nedostaju i upisuje ih u HDFS.
2. `build_reports` pokreće Spark SQL. Rezultati su u zoni Curated i u PostgreSQL-u.
3. `verify_reports` proverava ulaze i rezultat B01. Nakon uspešne provere upisuje oznaku `/air/curated/_POWER_B01_READY`. Obrada toka čeka tu oznaku pre čitanja istorijskog profila. Prikupljanje i arhiviranje rade i tokom paketne obrade.

[Grafana](http://localhost:13000/d/vazduh/kvalitet-vazduha) prikazuje rezultate, a [NameNode](http://localhost:19870/explorer.html#/air) sadržaj jezera. Posle prvog uspešnog izvršavanja DAG-a sačekati prvu minutnu obradu toka.

```bash
bash scripts/kt2.sh check
bash scripts/kt2.sh demo
bash scripts/kt2.sh down
```

Komanda `check` čeka do 15 minuta na prvu potvrdu iz Airflow-a, zatim proverava rezultate za snimak iz prezentacije. Čita stanje jezera, rezultate B01, ID-jeve u poslednjih devet datoteka i sva tri upita kontrolne table. Očekuje sveža merenja sa istorijskom referencom iz obe zemlje. Komanda `demo` računa B01 iz zone Silver za Beograd i Beč, čak i bez novih očitavanja. Komanda `down` zaustavlja prikupljanje i čuva imenovane volumene.

Airflow 3.3.2 radi u [lokalnom režimu](https://airflow.apache.org/docs/apache-airflow/stable/start.html). Istorija izvršavanja je na trajnom volumenu. Pri ponovnom pokretanju ostaju prethodni rezultati. Za ponavljanje cele obrade pokrenuti `bash scripts/kt2.sh rerun`. Po završetku osvežiti statički profil u toku komandom `docker compose restart stream` ako su se promenili ulazni podaci. U slučaju greške otvoriti dnevnik odgovarajućeg zadatka u Airflow-u ili pokrenuti `docker compose logs --tail 40 airflow producer archive stream`.

Za prikaz potpunog učitavanja na odbrani može se pokrenuti drugi, odvojen projekat. Za ovo je potreban internet. Sačuvani rezultati prvog projekta ostaju dostupni.

```bash
export COMPOSE_PROJECT_NAME=kt2proba HDFS_PORT=19871 GRAFANA_PORT=13001 AIRFLOW_PORT=18081
bash scripts/kt2.sh up
bash scripts/kt2.sh check
bash scripts/kt2.sh down
unset COMPOSE_PROJECT_NAME HDFS_PORT GRAFANA_PORT AIRFLOW_PORT
```

Portovi su vezani za lokalni računar. Airflow daje lokalnim korisnicima administratorski pristup bez prijave. Ovu konfiguraciju treba koristiti samo na ličnom računaru. Lozinke u Compose datoteci namenjene su lokalnoj demonstraciji. Za sopstvene vrednosti postaviti `DB_PASSWORD`, `DASHBOARD_PASSWORD` i `GRAFANA_PASSWORD` pre prvog pokretanja. Grafana koristi PostgreSQL ulogu sa pravom čitanja. HDFS ima jedan DataNode. Nema rezervne kopije na drugom računaru.

## Izvori i tok podataka

1. [EEA E1a](https://www.eea.europa.eu/en/datahub/datahubitem-view/778ef9f5-6293-4846-badd-56a29c70880d) obuhvata 401 Parquet datoteku, 341 567 981 bajt i 19 963 427 redova. [Popis](config/eea.csv) sadrži izvorne adrese i obim pri proveri. Cela arhiva ulazi u Raw. Samo redovi za odabrane gradove imaju vrednost u koloni `city`. Vreme satnih merenja je [stalni UTC+1](https://eeadmz1-downloads-webapp.azurewebsites.net/).
   Za šest mernih mesta [izvod metapodataka](config/stations.csv) sadrži šifru stanice, tip područja i nadmorsku visinu. Ostala merenja ostaju u skupu.
2. [NASA POWER](https://power.larc.nasa.gov/docs/services/api/temporal/hourly/) daje satne procene iz [reanalize MERRA-2](https://power.larc.nasa.gov/docs/methodology/data/sources_meteorology/) za [šest gradova](config/cities.csv). Preuzimamo `T2M`, `RH2M`, `WS10M`, `PRECTOTCORR`, `WD10M` i `PS` u UTC od 31.12.2023. do 31.12.2025. Uparujemo po gradu i UTC satu, pa za izveštaje koristimo 2024. i 2025. po lokalnom vremenu.
3. [Sensor.Community za Srbiju i Austriju](https://data.sensor.community/airrohr/v1/filter/country=RS,AT) vraća JSON. Sakupljač svakog minuta preuzima podatke, pamti ID-jeve u SQLite-u i šalje grupe novih merenja na 20 s u Kafka temu `sc.rs-at`. Potrošač arhivira poruke u HDFS. [Opis API-ja](https://github.com/opendata-stuttgart/meta/wiki/EN-APIs) i [licenca sadržaja](https://opendatacommons.org/licenses/dbcl/1-0/). Ranija skripta `collect_sensor_community.py` služi za nezavisno snimanje uzorka obe zemlje.

| Putanja ili tabela | Sadržaj |
| --- | --- |
| `/air/raw/{eea,power-v2,sensors}` | Izvorni Parquet, JSON i JSONL |
| `/air/silver/points` | Validna verifikovana satna merenja po zemlji |
| `/air/silver/hourly` | Merenja i vremenske prilike po gradu i satu |
| `/air/curated/{comparison,monthly,reference}` | Mesečni rezultati i istorijski P90 |
| `/air/state/pm_hour_rs_at` | Stanje obrade i poslednje obrađene datoteke |
| PostgreSQL `comparison`, `monthly`, `live` | Izveštaj B01 i satni rezultati toka sa referencom |

## Provera rezultata

Za B01 poredimo gradove u istom UTC satu uz razliku do 2 °C i 1 m/s. Tražimo oba polutanta i bar 24 uparena sata po mesecu. Rezultat je 195 mesečnih poređenja. Za Beograd i Beč u januaru 2024. dobijamo 102 sata, razliku od +22,87 µg/m³ za PM₂.₅ i +26,34 µg/m³ za PM₁₀. Smer razlike je Srbija − Austrija.

Za R01 pratimo spoljne senzore u obe zemlje. Referenca je istorijski P90 za zemlju, grad, mesec i lokalni sat. Za lokacije van kruga od 15 km oko odabranih centara prikazujemo samo očitavanja. Za KT3 ostaju B02–B10, R02–R05 i završne vizualizacije.

## Izmena materijala

[Prezentacija u Google Slides](https://docs.google.com/presentation/d/1flD-K23appZZijnZhMamphwJinbZRK5DPt6Tsi9pE0E/edit) izvozi se u `predaja/Prezentacija_KT1.pdf`. [Upitnik u Google dokumentima](https://docs.google.com/document/d/1KWYQZDsqozxO1ysGF9PTI0IxXbDnwFsUPR2EdYHwZx4/edit) i [dijagram u Google Slides](https://docs.google.com/presentation/d/1mcd6STb2R0juD9sAFZaWooBfEFOMhF_xxGG34CvDPUs/edit) mogu se izvesti direktno u PDF. Lokalne kopije nastaju iz [teksta upitnika](docs/pdf/sesije.txt) i skripte za dijagram uz DejaVu Sans i ReportLab. Izmene na Google disku ne prenose se automatski u repozitorijum. Iz korena projekta pokrenuti sledeće komande.

```bash
uv run --with reportlab python docs/pdf/diagram.py
uv run --with reportlab python docs/pdf/sessions.py
```
