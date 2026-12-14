# KT2 • Priprema za odbranu

## Predaja i pokretanje

Za nova pravila na Canvas se prilažu **tri zasebne datoteke** iz direktorijuma `predaja`. Rok je 19. decembra 2026. u 07:00 po vremenu u Srbiji. Prema obaveštenju za stara pravila predaje se dijagram, a na odbrani se pokazuju kontejneri, učitavanje istorijskih podataka i odgovor na jedno paketno pitanje. Ova priprema pokriva oba sadržaja. Koja pravila važe za konkretnog studenta potvrđuje asistent.

Pokreni sistem pre termina. Prvo preuzimanje zahteva mrežu. Ostavi imenovane volumene na računaru. Kada je baza spremna, B01 možeš da izračunaš ponovo iz zone Silver bez pristupa internetu.

```bash
cd ~/projects/asvsp
bash scripts/kt2.sh up
bash scripts/kt2.sh status
bash scripts/kt2.sh check
bash scripts/kt2.sh demo
```

Otvori [Airflow](http://localhost:18080) i izaberi DAG `air_quality`. Pre provere sačekaj da sva tri zadatka imaju status `success` i da stignu prva merenja. Za ponavljanje celog postupka koristi `bash scripts/kt2.sh rerun`. Komanda `demo` pokreće samo Spark nad tabelom iz zone Silver. U prvom redu za Beograd i Beč pokaži 102 sata, razliku PM₂.₅ od +22,87 i razliku PM₁₀ od +26,34 µg/m³. Zatim otvori [Grafanu](http://localhost:13000/d/vazduh/kvalitet-vazduha) i [HDFS](http://localhost:19870/explorer.html#/air).

## Predlog izlaganja uz dijagram

**1. Šta sam promenio posle KT1**

Analitičar poredi gradove iz dve zemlje. Ako je u Beogradu zagađenje veće nego u Beču, zanima ga da li se razlika vidi i kada su temperatura i vetar slični. Zato sam merenja EEA povezao sa satnim podacima NASA POWER. Koordinator bira koje lokacije prvo da proveri. On poredi tekuća očitavanja sa istorijskim vrednostima za grad i doba dana.

**2. Zašto su u istoriji dve zemlje**

U Srbiji je cela arhiva za ova dva polutanta oko 12 MB. Sa Austrijom dobijam 341,6 MB i mogu da postavim ista pitanja u obe zemlje. Svu istoriju učitavam u jezero. Za poređenje sa vremenskim prilikama biram dve pune godine i šest gradova. Uživo pratim senzore u obe zemlje.

**3. Gornja grana dijagrama**

U Airflow-u otvaram DAG air_quality. Prvi zadatak, ingest_raw, preuzima datoteke koje nedostaju. U Raw čuvam datoteke onako kako su stigle. U drugom zadatku, build_reports, Spark u Silver izdvaja proverena satna merenja. Oznaka u EEA predstavlja merno mesto za određeni polutant, pa ne spajam PM₁₀ i PM₂.₅ po toj oznaci. Grupisanje radim po gradu, satu i polutantu. Dobijene vrednosti povezujem sa vremenskim prilikama za isti grad i sat u UTC.

Za B01 biram iste sate kada oba grada imaju oba polutanta. Temperatura se razlikuje do dva stepena, a vetar do jednog metra u sekundi. U januaru 2024. Beograd i Beč imaju 102 takva sata. Prosek PM₂.₅ u Beogradu je 36,45, a u Beču 13,58 mikrograma po kubnom metru. Razlika je 22,87. Odatle ne mogu da zaključim šta je uzrok razlike.

U Curated upisujem mesečna poređenja i istorijske percentile. Poslednji zadatak, verify_reports, proverava podatke u HDFS-u i bazi. Tek tada objavljuje da istorijski profil može da se koristi. U Airflow-u mogu da pokažem trajanje i dnevnik svakog zadatka.

**4. Donja grana i mesto spajanja**

Jednom u minutu jednim pozivom preuzimam očitavanja iz Srbije i Austrije. Odgovori se preklapaju, pa ID merenja pamtim u SQLite-u. Grupe novih zapisa šaljem u Kafku na 20 sekundi. Potrošač snima grupu u HDFS i tek onda potvrđuje da ju je preuzeo. Ako Spark kasni, prikupljanje se nastavlja.

Spark svakog minuta obrađuje nove datoteke. Za lokaciju računa prosek unutar sata i pridružuje istorijski 90. percentil iz iste zemlje, grada, meseca i lokalnog sata. Na primer, za decembarsko merenje u 18 časova poredim ga sa decembarskim satima u 18 časova iz 2024. i 2025. Lokacije udaljene više od 15 km od izabranih centara prikazujem bez reference.

**5. Šta je spremno**

Mogu da pokažem sva tri sloja jezera, ponovljeno računanje B01 i dolazak novih merenja u bazu. Grafana prikazuje poređenje gradova, satne rezultate po lokaciji i mesečne proseke. Za KT3 ostaju B02–B10, R02–R05 i završne vizualizacije.

## Kratki odgovori na moguća pitanja

- **Zašto Airflow?** Kod prvog pokretanja mora se znati kojim redom idu preuzimanje, proračun i provera. Airflow beleži ishod svakog koraka i jednom ponavlja neuspešan zadatak. Za ovu demonstraciju dovoljan je lokalni režim rada.
- **Zašto najmanje 24 sata?** To je radni minimum za mesečno poređenje. Sati mogu biti iz različitih dana. Od 216 mogućih poređenja 195 ispunjava uslov. Uz svako prikazujem broj sati.
- **Zašto Kafka ako već postoji HDFS?** Kafka kratkotrajno čuva redosled poruka dok potrošač ne završi upis. HDFS čuva originalne zapise za ponovnu obradu. Jedna tema je dovoljna za ovaj obim.
- **Zašto prozor nije jedan minut?** Medijana razmaka između dva merenja čestica na istoj lokaciji bila je 146 sekundi. Minut je interval obrade. Za brzo poređenje koristim 15 minuta, a za poređenje sa satnom istorijom ceo sat.
- **Da li svaki zapis stiže za 20 sekundi?** Na 20 sekundi se šalje grupa novih podataka. Vreme koje prođe od merenja do prikaza zavisi i od API-ja, reda čekanja i trenutka obrade. Prazne grupe se ne šalju.
- **Zašto prag P90?** Omogućava poređenje sa gornjim delom raspodele za isto mesto i vreme. Nije zakonski prag. Javne koordinate su približne, a građanski senzori i stanice EEA imaju različitu preciznost.
- **Šta ako nestane internet?** B01 ponavljam iz sačuvanih podataka. Pokazujem poslednje vreme merenja. Prekid API-ja ne tumačim kao kvar svih senzora.
- **Zašto nema tri fizička skladišta?** Tri zone su odvojeni direktorijumi u istom jezeru. Jedan DataNode pojednostavljuje odbranu, uz rizik gubitka podataka pri otkazu diska.
- **Šta je ograničenje poređenja?** Za Beograd je izabrana stanica Mostar. U drugim gradovima može biti više mernih mesta. Rezultat opisuje odabranu mrežu. Reanaliza MERRA-2 daje približne uslove na području grada.

Nakon demonstracije pokreni `bash scripts/kt2.sh down`. Time prestaje preuzimanje merenja. Sačuvani podaci ostaju u volumenima.
