# Etapp 2 · Från namn till spelbar värld

Utgångspunkten var `design/veyr-kit-1.5.1` på `1ac5c26`. [Spelguiden](HJALP.md) beskriver kontrollerna. [Simuleringen](STAGE2_SIM.md) beskriver regler, platser och nätprov.

## Vad som har ändrats

* Startvyn visar den verkliga ön. Skriv ett namn och starta. **Spela tillsammans** öppnar adressfältet och valet att öppna den egna världen. Språket kan bytas direkt på startskärmen.
* **Utseende** visar resenärens spelmodell med samma material som i världen. Figuren kan vridas i åttondelsvarv och fyra sjalfärger kan provas. Valet sparas lokalt per namn i inställningsfilen. Färgen delas ännu inte med andra spelare och följer inte med en exporterad karaktär.
* Resenären börjar med tomma händer. **Tab** tar fram handbälg, glödtång, vattenflaska, isskopa och kondensator i tur och ordning, sedan är händerna fria igen. **Q** hämtar material inom räckhåll och väljer tillhörande verktyg. **Höger musknapp** använder det. På handkontroll gäller **RB**, **LT** respektive **RT**. Egna knappar från en äldre inställningsfil läses in även för de omdöpta handlingarna.
* När handen är tom syns inget verktyg på skärmen. Annars visas en liten bild, verktygets namn och för de fyra behållarna även mängden. Bälgen tar luft på plats. Väskan visar hur mycket som finns i varje verktyg, var materialet går att hämta och något att pröva. Siktet märker ut en nåbar källa. Knapprådet där är valfritt. Rådet om glödtången räknas som utfört först när mängden minskar.
* Folkvalet sker via **E**, **Esc** eller fliken **De fyra folken**. Ingen ruta avbryter ett språng. **Välj senare** har fokus på första sidan och **Tillbaka** på sista sidan. Först ett aktivt **Bekräfta mitt val** skickar valet till servern. Den nedre hissen kräver folkval.
* Kartan har valfria kompassmärken. Klicka igen för att ta bort ett märke. Avståndet avser kartplanet. Vid större nivåskillnader visas också höjdskillnaden till platsen på ytan. Platsrubriken och kartan läser samma adress. Riskzonen kommer från spelreglerna. En diagonal skåra visar hjärtan förseglade av trycket. Mörker visas separat.
* Råd och automatisk vägvisning kan slås på i inställningarna. Rörelseoskärpa börjar på noll. **Lugnare bild** stänger av effekten utan att radera reglagets värde.
* Gruppen kan begära följeslagare vid ingången till en dungeon eller raid. En ny dungeon får högst fyra följeslagare, en raid högst åtta. Servern begränsar antalet till lediga platser. En existerande grupp i samma instans fortsätter sitt försök. I The Bellfoundry och The Crucible of Kharoven anger tangenten för vissling vad en följeslagare kan göra.
* Rust-tabellerna behåller befintliga id:n för regioner, föremål, utrustning, fiender och instanser. Egennamn och etablerade speltermer följer N-01 och I-01 på båda språken. Dialog och reglage finns på svenska och engelska. Nellas repliker efter en leverans följer SC-06d/e. Flera andra rum har fortfarande äldre banor och regler. Ett nytt namn säger inget om hur långt ett rum är byggt.

## Reproducera

Bygg klient och server tillsammans. Importera Godot-projektet och kör i en **separat provprofil** med tom användarmapp. Proven skriver inställningar, spelaridentitet och lokal värld. Kör varje fristående prov i en egen profil. Återanvändning av `Knappen` från flera tidigare kontrollprov kan ställa spelaren intill en vägg. Rörelseprovet kräver fortfarande mer än 1,5 m för varje inmatning.

```sh
python3 tools/textprov.py
cargo test --locked -p karna veyr_namn
godot --path spel --headless --audio-driver Dummy -- klient
godot --path spel --headless --audio-driver Dummy -- lek
godot --path spel --headless --audio-driver Dummy -- resa tempo=1
godot --path spel --headless --audio-driver Dummy -- resa tempo=2 sal
godot --path spel --headless --audio-driver Dummy -- resa tempo=2 leth
```

För bildgranskning kör samma resa med grafisk visning och en befintlig utmatningsmapp, exempelvis `godot --path spel -- resa tempo=1 ut=/tmp/veyr-bilder`. Då sparas riktiga bildrutor från Godot. I skärmlöst läge sparar reseprovet inga bilder.

* `klient` prövar verkliga inmatningshändelser, ombindning, menyfokus, flikarna, kartmärken, båda språken, textskalorna 0,8, 1,0, 1,4 och 1,6 samt tre fönsterformat. På startplatsen prövas dessutom tomma händer, en begäran om material utan källa, hela verktygsordningen, handbälgens pumpslag och en tom glödtång. En skärmläsare, en fysisk handkontroll och mänsklig läsbarhet behöver prövas separat.
* `lek` går från Kite's End till bäcken och vidare till lägerelden. Provet kräver att rätt material går att nå, att ljudmotorn får bälgens pumpslag och att spelaren fyller flaskan, tar glöd i tången och använder en glödbit utan att förlora vattnet. Efter kastet måste uppvinden på samma plats stiga från noll till minst 7,6. Där finns inget andhål eller någon pelare. En lägereld ger i sig ingen uppvind. Enligt `Omgivning::uppvind` krävs ett brinnande fält i minst en av nio närliggande rutor. På en grafisk klient med `ut=/sökväg/till/bilder` sparas även spelbilder. Kontrollera i dem att glöden landar i gräset och att elden syns. Vindprovet kan påvisa brand i simuleringen även om bilden har ett ritfel.
* `resa` väljer sjal, skriver namn, skapar en spelare, backar ur folkvalet, besöker bäcken och porten, väljer folk vid kanten och markerar Old Kettle. Spelaren når byn, åker hissarna åt båda håll, lämnar den skyddade kajen och återvänder. Den lokala servern stängs, startar igen och provet jämför id, folkval och position. Om spelaren landar på Little Kettle under inflygningen måste en verklig hissfärd ta spelaren ner till byn. Rätt X/Z räcker inte längre för att räknas som framme.
* `sal` fortsätter från den återöppnade världen till The Bellfoundry och The Crucible of Kharoven. Vid varje ingång väljs följeslagare. Två visslingar ska ge svar från servern. Varje rum måste ge den befintliga belöningssignalen. Till sist ska pelaren i Kharoven vara vaken. Provet använder samma knappar som spelaren och skriver aldrig positioner.
* `leth` fortsätter från Old Kettle till Leth med en ny resenärs bär. En vara läggs ut för fem Breeze. Efter omstart går en annan karaktär från Kite’s End till The Bellfoundry med följeslagare, tjänar pengar och reser vidare till Leth. Ägarskap, antal, pris, betalning, synligt saldo och den ursprungliga säljarens väska kontrolleras. Avslutningen kräver en ny omstart och ett nytt svar från marknaden. Testet sker utan ändrade positioner eller insatta pengar.

## Kontroll efter bytet till verktyg

Godot 4.8 med API 4.6 klarade **1 145 av 1 145** klientkontroller. I en separat körning klarade `lek` **7 av 7**. Uppvinden på samma plats förändrades från 0,0 till 9,2 efter att spelaren kastat glöd på gräset. Tången hade då två glödbitar kvar och vattenflaskan var fortfarande full. Språkgranskningen hittade 376 texter, 53 namn och 233 använda nycklar utan fel. Dessa prov bedömer varken bildkvalitet eller hur ljudet faktiskt upplevs.

### Återbesök efter uppdatering

En första provkörning använde samma nybörjarprov två gånger i samma värld. Det gav tolv fel när Knappen återkom nära vattnet. Det provet förutsätter en torr startplats med tomma händer. Nybörjarprovet finns kvar med oförändrade krav i en ny profil.

[Återbesöket](../tools/desktop/prova_aterbesok.py) skapar i stället Knappen i arkivet från `ae514ee`, läser sparplatsen ur provvärlden och sparar egna tangentval i det äldre formatet. Därefter öppnar den nya klienten samma värld med samma namn. Identiteten, den horisontella positionen inom 20 cm, fria händer och tomma behållare, de två tidigare bindningarna samt ett pumpslag med den ombundna tangenten kontrolleras. Dessutom jämförs frön och saldon, och SQLite kontrolleras efter båda avsluten. Provets fröantal var noll. Det här är ett stickprov med en enda karaktär. En äldre klient kan inte ansluta till den uppdaterade servern med det gamla nätprotokollet.

[Startprov](stage2/mac-verktyg-20261228.txt) · [Återbesök](stage2/mac-aterbesok-20261228.txt) · [Kör proven på Mac](../tools/desktop/README.md#startprov-av-det-egna-mac-arkivet)

### Långt prov från en tom värld

[Spårning av den långa resan](../tools/desktop/README.md#långt-prov-med-ny-resenär) kontrollerar vald väg genom de fyra pelarna och slutet i Underlandet. Den prövar ett sätt att klara spelet. Den fastställer ingen ordning för spelaren.

Det första långa försöket med `cd4a1c3` startade under en annan lång körning. Det saknade egen sparfil och avbröts. Båda anropar `seed(1)` före valet av en lokal port. En kollision är därför möjlig men loggen fastställer inte vilken port som användes. Provet körs nu en gång i taget. Ett separat automatiskt test prövar att en andra körning avvisas, att utebliven sparfil ger fel och att nästa körning kan ta låset.

[Den separata körningen med cd4a1c3](stage2/mac-resa-cd4a1c3.txt) skapade en egen värld. Den kördes direkt från den byggda appen med `--headless --audio-driver Dummy -- genomspelning tempo=4`. Alla 14 filer i appen stämde byte för byte med en ny uppackning av det lokala arkivet. Resenären föll i Tavara och klarade The Mother of Thunder fyra sekunder senare. Vid 396 sekunder öppnades Gapet. Vid 422 sekunder nådde resenären Underlandet. The Last Exhalation var klar efter 478 sekunder. Efter ytterligare fyra sekunder bekräftades frigörelsen. Processen avslutades med kod 0 och loggen klarade kontrollen av samtliga delmål. De här tiderna avser provet i fyrdubbelt tempo.

## Tidigare kontrolläge på macOS arm64, före bytet till verktyg

Godot 4.8 och GDExtension mot API 4.6. I separata körningar passerade språkgranskningen med 361 texter och 53 namn, Rust-provet för samma namn på båda språken och klientprovet med 1 123 av 1 123 krav. En version av reseprovet avslöjade att ett hållet E ibland skickade spelaren tillbaka med hissen. En annan körning återställde en gammal position i djupet vid omstart. Efter ändrad inmatning och omedelbar positionsuppdatering vid ankomst passerade 13 av 13 krav med tempo 2.

En sammanhängande körning av `resa tempo=2 sal` med den korrigerade servern klarade **20 av 20 krav**. Servern körde i dubbelt tempo. Tiderna gäller just den här automatiserade körningen och säger inget om avsedd speltid.

| Förfluten tid | Observation i spelet |
| --- | --- |
| 32 s | Spelaren landade på Little Kettle och tog hissen till byn. |
| 43 s | Efter en ny tur till ön och tillbaka, nedstigning till The Flour Vault och en promenad utanför skyddet återvände spelaren till ytan. |
| 46 s | Samma spelare återkom efter omstart på (12, 10, 562) i Old Kettle. |
| 73–119 s | Gruppen gick in i The Bellfoundry. Brage och Alva svarade på visslingarna. Gruppen fick belöningen. |
| 170–190 s | Gruppen gick in i The Crucible of Kharoven. Embla svarade på båda visslingarna. Gruppen fick belöningen och servern bekräftade att pelaren vaknat. |

Proven använde genererade tangent-, mus- och handkontrollhändelser. Ett separat lokalt prov av figurens vridning, reglaget för rörelseoskärpa och färgvalet per namn klarade 12 av 12 kontroller. Den tillfälliga provkoden för de tolv kontrollerna ingår inte i repot. Den sammanhängande resan gjordes före tillägget av knapparna för vridning. Klientprovet och språkgranskningen kördes också efter det tillägget.

Grafiska fångster från en paketerad Mac-app granskades separat för start, utseende, karta, folkval, hissar och tryck. En tidig bild visade ett kvarliggande anslutningsfel trots lyckad anslutning. Klienten tömmer nu föregående sessions meddelandekö vid lyckat anslutningsförsök. Vid nästa grafiska prov syntes inget kvarliggande fel. De äldre spelbilderna visar den tidigare utrustningen. Bildgranskning och automatiska prov räcker inte för att godkänna de mänskliga upplevelsekraven eller kalla regionen färdig.

## Prov ur uppackat Mac-arkiv före bytet till verktyg

[Hela utdata](stage2/mac-20261228.txt) för revision `ae514ee` visar 1 132 av 1 132 klientkontroller. Vid gruppresan återkom spelaren till Old Kettle efter 44 sekunder, klarade The Bellfoundry efter 110 sekunder och The Crucible of Kharoven efter 172 sekunder. Alla 20 kontroller klarades. Vid handelsresan nådde säljaren Leth efter 74 sekunder. Efter namnbyte, besök i The Bellfoundry och färd till Leth köpte den andra spelaren varan efter 242 sekunder. Den första spelaren såg betalningen och en tom marknad efter andra namnbytet. Alla 27 kontroller klarades.

Handelslistan börjar nu tom tills ett nytt svar kommer. Endast ägaren får knappen **Dra tillbaka**. Andra ser **Köp**. Saldot och varuvalet uppdateras utan att skriva över ett påbörjat pris. Träffarna i namn- och språkprovet ökade till 362 texter och 53 namn efter tillägget av **Withdraw**. Växlingsläge för löpning och parering, oskickad chatt, mottagare, bytesfönster och inbjudningar rensas vid utloggning.
