extends Node
## All text i spelet, på svenska och engelska. Nyckel -> [sv, en].

signal bytt
var sprak := 0

# Gemensamma namn enligt N-01. Id och språkberoende repliker hålls åtskilda.
const BYAR := ["Old Kettle", "Brindlewick", "Crow's Rest", "Reedle"]
const HOG := "The High Drift"
const YTA := "The Reach"
const DJUP := "The Underfold"
const START := "Kite's End"
const KAJ := "Little Kettle"
const FORRAD := "The Flour Vault"
const MARKNAD := "Leth"
const SLATT := "The Common"
const PASSAGE := "Old Survey"
const SPEGEL := "The Inverted Dial"
const BERG := "Mount Orrek"

const T := {
	"bekrafta_folk": ["Bekräfta mitt val", "Confirm my choice"],
	"foljare_om": ["När ni startar kan upp till %d följeslagare ta lediga platser. Gruppen rymmer %d. Ett pågående försök behåller sin grupp.", "Up to %d companions can take empty places when you start. The party holds %d. A run in progress keeps its party."],
	"grupp_inga": ["Gruppmedlemmar inom 70 m följer med in.", "Party members within 70 m will enter with you."],
	"foljare_ingang": ["Välj följeslagare vid ingången till en dungeon eller raid.", "Choose companions at a dungeon or raid entrance."],
	"ledare_0": ["Nella Voss · bagare", "Nella Voss · baker"],
	"ledare_1": ["Edda Quill · lots", "Edda Quill · pilot"],
	"ledare_2": ["Tallis Reed · spejare", "Tallis Reed · scout"],
	"ledare_3": ["Toma Rill · instrumentmakare", "Toma Rill · instrument maker"],
	"ledare_4": ["Bram Oakes · hamnfogde", "Bram Oakes · harbourmaster"],
	"ledare_5": ["Mara Finch · segelmakare", "Mara Finch · sailmaker"],
	"flera": ["Spela tillsammans", "Play together"],
	"utseende": ["Utseende", "Appearance"],
	"vrid_v": ["Vrid åt vänster", "Turn left"],
	"vrid_h": ["Vrid åt höger", "Turn right"],
	"byt_sjal": ["Sjal", "Scarf"],
	"sjal_0": ["Ringblomma", "Marigold"],
	"sjal_1": ["Rönnbär", "Rowan"],
	"sjal_2": ["Himmel", "Sky"],
	"sjal_3": ["Viol", "Violet"],
	"visa_rad": ["Visa råd och vägvisning", "Show tips and directions"],
	"g_broms": ["Håll bromsen", "Hold the brake"],
	"g_lucka": ["Håll luckan öppen", "Hold the hatch open"],
	"g_slapp": ["Släpp", "Let go"],
	"g_lossa_lina": ["Lossa linan", "Untie the line"],
	"o_hall": ["Be en följeslagare hålla kvar", "Ask a companion to hold it"],
	"o_slapp": ["Be följeslagaren släppa", "Ask them to let go"],
	"o_fanga": ["Stå beredd eller följ", "Stand ready or follow"],
	"order_hall": ["Jag håller den.", "I’ll hold it."],
	"order_slapp": ["Släpper!", "Letting go!"],
	"order_fanga": ["Jag står beredd.", "Standing by."],
	"order_folj": ["Vi följer dig.", "We’re with you."],
	"order_nar_inte": ["Jag kommer inte fram dit.", "I can’t get there."],
	"klapp_hel": ["Kläppen kom hel fram till Old Kettle.", "The clapper reached Old Kettle in one piece."],
	"klapp_monster": ["Kläppen sprack. Old Kettle har fått gjutmönstret.", "The clapper cracked. Old Kettle received the casting pattern."],
	"tal_klapp_hel": ["Bra. Då kan jag lägga ifrån mig stekpannan.", "Good. I can put the pan down now."],
	"tal_klapp_monster": ["Hur många kan vi göra?", "How many can we make?"],
	"sc06_a": ["Axeln glöder!", "Axle's hot!"],
	"kista_vagn": ["Vagnen måste ner först.", "The cart has to come down first."],
	"pelare_luft": ["Håll luckorna öppna så att pelaren får luft.", "Keep the hatches open so the pillar can breathe."],
	"saker_eld": ["Lägret är säkrat. Här vaknar ni om ni faller.", "Camp secured. If you fall, you’ll wake here."],
	"pelare_ater": ["Luften tog slut. Väktaren har rest sig.", "The air ran out. The guardian has risen."],
	"vagn_kilad": ["Vagnen har fastnat. Håll en broms för att veva ner den.", "The cart is stuck. Hold a brake to winch it down."],
	"morker": ["Mörker %d %%", "Darkness %d %%"],
	"g_old_survey": ["Upp till Old Survey", "Ascend to Old Survey"],
	"g_mjolvalv": ["Ner till The Flour Vault · PvP och tryck efter 12 m", "Descend to The Flour Vault · PvP and pressure beyond 12 m"],
	"g_little_kettle": ["Upp till Little Kettle", "Ascend to Little Kettle"],
	"g_old_kettle": ["Till Old Kettle", "Travel to Old Kettle"],
	"g_valj_folk": ["Välj folk", "Choose your people"],
	"g_sten": ["Ta upp stenen", "Pick up stone"],
	"g_lagg_sten": ["Lägg ner stenen", "Put down stone"],
	"g_vikt": ["Fäst stenen i linan", "Attach stone to line"],
	"g_lossa": ["Lossa stenen", "Untie stone"],
	"skydd": ["Fredad kaj", "Sheltered dock"],
	"vila": ["Vapenvila", "Truce"],
	"valj_marke": ["Markera på kompassen", "Mark on compass"],
	"over": ["%d m högre", "%d m above"],
	"under": ["%d m lägre", "%d m below"],
	"kart_hojd": ["Höjd %d m", "Elevation %d m"],
	"bok": ["Fälthandbok", "Field guide"],
	"nasta": ["Nästa", "Next"], "forra": ["Föregående", "Previous"],
	# Meny
	"markt_kort": ["märkt", "marked"], "oster": ["Ö", "E"], "vaster": ["V", "W"],
	"titel": ["Breathing in the Open", "Breathing in the Open"],
	"undertitel": ["Världen håller andan. Lär den att andas igen.", "The world is holding its breath. Teach it to breathe again."],
	"spela_ensam": ["Spela på egen dator", "Play on this computer"],
	"spela_ensam_om": ["Fungerar utan nät. Världen sparas här.", "Works offline. The world is saved here."],
	"oppna": ["Öppna min värld för andra", "Open my world to others"],
	"oppna_om": ["Servern körs på din dator. Andra ansluter till din adress.", "The server runs on your computer. Others connect to your address."],
	"anslut": ["Anslut till en värld", "Join a world"],
	"adress": ["Serveradress", "Server address"], "namn": ["Namn", "Name"], "fortsatt": ["Fortsätt", "Continue"], "tillbaka": ["Tillbaka", "Back"], "stang": ["Stäng", "Close"],
	"installningar": ["Inställningar", "Settings"], "avsluta": ["Avsluta", "Quit"], "till_menyn": ["Till huvudmenyn", "Main menu"],
	"importera": ["Importera", "Import"], "exportera": ["Spara karaktären som fil", "Save character to file"],
	"exporterad": ["Karaktären är sparad: %s", "Character saved: %s"], "importerad": ["Karaktären är hämtad. Starta spelet för att ta med den.", "Character loaded. Start the game to bring it along."],
	"startar": ["Världen vaknar…", "The world is waking…"], "ansluter": ["Söker världen…", "Looking for the world…"], "loggar_in": ["Går in i världen…", "Entering the world…"],
	"varlden_upptagen": ["Din värld gick inte att öppna. Är spelet redan igång i ett annat fönster?", "Your world could not be opened. Is the game already running in another window?"],
	"fil_andrad": ["Filen är ändrad sedan den sparades. Bara namn och folk följde med.", "The file was changed after it was saved. Only name and people came along."],
	"tappad": ["Kontakten med världen bröts. Försöker igen…", "Lost contact with the world. Trying again…"], "server_saknas": ["Servern hittades inte bredvid spelet.", "The server was not found next to the game."],
	"skriv_namn": ["Karaktärens namn", "Character name"], "krediter": ["Om spelet", "About"],
	"om_text": ["Veyr har skapats med Godot, Rust och modeller från Blender. Menyillustrationerna är AI-genererade.\n\nDin värld sparas på din dator. Du kan bjuda in vänner och spela utan nät. Du kan också spara din karaktär som fil och ta med den till en annan värld som tillåter det.", "Veyr is built in Godot and Rust with models from Blender. Menu illustrations are AI-generated.\n\nYour world is saved on your computer. Play offline or invite friends. You can also save your character to a file and bring it to another world that accepts imports."],
	# Inställningar
	"sprak": ["Språk", "Language"], "volym": ["Ljud", "Sound"], "musik": ["Musik", "Music"], "kanslighet": ["Kamerans fart", "Camera speed"], "vand_y": ["Vänd kameran upp och ner", "Invert camera Y"],
	"grafik": ["Grafik", "Graphics"], "lag": ["Låg", "Low"], "mellan": ["Mellan", "Medium"], "hog": ["Hög", "High"], "sikt": ["Hur långt du ser", "View distance"], "helskarm": ["Helskärm", "Fullscreen"], "vsync": ["Vänta på skärmen (vsync)", "Vertical sync"],
	"textstorlek": ["Textstorlek", "Text size"], "mindre_rorelse": ["Lugnare bild utan skakning och oskärpa", "Reduce motion, shake and blur"], "rorelseoskarpa": ["Rörelseoskärpa", "Motion blur"], "farger": ["Tydligare färger för vän och fiende", "Clearer colours for friend and foe"], "vaxla_spring": ["Tryck en gång för att springa", "Press once to run"], "vaxla_parera": ["Tryck en gång för att parera", "Press once to guard"], "visa_natlage": ["Visa bildfrekvens och nät", "Show frame rate and network"],
	"kontroller": ["Tangenter och knappar", "Keys and buttons"], "aterstall": ["Återställ alla", "Reset all"], "tryck_ny": ["Tryck en ny knapp… (Esc avbryter)", "Press a new key… (Esc cancels)"], "krock": ["Den används redan till: %s. De har bytt plats.", "Already used for: %s. They have swapped."],
	"tangent": ["Tangent eller mus", "Key or mouse"], "kontroll": ["Handkontroll", "Gamepad"], "allmant": ["Allmänt", "General"], "pa": ["På", "On"], "av": ["Av", "Off"],
	# Handlingar
	"a_fram": ["Framåt", "Forward"], "a_bak": ["Bakåt", "Back"], "a_vanster": ["Vänster", "Left"], "a_hoger": ["Höger", "Right"], "a_hopp": ["Hoppa, glid, klättra", "Jump, glide, climb"], "a_spring": ["Spring", "Run"], "a_slag": ["Slå", "Strike"], "a_hamta": ["Hämta material", "Gather material"], "a_bruka": ["Använd verktyg", "Use tool"], "a_parera": ["Parera", "Guard"], "a_rulla": ["Rulla undan", "Roll"], "a_anvand": ["Använd, prata, rid", "Use, talk, ride"], "a_byt": ["Växla verktyg", "Switch tool"], "a_surf": ["Surfa på skölden", "Shield surf"], "a_vissla": ["Vissla på riddjur eller följeslagare", "Whistle for mount or companion"], "a_ata": ["Ät", "Eat"], "a_vaska": ["Väska och folk", "Bag and people"], "a_karta": ["Karta", "Map"], "a_chatt": ["Chatt", "Chat"], "a_meny": ["Meny", "Menu"], "a_titta_v": ["Titta åt vänster", "Look left"], "a_titta_h": ["Titta åt höger", "Look right"], "a_titta_u": ["Titta uppåt", "Look up"], "a_titta_n": ["Titta nedåt", "Look down"],
	# Verktygets id är materialets index + 1. Tomma händer saknar material.
	"verktyg_0": ["Tomma händer", "Empty hands"],
	"verktyg_1": ["Handbälg", "Hand bellows"],
	"verktyg_2": ["Glödtång", "Ember tongs"],
	"verktyg_3": ["Vattenflaska", "Water bottle"],
	"verktyg_4": ["Isskopa", "Ice scoop"],
	"verktyg_5": ["Kondensator", "Capacitor"],
	"hamta_1": ["Ta glöd", "Gather embers"],
	"hamta_2": ["Fyll flaskan", "Fill bottle"],
	"hamta_3": ["Fyll isskopan", "Fill ice scoop"],
	"hamta_4": ["Ladda kondensatorn", "Charge capacitor"],
	"verktyg_om": ["Växla verktyg med {byt}. Vid en källa hämtar {hamta} material och väljer rätt verktyg. Sikta och använd det med {bruka}.", "Switch tools with {byt}. At a source, {hamta} gathers material and selects the right tool. Aim and use it with {bruka}."],
	"kalla_1": ["Luft finns överallt. Prova på klockans kläpp.", "Air is all around you. Try moving the bell’s clapper."],
	"kalla_2": ["Ta glöd från en lägereld. Torrt gräs fattar lätt eld.", "Take embers from a campfire. Dry grass catches easily."],
	"kalla_3": ["Hämta vatten i en bäck eller sjö. Släck en brand.", "Collect water from a stream or lake. Put out a fire."],
	"kalla_4": ["Skopa upp snö. Frys en väg över vattnet.", "Scoop up snow. Freeze a path across the water."],
	"kalla_5": ["Ladda vid en åskväxt. Våta mål leder ström.", "Charge at a storm plant. Wet targets conduct electricity."],
	# Flikar
	"vaska": ["Väska", "Bag"], "tillverka": ["Tillverka", "Craft"], "karta": ["Karta", "Map"], "grupp": ["Folk och grupp", "People and group"], "klan": ["Klan och bas", "Clan and base"], "handel": ["Handel", "Trade"], "folken": ["De fyra folken", "The four peoples"],
	"tom_vaska": ["Väskan är tom.", "Your bag is empty."], "ata": ["Ät", "Eat"], "bar": ["Bär", "Wear"], "ta_av": ["Ta av", "Take off"], "drakt": ["Dräkt", "Outfit"], "vapen": ["Vapen", "Weapon"], "inget": ["Inget", "Nothing"], "bris": ["Breeze", "Breeze"],
	"kostar": ["Kostar", "Costs"], "gor": ["Gör", "Make"], "laga_vid": ["Mat lagas vid en lägereld. Utrustning smids i en smedja.", "Cook at a campfire. Forge gear at a smithy."],
	"suckar": ["Antal Sigh du hittat · %d", "Sighs found · %d"], "hjartan": ["Hjärtan", "Hearts"], "ork": ["Ork", "Stamina"],
	"i_narheten": ["I närheten", "Nearby"], "ingen_nara": ["Ingen annan spelare är nära.", "No other player is near."], "bjud": ["Bjud in", "Invite"], "byt": ["Byt", "Trade"], "duell": ["Duell", "Duel"], "blockera": ["Blockera", "Block"], "avblockera": ["Häv blockering", "Unblock"], "rapportera": ["Anmäl", "Report"], "ja": ["Ja", "Yes"], "nej": ["Nej", "No"], "lamna": ["Lämna", "Leave"], "din_grupp": ["Din grupp", "Your group"], "ingen_grupp": ["Du är inte i någon grupp.", "You are not in a group."],
	"kalla": ["Ta med en följeslagare", "Bring a companion"], "skicka_hem": ["Skicka hem följeslagarna", "Send companions home"], "ar_inne": ["I världen nu: %d", "In the world now: %d"],
	"grunda_klan": ["Grunda klan", "Found clan"], "klannamn": ["Klanens namn", "Clan name"], "din_klan": ["Din klan: %s", "Your clan: %s"], "ingen_klan": ["Du är inte med i någon klan.", "You are not in a clan."], "grunda_bas": ["Ta tomten här (12 Timber, 6 Stone)", "Claim this plot (12 Timber, 6 Stone)"], "bygg": ["Bygg framför dig", "Build in front of you"], "bas_timme": ["Vi vill försvara basen klockan", "We want to defend the base at"], "baser": ["Baser i världen", "Bases in the world"], "belagra": ["Belägra", "Besiege"], "belagras": ["Belägras av %s", "Besieged by %s"], "inga_baser": ["Ingen klan har byggt än.", "No clan has built yet."],
	"marknad": ["Marknaden i Leth", "Market in Leth"], "salj": ["Sälj", "Sell"], "dra_tillbaka": ["Dra tillbaka", "Withdraw"], "kop": ["Köp", "Buy"], "antal": ["Antal", "Amount"], "pris": ["Pris", "Price"], "uppdatera": ["Se varorna", "See the goods"], "inga_bud": ["Inget är till salu just nu.", "Nothing is for sale right now."], "karavan": ["Skicka en karavan till", "Send a caravan to"], "karavan_om": ["Följ vagnen. Ju längre väg, desto mer betalt. Andra kan råna den.", "Follow the wagon. The longer the road, the better the pay. Others may rob it."],
	"byte_med": ["Byte med %s", "Trade with %s"], "du_ger": ["Du ger", "You give"], "du_far": ["Du får", "You receive"], "lagg_i": ["Lägg till", "Add"], "godkann": ["Godkänn", "Accept"], "avbryt": ["Avbryt", "Cancel"], "godkant": ["Godkänt", "Accepted"], "vantar": ["Väntar", "Waiting"],
	"valj_folk": ["Var hör du hemma?", "Where is home?"], "valj_folk_om": ["Ditt folk avgör vilka du kan möta i strid. Du kan använda alla redskap och resa med vem du vill. Valet är bestående.", "Your people determine whom you may fight. Use any gear and travel with anyone. This choice is permanent."], "valj": ["Välj", "Choose"], "valj_senare": ["Välj senare", "Choose later"],
	"folk_0": ["Vi smider där berget andas. Ta ett bröd medan det är varmt.", "We forge where the mountain breathes. Take a loaf while it’s warm."], "folk_1": ["Vid högvatten kan vi ro ända fram till köksfönstret.", "At high tide we can row all the way to the kitchen window."], "folk_2": ["Repet håller för två. Oftast är man två.", "The rope holds two. Most of the time there’s two."], "folk_3": ["Vi följer flocken. Ibland är det tvärtom.", "We follow the herd. Some days it’s the other way round."],
	"allierade": ["Allierade", "Allied"], "vaksamma": ["Vaksamma", "Wary"], "fientliga": ["Fientliga", "Hostile"], "fortroende": ["Handel och gemensamma äventyr höjer förtroendet. Rån och erövring sänker det.", "Trade and shared adventures raise trust. Robbery and conquest lower it."], "overmakt": ["%s håller minst fyra Windspires. Andra folk gör 15%% mer skada mot dem.", "%s hold at least four Windspires. Other peoples deal 15%% more damage to them."],
	"ga_in_fraga": ["Hur vill du gå in?", "How do you want to enter?"], "med_grupp": ["Utan följeslagare", "Without companions"], "med_foljare": ["Ta med följeslagare", "Bring companions"],
	"vakna": ["Vakna", "Wake up"], "foll": ["Du föll", "You fell"], "foll_om": ["Någon kan hjälpa dig upp, eller så vaknar du i trygghet.", "Someone can help you up, or you can wake somewhere safe."], "ga_ut": ["Gå ut härifrån", "Leave this place"],
	"meddelande": ["Skriv…", "Write…"], "skal": ["Varför? (valfritt)", "Why? (optional)"], "skicka": ["Skicka", "Send"],
	"k_Nara": ["Nära", "Near"], "k_Folk": ["Folk", "People"], "k_Grupp": ["Grupp", "Group"], "k_Klan": ["Klan", "Clan"], "k_Varlden": ["Världen", "World"], "timme_utc": ["(UTC)", "(UTC)"], "k_Viska": ["Viskar", "Whisper"],
	# Vad knappen gör
	"g_oppna": ["Öppna", "Open"], "g_ta_suck": ["Ta emot ett Sigh", "Collect a Sigh"], "g_prata": ["Prata", "Talk"], "g_klattra_upp": ["Klättra upp till knuten", "Climb up to the knot"], "g_hjalp_upp": ["Hjälp upp", "Help up"], "g_rid": ["Hoppa upp på", "Mount"], "g_kliv_av": ["Kliv av", "Dismount"], "g_ga_in": ["Gå in i", "Enter"],
	"el_0": ["Luft", "Air"], "el_1": ["Eld", "Fire"], "el_2": ["Vatten", "Water"], "el_3": ["Köld", "Cold"], "el_4": ["Blixt", "Lightning"],
	"zon_0": ["Fredad himmel", "Sheltered sky"], "zon_1": ["Fredat land", "Sheltered land"], "zon_2": ["Öppet land", "Open land"], "zon_3": ["Krigszon", "War zone"], "zon_4": ["PvP och tryck i djupet", "PvP and pressure at depth"],
	"rad_0": ["Titta omkring och gå med {fram}{vanster}{bak}{hoger}.", "Look around and walk with {fram}{vanster}{bak}{hoger}."],
	"rad_1": ["Vid lägerelden kan du ta glöd med {hamta}. Glödtången kommer fram av sig själv.", "Press {hamta} by the campfire to take embers. You’ll equip the tongs automatically."],
	"rad_2": ["Sikta mot torrt gräs och använd glödtången med {bruka}. Elden följer vinden.", "Aim at dry grass and use the tongs with {bruka}. Fire follows the wind."],
	"rad_3": ["Varm luft stiger. Hoppa in i den med {hopp}, och tryck {hopp} igen för att fälla ut vingen.", "Warm air rises. Jump into it with {hopp}, then press {hopp} again to open your wing."],
	"rad_4": ["Du kan välja folk i menyn när du vill.", "Choose your people in the menu whenever you’re ready."],
	"rad_5": ["Vill du till %s? Hoppa och fäll ut vingen i luften.", "Heading for %s? Jump and open your wing in the air."],
	"rad_6": ["En Breath Pillar i %s behöver luft. Du kan ta med följeslagare in.", "A Breath Pillar in %s needs air. You can take companions inside."],
	"rad_7": ["Alla fyra pelare andas. Vägen ner vid Old Survey är öppen.", "All four pillars breathe. The way down at Old Survey is open."],
	"rad_8": ["The First Breath sitter fast under Skeld. Få den på knä och klättra upp. Välj verktyg efter knutens material.", "The First Breath is trapped below Skeld. Bring it to its knees and climb up. Choose a tool to match the knot’s material."],
	"rad_9": ["Världen andas ut. Några dagar av ljus. Sedan börjar det om.", "The world breathes out. A few days of light. Then it begins again."],
	# Händelser
	"fick": ["+%s %s", "+%s %s"], "suck_hittad": ["Du har hittat ett Sigh. Totalt %s.", "A Sigh rises with you. Total found · %s"], "suck_redan": ["Det här andetaget känner du igen.", "You already know this breath."], "suck_frusen": ["Ett Sigh sitter fast i isen.", "A Sigh lies frozen in the ice."],
	"tamjd": ["%s litar på dig. Vissla så kommer den.", "%s trusts you. Whistle and it will come."], "duell_vann": ["Du vann duellen mot %s.", "You won the duel against %s."], "duell_forlorade": ["%s vann duellen.", "%s won the duel."], "duell_start": ["Duellen börjar!", "The duel begins!"],
	"bjuden_byt": ["%s vill byta saker med dig.", "%s wants to trade with you."], "bjuden_duell": ["%s utmanar dig på duell.", "%s challenges you to a duel."], "bjuden_grupp": ["%s bjuder in dig till sin grupp.", "%s invites you to their group."], "bjuden_klan": ["%s bjuder in dig till sin klan.", "%s invites you to their clan."],
	"belagring": ["%s belägrar %s. Striden börjar klockan %s.", "%s besiege %s. The fight begins at %s o'clock."], "byte_klart": ["Bytet är klart.", "The trade is done."], "byte_avbrutet": ["Bytet avbröts. Inget har bytt ägare.", "The trade was cancelled. Nothing changed hands."],
	"karavan_start": ["Karavanen rullar mot %s. Lasten är värd %s Breeze.", "The caravan rolls towards %s. The load is worth %s Breeze."], "karavan_framme": ["Karavanen är framme! Du fick %s Breeze.", "The caravan has arrived! You earned %s Breeze."], "karavan_ater": ["Karavanen vände om. Du fick tillbaka lasten.", "The caravan turned back. You got the load back."], "karavan_forlorad": ["Karavanen är förlorad.", "The caravan is lost."], "karavan_ranade": ["Ni rånade karavanen: %s Breeze.", "You robbed the caravan: %s Breeze."],
	"rapport_tack": ["Tack. Den som sköter världen kan läsa din anmälan.", "Thank you. Whoever runs this world can read your report."], "starkare": ["Du känner dig starkare.", "You feel stronger."], "valde_folk": ["Du hör till %s.", "You belong to %s."], "salt": ["Sålt: %s %s för %s Breeze.", "Sold: %s %s for %s Breeze."], "markt": ["%s jagar de svaga och är märkt för hela världen.", "%s preys on the weak and is marked for all the world."], "markt_stoppad": ["%s stoppade %s och fick %s Breeze.", "%s stopped %s and earned %s Breeze."],
	"pelare_vackt": ["En Breath Pillar i %s andas igen!", "A Breath Pillar in %s breathes again!"], "gapet_oppnas": ["Vägen ner vid Old Survey är öppen.", "The way down at Old Survey is open."], "befriad": ["The First Breath är fri. Världen andas ut!", "The First Breath is free. The world breathes out!"], "bas_fallen": ["Basen %s har fallit för %s.", "The base of %s has fallen to %s."], "behover_hjalp": ["Den är för stark för en ensam. Ta med fler.", "It is too strong for one. Bring others."], "kista_last": ["Kistan är låst så länge The Hush finns kvar här.", "The chest is locked while The Hush remains here."], "upptackt": ["Du är upptäckt!", "You have been seen!"], "vindpelare_tagen": ["%s har tagit en Windspire.", "%s have taken a Windspire."],
	# Nej
	"n_annat_folk": ["Hen hör till ett annat folk.", "They belong to another people."], "n_bara_i_la": ["Det går bara i Leth.", "You can only do that in Leth."], "n_bas_skyddad": ["Den basen är fredad just nu.", "That base is protected right now."], "n_behover_lager": ["Du behöver stå vid en lägereld.", "You need to stand by a campfire."], "n_behover_smedja": ["Du behöver stå vid en smedja.", "You need to stand by a smithy."], "n_belagrad": ["Det går inte under en belägring.", "Not during a siege."], "n_fel_byt": ["Bytet stämmer inte längre.", "The trade is no longer valid."], "n_fel_namn": ["Det namnet går inte att använda.", "That name cannot be used."], "n_fel_plats": ["Det går inte att göra här.", "You cannot do that here."], "n_finns_inte": ["Det finns inte längre.", "It is no longer there."], "n_for_langt": ["Det är för långt bort.", "It is too far away."], "n_grupp_full": ["Gruppen är full.", "The group is full."], "n_har_bas": ["Klanen har redan en bas.", "Your clan already has a base."], "n_har_inte": ["Du har inte det.", "You do not have that."], "n_har_inte_rad": ["Du har inte råd.", "You cannot afford it."], "n_har_vagn": ["Du har redan en vagn på väg.", "You already have a wagon on the road."], "n_i_strid": ["Inte mitt i en strid.", "Not in the middle of a fight."], "n_ingen_bas": ["Klanen har ingen bas.", "Your clan has no base."], "n_ingen_sadan": ["Hittar ingen med det namnet.", "No one by that name was found."], "n_ingen_ingang": ["Här finns ingen ingång.", "There is no entrance here."], "n_inte_ledare": ["Bara ledaren kan göra det.", "Only the leader can do that."], "n_klan_for_ny": ["Klanen är för ny för det.", "The clan is too new for that."], "n_redan_belagrad": ["Den belägras redan.", "It is already under siege."], "n_redan_klan": ["Hen är redan med i en klan.", "Already in a clan."], "n_redan_valt": ["Du har redan valt folk.", "You have already chosen a people."], "n_saknar_material": ["Du saknar material.", "You lack materials."], "n_samma_folk": ["Ni hör till samma folk.", "You belong to the same people."], "n_upptagen": ["Hen är upptagen.", "They are busy."], "n_fel_nyckel": ["Namnet är taget av någon annan i den här världen.", "Someone else has that name in this world."], "n_fel_version": ["Spelet och världen har olika versioner.", "The game and the world have different versions."], "n_full": ["Den som kör världen har satt ett tak, och det är nått.", "Whoever runs this world has set a limit, and it is reached."], "n_import_av": ["Den här världen tar inte emot karaktärer utifrån.", "This world does not accept outside characters."], "n_ingen_varld": ["Världen svarar inte.", "The world does not answer."], "n_namn_upptaget": ["Namnet är upptaget.", "That name is taken."], "n_fel_fil": ["Filen går inte att läsa.", "The file cannot be read."], "n_fel": ["Det gick inte.", "That did not work."],
	# Folk som pratar
	"tal_ledare_0": ["Min deg vet vad som händer under berget. När Orrek drar in luft sjunker varenda limpa.", "My dough knows what goes on under the mountain. When Orrek draws breath, every loaf sinks."],
	"tal_ledare_1": ["The Sparkmother har spunnit fast pelaren. Stå för allt i världen inte i vattnet när hon sjunger.", "The Sparkmother has spun the pillar shut. Whatever you do, stay out of the water when she sings."],
	"tal_ledare_2": ["Hör du? Inte ens snön viskar. The Icefather håller pelaren i sin hand. Ta med glöd i tången.", "Hear that? Not even the snow whispers. The Icefather holds the pillar in his fist. Bring embers in your tongs."],
	"tal_ledare_3": ["Åskan går runt oss numera. The Emberborn har slagit rot i pelaren. Fyll vattenflaskan innan du går.", "Thunder walks around us these days. The Emberborn has taken root in the pillar. Fill your water bottle before you go."],
	"tal_ledare_4": ["Välkommen till Leth. Fyra folk vid samma bord, och allihop tror att det är fel på min våg.", "Welcome to Leth. Four peoples at one table, and every last one thinks my scales are off."],
	"tal_ledare_5": ["Lägg inga stenar på trappan. Jag gjorde det en gång. Morgonen därpå stod trappan vid bäcken.", "Keep stones off the doorstep. I tried it once. Next morning the step was down by the brook."],
	"tal_folk_0": ["Blöt kläderna innan du går över glöden. Men frys inte efteråt.", "Dampen your clothes before crossing the embers. Just don’t freeze afterwards."], "tal_folk_1": ["En Copperjaw blir snäll om någon rider tills den tröttnar. Det tar sin lilla tid.", "A Copperjaw turns gentle if you ride it until it tires. It takes a while."], "tal_folk_2": ["Min mormor smidde i pelarens drag. Nu får jag trampa bälgen själv.", "My grandmother forged in the pillar’s draught. Now I work the bellows myself."],
	"tal_folk_3": ["Fyll isskopan i snön. Med lite tur har du snart en väg över sjön.", "Fill the ice scoop in the snow. With a little luck you’ll soon have a road across the lake."], "tal_folk_4": ["Ånga läker alla som står i den. Alla. Tänk på det i en strid.", "Steam heals all who stand in it. All. Remember that in a fight."], "tal_folk_5": ["Det sitter någon som suckar uppe på klippan. Jag når inte dit.", "Something is sighing up on the cliff. I cannot reach it."],
	"tal_folk_6": ["Slå hårt på det som är fruset. Hårt, sa jag. Ett enda slag räcker.", "Strike hard at what is frozen. Hard, I said. One blow is enough."], "tal_folk_7": ["Bergen som går kommer förbi här på kvällarna. De bryr sig inte om att man åker med.", "The walking mountains pass here in the evenings. They do not mind passengers."], "tal_folk_8": ["Drick något varmt innan du går upp. Fjället tar den som fryser.", "Drink something warm before you climb. The fell takes those who freeze."],
	"tal_folk_9": ["Jag laddar min kondensator vid åskväxten. Sen håller jag mig torr. Blixten väljer den blöta.", "I charge my capacitor at the storm plant. Then I stay dry. Lightning picks the wet one."], "tal_folk_10": ["Man springer aldrig ikapp en Skerrick. Smyg, eller var fler.", "You can’t outrun a Skerrick. Sneak up, or bring friends."], "tal_folk_11": ["När världen andas ut stiger luften ur hålen i marken. Då flyger till och med jag.", "When the world breathes out, air rises from the holes in the ground. Then even I can fly."],
	"tal_folk_12": ["Karavanerna betalar bäst när vägen är farlig.", "Caravans pay best when the road is dangerous."], "tal_folk_13": ["Jag har sålt till alla fyra folken i dag. De klagar på samma saker.", "I have sold to all four peoples today. They complain about the same things."], "tal_folk_14": ["Har du varit nere i mörkret? Inte jag heller. Men de som kommer upp betalar bra.", "Have you been down in the dark? Nor have I. But those who come back up pay well."],
}
func t(k: String, arg: Array = []) -> String:
	if not T.has(k):
		return "[" + k + "]"
	var s: String = T[k][sprak]
	return s % arg if arg.size() > 0 and s.contains("%") else s
func verktyg(id: int, j: Dictionary) -> String:
	var namn := t("verktyg_%d" % id)
	if id < 2: return namn
	return "%s  %d/%d" % [namn, j.mangd[id - 1], j.kapacitet]
func finns(k: String) -> bool:
	return T.has(k)
func byt(n: int) -> void:
	sprak = n
	bytt.emit()
## Servern skickar titlar som nycklar (@ledare_0). Egennamn skickas som de är.
func namn(n: String) -> String: return t(n.substr(1)) if n.begins_with("@") else n


# Samma gränser som i karna/src/samhalle.rs. Vapenvilan ändrar inte grundvärdet.
func relation(varde: float, vapenvila: bool) -> String:
	if vapenvila: return "vila"
	if varde < 33.0: return "fientliga"
	return "allierade" if varde >= 67.0 else "vaksamma"

# Kartan och platsrubriken läser samma adress. Risk kommer från Rust, aldrig från kartans färg.
func plats(tb: Dictionary, p: Vector3, region: int, zon: int, mall: int) -> Array:
	if mall >= 0:
		return [tb.mallar[mall].namn[sprak], "", ""]
	var q := Vector2(p.x, p.z)
	if p.y < -340.0:
		if zon == 0: return [FORRAD, DJUP, t("skydd")]
		if q.length() < 45: return [SPEGEL, DJUP, t("zon_4")]
		return [DJUP, "", t("zon_4")]
	if p.y > 125:
		if q.distance_to(Vector2(120, 300)) <= 36 and p.y > 294:
			return [START, HOG, t("zon_0")]
		if q.distance_to(Vector2(0, 562)) <= 22 and absf(p.y - 240.0) < 24:
			return [KAJ, HOG, t("zon_0")]
		return [HOG, "", t("zon_0")]
	var skydd := t("zon_%d" % [1, 2, 3, 4, 1][zon])
	if q.distance_to(tb.la) < 130: return [MARKNAD, YTA, skydd]
	if q.length() < 50: return [PASSAGE, YTA, skydd]
	for i in 4:
		if q.distance_to(tb.byar[i]) < 88: return [BYAR[i], YTA, skydd]
		if q.distance_to(tb.dungeons[i]) < 32: return [tb.mallar[i].namn[sprak], YTA, skydd]
	if q.distance_to(tb.regioner[0].mitt) < 108: return [BERG, YTA, skydd]
	if zon == 2: return [SLATT, YTA, skydd]
	if region >= 0: return [tb.regioner[region].namn[sprak], YTA, skydd]
	return [YTA, "", skydd]
