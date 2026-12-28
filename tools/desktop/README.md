# Lokal kontroll av skrivbordspaket

[check.py](check.py) läser en uppackad export från disk med Python 3.9 eller senare och standardbiblioteket. Kör från repots rot. Peka på mappen som ska levereras, för macOS på själva appen. Kör kontrollen per plattform och upprepa den på ett nyinstallerat paket när ett sådant finns.

```sh
python3 tools/desktop/check.py linux build/linux
python3 tools/desktop/check.py windows build/windows
python3 tools/desktop/check.py macos "build/macos/Breathing in the open.app"
```

På Windows kan `py -3` ersätta `python3`. För Linux och macOS behöver kontrollen köras på ett POSIX-system med bevarade filrättigheter. Returkod 0 betyder att paketet klarade kontrollerna nedan. Returkod 1 betyder att minst ett krav inte gick att verifiera. Returkod 2 betyder felaktiga argument. Inga filer i paketet körs eller ändras. Verktyget använder varken nätverk, Steam-konto eller Steamverktyg.

## Förväntad struktur

Linux och Windows följer filnamnen i [bygg.sh](../bygg.sh), [exportprofilerna](../../spel/export_presets.cfg) och [GDExtension-konfigurationen](../../spel/klient.gdextension). [serverfil()](../../spel/skript/huvud.gd) letar först bredvid klienten. En server som bara ligger i en utvecklares byggkatalog räcker därför inte för distribution.

| Plattform | Klient | Lokal server | GDExtension | Resurser |
|---|---|---|---|---|
| Linux | `breathing.x86_64` | `server` | `libklient.so` | `breathing.pck` |
| Windows | `breathing.exe` | `server.exe` | `klient.dll` | `breathing.pck` |
| macOS, relativt `Contents/` | `MacOS/<namn>` | `MacOS/server` | `Frameworks/libklient.dylib` | `Resources/<namn>.pck` |

**macOS har ett lokalt byggskript.** `<namn>` hämtas ur `CFBundleExecutable` i `Contents/Info.plist`. Använd samma basnamn för resurspaketet. Det granskade byggskriptet och exportprofilerna har bara Linux och Windows. Det valfria Mac-skriptet nedan skapar en egen profil i en tillfällig projektkopia. Skicka inte `macos` till det nuvarande byggskriptet. Dess andra kodväg väljer Windows.

## Vad ett godkänt resultat omfattar

- Filerna måste vara läsbara, vanliga filer med innehåll. Filer vars mål ligger utanför paketet underkänns. På Linux och macOS måste ägarens körbit vara satt på klient och server.
- Linux kräver ELF64 för x86_64 med programhuvuden och körbart segment. Klient och server får vara positionsoberoende. Biblioteket ska vara ett delat objekt utan programtolk.
- Windows kräver PE32+ för x86_64 med körbar sektion. Verktyget skiljer EXE från DLL och kontrollerar att programmens startadresser hör till en körbar sektion.
- macOS kräver en universell Mach-O per fil med både x86_64 och arm64. Kontrollen läser både arkitekturtabellen och varje inre huvud, skiljer program från dynamiska bibliotek och granskar intervall och körbara segment.
- Godot 4.8 kräver i denna profil separat, okrypterad PCK i format 4 med relativa offset. Verktyget läser katalogen, kontrollerar posternas gränser och söker `project.binary` med `ECFG` samt `.godot/extension_list.cfg` med `res://klient.gdextension`.
- I packade `klient.gdextension` ska `entry_symbol` vara `"gdext_rust_init"`. Under `[libraries]` ska `linux.release.x86_64` eller `windows.release.x86_64` för respektive plattform ange `"res://bin/libklient.so"` eller `"res://bin/klient.dll"`. Mac-klienten använder `macos.release = "res://bin/libklient.dylib"`. Två separata val för `macos.release.x86_64` och `macos.release.arm64` med samma sökväg fungerar också i kontrollen.

## Prov och gränser

```sh
python3 -B -m unittest discover -s tools/desktop -v
```

[test_check.py](test_check.py) skapar syntetiska filhuvuden, PCK-kataloger och plist-filer i tillfälliga mappar. De positiva fallen täcker alla tre profilerna på POSIX, inklusive två varianter av Mac-tabellen. De negativa fallen omfattar bland annat fel arkitektur under rätt filnamn, tunna eller överlappande Mac-delar, avklippta filer, fel bibliotekstyp, saknad server, saknad körbit och fel releaseval. På Windows hoppas två Unix-specifika prov över.

Det här är en strukturkontroll för det angivna formatet. Den verifierar varken faktisk programkod, exporterade symboler, bibliotekens beroenden, signering, notarisation, rättigheter hos en annan användare eller innehållet i hela PCK-filen. Ett positivt syntetiskt test säger inget om spelbarhet. Prova varje skarp export på målplattformen med klientstart, lokal server, sparning, omstart och anslutning. För macOS behövs prov på både Intel och Apple Silicon. För Steam återstår separat kontroll av installation, startkommando, uppdatering och bevarade sparfiler via en faktisk testgren.


## Valfritt provbygge på Mac

[build_macos.py](build_macos.py) är ett separat lokalt byggförsök. Förbered en Mac med Godot 4.8 och motsvarande exportmallar, Apples kommandoradsverktyg inklusive SDK, `lipo` och `codesign`, Rust för edition 2024 och målen `aarch64-apple-darwin` och `x86_64-apple-darwin`. Beroendena i `Cargo.lock` måste finnas i den lokala Cargo-cachen. Skriptet installerar ingenting, kräver ingen inloggning och gör ingen uppladdning.

```sh
python3 tools/desktop/build_macos.py --godot /Applications/Godot.app/Contents/MacOS/Godot
```

Utelämna `--godot` om miljövariabeln `GODOT` pekar på programmet eller om kommandot `godot` finns i sökvägen.

1. Skriptet skapar en arbetskopia av `spel/` i systemets tillfälliga katalog. Enbart kopian får profilen `LocalMac`. Bygget validerar Mac-valen i `klient.gdextension` och skriver importlistan `.godot/extension_list.cfg`. Det lokala paket-id:t är `local.veyr.breathing`.
2. Cargo kör `--frozen` för `klient` och `server` med återanvändning av projektets `target/` och rätt arkitektur för respektive binär. `lipo` förenar biblioteken. Biblioteket signeras lokalt före Godots import. Klienten kommer från den universella Mac-exportmallen. Felrader med `ERROR:` stoppar försöket även om Godot returnerat 0.
3. De två serverbyggena förenas och placeras bredvid programmet. Skriptet lägger `CREDITS.md`, eventuella `LICENSE*`-filer, `licenser/`, `SERVER.md` och `HJALP.md` i `Contents/Resources/`. Bibliotek, server och app signeras lokalt med ad hoc-signatur. Skriptet kör `codesign --verify --deep --strict` och paketkontrollen ovan.
4. Vid godkänt resultat flyttas appen till `build/macos/Breathing in the open.app`. En upptagen mapp lämnas kvar och nästa lediga mapp väljs, exempelvis `build/macos-2/`. Läs den utskrivna sökvägen. Vid fel tas den tillfälliga kopian bort.

5. Skriptet packar även `Veyr-Etapp-2-macOS.zip` i den valda byggmappen. Det provar att packa upp arkivet och verifierar kopian med både `codesign` och `check.py`. Välj arkivet för att flytta spelet. Synkroniserade dokumentmappar kan lägga till FinderInfo på en fristående app efter signering. På testmaskinen gav detta fel i strikt signaturkontroll av den flyttade appen. Arkivet klarade kontrollen efter uppackning utanför den synkroniserade mappen.

**Provstatus.** Godot 4.8 på macOS arm64 har byggt en universell klient, ett universellt tillägg och en universell server ur det riktiga projektet. Se [Mac-proven](../../docs/STAGE2.md) för gränser och utfall. Ad hoc-signaturen avser lokalt bruk. Distribution kräver en egen genomgång av signering, notarisering, licenser, dokumentation och plattformstester.

## Startprov av det egna Mac-arkivet

Kör bara ett eget lokalt bygge du litar på. Till skillnad från strukturkontrollen startar detta prov den uppackade appen och dess server. Använd sökvägen som byggskriptet skrev ut.

```sh
python3 -B tools/desktop/prova_macos.py build/macos/Veyr-Etapp-2-macOS.zip
```

Varje körning får ett eget tillfälligt hem med både `HOME` och `CFFIXED_USER_HOME`. Verktyget kontrollerar att en egen värld har skapats där. Det skriver ut arkivets SHA-256 och motorns loggar för klient, verktyg vid bäcken, flygtur norrut, gruppresa och handel. Standardläget kör proven i följd. Med `--parallellt` körs högst tre Godot-processer på samma gång. Ingen av körningarna kan ersätta en grafisk granskning. Kör mätning av kapacitet separat.

### Flygning med spelkamera

I startprovet `norr` ska spelaren nå den första ön med vingen, hitta uppvinden och landa på nästa ö. En landning genom klättring underkänns. I det uppackade arkivet körs provet utan grafik.

För bildgranskning från ett källbygge med färdigt klientbibliotek och server kan du använda en ny tillfällig profil. Kör från projektroten.

```sh
prov="$(mktemp -d)"
HOME="$prov" CFFIXED_USER_HOME="$prov" godot --path spel -- norr "ut=$prov"
```

Håll fönstret synligt och låt provet styra. Kontrollera att det finns sju PNG-bilder och att loggen visar två rader med bildintervall, båda landningarna och slutraden `NORR KLART: 3 av 3 krav`. Mätningarna använder tiden mellan färdigritade bilder efter uppvärmning. Stäng andra prov innan du gör en prestandajämförelse. Bilder kan saknas i ett skymt fönster. Ett sådant prov ska redovisas som avbrutet.

### Långt prov med ny resenär

```sh
python3 -B tools/desktop/prova_macos.py --bara-genomspelning build/macos/Veyr-Etapp-2-macOS.zip
```

Det här provet tar flera minuter. Den automatiska spelaren går från Kite’s End genom The Bellfoundry till de fyra pelarna och vidare till smedjan, Gapet och The Last Exhalation. Spelet går i fyrdubbelt tempo. Resultatet kräver ett normalt avslut, egen sparfil, alla delmål längs provvägen och en enda slutmarkering utan motorfel. Ordningen gäller bara denna provspelare. De fem separata startproven och återbesöket körs med sina egna kommandon.

Kör en enda lång resa åt gången. Det fasta fröet i `genomspelning` kan ge två samtidiga resor samma lokala serverport även i separata hem. Mac-verktyget tar ett lås under körningen. En rå appstart utanför provverktyget ser inte låset. Om ingen sparvärld har skapats efter 45 sekunder avbryter verktyget med ett startfel. Den långa resan har fortfarande en total tidsgräns på 1 200 sekunder.

## Återbesök med en äldre karaktär

Bygg först ett eget lokalt arkiv från revision `ae514ee` och ett från den nya versionen. Ange de två sökvägarna i den ordningen.

```sh
python3 -B tools/desktop/prova_aterbesok.py build/gammal/Veyr-Etapp-2-macOS.zip build/ny/Veyr-Etapp-2-macOS.zip
```

Programmet packar upp, kontrollerar och kör båda apparna. Ett enda tillfälligt hem används för de båda starterna. Den första klienten skapar Knappen och en sparvärld. Provet väljer J och K i det gamla inställningsformatet. Den nya klienten återvänder till sparplatsen och provar bälgen. Programmet jämför identitet, frön och saldon och kör integritetskontroll på databasen efter varje avslut. Kör provet för sig eftersom det gamla klientprovet också använder en bestämd testport.

## Lokal förhandsgranskning inför Steam

[steam_preview.py](steam_preview.py) skriver fyra VDF-filer för lokal granskning. Ge skriptet en ren byggrot med katalogerna `linux/`, `windows/` och `macos/`. Lägg den önskade appkopian i `macos/Breathing in the open.app`. Använd ett POSIX-system som bevarar körbitarna. Följande exempel förutsätter att miljövariablerna innehåller de numeriska ID:n som hör till spelet och de tre depåerna i Steamworks.

```sh
python3 tools/desktop/steam_preview.py build build/steam-preview \
  --app "$APP_ID" --linux "$LINUX_DEPOT" --windows "$WINDOWS_DEPOT" --macos "$MAC_DEPOT"
```

Skriptet läser paketen, avvisar bland annat sparvärldar, loggar och dolda filer samt kräver en ny målkatalog. Granska samtliga filer manuellt innan någon distribution. De genererade definitionerna använder absoluta sökvägar, en separat depå per system och `Preview` satt till 1. Ingen publiceringsgren anges. Inga konton, uppladdningar eller Steam-kommandon används av skriptet. [SteamPipe](https://partner.steamgames.com/doc/sdk/uploading) beskriver hur en behörig byggare senare kan kontrollera en sådan definition mot den faktiska partnerkonfigurationen. Verifiera installationssökvägar, startalternativ och körbarhet efter butikens leverans.

**Prov på Linux.** Två tester i [test_steam_preview.py](test_steam_preview.py) kontrollerar depåkopplingar, förhandsläge och felvägar med syntetiska paket. Kör alla tester med `python3 -B -m unittest discover -s tools/desktop -v`. Ett riktigt AppID, SteamPipe och installation från Steam har inte prövats.
