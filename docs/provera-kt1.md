# Provera pitanja i arhitekture za odbranu

Ovo su beleške za pripremu. Za predaju po novim pravilima koriste se tri PDF dokumenta u direktorijumu `predaja`.

## Kako su izabrana pitanja

Upitnik za projektovanje i korisnička pitanja imaju različite svrhe. Na slajdovima 111–114 predavanja „Uvod u ASVSP“ postoje 23 pitanja o projektu, podacima, upotrebi i ograničenjima. U [popunjenom upitniku](pdf/sesije.txt) svako je prilagođeno ovom sistemu. Slajd 116 traži da iz odgovora izvedemo posledice po arhitekturu. Zato dodatak objašnjava devet odluka. Odgovori su zasnovani na specifikaciji, stvarnim podacima i uslovima studentske demonstracije. Procene budžeta i broja korisnika nisu rezultati intervjua.

Korisnička pitanja su nastala iz dve odluke. Analitičar mora da odabere poređenja za mesečni izveštaj i objasni zašto su uporediva. Koordinator mora da odredi koju lokaciju prvo da proveri i koliko može da veruje rezultatu. Izbor se oslanja na primedbe sa prve odbrane. Temperatura i vetar određuju koje sate ima smisla upariti. Vlažnost i padavine omogućavaju druga poređenja. Istorijska raspodela daje kontekst novom očitavanju. Svako pitanje ima svoj rezultat i jedinicu posmatranja.

## Šta je provereno

Za istorijske primere korišćene su 2024. i 2025. godina. Zabeležene su 104 923 kombinacije grada i sata sa najmanje jednim polutantom i vremenskim podacima. Oba polutanta su izmerena u 103 673 slučaja. U mrežnim analizama svako merno mesto se posmatra zasebno. Za gradske primere koristimo medijanu dostupnih mernih mesta za isti grad, polutant i sat.

Primeri su izračunati nezavisno u DuckDB-u i Pythonu, prema [pravilima analiza](analize.md). Za medijanu gradskih merenja i percentile korišćen je diskretni kvantil. Spark koristi približne percentile. Navedeni primeri služe za proveru izvodljivosti. U aplikaciji trenutno rade mesečno poređenje gradova i satno poređenje lokacija sa istorijskim profilom. Ostale analize su plan za završnu odbranu.

## Analitičar za kvalitet vazduha

Kolika je razlika između gradova pri sličnom vremenu?

Za 195 od 216 kombinacija para gradova i meseca ima bar 24 uporediva sata. U januaru 2024. Beograd i Beč imaju 102 sata sa oba polutanta i razlikama do 2 °C i 1 m/s. Prosek PM₂.₅ iznosi 36,45 naspram 13,58 µg/m³. Razlika je +22,87 µg/m³ za PM₂.₅ i +26,34 µg/m³ za PM₁₀. Rezultat važi za izabrane sate i merna mesta.

Gde je promena PM₂.₅ između 2024. i 2025. najveća?

Uslov od devet uparenih meseci sa bar 75% očekivanih sati ispunjava 11 mernih mesta u Srbiji i 58 u Austriji. Najveća apsolutna promena u Srbiji je pad od 5,88 µg/m³ na mernom mestu RS/SPO-RS0030A_06001_100. U Austriji je najveći pad 2,89 µg/m³ na AT/SPO.06.197.65540.6001.1. Svaki par meseci ima jednaku težinu.

U kom satu se radni dan i vikend najviše razlikuju?

U Beogradu, zimi, pri vetru ispod 2 m/s najveća razlika PM₁₀ javlja se u 11 časova. Radnim danima je prosek 73,55 µg/m³ za 28 sati, vikendom 34,86 µg/m³ za osam sati. Mala vikend grupa pokazuje zašto uz razliku treba prikazati i broj sati. Pre rangiranja za završnu odbranu treba odrediti minimalnu veličinu obe grupe.

Koja merna mesta ostaju u gornjoj četvrtini po PM₂.₅ najmanje tri meseca?

Pri mesečnoj pokrivenosti od najmanje 75% takav niz imaju četiri merna mesta u Srbiji i 32 u Austriji. Najduži nizovi su osam i 17 meseci. Rang se računa unutar zemlje i meseca. Ovo meri trajnost relativnog položaja, dok međugodišnja promena meri razliku u µg/m³.

Kako se PM₂.₅ razlikuje pri slabom i jačem vetru tokom hladnih sati?

U Beogradu, zimi, od 0 do ispod 5 °C i pri vlažnosti ispod 85%, medijana je 40,55 µg/m³ tokom 138 sati sa vetrom ispod 2 m/s. Za 358 sati sa jačim vetrom iznosi 25,40 µg/m³. Razlika u ovoj grupi iznosi 15,15 µg/m³. Poređenje ne dokazuje uzročnost.

Koliko dugo traju epizode povišenog PM₁₀ i koliki je vrh?

Najduži niz u šest gradova zabeležen je u Novom Sadu od 28. avgusta 2024. u 20 časova UTC. Trajao je 215 sati. Najviši klizni 24-časovni prosek iznosio je 83,12 µg/m³. Za svaki prosek traženo je bar 18 validnih sati. Epizoda traje dok je prosek iznad gradskog 90. percentila tih proseka.

Kada je visok PM₁₀ istovremeno zabeležen na većem delu mreže?

U Srbiji je uslov pokrivenosti ispunilo 12 mernih mesta, a u Austriji 118. Zabeleženo je 1 269 sati u Srbiji i 882 u Austriji kada je radilo najmanje 60% tih mesta i bar polovina aktivnih mesta bila iznad svog 90. percentila. To su sati, a broj zasebnih događaja dobija se spajanjem uzastopnih sati. Pri poređenju zemalja treba prikazati i udeo u satima sa dovoljnom pokrivenošću.

Kako se odnos PM₂.₅ i PM₁₀ menja sa vlažnošću?

Zimi u Beogradu medijana odnosa iznosi 0,65 pri vlažnosti ispod 60% (360 sati), a 0,88 pri vlažnosti od najmanje 85% (2 412 sati). U imenilac ulazi samo pozitivan PM₁₀. Odnos gradskih medijana ne predstavlja hemijski sastav uzorka sa jedne stanice.

Kako se PM₁₀ menja posle početka padavina?

U Beogradu je bilo 236 početaka padavina za koje postoje sva merenja i uporediv suv period. Medijana promene, posle oduzimanja tipične promene u suvim uslovima, iznosi −0,83 µg/m³. Upoređena su po tri sata pre i od početka padavina od najmanje 0,1 mm/h. Suvi periodi su iz istog grada, kalendarskog meseca i dela dana.

Kada su istovremeno visoki PM₁₀ i PM₂.₅?

U Beogradu je tokom zime pri slabom vetru bilo 908 sati sa oba merenja. U 309 sati oba polutanta bila su iznad svojih gradskih 90. percentila, u 95 samo jedan, a u 504 nijedan. Ovde se meri zajednička pojava dve visoke vrednosti. Odnos koncentracija iz prethodne analize može biti visok i pri niskim vrednostima oba polutanta.

## Koordinator monitoringa

Primeri se odnose na snimak od 29. do 30. novembra 2026. koji traje 12 sati i 41 minut. Za kratke prozore proverene su četvrtine sata poravnate sa satom. U završnoj verziji brzo povećanje treba računati svakog minuta. Jedna lokacija može učestvovati u više prozora.

Gde satni prosek PM₂.₅ najviše odstupa od istorijskog profila?

Najveće sirovo odstupanje bilo je +977,33 µg/m³ na lokaciji 77936 kod Linca, 30. novembra od ponoći do 1 čas UTC. Svih 25 očitavanja iznosilo je tačno 999,9 µg/m³. Koordinator bi prvo proverio senzor. Za završnu verziju treba posebno označiti duge nizove identičnih ekstremnih vrednosti i odvojiti proveru uređaja od rangiranja zagađenja. Ne brisati izvorne podatke.

Gde PM₂.₅ brzo raste?

Na 360 lokacija postoji bar jedan rast između susednih perioda od po 15 minuta koji potvrđuje i poređenje poslednja dva petominutna proseka. U uzorku je takvih poređenja 4 027. Za prioritet treba rangirati veličinu pozitivne promene u µg/m³. Broj potvrđenih porasta ne predstavlja broj nezavisnih epizoda.

U kojim gradovima povišene vrednosti traju bar dva sata?

Za svih šest gradova postoji po 11 parova uzastopnih sati sa bar tri iste uporedive lokacije. Nijedan grad nije dostigao prag od 50% lokacija iznad istorijskog percentila u oba sata. Za svaki grad treba prikazati udeo u oba sata, broj lokacija i promenu u procentnim poenima, čak i kada nijedan grad ne ispuni uslov za upozorenje.

Koje lokacije su prestale da šalju podatke?

Na 21 lokaciji postoji razmak od bar 30 minuta između dva merenja čestica. To su kandidati za proveru. Snimak je kraći od 24 sata i nema evidenciju svakog poziva servisa. Ne može se utvrditi uzrok prekida. U završnoj verziji čuvati vreme poziva, uspeh, broj novih zapisa po zemlji i poslednje merenje lokacije. Razlikovati kvar izvora, prekid prikupljanja i izostanak merenja na jednoj lokaciji.

Gde se porast PM₂.₅ poklapa sa visokom vlažnošću?

Na 268 lokacija postoji najmanje jedan par susednih 15-minutnih prozora sa dovoljno uparenih očitavanja čestica i vlažnosti. Na 149 lokacija PM₂.₅ je bar jednom porastao dok je medijana vlažnosti u novijem prozoru bila najmanje 85%. Uparivanje koristi istu lokaciju i razmak do 120 sekundi. Iz ovoga se ne može zaključiti da je vlaga izazvala rast.

## Usklađenost sa predmetom

Tehnička specifikacija, strane 1–3, traži najmanje dva nezavisna izvora, primarni skup preko 300 MB, najmanje tri zone jezera, automatizovano učitavanje i kontejnerizaciju. Ceo popis EEA ima 341 567 981 bajt. Arhiva ulazi u Raw, proverena merenja u Silver, a izvedeni rezultati u Curated. Izbor šest gradova važi za vremenska poređenja. Mrežne analize koriste i ostala merna mesta. Senzorski tok nastaje nezavisno od EEA.

Predavanje o arhitekturama, strane 78–81 u PDF-u, opisuje uloge slojeva. Vežbe iz Docker Compose-a i HDFS-a pokrivaju pokretanje servisa i skladište. Vežbe iz Sparka, strane 26–30, pokrivaju pivotiranje, spajanje, agregacije i analitičke prozore. Predavanje o obradi u realnom vremenu, strane 39–42 i 54, razdvaja vreme događaja, kašnjenje i učestalost obrade. U projektu se očitavanja prikupljaju na 60 sekundi, nove grupe šalju na 20 sekundi, a obrada pokreće svakog minuta.

Za drugu kontrolnu tačku zadržao bih postojeće komponente. Za završnu odbranu treba dovršiti preostale transformacije i najmanje tri vizualizacije paketnih rezultata. Predlog su mesečne razlike između gradova, trajanje epizoda i raspodela odnosa čestica po vlažnosti. Ugrađeni analitički prozori služe za rangove, uzastopne mesece i klizne proseke. Za obradu toka treba pokazati spajanje sa istorijom, vremensko grupisanje i upis u bazu. Za završnu odbranu važe i uslovi iz testova. Link ka javnom repozitorijumu sa uputstvom treba dostaviti asistentu pre odbrane.

## Koliko često stižu nova merenja?

Dana 17. decembra 2026. od 20.28 do 20.31 po lokalnom vremenu proverili smo [zajednički izvor za Srbiju i Austriju](https://data.sensor.community/airrohr/v1/filter/country=RS,AT) u razmacima od približno 30 sekundi. Prvi odgovor sadržao je 1 543 različita ID-ja. U narednih sedam odgovora redom smo našli 279, 0, 323, 0, 262, 0 i 336 do tada neviđenih ID-jeva. Brojevi obuhvataju sve vrste senzora. Kratak uzorak pokazuje preklapanje odgovora i ne garantuje učestalost budućih merenja.

Pet minuta je period koji odgovor pokriva. Sakupljač jednom u minutu proverava izvor. SQLite pamti ID-jeve, a sakupljač raspoređuje nove zapise u najviše tri grupe i pokušava slanje na svakih 20 sekundi. Ako nema novih zapisa, nema ni poruke. Čuvamo vreme merenja koje je poslao senzor. Razmak između slanja grupa ne određuje koliko često pojedinačan senzor meri.

## Da li u analizu uključiti polen?

U [objedinjenim podacima SEPA](https://data.gov.rs/sr/datasets/polen-objedinjeni-podatsi-od-2016-godine/) za 2024. i 2025. ambrozija je zabeležena tokom 287 različitih datuma u Beogradu i 192 u Nišu. Brojimo datum ako bar jedna lokacija ima zapis za ambroziju, uključujući izmerenu nulu. Za Novi Sad nema podataka u ovom izvodu. Pokrivenost neujednačenih sezona ograničava poređenje.

Moguće dodatno pitanje za analitičara je da li se u istom gradu i mesecu češće javljaju visoke dnevne vrednosti PM₂.₅ kada je koncentracija polena ambrozije visoka. Za svaki grad i datum prvo bismo sveli lokacije na jednu medijanu polena i izračunali dnevni prosek PM₂.₅ iz najmanje 18 sati. Zatim bismo spojili podatke po gradu i datumu, uz proveru broja dana u obe grupe. Izostanak zapisa nije nulta koncentracija. Na osnovu ovoga ne možemo da zaključimo koliko je ljudi imalo simptome. Polen ostaje van obima projekta.
