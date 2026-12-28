# Veyr · första spelbara resan i etapp 2

28 december 2026 · arbetsgren `development/veyr-stage-2` · ursprung `design/veyr-kit-1.5.1` vid `1ac5c26`.

![Kite's End i den körande Godot-klienten på Mac](stage2/resa_meny.png)

## Spela på Mac

Packa upp `Veyr-Etapp-2-macOS.zip` lokalt och öppna **Breathing in the open.app**. Skriv ett namn. Under **Utseende** kan du vrida resenären och välja sjal. Välj **Spela på egen dator**. Världen sparas på datorn. Välj samma namn i samma värld när du kommer tillbaka. En lokal Mac-signatur är avsedd för utvecklingsprovet. Distribution och notarisering återstår.

Titta på vad Pibble gör om du flyttar en sten. Prova att få kläppen att röra sig. Gå åt ett annat håll om du vill. Vid kanten kan du välja folk. Hoppa och tryck igen i luften för att fälla ut vingen. Öppna kartan och markera Old Kettle om du vill ha ett riktmärke. Från byn når du både Little Kettle och The Flour Vault. Fler knappar och vägar finns i [spelarhjälpen](HJALP.md).

[Bygg från källkod på Mac](../tools/desktop/README.md) · [Gränssnitt och speltest](STAGE2_UI.md) · [Regler och gruppförsök](STAGE2_SIM.md) · [Modeller](STAGE2_MODELS.md) · [Långa resor](STAGE2_DISTANCE.md)

## Jämför samma startö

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

Bilderna ovan är från samma automatiserade resa med nya identitetsfiler och en riktig lokal server. Omstarten ledde tillbaka till Old Kettle. Kameran hamnade för nära spelarens rygg vid ingångarna. Bakom en schaktvägg syntes livmätare. Efter bildserien fick fiendemätarna en siktkontroll. Den permanenta raden med två andningsknappar togs bort och knapphjälpen i siktet följer nu inställningen för spelråd. De sista ändringarna saknar ny grafisk fångst.

### Fria kameror och uppställda figurer

| Miljö eller detalj | Miljö eller detalj |
|---|---|
| ![Leth med segel över stenläggningen](stage2/leth.png) | ![Klockorna utanför The Bellfoundry](stage2/bellfoundry.png) |
| ![Basalt och glöd vid Mount Orrek](stage2/orrek.png) | ![Pibble uppställd i modellprovet](stage2/kit_pibble.png) |
| ![Bromsen och vagnen i gjuteriet](stage2/kit_k1.png) | ![Luftluckan med lina och handtag](stage2/kit_valve.png) |

Dessa sex bilder visar plats eller form. De ger inget belägg för en genomförd färd. Leth har fått sin handelsplats och kan nås på marken. En sammanhängande speltestad avstickare dit med handelslast återstår. Gjuteriet och degeln har fortfarande enkla rum och behöver ljus, inredning, mer läsbara hot och hela sina tänkta förlopp. Vissa invånare delar ansikte med spelaren. Nästa konstprov bör lägga störst vikt vid den första levande minuten, avsatsernas silhuetter på glidflykten och avståndet till gruppen under strid.

## Tekniska val

* GDScript placerar upprepade detaljer med MultiMesh. Enkla vikta blad ersätter rektanglar i luften. Strömmen har förskjutning av hörnpunkter. Trädkronor och gräs rör sig i vindfältet. Brons, sten och tyg har olika ljussvar. Spelet kombinerar PBR-material och egna stiliserade shaders. En full uppsättning texturkartor och detaljförskjutning för alla ytor återstår.
* Dygnets sol, himmel, dis, skuggfärg, färgmättnad och kontrast följer tiden. Glödande material och lokala ljuskällor används på utvalda platser. Den valfria rörelseoskärpan bygger på kamera och fart, har ingen individuell hastighetsbuffert för varje föremål och börjar avstängd. Se [senare grafikprov och filmsekvenser](SENARE.md).
* Tidig separat Mac-mätning i byn med skuggor, 60 bildintervall efter uppvärmning, gav 18,0 ms median och 27,1 ms p95. En upprepning gav 16,7 och 27,5 ms. Mätningen avser tiden mellan färdigritade bilder. Värdet i nätpanelen avser endast tiden i klientens Rust-steg. Jämför igen efter de lättare löven och snävare synlighetsvolymerna. Inga prestandakrav godkänns av dessa stickprov.
* Codex och Claude Code samarbetade om koden. Opus 5.6 bidrog med bland annat stora adresser, mekanikförslag, genomgång av renderingen och byggkoden för södra orter. Originalmodellerna kontrollerades i Godot. Blender och Sculta kördes inte. Ingen filmsekvens eller ny musikmodell behövs för att spela.

## Provjournal på Mac

Följande delresultat hör till etappens olika byggen. De ersätter inte [GOAL](GOAL.md). Den fulla kontrollen från en ren klon med `tools/verify.sh` har inte körts.

| Krav | Utfall och kvarstående prov |
|---|---|
| A | Efter rättningen av brandordningen klarade `cargo test --frozen --release --workspace` 66 kärnprov, 5 klientprov, 25 serverprov och ett separat nätprov för två klienter och omstart. Full kemitäckning behöver granskas. |
| B | I en isolerad Mac-profil med Godot utan grafikfönster nådde `genomspelning tempo=4` The First Breath efter 477 sekunder. Karaktären valde folk, klarade The Bellfoundry, föll, kom tillbaka, klarade fyra pelare, högg ved, smidde, öppnade Gapet och nådde slutet. Servern körde lokalt. Det här var före ändringen av brandordningen. |
| C–E | Ingen verifiering av hela protokollets gränser, tusen samtidiga spelare, 200 deltagare i samma strid eller haveri under handel i det här Mac-provet. |
| F | Alla 14 kombinationer i gruppmatrisen och två extra med följeslagare klarade [nätproven](STAGE2_SIM.md). En separat grafisk resa i normal klient med automatiska inmatningar och bildtagning klarade 20 av 20 kontroller vid dubbel spelhastighet. Bildritningen pausades mellan bilder under långa förflyttningar. |
| G–H | Kontroller av grepp, position och tillstånd har tillkommit. Helhetskraven på alla MMO-system och manipulerade klienter är öppna. |
| I | Språkprovet fann 361 texter och 53 namn på svenska och engelska utan fel i kontrollerade nycklar. Spelprovet prövar knapphändelser, fokus och skalning. Fysisk handkontroll, uppläsning och mänsklig språkgranskning återstår. |
| J | Lokalt universellt paket med klient, tillägg och server. 19 Pythonprov för paketeringen. Kontroll av strukturen och den lokala signaturen efter uppackning. Testmaskinen är Apple Silicon. Inget nytt resultat för Windows, Linux, Intel-Mac eller Steam. |
| K–Q | Inget godkänt mänskligt prov. Först behöver vi se om en ny spelare väljer både att stanna på ön och att lämna den utan anvisningar. |

## Fortsätt här

1. Kontrollera entrékameran, fri sikt till vänner och bromsar, livmätare bakom väggar, partikelstorlek och spelråd. Jämför samma vy med både tangentbord och handkontroll. Mät bildtider vid färd, inte bara stillastående.
2. Gör en riktig handelsresa till Leth med last och medspelare. Pröva Pibbles väg förbi hinder, ett främmande föremål i linan, vind som flyttar ånga och följder av en släckt ugn. Jämför med EC-01–03.
3. Bevara inga genvägar till godkännande. Granska säkra återvägar, fler spelare och sparade världar innan kustprovet ansluts till den levande kartan.
