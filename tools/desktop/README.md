# Local check of desktop packages

[check.py](check.py) reads an unpacked export from disk with Python 3.9 or later and the standard library. Run it from the repo root. Point it at the folder to be delivered or, for macOS, at the app itself. Run the check for each platform and repeat it on a freshly installed package when one is available.

```sh
python3 tools/desktop/check.py linux build/linux
python3 tools/desktop/check.py windows build/windows
python3 tools/desktop/check.py macos "build/macos/Breathing in the open.app"
```

On Windows, `py -3` can replace `python3`. For Linux and macOS, the check must be run on a POSIX system with file permissions preserved. Return code 0 means that the package passed the checks below. Return code 1 means that at least one requirement could not be verified. Return code 2 means invalid arguments. No files in the package are run or changed. The tool uses no network, Steam account or Steam tools.

## Expected structure

Linux and Windows follow the file names in [bygg.sh](../bygg.sh), the [export profiles](../../spel/export_presets.cfg) and the [GDExtension configuration](../../spel/klient.gdextension). [serverfil()](../../spel/skript/huvud.gd) looks beside the client first. A server that exists only in a developer's build directory is therefore not enough for distribution.

| Platform | Client | Local server | GDExtension | Resources |
|---|---|---|---|---|
| Linux | `breathing.x86_64` | `server` | `libklient.so` | `breathing.pck` |
| Windows | `breathing.exe` | `server.exe` | `klient.dll` | `breathing.pck` |
| macOS, relative to `Contents/` | `MacOS/<name>` | `MacOS/server` | `Frameworks/libklient.dylib` | `Resources/<name>.pck` |

**macOS has a local build script.** `<name>` is taken from `CFBundleExecutable` in `Contents/Info.plist`. Use the same base name for the resource package. The reviewed build script and export profiles cover only Linux and Windows. The optional Mac script below creates its own profile in a temporary copy of the project. Do not pass `macos` to the current build script. Its other code path selects Windows.

## What a passing result covers

- The files must be readable, regular files with content. Files whose targets lie outside the package are rejected. On Linux and macOS, the owner's execute bit must be set on the client and server.
- Linux requires ELF64 for x86_64 with program headers and an executable segment. The client and server may be position-independent. The library must be a shared object without a program interpreter.
- Windows requires PE32+ for x86_64 with an executable section. The tool distinguishes EXE from DLL and checks that the programs' entry points belong to an executable section.
- macOS requires one universal Mach-O per file with both x86_64 and arm64. The check reads both the architecture table and each inner header, distinguishes programs from dynamic libraries, and examines ranges and executable segments.
- In this profile, Godot 4.8 requires a separate, unencrypted PCK in format 4 with relative offsets. The tool reads the directory, checks the bounds of the entries and looks for `project.binary` with `ECFG` and `.godot/extension_list.cfg` with `res://klient.gdextension`.
- In the packed `klient.gdextension`, `entry_symbol` must be `"gdext_rust_init"`. Under `[libraries]`, `linux.release.x86_64` or `windows.release.x86_64` for the respective platform must specify `"res://bin/libklient.so"` or `"res://bin/klient.dll"`. The Mac client uses `macos.release = "res://bin/libklient.dylib"`. Two separate options for `macos.release.x86_64` and `macos.release.arm64` with the same path also work in the check.

## Tests and limits

```sh
python3 -B -m unittest discover -s tools/desktop -v
```

[test_check.py](test_check.py) creates synthetic file headers, PCK directories and plist files in temporary folders. The positive cases cover all three profiles on POSIX, including two variants of the Mac table. The negative cases include the wrong architecture under the right file name, thin or overlapping Mac slices, truncated files, the wrong library type, a missing server, a missing execute bit and incorrect release options. On Windows, two Unix-specific tests are skipped.

This is a structural check for the specified format. It does not verify actual program code, exported symbols, library dependencies, signing, notarisation, another user's permissions or the contents of the entire PCK file. A positive synthetic test says nothing about playability. Test every real export on the target platform with client launch, local server, saving, restart and connection. macOS needs tests on both Intel and Apple Silicon. For Steam, separate checks of installation, launch command, updating and preserved save files through an actual test branch remain to be done.


## Optional test build on Mac

[build_macos.py](build_macos.py) is a separate local build experiment. Prepare a Mac with Godot 4.8 and the matching export templates, Apple's command-line tools including the SDK, `lipo` and `codesign`, Rust for edition 2024 and the targets `aarch64-apple-darwin` and `x86_64-apple-darwin`. The dependencies in `Cargo.lock` must be in the local Cargo cache. The script installs nothing, requires no login and uploads nothing.

```sh
python3 tools/desktop/build_macos.py --godot /Applications/Godot.app/Contents/MacOS/Godot
```

Omit `--godot` if the environment variable `GODOT` points to the program or if the `godot` command is on the path.

1. The script creates a working copy of `spel/` in the system's temporary directory. Only the copy is given the `LocalMac` profile. The build validates the Mac options in `klient.gdextension` and writes the import list `.godot/extension_list.cfg`. The local package ID is `local.veyr.breathing`.
2. Cargo runs `--frozen` for `klient` and `server`, reusing the project's `target/` and the right architecture for each binary. `lipo` joins the libraries. The library is signed locally before Godot's import. The client comes from the universal Mac export template. Error lines containing `ERROR:` stop the attempt even if Godot returned 0.
3. The two server builds are joined and placed beside the program. The script puts `CREDITS.md`, any `LICENSE*` files, `licenses/`, `SERVER.md` and `HELP.md` in `Contents/Resources/`. The library, server and app are signed locally with an ad hoc signature. The script runs `codesign --verify --deep --strict` and the package check above.
4. If the result passes, the app is moved to `build/macos/Breathing in the open.app`. An occupied folder is left in place and the next free folder is chosen, for example `build/macos-2/`. Read the printed path. On failure, the temporary copy is removed.

5. The script also packs `Veyr-Stage-2-macOS.zip` in the chosen build folder. It tests unpacking the archive and verifies the copy with both `codesign` and `check.py`. Choose the archive for moving the game. Synchronised document folders can add FinderInfo to a standalone app after signing. On the test machine, this caused an error in the strict signature check of the moved app. The archive passed the check after being unpacked outside the synchronised folder.

**Test status.** Godot 4.8 on macOS arm64 has built a universal client, a universal extension and a universal server from the real project. See the [Mac tests](../../docs/STAGE2.md) for limits and outcomes. The ad hoc signature is for local use. Distribution requires its own review of signing, notarisation, licences, documentation and platform tests.

## Verify an archive without opening the game

Use [the read-only ZIP checker](check_macos_archive.py) against the release checkout that produced the archive. For example, the following verifies the development package from commit `46b29a9`.

```sh
python3 -B tools/desktop/check_macos_archive.py build/macos-28/Veyr-Stage-2-macOS.zip --sha256 e96f35a76e92624738c1747cad2a15be325c58a4abd04eb27d4c9ae9b2860814
```

Omit the digest when recording a new build for the first time. The checker inspects the ZIP layout, both architectures, the main scene and remaps, and compares packaged help, server instructions, credits and licence files with the checkout. On macOS it verifies the signature on a temporary copy. It does not execute the game or server. A local signature establishes neither publisher identity nor permission to distribute.

## Launch test of your own Mac archive

Run only a local build of your own that you trust. Unlike the structural check, this test launches the unpacked app and its server. Use the path printed by the build script.

```sh
python3 -B tools/desktop/prova_macos.py build/macos/Veyr-Stage-2-macOS.zip
```

Each run gets its own temporary home with both `HOME` and `CFFIXED_USER_HOME`. The tool checks that a separate world has been created there. It prints the archive's SHA-256 and the engine's logs for the client, the four origins, journal, tools at the stream, flights north and west, a cooking fire crossing with the grates at rest, group travel and trade. The default mode runs the tests in sequence. With `--parallellt`, at most three Godot processes run at the same time. None of the runs can replace a graphical review. Run capacity measurements separately.

### The school and the return flight

Use a fresh world for each route. The school pilot reads the rail before meeting Etta, reloads the same character away from it, speaks to Mara and checks a second character. The return flight crosses on hearth lift, comes back by vent and walks across the original bridge. Neither requires accepting a job.

```sh
python3 -B tools/desktop/prova_macos.py --route school "$ZIP"
python3 -B tools/desktop/prova_macos.py --route revisit "$ZIP"
```

With a matching native extension and an imported project, the following scenes exercise the roll call, contacts and freight chart without a server or saved character.

```sh
godot --headless --audio-driver Dummy --path spel res://prov/roll_call.tscn
godot --headless --audio-driver Dummy --path spel res://prov/people.tscn
godot --headless --audio-driver Dummy --path spel res://prov/atlas.tscn
```

### Movement and route checks

The default suite measures walking, jogging and sprinting on the road from Old Kettle. It toggles X, keeps forward pressed and holds Shift through exhaustion. The speed check divides actual horizontal movement by elapsed game time after acceleration. Walking and jogging each use six seconds at a steady pace, sprinting uses 2.5 seconds. The client must reach 5, 9 and 24 km/h within 10 percent, slow under sustained effort and recover at rest. The twofold test pace accelerates the entire local simulation. The reported game seconds and the process wall time remain separate.

Run a single route using `--route pace` or `--route coast`. The coast test measures net ground displacement for each of 86 legs, omitting logins, load time and any movement between sessions. It checks both the charted distance and at least 5.4 km of measured travel. Its on-foot check rejects riding, climbing, swimming and gliding.

To run all standard checks, every expedition and the complete four-pillar journey against the same archive, use the following command.

```sh
python3 -B tools/desktop/prova_macos.py --all --parallellt build/macos/Veyr-Stage-2-macOS.zip
```

Omit `--parallellt` on a busy machine. Parallel mode starts the longest journeys first. Run the separate two-archive upgrade check after this command has finished.

### The foundry road through the game camera

Use a fresh development profile and an existing empty image directory. The optional survey refuses to reuse a local world. It uses movement and mouse input, stops to take photographs and closes after crossing the gate. The default `coast` expedition still runs all the way to Ladles and back.

```sh
godot --path spel -- coast foundry ut=/absolute/path/to/empty/directory
```

Files starting with `road_` preserve the forward view. Files starting with `foundry_` show the inspection turn at the same stop. The last two pairs cover crossing the gate. Logs show camera positions and completed draw intervals between stops. Stops and screenshot readbacks are left out. A moving actor can differ between paired images. See the [geometry and contact survey](../../docs/STAGE2_ROADS.md) for what the different tests measure.

### Uninterrupted frame timing

For timing alone, start a separate fresh profile in the foreground. The traveller follows the same road, with the same ten distance samples, without stopping to take pictures or turning aside.

```sh
godot --path spel -- coast foundry rolling
```

The report at the end separates game loop intervals from completed draws. Gaps over 100 ms include the window focus when work resumes. A hidden window can suppress presentation. Keep unavailable legs out of frame statistics and investigate stalls against both clocks. A post-draw interval includes waiting and scheduling as well as rendering.

The optional `--route wool` package test creates an unpledged traveller at Crow’s Rest. It walks to the rescue post via the stable road, inspects it twice, restarts the local world and checks the lamp and the single journal page. The two-reader test in [wayside](../../server/tests/wayside/relay.rs) covers the other layers and a restored host.

The optional `--route crew` package test starts a new traveller at Old Kettle. It follows the four workers, uses Talk once per person, checks the actual words and the journal after each meeting, then walks into The Bellfoundry. It also runs with `--all`.

### Record the trip in either direction

Use `coast foundry reverse` for the way back. Give both runs an empty writeable output folder with `ut=` and identify the revision with `build=`. In a headless client the two runs record twenty camera poses apiece, with no rendered frames. Check the [recorded trial](../../docs/REFERENCE_STUDY.md) from the repository root with

```sh
python3 -B tools/desktop/survey_camera.py docs/stage2/foundry-camera.jsonl docs/stage2/reverse-camera.jsonl
godot --headless --path spel res://prov/rigging.tscn
```

The second command requires an imported project with the native client library. It builds the workshop and measures the tied edges, pressure response at minimum flutter and sampled terrain clearance. The pressure calculation applies the shader displacement formula on the CPU. Review the rendered result separately.

### Flight with the game camera

The `norr hearth` route leaves Kite’s End with the standard wing, finds the fire on Reedwake and waits for the grates to fall quiet. The player has to climb at least 14.5 metres in the heat and land safely on the eastern outcrop before the wind returns. No quest is required.

In the `norr` launch test, the player must reach the first island with the wing, find the updraft and land on the next island. A landing made by climbing fails. In the unpacked archive, the test runs without graphics.

For image review from a source build with a finished client library and server, you can use a new temporary profile. Run from the project root.

```sh
prov="$(mktemp -d)"
HOME="$prov" CFFIXED_USER_HOME="$prov" godot --path spel -- norr "ut=$prov"
```

Keep the window visible and let the test steer. Check that there are seven PNG images and that the log shows two lines with frame intervals, both landings and the final line `NORTH DONE: 3 of 3 checks`. The measurements use the time between fully drawn frames after warm-up. Close other tests before making a performance comparison. Frames may be missing in an obscured window. Such a test must be reported as interrupted.

### Long test with a new traveller

```sh
python3 -B tools/desktop/prova_macos.py --bara-genomspelning build/macos/Veyr-Stage-2-macOS.zip
```

This test takes several minutes. The automated player goes from Kite’s End through The Bellfoundry to the four pillars and on to the smithy, the Gap and The Last Exhalation. The game runs at four times normal speed. The result requires a normal exit, its own save file, every milestone along the test route and a single end marker without engine errors. The order applies only to this test player. The five separate launch tests and the return visit are run with their own commands.

Run only one long journey at a time. The fixed seed in `genomspelning` can give two simultaneous journeys the same local server port even in separate homes. The Mac tool takes a lock during the run. A raw app launch outside the test tool does not see the lock. If no saved world has been created after 45 seconds, the tool aborts with a launch error. The long journey has a wall-clock limit of 45 minutes. The coast has 35 minutes, Leth and the group journey 30 minutes each, and other routes 20 minutes each.

## Return visit with an older character

First build a local archive of your own from revision `ae514ee` and one from the new version. Give the two paths in that order.

```sh
python3 -B tools/desktop/prova_aterbesok.py build/old/Veyr-Etapp-2-macOS.zip build/new/Veyr-Stage-2-macOS.zip
```

The program unpacks, checks and runs both apps. A single temporary home is used for the two launches. The first client creates Knappen and a saved world. The test selects J and K in the old settings format. The new client returns to the save location and tries the bellows. The program compares identity, seeds and balances and runs an integrity check on the database after each exit. Run the test on its own, because the old client test also uses a fixed test port.

## Back up a closed offline world

Close the client and local server. On a Mac or Linux machine, choose an existing private directory on a local disk with POSIX permissions and hard links. Keep it outside source control, cloud sync and build folders. In this example, `PROFILE` points to the game data directory containing `min.varld`, and `PRIVATE` points to the private directory. Both output names must be new.

```sh
python3 -B tools/desktop/offline_world.py snapshot "${PROFILE:?}" "${PRIVATE:?}/evening"
python3 -B tools/desktop/offline_world.py restore "${PRIVATE:?}/evening" "${PRIVATE:?}/recovered"
```

[The tool](offline_world.py) copies the world database, the local player identity and any saved controls and appearance settings. It leaves out logs, caches, locks and separate character exports. **Keep both copies private.** They are unencrypted and can contain the world signing key. Only restore a trusted local snapshot. The checksums detect accidental changes.

The tool checks the server lock, refuses pending SQLite files, verifies each copy and checks database integrity and the local identity against a saved character. If `-wal`, `-shm` or `-journal` files remain, leave them intact and allow the server to recover and close normally. Some SQLite viewers leave sidecars even after reading. Take the snapshot before inspecting a profile with another program.

Recovery creates a separate data directory. It leaves the original and the game's active profile selection unchanged. Test the recovered copy in an isolated home, check the [ledger](../../docs/SERVER.md#back-up-and-check-a-world) there and verify that the same traveller can return. A clean database alone cannot confirm a successful return.

If the copy process stops abruptly, leave the partial directory alone. Repeat the same operation from the original source into a new directory. A missing `VEYR.sha256` means the snapshot never finished. A missing `min.varld` means the restore never finished. Keep the interrupted directory private because it can already contain the local identity.

Add `--restore` to the return visit command to test a complete recovery. This creates a fresh character in the old package, snapshots the closed profile and restores it into another temporary home. The new build plays the recovered copy. The test compares identity, world and settings byte for byte before return, checks the saved character on login and verifies that the original profile remains unchanged.

### Check one regional candidate

Run a single route per log in an isolated profile. Retain the SHA256 line, the pilot output and its final verdict. Keep failed attempts separately. The [route register](stage_review.py) repeats the gameplay checks against the archive digest. It rejects mixed builds, truncated and duplicate routes. It lists gaps in recorded routes and the other observations needed for each of the [nine milestones](../../docs/ETAPPER.md). It never launches a world. The logs are test records, not signed attestations.

```sh
python3 -B tools/desktop/prova_macos.py --route islander "$ZIP" > islander.txt
python3 -B tools/desktop/stage_review.py "$ZIP" islander.txt
# With the matching Sea Gates archive and recorded runs
python3 -B tools/desktop/stage_review.py "$ZIP" docs/stage2/sea-gates/*.txt
```

### Rehearse a new island over an old save

Validate each archive against its own source revision. Unpack each into its own temporary directory. Set OLD_APP to the pre-strait bundle (Pass 10), PRE_YARD_APP to the pre-yard bundle (Pass 11) and APP to the current bundle. Use absolute paths. Use the same build for each server and its workers.

```sh
VEYR_PRE_YARD_SERVER="${PRE_YARD_APP:?}/Contents/MacOS/server" \
VEYR_PRE_STRAIT_SERVER="${OLD_APP:?}/Contents/MacOS/server" \
VEYR_WAYSIDE_SERVER="${APP:?}/Contents/MacOS/server" \
cargo test --frozen -p server --test wayside -- --test-threads=1 strait:: windfall:: appearance:: inkwell::
```

The [strait rehearsal](../../server/tests/wayside/strait.rs) uses a temporary world. It places a test profile in the former sea at Rose Salt while the previous server is stopped. It reopens that world with the original host, copies the closed database to a separate directory and logs in twice with the new host. It checks dry ground, identity, inventory and the ledger, then verifies that the source database is byte-for-byte unchanged before the original host returns to the water. Without VEYR_PRE_STRAIT_SERVER the fixture exercises a seeded swimming position on the current host alone.

The second strait case covers a saved position on the former salt pan where a cargo stack now stands. The restored traveller should stand on the stack, then return to the old ground when the untouched original is reopened. Without VEYR_PRE_YARD_SERVER this tests only the current host with the earlier position seeded.

The other cases cover Hettie’s shared repair, an appearance change on reconnect and the Inkwell trade and restore below. Keep all three archive digests and any failed route with the run. Omit the four filters after `--test-threads=1` for the whole wayside suite.

### Follow two travellers through a hosted-world restore

After validating and unpacking a matching package, set `VEYR_WAYSIDE_SERVER` to the absolute path of its server binary for this command. Leaving it unset uses the local Cargo server. The same executable runs the ledger audits.

```sh
VEYR_WAYSIDE_SERVER="${APP:?}/Contents/MacOS/server" cargo test --frozen -p server --test wayside -- --test-threads=1 inkwell::the_orange_line
```

[The rehearsal](../../server/tests/wayside/inkwell.rs) creates two profiles on a disposable loopback host and places them on the bank while it is closed. Every subsequent action uses the regular game session. One traveller swims, the other watches. They exchange Frostglass and a berry, then the observer accepts Orin’s job. A closed SQLite backup starts in a separate directory. Both travellers return with independent jobs and balances. Check that the second traveller can still earn a reward and the original database stays unchanged. This test exercises the server and session protocol without launching Godot.

### Rehearse a market sale across versions

Use a local Mac build that supports the 27-check Leth journey and a second one that includes the market return pilot. Run them in sequence on the same machine.

```sh
python3 -B tools/desktop/market_return.py build/macos-31/Veyr-Stage-2-macOS.zip build/macos-32/Veyr-Stage-2-macOS.zip
```

The old client creates two travellers in one temporary profile. The seller leaves a berry with the market. The buyer reaches Leth by way of The Bellfoundry and spends five Breeze. The test snapshots the closed world and recovers it into a new temporary home. The new client rejoins once per name, opens the market and checks the delivery in Old Kettle. The [audit](market_audit.py) checks the listing and purchase entries, every balance and all operations that moved goods before and after each return. It rejects a second sale, a revived listing and changes to the first profile. Use the separate network tests for different account owners. The command accepts local game archives only and never asks for a real player profile.


### Return to the earlier build

The Leth audit also compares allegiance, the order of active and finished jobs, discoveries and the shared signal lamps. It requires the buyer’s trade memory. This test expects the journal-era save format. Use the separate old-character test for saves that predate the journal.

If **both** packages include the return pilot (archive 32 onwards), add `--rollback`. Use a separate sequential run after any active Mac tests finish.

```sh
python3 -B tools/desktop/market_return.py --rollback build/macos-32/Veyr-Stage-2-macOS.zip build/macos-34/Veyr-Stage-2-macOS.zip
```

The candidate opens one restored copy. After both names have returned successfully, the earlier game opens a second copy from the original snapshot. Both return visits repeat on the earlier build. This tests falling back to the last pre-upgrade save. Progress made after that snapshot stays with the candidate. A failed upgrade stops the test. The tool never opens a newer database with an older program.

The [fixture tests](test_market_audit.py) use disposable SQLite files and stand in for the client. A changed schema version must stay in the candidate copy. A lost trade discovery must stop the rehearsal before a success message. Run these checks with `python3 -B -m unittest discover -s tools/desktop -p test_market_audit.py`.


## Local preview ahead of Steam

[steam_preview.py](steam_preview.py) writes four VDF files for local review. Give the script a clean build root with the directories `linux/`, `windows/` and `macos/`. Put the desired copy of the app in `macos/Breathing in the open.app`. Use a POSIX system that preserves the execute bits. The following example assumes that the environment variables contain the numeric IDs belonging to the game and the three depots in Steamworks.

```sh
python3 tools/desktop/steam_preview.py build build/steam-preview \
  --app "$APP_ID" --linux "$LINUX_DEPOT" --windows "$WINDOWS_DEPOT" --macos "$MAC_DEPOT"
```

The script reads the packages, rejects saved worlds, logs and hidden files among other things, and requires a new target directory. Review all files manually before any distribution. The generated definitions use absolute paths, a separate depot for each system and `Preview` set to 1. No release branch is specified. The script uses no accounts, uploads or Steam commands. [SteamPipe](https://partner.steamgames.com/doc/sdk/uploading) describes how an authorised builder can later check such a definition against the actual partner configuration. Verify installation paths, launch options and executability after delivery by the store.

**Tests on Linux.** Two tests in [test_steam_preview.py](test_steam_preview.py) check depot mappings, preview mode and error paths with synthetic packages. Run all tests with `python3 -B -m unittest discover -s tools/desktop -v`. A real AppID, SteamPipe and installation from Steam have not been tested.

## Longer journeys

Run `python3 tools/desktop/prova_macos.py --expeditions --parallellt build/macos-28/Veyr-Stage-2-macOS.zip` with the path to your archive. Each expedition gets a separate temporary home and world. The coastal walk restarts at both ports. The return flight crosses on a cooking fire, and the longer journey south follows Joby’s missing pie. The mill visit checks a local sale and an indoor restart. The quarry trip lands beside the spring and crosses the timber bridge on foot. Omit `--parallellt` to run the five in sequence.
