# Pitanja posle KT1

## Šta se promenilo

Primarni skup ostaje EEA E1a za PM₁₀ i PM₂.₅ u Srbiji i Austriji. U delu za Srbiju ima 12 016 360 bajtova. Čak i svih 179 datoteka koje je EEA vratio za Srbiju bez filtera polutanta ima ukupno 120 206 476 bajtova prema HTTP zaglavljima od 14. decembra 2026. Austrija omogućava poređenje sa drugim mernim mrežama za ista dva polutanta i isti period.

[NASA POWER](https://power.larc.nasa.gov/docs/services/api/temporal/hourly/) daje satne procene iz reanalize MERRA-2 za koordinate šest gradova. Temperatura na 2 m (`T2M`, °C) i vetar na 10 m (`WS10M`, m/s) određuju koje sate poredimo u B01. Relativna vlažnost na 2 m (`RH2M`, %) ulazi u B05 i B08, a korigovane padavine (`PRECTOTCORR`, mm/h) u B09. Smer vetra na 10 m (`WD10M`, stepeni) omogućava podelu sati u B05 po strani sveta iz koje vetar duva. Za tišinu ne određujemo smer. Površinski pritisak (`PS`, kPa) koristimo za promenu u odnosu na prethodna tri sata istog grada u B06. Razliku računamo samo kada postoje obe vrednosti. To su dodatni opisi postojećih rezultata za KT3. Procena važi za ćeliju modela. Lokalni pljusak kod jedne stanice može ostati nezabeležen.

[EEA metapodaci](https://ereporting.blob.core.windows.net/downloadservice/metadata.csv) imaju 25 kolona. U [izvodu](../config/stations.csv) povezujemo `Countrycode` i `SamplingPoint` sa ključem merenja. Od 401 oznake pronašli smo sedam potpunih poklapanja ključa. Za RS0009A nedostaju šifra i tip područja, a visina je označena sa −999. Preostalih šest ima šifru stanice, nadmorsku visinu i oznaku urbanog područja. Sva poklapanja su iz Srbije i odnose se na PM₁₀. Kod ostalih oznaka ta tri polja ostaju prazna. Ovaj izvod ne potvrđuje istorijske promene klasifikacije niti omogućava poređenje saobraćajnih i pozadinskih stanica.

## Šta tačno poredimo

- Za mrežne analize koristimo oznaku `Samplingpoint` i polutant. Dve oznake na istoj stanici mogu označavati različite polutante. Ne izvodimo austrijsku šifru fizičke stanice iz naziva datoteke.
- Za gradske analize uzimamo podskup sa poznatim gradom. Za Srbiju su odabrane [stanice](https://samoeko.com/en/air/stations) Beograd Mostar (RS0028A), Novi Sad Rumenačka (RS0029A), Niš IZJZ (RS0030A) i Niš OŠ Sveti Sava (RS0033A). Za Austriju je korišćen [EEA servis](https://eeadmz1-downloads-api-appservice.azurewebsites.net/swagger/index.html), zahtev `POST /ParquetFile/urls`, posebno za Wien, Graz i Linz, zemlja AT, dataset 2, PM10 i PM2.5, satne vrednosti 2024. i 2025. Čuvamo tačne adrese u [popisu](../config/eea.csv). Veza sa gradom ne zavisi od raspoloživosti portala za metapodatke na dan odbrane.
- Za svaki sat i polutant računamo približnu medijanu dostupnih mernih mesta u gradu. Sat je jedinica posmatranja. Više mernih mesta u Beču ne daje tom gradu veću težinu u proseku kroz vreme. Ovaj izbor ne predstavlja izloženost celog stanovništva.
- EEA označava sat stalnim pomakom UTC+1. Za spajanje oduzimamo jedan sat. Za dan, mesec i sat u danu koristimo lokalno vreme sa letnjim računanjem. Ključ pojedinačnog sata ostaje UTC. Na primer, 1. januara 2024. u 00 h po EEA spajamo sat koji počinje 31. decembra u 23 h UTC. Od NASA POWER tražimo UTC i za svih šest veličina koristimo ključ `2023123123`. Proveravamo da su svih 17 544 sata po gradu dostupna za 2024. i 2025. Iz odgovora za 731 dan i dodatni dan na početku uzimamo samo potrebne sate.
- Za ulaz u Silver tražimo `AggType=hour`, `Unit=ug.m-3`, `Validity=1`, `Verification=1` i koncentraciju koja nije prazna. Ova polja su kontrole kvaliteta. Analitičke kategorije su zemlja, grad, polutant, sezona, deo dana i vremenski uslovi.
- Za senzore na otvorenom u Srbiji i Austriji koristimo ID lokacije, a za uklanjanje ponavljanja ID zapisa. Preko približnih koordinata biramo centar grada u istoj zemlji na udaljenosti do 15 km. Pratimo i ostale lokacije, bez gradskog P90. Spoj je sa gradskim profilom, bez pretpostavke da se instrumenti nalaze na istoj adresi ili da imaju jednaku preciznost.

## Analitičar za kvalitet vazduha

B01 je izveden u KT2. Preostali redovi definišu postupak za KT3. Brojčani pragovi su radni kriterijumi za analizu, bez regulatornog značenja.

| ID | Šta se utvrđuje | Obračun i rezultat |
| --- | --- | --- |
| B01 | Kolike su razlike u PM₁₀ i PM₂.₅ između gradova iz Srbije i Austrije pri sličnom vremenu? | Za svaki par gradova uzeti iste UTC sate sa oba polutanta na obe strane. Dozvoljene razlike su do 2 °C i do 1 m/s. Za mesec sa bar 24 takva sata izračunati srednju razliku za oba polutanta (RS − AT), srednje PM₂.₅ po gradu i broj uparenih sati. |
| B02 | Gde je međugodišnja promena najveća? | Za isto merno mesto upariti iste mesece 2024. i 2025. Tražiti 75% očekivanih sati u oba meseca. Rangirati prosečnu promenu PM₂.₅ na mestima sa bar devet parova meseci. |
| B03 | Kada je razlika radnog dana i vikenda najveća? | Za grad, sezonu i grupu brzine vetra porediti lokalne sate od ponedeljka do petka sa subotom i nedeljom. Izdvojiti sat najveće apsolutne razlike PM₁₀ i smer razlike. |
| B04 | Gde visoke vrednosti traju mesecima? | Za svaki mesec i zemlju rangirati mesta sa 75% sati po PM₂.₅. Tražiti najmanje četiri mesta. PERCENT_RANK ≥ 0,75 i razmak od tačno jednog meseca izdvajaju nizove od bar tri meseca. |
| B05 | Kolika je razlika pri slabom i jačem vetru? | Za hladne sate ispod 10 °C porediti medijane PM₂.₅ pri vetru ispod 2 m/s i od 2 m/s naviše. Upariti isti grad, sezonu i temperaturni opseg od 5 °C. Razdvojiti sate prema pragu vlažnosti od 85%. Prikazati broj sati po grupi. |
| B06 | Koliko traju epizode i koliko je visok vrh? | Nad gradskim PM₁₀ računati prosek prethodna 24 sata uz najmanje 18 validnih sati. Uzastopni sati iznad gradskog P90 tih proseka čine epizodu. Prekid završava niz. Prikazati trajanje, vrh i prosečan vetar. |
| B07 | Da li je pojava istovremena na većem delu mreže? | Po zemlji i satu računati udeo aktivnih mesta iznad sopstvenog P90 satnih PM₁₀. Uključiti mesta sa 75% sati u periodu. Ako je aktivno bar 60% tih mesta, meriti trajanje nizova sa udelom od bar 50%. |
| B08 | Kako se odnos čestica menja sa vlažnošću? | Deliti gradske medijane PM₂.₅ i PM₁₀ za isti sat kada je PM₁₀ pozitivan. Po sezoni i opsegu vlažnosti prikazati medijanu, kvartile i broj parova. To je odnos gradskih pokazatelja. |
| B09 | Kako se PM₁₀ menja posle početka padavina? | Posle tri sata sa manje od 0,1 mm/h naći prvi sa bar 0,1 mm/h. Uporediti prosek PM₁₀ prethodna tri sata sa prosekom prva tri sata od početka padavina. Oduzeti medijanu takve promene za šest suvih sati u istom gradu, mesecu i delu dana. Tražiti svih šest sati. |
| B10 | Kada su istovremeno visoki i PM₁₀ i PM₂.₅? | Za svaki grad izračunati P90 za svaki polutant u periodu 2024–2025. Među satima sa oba merenja izdvojiti one iznad oba praga, samo jednog ili nijednog. Prikazati broj i udeo sati po gradu, sezoni i grupi brzine vetra. |

Za B01 dobijamo 195 od 216 mogućih mesečnih poređenja (9 parova × 24 meseca). Za 20 kombinacija postoji manje od 24 uparena sata, a za jednu nema nijednog. U januaru 2024. Beograd i Beč imaju 102 uporediva sata. Proseci PM₂.₅ su 36,45 i 13,58 µg/m³. Razlika od +22,87 µg/m³ važi za te sate. Za sve sate sa oba polutanta u Beogradu prosek je 35,13 µg/m³.

Za B03, B05 i B10 prag između slabijeg i jačeg vetra je 2 m/s. Za B08 koristimo raspone ispod 60%, od 60% do ispod 85% i od 85% naviše. Za B09 dan delimo na četiri perioda od po šest sati. Sezone su decembar–februar, mart–maj, jun–avgust i septembar–novembar.

## Koordinator monitoringa

[Sensor.Community](https://data.sensor.community/airrohr/v1/filter/country=RS,AT) vraća podatke iz obe zemlje. KT2 obuhvata prikupljanje i arhiviranje, satne prozore, broj popunjenih četvrtina sata i poređenje sa P90. Za R02–R05 slede dodatne transformacije u KT3. Za prozor od 15 minuta tražimo bar jedno očitavanje u svakom intervalu od pet minuta. U R05 isto pravilo važi za parove.

Od 29. do 30. novembra 2026. snimljeno je 85 877 zapisa iz Srbije i 129 129 iz Austrije. Medijana razmaka između uzastopnih različitih vremena merenja čestica na istoj lokaciji bila je 146 s u obe zemlje. Unutar šest područja bar jedan sat sa sve četiri četvrtine imalo je 27 spoljnih lokacija u Srbiji i 101 u Austriji. Brojevi zavise od aktivnosti senzora.

| ID | Odluka koordinatora | Obračun i rezultat |
| --- | --- | --- |
| R01 | Koju lokaciju prvo proveriti? | Rangirati razliku satnog proseka PM₂.₅ i istorijskog P90 iste zemlje, grada, meseca i lokalnog sata. Referenca traži 30 istorijskih sati. Za poređenje tražimo sve četiri četvrtine sata i čekamo deset minuta po završetku. Ostale lokacije prikazati bez razlike. |
| R02 | Gde se primećuje brz rast? | Rangirati pozitivnu razliku dva susedna proseka PM₂.₅ od po 15 minuta, uz potvrdu da je poslednjih pet minuta iznad prethodnih pet. Izračunati svakog minuta. |
| R03 | U kojim gradovima povišene vrednosti traju bar dva sata? | Za dva uzastopna završena sata uzeti iste lokacije koje ispunjavaju uslove R01 u oba sata, bar tri po gradu. Za svaki sat izračunati udeo iznad odgovarajućeg P90. Izdvojiti gradove sa najmanje 50% u oba sata, broj lokacija i promenu udela u procentnim poenima. |
| R04 | Da li treba proveriti senzor ili izvor? | Od aktivnih lokacija u svakoj zemlji iz prethodna 24 sata izdvojiti one bez PM u dva uzastopna prozora od 15 minuta. Porediti sa uspehom čitanja API-ja i prijemom sa drugih lokacija. Za KT3 sačuvati ishod svakog čitanja uz vreme, sada vidljiv u dnevniku. |
| R05 | Da li porast prati visoka vlažnost? | Za svako merenje PM₂.₅ birati najbližu vlažnost u okviru ±120 s na istoj lokaciji. Pri jednakom razmaku birati raniji zapis. Porediti susedne prozore od 15 minuta i označiti rast uz medijanu vlažnosti bar 85%. Prikazati i broj uparenih očitavanja. |

Za B06 i B07 beležimo prekide čim očekivani sat nedostaje. Za R01 i R03 vrednosti ispod P90 ostaju u imeniocu. Ni istorijski percentil ni očitavanje građanskog senzora sami po sebi ne dokazuju prekoračenje zakonske granice.
