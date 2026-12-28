# Veyr · första spelbara resan i etapp 2

28 december 2026 · arbetsgren `development/veyr-stage-2` · ursprung `design/veyr-kit-1.5.1` vid `1ac5c26`.

![Kite's End i den körande Godot-klienten på Mac](stage2/resa_meny.png)

## Spela på Mac

Packa upp `Veyr-Etapp-2-macOS.zip` i Hämtade filer och öppna **Breathing in the open.app**. Skriv ett namn. Under **Utseende** kan du vrida resenären och välja sjal. Välj **Spela på egen dator**. Världen sparas på datorn. Välj samma namn i samma värld när du kommer tillbaka. En lokal Mac-signatur är avsedd för utvecklingsprovet. Distribution och notarisering återstår.

Titta på vad Pibble gör om du flyttar en sten. När löven stannar, se efter vad som händer i vattenskålen vid bron. Prova att få kläppen att röra sig. Gå åt ett annat håll om du vill. Vid kanten kan du välja folk. Hoppa och tryck igen i luften för att fälla ut vingen. Öppna kartan och markera Old Kettle om du vill ha ett riktmärke. Från byn når du både Little Kettle och The Flour Vault. Fler knappar och vägar finns i [spelarhjälpen](HJALP.md).

[Bygg från källkod på Mac](../tools/desktop/README.md) · [Gränssnitt och speltest](STAGE2_UI.md) · [Regler och gruppförsök](STAGE2_SIM.md) · [Modeller](STAGE2_MODELS.md) · [Långa resor](STAGE2_DISTANCE.md) · [Belastning och återkomst](STAGE2_LOAD.md)

### Det provade arkivet

Bygget från [cd4a1c3](https://github.com/Jtensetti/breating-in-the-open/tree/cd4a1c3fabc3d85231c6ea3139388a5b5d4855b4) innehåller klient, tillägg och server. Arkivet ligger på utvecklingsdatorn. Den lokala signaturen, paketets struktur och körning ur en ny uppackning har provats på Apple Silicon. [Logg från det uppackade spelet](stage2/mac-verktyg-20261228.txt) · [Kör samma prov](../tools/desktop/README.md#startprov-av-det-egna-mac-arkivet)

| Prov | Kontroller | Observation |
|---|---:|---|
| Klient | 1 145 / 1 145 | Ny testprofil, två språk, inmatning, menyfokus, tomma händer och växling mellan alla redskap. |
| Vid bäcken | 7 / 7 | Ett pumpslag, en fylld flaska och glöd från elden. När det torra gräset tog eld ökade uppvinden från 0,0 till 9,2. |
| Gruppresa | 20 / 20 | Tre lager, omstart, visslingar och båda grupprummen med följeslagare. |
| Leth | 27 / 27 | Ett bär på marknaden, byte av karaktär, förtjänst i The Bellfoundry, köp och kontroll hos den återvändande säljaren. |

SHA-256 för det lokala arkivet är `9e2b025564bf60e438b0f548f514f101ac36bbbd3ee900c7d9a860eb2e59119e`. Testprogrammet använde fyra separata sparvärldar, automatisk inmatning och inget grafikfönster. De två resorna gick i dubbelt tempo. I ett [återbesök med egen sparvärld från ae514ee](stage2/mac-aterbesok-20261228.txt) fungerade även de tidigare tangentvalen. Nätspelare behöver uppdatera både klienten och servern till protokoll 3.

## Jämför samma startö

Motorbilderna nedan togs före verktygsbytet. De visar platser, ljus och kameror i äldre byggen. Nästa bildprov behöver visa händerna i vila, bälgens gångjärn, den fyllda flaskan och glöden i tången.

| Före etapp 2, fri kamera | Ny spelare, lokal server |
|---|---|
| ![Äldre äng och ett träd](stage2/before.png) | ![Stigen vid marknaden, bron och klockan](stage2/resa_kite.png) |

Bilderna kommer direkt ur Godot 4.8 i 1 280 × 720 på en Mac med Apple A18 Pro. Startbilderna har olika kamera. [Konceptbilden](art/kites-end.webp) och [bildmanuset](STORYBOARD.md) är fortfarande referenser. Byn har nu varm kalksten, glaserade tak, ett vad, en bro, segel, fruktstånd, tolv fruktträd och en spelbar klocka. Klockan har ett modellerat skal och en ledad kläpp. Stenar och kläpp styrs av servern. Vägen och träden saknar ännu förebildernas detaljrikedom, variation och tydliga spår av lång användning.

### En sammanhängande resa med sparning

| Ny karaktär | Valfritt resmål |
|---|---|
| ![Sjalfärg och roterbar modell](stage2/resa_sjal.png) | ![Karta med kompassmärke](stage2/resa_karta.png) |
| ![På vingen från Kite's End](stage2/resa_flyg.png) | ![Torget i Old Kettle](stage2/resa_old_kettle.png) |
| ![Övre stationen på Little Kettle](stage2/resa_little_kettle.png) | ![Skyddad luft vid den nedre stationen](stage2/resa_kaj.png) |
| ![Gruppen vid gjuteriets ingång](stage2/resa_order_0.png) | ![Order vid ingången till degeln](stage2/resa_order_4.png) |

Bilderna ovan är från samma automatiserade resa med nya identitetsfiler och en riktig lokal server. Omstarten ledde tillbaka till Old Kettle. Kameran hamnade för nära spelarens rygg vid ingångarna. Bakom en schaktvägg syntes livmätare. Efter bildserien fick fiendemätarna en siktkontroll. Den permanenta raden med två andningsknappar togs bort och knapphjälpen i siktet följer nu inställningen för spelråd. Skålen på brostolpen, ändringarna av mätarna och handeln saknar ny grafisk fångst.

### Fria kameror och uppställda figurer

| Miljö eller detalj | Miljö eller detalj |
|---|---|
| ![Leth med segel över stenläggningen](stage2/leth.png) | ![Klockorna utanför The Bellfoundry](stage2/bellfoundry.png) |
| ![Basalt och glöd vid Mount Orrek](stage2/orrek.png) | ![Pibble uppställd i modellprovet](stage2/kit_pibble.png) |
| ![Bromsen och vagnen i gjuteriet](stage2/kit_k1.png) | ![Luftluckan med lina och handtag](stage2/kit_valve.png) |

Dessa sex bilder visar plats eller form. De ger inget belägg för en genomförd färd. En separat resa med två karaktärer i samma lokala värld prövar vägen från Old Kettle till Leth, en annons, ett köp efter omstart och betalning under säljarens frånvaro. Den resan körs utan bildtagning. Gjuteriet och degeln har fortfarande enkla rum och behöver ljus, inredning, mer läsbara hot och hela sina tänkta förlopp. Vissa invånare delar ansikte med spelaren. Nästa konstprov bör lägga störst vikt vid den första levande minuten, avsatsernas silhuetter på glidflykten och avståndet till gruppen under strid.

## Vad är det som andas?

[L-01 och L-02](LORE.md) beskriver kretsloppet mellan lagren och hur invånarna läser av vattnet i skålar. När vinden mojnar vid bron på Kite’s End och vid de fyra stationerna föregår en ring nästa vindvändning. En utåtgående ring förebådar vind från Gapet. En inåtgående ring förebådar vind mot Gapet. Den som valt **Lugnare bild** får en stilla ring vid den yttre respektive inre kanten. Det förloppet följer världens klocka även när man byter karaktär. Riktningen på ringarna är ett förslag i detta bygge. Skålarna är avläsare, ännu inga flyttbara kärl.

Veyr andas. Resenären börjar med tomma händer. Vid bäcken kan du fylla en flaska med **Q**. Gå fram till lägerelden och ta glöd med tången. Använd **höger musknapp** mot torrt gräs. Vinden avgör vart elden sprider sig. Växla till flaskan med **Tab** och försök släcka innan elden når dig. [Verktygen](COMBAT.md) har separata förråd. [Frön](PROGRESSION.md) kan ge större behållare.

I två nya [nätprov](../server/tests/kites_end.rs) tävlar två spelare om samma skvätt och skapar tillsammans en ångplym som går att flytta med bälgen. [Så fungerar försöken](STAGE2_SIM.md#en-skvätt-på-två-spelare)

Ett [nätprov](../server/tests/kites_end.rs) bekräftar att en spelare kan få klockan att slå i vindstilla med endast rörelse och två tryck på Använd. Den andra klienten får samma tid för anslaget. Provet lyckades också i tre nya provvärldar. Ingen behöver välja folk eller använda ett element. Prova detta med en ny spelare utan ledning. Anteckna vad spelaren prövar först. Fråga efteråt ”Vad är det som andas här, och hur märkte du det?”

## Tekniska val

* GDScript placerar upprepade detaljer med MultiMesh. Enkla vikta blad ersätter rektanglar i luften. Strömmen har förskjutning av hörnpunkter. Trädkronor och gräs rör sig i vindfältet. Brons, sten och tyg har olika ljussvar. Spelet kombinerar PBR-material och egna stiliserade shaders. En full uppsättning texturkartor och detaljförskjutning för alla ytor återstår.
* Dygnets sol, himmel, dis, skuggfärg, färgmättnad och kontrast följer tiden. Glödande material och lokala ljuskällor används på utvalda platser. Den valfria rörelseoskärpan bygger på kamera och fart, har ingen individuell hastighetsbuffert för varje föremål och börjar avstängd. Se [senare grafikprov och filmsekvenser](SENARE.md).
* Tidig separat Mac-mätning i byn med skuggor, 60 bildintervall efter uppvärmning, gav 18,0 ms median och 27,1 ms p95. En upprepning gav 16,7 och 27,5 ms. Mätningen avser tiden mellan färdigritade bilder. Värdet i nätpanelen avser endast tiden i klientens Rust-steg. Jämför igen efter de lättare löven och snävare synlighetsvolymerna. Inga prestandakrav godkänns av dessa stickprov.
* Codex och Claude Code samarbetade om koden. Opus 5.6 bidrog med bland annat stora adresser, mekanikförslag, genomgång av renderingen och byggkoden för södra orter. Originalmodellerna kontrollerades i Godot. Blender och Sculta kördes inte. Ingen filmsekvens eller ny musikmodell behövs för att spela.

## Provjournal på Mac

Följande delresultat hör till etappens olika byggen. De ersätter inte [GOAL](GOAL.md). Den fulla kontrollen från en ren klon med `tools/verify.sh` har inte körts.

| Krav | Utfall och kvarstående prov |
|---|---|
| A | `cargo test --frozen --release --workspace` klarade 72 kärnprov, 8 klientprov, 41 serverprov och 4 nätprov med två klienter. De senare prövar två sätt att få klockan att slå, en pöl som två vill dela och hur två spelare kan skapa och flytta ånga. Full kemitäckning behöver granskas. |
| B | [Första fulla körningen med verktyg](stage2/mac-resa-9b2f36f.txt) i `9b2f36f` tog 445 sekunder med `genomspelning tempo=4`. En ny karaktär klarade The Bellfoundry och fyra pelare, högg ved, smidde, öppnade Gapet och befriade The First Breath. Spelaren föll två gånger. [Nästa körning](stage2/mac-resa-ec378e0.txt) i `ec378e0` tog 512 sekunder efter tre fall. Mac-proven kördes med lokal server i isolerade profiler utan grafikfönster. Nätet var inte avstängt på systemnivå. |
| C | 31 kodträffar granskade, inga okända gränser. Karaktär 100 001 skapad. En full genomgång av hela protokollet återstår. |
| D | I ett 35-sekundersprov körde fyra världsprocesser 1 100 samtidiga robotspelare utan tappade steg. Medianen var 252 levande deltagare nära stridsplatsen. Se [belastningsproven](STAGE2_LOAD.md) för gränser och underkända körningar. |
| E | Efter fem processavbrott under spel och handel stämde 600 av 600 väskor med bokföringen. Som lägst var 425 av 600 anslutna. Längsta tystnad var 2,545 sekunder. |
| F | Alla 14 kombinationer i gruppmatrisen och två extra med följeslagare klarade [nätproven](STAGE2_SIM.md). Före verktygsbytet genomfördes även en grafisk resa. Den klarade 20 av 20 kontroller med automatiska inmatningar och dubbel spelhastighet. Bildritningen pausades mellan bilder under långa förflyttningar. |
| G–H | Kontroller av grepp, position och tillstånd har tillkommit. Helhetskraven på alla MMO-system och manipulerade klienter är öppna. |
| I | Språkprovet fann 376 texter och 53 namn på svenska och engelska utan fel i kontrollerade nycklar. Spelprovet prövar knapphändelser, fokus och skalning. Fysisk handkontroll, uppläsning och mänsklig språkgranskning återstår. |
| J | Lokalt universellt paket med klient, tillägg och server. 25 Pythonprov för paketeringen och provverktyget. Kontroll av strukturen och den lokala signaturen efter uppackning. Testmaskinen är Apple Silicon. Inget nytt körprov på Windows, Linux, Intel-Mac eller Steam. |
| K–Q | Inget godkänt mänskligt prov. Först behöver vi se om en ny spelare väljer både att stanna på ön och att lämna den utan anvisningar. |

## Fortsätt här

1. Jämför först tom hand, bälgens led, vattnet i flaskan och glöden i tången i en ny grafisk körning av `lek`. Kontrollera entrékameran, fri sikt till vänner och bromsar, livmätare bakom väggar, partikelstorlek och spelråd. Jämför samma vy med både tangentbord och handkontroll. Mät bildtider vid färd, inte bara stillastående.
2. Res till Leth med last och två samtidiga mänskliga spelare. Pröva köp i samma ögonblick som säljaren drar tillbaka annonsen. Pröva Pibbles väg förbi hinder, ett främmande föremål i linan, vind som flyttar ånga och följder av en släckt ugn. Jämför med EC-01–03.
3. Bevara inga genvägar till godkännande. Granska säkra återvägar, fler spelare och sparade världar innan kustprovet ansluts till den levande kartan.
