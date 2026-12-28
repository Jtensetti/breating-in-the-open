# Ägande, hosting och livslängd

Principen från Stop Killing Games: **ett köpt spel ska gå att spela även när vi har slutat bry oss.** Här är det inte en plan för spelets slut, utan hur spelet är byggt från första dagen.

## Löftena

Varje löfte har ett test som ska gå igenom före varje utgåva.

| # | Löfte | Så bevisas det |
|---|---|---|
| 1 | Hela spelet går att spela klart ensam och utan nät | Genomspelning med nätverket avstängt |
| 2 | Spelet startar utan Steam, konto eller aktivering | Bygget startas på en ren maskin utan Steam |
| 3 | Servern följer med spelet, samma version, gratis | Servern startas ur det levererade paketet |
| 4 | Man kan spela ihop utan våra servrar | Två klienter ansluter via IP-adress med vår infrastruktur borta |
| 5 | Världen är din: en dokumenterad fil du kan kopiera, flytta och säkerhetskopiera | Fil flyttas från klient till server och tillbaka |
| 6 | Äldre versioner går att köra, uppdateringar tvingas inte in | Versionerna sparas och sparfiler migreras med kopia |
| 7 | Inget innehåll bakom säsonger, mikrotransaktioner eller tidsfönster | Granskning av innehållslistan |

Dessutom:

- **Inget får bero på att många spelar.** Folken, följeslagarna och politiken drivs av spelet självt. Ett spel som behöver tusen samtidiga spelare dör med dem, även om servern finns kvar.
- **Ingen insamling av speldata** utan att spelaren slår på den.
- **Moddning är tillåten.** Data ligger i öppna format.

Steam säljer formellt en licens, inte ägande. Det kan vi inte ändra, men vi kan se till att den som har filerna aldrig behöver oss. Ett DRM-fritt bygge på itch.io, och eventuellt GOG som väljer sina spel själva, gör löftet tydligare.

## Hosting

| Sätt att spela | Vem är värd | Kostnad för oss |
|---|---|---|
| Ensam | Spelarens dator | 0 kr |
| Med vänner via Steam | En av spelarna, via Steams nät | Ingen egen server |
| Med vänner utan Steam | En av spelarna, via IP-adress eller lokalt nät | 0 kr |
| Värld som alltid är igång | Spelaren eller gruppen, med den medföljande servern på Linux, Windows eller i Docker | 0 kr |
| Officiell testvärld (valfri) | Vi, en liten virtuell server | Runt 6 € per månad före moms enligt prisjämförelser från 2026 |

Servern bestämmer utfallet i spelet. Klienten skickar bara vad spelaren vill göra. Nätverkslagret är utbytbart: Steam är en väg in, direkt anslutning en annan. All kod som rör Steam ligger i en modul som spelet klarar sig utan.

En central serverlista ingår inte i 1.0. Då finns heller ingen central tjänst som kan stängas av.

## När vi slutar

1. Sista versionen är redan komplett, så inget behöver låsas upp.
2. Servern, filformatet och nätverksprotokollet är dokumenterade och ligger i paketet.
3. Vi säger till minst sex månader innan spelet slutar säljas. De som köpt det behåller det.
4. Källkoden: **obeslutat.** Förslag: öppen källkod för servern från lansering, hela spelet när försäljningen upphör.

## Läget i EU

Enligt medierapporter svarade EU-kommissionen i juni 2026 att den inte föreslår någon lag nu, utan en frivillig uppförandekod. Löftena ovan är alltså vårt eget val och inte ett lagkrav. Kommissionens originaltext är inte läst. Kontrollera läget igen före lansering.
