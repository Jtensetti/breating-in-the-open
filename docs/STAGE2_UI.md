# Stage 2 · From a name to a playable world

The starting point was `design/veyr-kit-1.5.1` at `1ac5c26`. The [player guide](HJALP.md) explains the controls. [Simulation](STAGE2_SIM.md) covers rules, locations and network tests.

## Interface changes

* The start screen shows the actual island. Enter a name and start. **Play together** opens the address field and the option to host your own world. Earlier builds included a language switch here. The current interface uses English only.
* **Appearance** shows the traveller's in-game model with the same materials used in the world. Rotate it in eighth turns and try four scarf colours. The settings file stores your choice locally by name. Other players cannot yet see this colour and it does not travel with an exported character.
* Travellers begin empty-handed. **Tab** cycles through hand bellows, ember tongs, water bottle, ice scoop and capacitor, then returns to empty hands. **Q** gathers material within reach and selects the corresponding tool. **Right-click** uses it. The controller equivalents are **RB**, **LT** and **RT** respectively. The game reads custom bindings from older settings files even for renamed actions.
* With empty hands, no tool appears on screen. Otherwise a small picture and name appear, plus the amount held by each of the four containers. The bellows draw air on the spot. The bag shows each tool's contents, where to gather material and something to try. The reticle marks reachable sources. The key hint there is optional. The ember tongs tip counts as completed only when the amount decreases.
* Choose a people through **E**, **Esc** or the tab labelled **The four peoples**. No dialogue interrupts a jump. **Choose later** has focus on the first page and **Back** on the last. Only an explicit **Confirm my choice** sends the selection to the server. The lower lift requires a choice.
* The map offers optional compass markers. Click again to remove a marker. Distance is measured on the map plane. For large changes in elevation, the map also shows the height difference to the surface destination. The location heading and map read the same address. Game rules determine the danger zone. A diagonal notch marks hearts sealed by pressure. Darkness has a separate indicator.
* Settings can enable tips and automatic directions. Motion blur starts at zero. **Reduce motion, shake and blur** disables the effect while preserving the slider value.
* A party can request companions at a dungeon or raid entrance. A new dungeon takes at most four companions and a raid at most eight. The server limits them to available places. An existing party in the same instance continues its attempt. In The Bellfoundry and The Crucible of Kharoven, the whistle prompt shows what a companion can do.
* Rust tables preserve existing IDs for regions, items, equipment, enemies and instances. Proper names and established game terms follow N-01 and I-01. The earlier build included dialogue and controls in Swedish and English. English is now the sole interface language. Nella's lines after a delivery follow SC-06d/e. Several other rooms still have earlier layouts and rules. A new name alone says little about how complete a room is.

## Reproduction

Build client and server together. Import the Godot project and run with a **separate test profile** and an empty user directory. The tests write settings, player identity and a local world. Use a fresh profile for each standalone test. Reusing `Knappen` from several earlier checks can put the player beside a wall. The movement test still requires more than 1.5 m per input.

The following commands reproduce the historical checks and keep their original identifiers. Language coverage below refers to what those builds tested.

```sh
python3 tools/textprov.py
cargo test --locked -p karna veyr_namn
godot --path spel --headless --audio-driver Dummy -- klient
godot --path spel --headless --audio-driver Dummy -- lek
godot --path spel --headless --audio-driver Dummy -- resa tempo=1
godot --path spel --headless --audio-driver Dummy -- resa tempo=2 sal
godot --path spel --headless --audio-driver Dummy -- resa tempo=2 leth
```

For visual review, run the same journey with graphics and an existing output directory, for example `godot --path spel -- resa tempo=1 ut=/tmp/veyr-images`. This saves actual frames from Godot. Headless runs of the travel test save no images.

* `klient` exercises actual input events, rebinding, menu focus, tabs, map markers, both languages in the earlier build, text scales 0.8, 1.0, 1.4 and 1.6, and three window formats. At spawn it also tests empty hands, requesting material without a source, the full tool cycle, a pump of the hand bellows and empty ember tongs. Screen readers, a physical controller and human legibility need separate tests.
* `lek` travels from Kite's End to the brook and then the campfire. The correct materials must be within reach. The audio engine must receive the bellows stroke. The player must fill the bottle, collect embers in the tongs and use one without losing the water. After the throw, the updraft at that spot must rise from zero to at least 7.6. There is no vent or pillar there. A campfire alone generates no updraft. Under `Omgivning::uppvind`, at least one of nine nearby tiles must contain a burning field. A graphical client with `ut=/path/to/images` also saves gameplay frames. Check that the ember lands in the grass and fire is visible. The wind test can detect simulated fire even if rendering fails.
* `resa` selects a scarf, enters a name, creates a character, backs out of choosing a people, visits the brook and gate, chooses a people at the edge and marks Old Kettle. The traveller reaches the village, rides both lifts each way, leaves the protected quay and returns. The local server shuts down and restarts. The test compares ID, people and position. If the player lands on Little Kettle during the approach, an actual lift trip must take them down to the village. Matching X/Z coordinates alone no longer count as arrival.
* `sal` continues from the reopened world to The Bellfoundry and The Crucible of Kharoven. Select companions at each entrance. Two whistles must receive server replies. Each room must send the existing reward signal. At the end, the pillar in Kharoven must be awake. The test uses player controls and never writes positions.
* `leth` continues from Old Kettle to Leth with a new traveller's berries. List an item for five Breeze. After restart another character travels from Kite's End to The Bellfoundry with companions, earns money and continues to Leth. The test checks ownership, quantity, price, payment, visible balance and the original seller's bag. Completion requires another restart and a fresh market response. The test injects neither positions nor money.

## Checks after switching to tools

Godot 4.8 with API 4.6 passed **1,145 of 1,145** client checks. A separate `lek` run passed **7 of 7**. The updraft at the same spot changed from 0.0 to 9.2 after the player threw an ember onto grass. Two embers remained in the tongs and the water bottle was still full. The language audit counted 376 strings, 53 names and 233 referenced keys with no errors. These checks do not assess visual quality or the listening experience.

### Returning after an update

An initial trial ran the same beginner test twice in the same world. Twelve checks failed when Knappen returned near water. That test assumes a dry starting spot and empty hands. Its original requirements remain in place for a fresh profile.

The [return test](../tools/desktop/prova_aterbesok.py) first creates Knappen in the archive from `ae514ee`, reads the saved position from the test world and saves custom bindings in the old format. The new client then opens that same world with the same name. The test verifies identity, horizontal position within 20 cm, free hands, empty containers, the two previous bindings and a pump using the rebound key. It also compares seeds and balances and checks SQLite after each shutdown. The seed count in this test was zero. This is a sample of one character. An older client cannot connect to the updated server using the old network protocol.

[Launch test](stage2/mac-verktyg-20261228.txt) · [Return visit](stage2/mac-aterbesok-20261228.txt) · [Run the tests on Mac](../tools/desktop/README.md#launch-test-of-your-own-mac-archive)

### Long run from an empty world

[Tracking the long journey](../tools/desktop/README.md#long-test-with-a-new-traveller) checks a chosen route through the four pillars and the ending in The Underfold. It exercises one way to finish the game. Players remain free to choose their own order.

The first long attempt with `cd4a1c3` began while another long run was active. It lacked a separate save file and stopped. Both runs call `seed(1)` before choosing a local port. A collision is possible, although the log does not establish which port was used. Long tests now run one at a time. A separate automated check verifies that a second run is refused, a missing save file raises an error and the next run can acquire the lock.

[The separate run with cd4a1c3](stage2/mac-resa-cd4a1c3.txt) created its own world. It ran directly from the built application with `--headless --audio-driver Dummy -- genomspelning tempo=4`. All 14 files in the application matched a fresh extraction of the local archive byte for byte. The traveller fell in Tavara and cleared The Mother of Thunder four seconds later. The Gap opened at 396 seconds. The traveller reached The Underfold at 422 seconds. The Last Exhalation was clear after 478 seconds. Release was confirmed another four seconds later. The process exited with code 0 and the log passed every milestone check. These timings apply to the test at quadruple speed.

## Earlier macOS arm64 checks before the tool change

Godot 4.8 and GDExtension targeting API 4.6 ran separate checks. The language audit passed with 361 strings and 53 names. The Rust test confirmed identical proper names across both languages and the client passed 1,123 of 1,123 requirements. One version of the journey test revealed that holding E sometimes sent the player back on the lift. Another run restored an old underground position on restart. After revising input handling and immediately updating position on arrival, 13 of 13 checks passed at speed 2.

A continuous run of `resa tempo=2 sal` with the corrected server passed **20 of 20 checks**. The server ran at double speed. These times describe this automated run only. They do not predict intended playtime.

| Elapsed time | Observation in play |
| --- | --- |
| 32 s | The player landed on Little Kettle and took the lift to the village. |
| 43 s | After another round trip to the island, a descent to The Flour Vault and a walk outside protection, the player returned to the surface. |
| 46 s | The same player returned after restart at (12, 10, 562) in Old Kettle. |
| 73–119 s | The party entered The Bellfoundry. Brage and Alva responded to the whistles. The party received the reward. |
| 170–190 s | The party entered The Crucible of Kharoven. Embla responded to both whistles. The party received the reward and the server confirmed the pillar had awakened. |

The tests generated keyboard, mouse and controller events. A separate local test of character rotation, motion blur adjustment and colour selection per name passed 12 of 12 checks. Its temporary code is absent from the repository. The continuous journey preceded the addition of rotation buttons. The client test and language audit also ran after that addition.

Screenshots from a packaged Mac application were reviewed separately for startup, appearance, map, choice of people, lifts and pressure. An early frame showed a lingering connection error after successful connection. The client now clears the previous session's message queue when it connects. The next graphical test showed no stale error. The older gameplay frames show the previous equipment. Visual review and automated tests alone cannot establish that the human experience requirements are met or the region is finished.

## Tests from an extracted Mac archive before the tool change

[Full output](stage2/mac-20261228.txt) for revision `ae514ee` records 1,132 of 1,132 client checks. On the group journey, the player returned to Old Kettle after 44 seconds, cleared The Bellfoundry after 110 seconds and cleared The Crucible of Kharoven after 172 seconds. All 20 checks passed. On the trading journey the seller reached Leth after 74 seconds. After a name change, a visit to The Bellfoundry and travel to Leth, the second player purchased the item after 242 seconds. After the second name change the original player saw the payment and an empty market. All 27 checks passed.

The trading list now starts empty until a fresh response arrives. Only the owner sees **Withdraw**. Others see **Buy**. Balance and item selection update without overwriting a price in progress. Adding **Withdraw** raised the name and language audit counts to 362 strings and 53 names. Logout clears run and parry toggles, unsent chat, recipients, trade windows and invitations.
