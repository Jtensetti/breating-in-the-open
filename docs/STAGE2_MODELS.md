# Etapp 2 · Figurer, vingar och mekanik i spelmotorn

## Vad klienten ritar

Den äldre klienten byggde spelare, djur och utrustning av enkla kroppar. Modellstudierna fanns i separata visningsprojekt. Nu använder [klient/src/kit.rs](../klient/src/kit.rs) de egna studierna i den ordinarie klienten. När en figurtyp först syns skapas en gemensam yta per dräkt, redskap eller art och detaljgrad. Lika former delar sedan ett MultiMesh. En förekomst behöver position, vridning, färg, gångfas, fart, kroppsläge och handrörelse.

De 18 filerna ligger kvar vid originalen i designkatalogen. Rust bäddar in dem vid kompilering. Efter ett byte av GLB behöver klientbiblioteket byggas om. Läsaren stöder bara studiernas exportprofil, lokalt förskjutna noder, trianglar med 8- eller 16-bitars index och flyttal för position och normal. Färgen kommer från materialet och eventuella hörnfärger. Data från en värld eller sparfil kan aldrig bli filnamn eller GLB-indata. Testerna ska stoppa ändrade exporter som bryter profilen.

| Underlag | I spelet |
|---|---|
| [Traveler och fyra dräkter](../design/veyr-kit/people/README.md) | Samma huvud, händer, halsduk och grepp vid klädbyte. Överarm och underarm har skilda leder. Spännen vid armen och band på skaftet visar grad. Sjalfärgen i förhandsvisningen gäller den egna klienten. |
| Mara Finch, Nella Voss, Tallis Reed, Bram Oakes, Edda Quill | Egna silhuetter och handredskap i stället för en generell rustning. Samma namnnycklar på svenska och engelska. Toma Rill har tills vidare en dräkt från rollsystemet. |
| [Sju djur](../design/veyr-kit/fauna/README.md) | Orrumbel, Siltwhale, Brindlehorn, Copperjaw, Gullump, Skerrick och Bellowram har ledade kroppsdelar. Ryttarens höjd styrs av serverns sits. Bellowram får en hög sadel när den bär ryttare. |
| [Pibble](../design/veyr-study/Pibble.glb) | 33 cm, svans, blinkning, tassar och tre lager ryggpäls. Studiens lösa sten utelämnas. Endast bäckens verkliga stenar kan visas i famnen. |
| [Vinge](../klient/src/modeller.rs) | Två handtag i den utsträckta armens grepp, läderremmar, beslag, böjda spröt och tyg som rör sig i bakkanten. Vid klättring, simning och glidning är händerna fria från vapen. |

[Skuggaren](../spel/skuggor/figur.gdshader) roterar delarna kring sina fästen. Färg i GLB är linjär. Läsaren räknar om till samma sRGB-palett som byggda nät använder i `CUSTOM1`. Samma ljusfunktion används därefter på båda. Vävstrukturen utgår från viloposen. Metall får en smal reflex. Den fria sjaländen reagerar på vind i spelarens koordinater.

[H3](plates/H3.webp) visar en båge. Den nuvarande utrustningsposten är Wind Spear och ökar närstridens räckvidd. Klienten visar därför spjutet. En fungerande båge, pil i handen och skottets fysik återstår. Huvud, hud och kropp kan ännu inte väljas oberoende av varandra. Den ledade riggen använder styva delar. Fingrar, fotisättning på ojämn mark och kontakt med alla ryttarsäten behöver egna närprov.

## Verktyg i handen

En ny spelare börjar med tomma händer. Ett utrustat vapen sitter på ryggen i viloläge. Tab växlar i ordningen nedan. Q hämtar material från en källa inom räckhåll och väljer rätt redskap. Höger musknapp använder det valda redskapet. Den egna spelaren ser behållarens innehåll. För andra spelare och följeslagare visar nätet vilket redskap de har framme och när de använder eller fyller det. Exakta mängder delas inte med åskådaren.

| Val | Redskap | Kännetecken i rörelse |
|---|---|---|
| 0 | Tomma händer | Händerna fria tills spelaren tar ett grepp, slår eller parerar |
| 1 | Handbälg | Veckat läder pressas ihop mellan två gröna skivor. Luften lämnar mässingspipen. |
| 2 | Glödtång | Två järnskänklar och kopparkäftar med en synlig kolbit vid laddning |
| 3 | Vattenflaska | Blå keramik med bärrem och ljus vattenyta i flaskhalsen |
| 4 | Isskopa | Bred, öppen skopa med förstärkt skär. Isen syns över kanten. |
| 5 | Kondensator | Kopparlindning och isolatorer med två kontaktstift. En laddad kärna lyser lila. |

[Redskapens nät](../klient/src/verktyg.rs) har tre detaljgrader. Den utsträckta högra handen ligger 32,8 cm åt sidan, 1,14 m över fotnivån och 41 cm framåt. Verktyget sträcker sig ytterligare 27 cm. Vid bruk tar [partiklarna](../klient/src/effekter.rs) startpunkt, hastighet och maximal flygtid från serverns `Hande::Puff`. De använder samma [tyngdacceleration och banberäkning](../karna/src/verktyg.rs) som servern. Ett avvisat försök skapar ingen lokal effekt.

Vid en tidig träff anger `Hande::Stopp` slutpunkten. Spelarens alias och serversteget då kastet började identifierar tillsammans banan. Klienten lägger det sista stänket på träffpunkten och slutar rita nya partiklar längs banan. Tidigare partiklar tonar ut på plats. Ett begränsat minne över avslutade kast i tre sekunder hindrar att ett försenat startpaket återupptar rörelsen. Om stoppbeskedet fördröjs kan det visas en kort fortsättning förbi träffpunkten innan beskedet når klienten. Om det helt uteblir avslutas spåret när dess flygtid går ut.

I [figurens skuggare](../spel/skuggor/figur.gdshader) betecknar handläge 7 påfyllning, 8 bruk och 11 ett verktyg i beredskap. Animeringen lämnar företräde åt ett bekräftat grepp runt en sten eller draglina. Ben 37 bär verktygets fasta delar och 38 styr bälgens hoppressning. Ljuden `fyll` och `bruka` kommer från spärr och fjäder. Påfyllningsstänk och ljud startar först när servern bekräftar att en behållare faktiskt har fyllts.

## Gjuteriet och degeln

[klient/src/smedja.rs](../klient/src/smedja.rs) använder samma `Mote` som [servern](../karna/src/mote.rs). Bjälkar, klangkroppar, räls och stolpe ingår i rummets fasta geometri. Klienten ritar den rörliga vagnen vid `Vagn::pos()`. Hjulens vinkel beror på tillryggalagd sträcka. Två skift sten når 1,595 m över golvet, inom den 1,60 m höga kollisionsytan. Axelns ändar och båda kortsidorna visar värmen före lågorna. Linan försvinner när servern lossar den.

På de fyra luftluckorna har varje halva sitt eget gångjärn. En hållen broms eller lucka ändrar både form och färg. Den som håller i har en draglina från mekanismen till händerna. Orrek går ner på knä när draget kan öppnas. De här bilderna styr aldrig när vagnen fastnar, vem som håller eller när Orrek reser sig igen.

## Mätning och återprov

`cargo test --release -p klient -- --nocapture` kontrollerar bland annat alla 44 närnät, höjder, normala talvärden, händer, hjulens utsidor och vagnens mått mot rummets hinder. En separat kontroll kombinerar 15 dräktnycklar och 15 redskapsnycklar per avstånd och tar även med surfsköld eller utfälld vinge. Det största utfallet på varje avstånd är en utfälld vinge med dräkt. Riddjur är separata kroppar.

| Avstånd enligt A-07 | Högst med redskap | Högst med vinge | Startbudget inklusive utrustning |
|---|---:|---:|---:|
| 10 m | 6 152 | 7 432 | 18 000 |
| 40 m | 4 460 | 4 836 | 5 000 |
| 120 m | 580 | 796 | 900 |

På medelavstånd förenklas hår, ansikte och vinge. Längst bort behålls samma leder, rollens stora färgfält, rygglast och verktygets form. Gränserna är 14 och 52 m på låg grafik, 25 och 70 m på mellan samt 34 och 90 m på hög. De styr vilka detaljer spelaren ser. Världens deltagare och spelregler påverkas inte.

Tabellen avser stridsutrustning och vinge. Provet `fem_spetsar_i_serverns_grepp_och_inom_a07` mäter separat varje tomt och fyllt fältverktyg med den tyngsta dräkten och surfsköld. `kast_borjar_i_hand_och_foljer_serverns_bana` jämför det visuella spårets början och slut med simuleringen för samtliga fem redskap. `tidigt_stopp_galler_bara_ratt_kast_och_ratt_person` prövar två spelare som kastar vid samma serversteg, två samtidiga kast från samma person, ett upprepat stoppbesked och en start som kommer fram efter stoppet.

Kör följande med byggt klientbibliotek och ett grafikfönster. Använd en separat målkatalog per bygge så att tidigare bilder bevaras.

```sh
mkdir -p bilder/figurer
godot --path spel -- bilder galleri lista=res://prov/figurer.txt t=2 ut="$PWD/bilder/figurer"
```

[Kameralistan](../spel/prov/figurer.txt) innehåller även `rum=0` och `rum=4`. Rummen byggs med samma kod som under spel. Figurerna är uppställda och mekaniken visas i valda lägen. Jämför dem med [C2](plates/C2.webp), [K1](plates/K1.webp) och [L4](plates/L4.webp). En sådan bild kan hitta fel i grepp eller ljus, men kan inte visa om en verklig grupp klarar uppgiften.

## Bildgranskning 28 december 2026

Godot 4.8 på macOS med Apple Silicon gav följande resultat vid 1 280 × 720 före införandet av de fem fältverktygen. Filnamnen avser utdata från proven.

* **Ny karaktär i en lokal värld.** I `resa_sjal` valdes en himmelsblå sjal. I `resa_kite` syns samma sjal från ryggen. Första försöket hade spelaren vänd mot kameran. Efter ändrad startriktning och justerat lövverk syns bron och klockan redan vid start. I `resa_flyg` når båda händerna handtagen. Landskapet under vingen bleknar och terrängens ytterkant syns som trappsteg. Höjdkänslan och siktdjupet når ännu inte C2.
* **Uppställda figurer.** I `kit_close` går det att följa samma ansikte genom dräktbytet. `kit_people` visar fem skilda ledare. I `kit_pibble` når gräset över öronen. Kameran i `kit_back` hamnade delvis inne i ett hus och `kit_wing` överlappar ett marknadsstånd. Flytta dessa två provkameror före nästa jämförelse. I skugga försvinner detaljer i ögon, hår och mörk metall.
* **På torget och under mark.** I `resa_old_kettle` har en bybo samma ansikte och frisyr som spelaren. En annan sjal räcker inte för att skilja dem åt. I `resa_kaj` syns tre livmätare mot en vägg utan synliga kroppar. Kontrollera siktlinjerna.
* **Uppställda rum.** I `kit_k1` syns vagn, beslag, broms och lina. I `kit_l4` syns Orreks knäfall och i `kit_valve` går det att följa draglinan från spelaren till den öppna luckan. Den öppna himlen, kala väggarna och upprepade ljuskorsen ger för få ledtrådar om var i gjuteriet man befinner sig. Nästa miljöpass behöver ge rummen skilda silhuetter, ljus från ugnar och spår av arbetet som pågår i K1 och L4.

Ett separat prov utan grafikfönster mätte förhandsfigurens höjd till 1,751 m. Summan av `visible_instance_count` för figurgrupperna var 96 i galleriet, 8 i rum 0, 10 i rum 4, 8 vid återbesök i rum 0 och 0 efter tömning. Det kontrollerar att föregående uppställning försvinner vid rumsbyte.

Full bedömning enligt [A-07](ART_DIRECTION.md) och [Q](GOAL.md) återstår. Den behöver levande spel i regn, motljus och mörker, de två upplösningarna, alla grafiklägen, en strid med 200 deltagare, tidsmätning på målmaskinerna och människors försök att tolka hot och redskap. Triangelantalen ovan är en geometrikontroll.

## Återprov efter verktygsbytet

Det automatiserade spelprovet `lek` kördes mot en lokal värld i Godot 4.8 på Mac. Alla sju kontroller gick igenom. Handbälgen fungerade utan material. Bäcken låg inom räckhåll och fyllde flaskan. Lägerelden gick att nå. Servern valde glödtången och flaskan behöll sitt vatten. Ett kast förbrukade en glöd. Gräset antändes och uppvinden på samma plats ökade från 0 till 9,2 m/s i provet. Det här provet mäter tillstånd och ljudhändelser. Kontrollera även handleden och redskapens lägen i bilderna `1_handbalg`, `1_flaska`, `2_glodtang` och `3_glod` vid nästa grafiska körning.
