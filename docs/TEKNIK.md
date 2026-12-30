# Engineering a world without a fixed player cap

## World size and precision

The [playable square](STAGE2_GEOGRAPHY.md) has a common XZ limit of ±400,000 m, measured from the centre. The 128 m terrain tiles and 32 m collision chunks are local to the camera and simulation. The 64 m server cells at the extreme addresses have indices ±6250. The ownership grid still groups distant cells at its edges, so test concurrent loads before estimating outer-region capacity.

Near an edge, adjacent single-precision positions are 0.03125 m apart. Moving bodies retain the fractional XZ displacement from each step outside the home chart. This local correction resets on deserialisation and preserves the existing packet and character layouts. A fresh prediction may differ by one position step per axis. The square limits remove outward momentum while preserving motion parallel to the edge.

## Player capacity

- **Design.** No number in code, protocol or content sets a ceiling on the world's population. A server owner can set a limit for their own machine.
- **The world as a whole.** Add processes and machines to accommodate more players.
- **One location has a physical limit.** If everyone stands on the same hill and everyone needs to know what everyone else is doing, the work grows with the square of the population. Reduce distant detail first, in stages. Use a login queue as a last resort.

Capacity per machine remains unknown until measured. Make no promises in advance.

## Architecture

| Component | Choice | Reason |
|---|---|---|
| Client | Godot 4.8 | Open licence. Windows, Linux and macOS targets under T-06 |
| Rules (`karna`) | Rust library | Implement chemistry, movement and combat once for both client and server |
| Server | Rust | Many players per core without a game engine window |
| Integration | godot-rust (GDExtension) | Client prediction uses exactly the same rules |
| Storage | SQLite behind a single process, the heart | One file holds the world, making it easy to host, copy and share at home |

**The client always connects to a server.** When playing alone, the game launches the bundled server on your computer. Solo play stays on the same maintained code path.

- Divide the world into cells. A process owns one or more cells. Split or transfer busy cells while the world runs.
- Send each player only nearby or important information.
- Transfer players between processes at cell boundaries without loading screens.
- Give dungeons and raids their own instances.
- The server makes authoritative decisions. The client sends intentions.
- Record items and trades in transactions to prevent duplication during crashes and cell transfers.

## Development environment checks

- Godot 4.8 starts and renders with software graphics.
- A Rust class using godot 0.5.6 loads and responds in Godot 4.8.
- **The import crash was resolved.** Godot can crash if `--import` first discovers the extension halfway through import. Before importing, create `spel/.godot/extension_list.cfg` with the line `res://klient.gdextension`. Testing found 0 crashes in 6 runs with the file and 3 in 3 runs without it. `tools/bygg.sh` handles this step.

## Order of work

Demonstrate scaling with bot players before building content. The architecture must support it from the outset.

## Veyr · A proposal for longer journeys

**Stage 1 status.** T-01–05 specify a technical plan and tests for [W-11–12](WORLD.md). At that stage [varld.rs](../karna/src/varld.rs) had 32 m terrain chunks, eleven defined islands, four centres and an outer taper at `VARLD_R = 1450`. [karta.gd](../spel/skript/karta.gd) used a 3,000 m span. Increasing the radius alone left vertical travel, precision and fixed tables unresolved. Preserve the rules version of existing worlds. Begin with a new test world. See [Stage 2 distance tests](STAGE2_DISTANCE.md) for subsequent changes.

### T-01 · An address that takes you all the way home

Keep positive x east and positive z south. Divide each axis into 1,024 m regions. Store the region as a signed 64-bit integer and the local position in millimetres. Include height, layer and any instance. A map address identifies three related places. A physical hatch belongs to a specific layer and its connection. Store a flying object's home address, trajectory and current local position separately.

```rust
// Advance one simulation axis. On failure, leave the prior address intact.
fn advance(area: i64, local_mm: u32, delta_mm: i64) -> Option<(i64, u32)> {
    const SPAN: i64 = 1_024_000;
    if i64::from(local_mm) >= SPAN { return None }
    let next = i64::from(local_mm).checked_add(delta_mm)?;
    Some((area.checked_add(next.div_euclid(SPAN))?,
          next.rem_euclid(SPAN) as u32))
}
```

Each side holds 16 ownership cells of 64 m or 32 terrain chunks of 32 m. Divide the local value by 64,000 or 32,000 respectively for the correct index. Assign separate owners to layers when load warrants it. Compare region distances using wide integer arithmetic first. Subtract the common origin **before** converting to local floating-point values. Carry the remainder for submillimetre steps. Position packets, replays, route finding, rescue points and map pins all need the same address format. A new wire format requires version negotiation.

| Starting point and step in mm | Expected result | Error caught |
|---|---|---|
| (0, 0) − 1 | (−1, 1 023 999) | Rounding towards zero |
| (−1, 1 023 999) + 1 | (0, 0) | Two owners for the same point |
| (7, 250) − 2 048 500 | (4, 1 023 750) | Multiple crossings in one step |
| (1 000 000 000, 42) + 1 | (1 000 000 000, 43) | Losing a millimetre in a large floating-point value |
| Largest region number, 1 023 999, step +1 | Error, previous point retained | Wrapping to the far side of the world |

The representation has a finite range. Content must leave the next coast open. On the client, shift the origin by whole regions in the same frame for the camera, physics, audio, cloth, particles, hands and every object undergoing interpolation. Compute velocity between two positions in one reference frame. During a shift, test a rope anchored on opposite sides, falling cargo, an optical sight and a simultaneous thunderstorm.

### T-02 · Identical terrain from every direction

1. Compute watersheds, coastlines and routes from seed, generator version and regional address. Handmade atlas locations specify connections, elevation ranges and reserved space in the same system. Store the region's base version to keep a new algorithm from moving an existing port.
2. Identify each shared edge by the ordered pair of neighbouring addresses. Share height samples, flow, road type, crossing and material. Use one corner key for all four regions. Computing slope at a boundary also requires the next sample on the far side. Thread order, locale and online population must have no effect.
3. Derive The High Drift and The Underfold from shared relief. Store a connection's source, destination, opening condition, visible sign, alternate route and safe landing. Check the network in every wind phase and when a pillar goes dark. A return journey already underway must remain possible.
4. Choose a local history under W-11. Select resources, livelihoods, animal tracks and roads that can sustain it. Verify a safe escape and at least two onward routes before accepting a district. Log recurring combinations in test runs. Draw names from each culture's vocabulary and preserve location IDs through name changes.

**Countertest.** Have two processes generate the same coast in reverse orders from empty caches. Compare heights, normals, river mouths, map images, local names and crossings. Fly straight down onto a shared corner. Test in all four quadrants, after restart and after eviction. A single crack that stops cargo counts as a travel failure even if the ground looks intact.

### T-03 · Only what is needed now

| Distance and responsibility | Content | When the workload changes |
|---|---|---|
| Within reach | The server simulates bodies, chemistry, projectiles, grips, cargo, supports and threats. The client predicts movement with the same rules. | Include anything that could cross the zone before the next safe update. Objects outside the camera can still hit. |
| Approaching | Prepare heights, collision, major meshes and current changes along a possible path. | Begin at a distance of at least maximum travel speed times the measured 99th percentile of fetch and build time, plus braking distance and a safety margin. Include falls, throws, fast ferries and sharp turns. |
| Horizon and other layers | Low detail, drainage lines, island profiles, smoke, banners, wind, ferry times and major movements. | Update when a signal changes. Withhold hidden individual positions. Prioritise known destinations and clear attack warnings over ornament. |
| Out of sight | Persistent cargo ledger, changes and timed processes. Recompute position along the route on entry. | Wake at a milestone, encounter or route change. Assign an authoritative process before resolving an encounter. |

Use different load and eviction thresholds so that a player standing on a bridge does not trigger a reversal every frame. Reuse geometry. Measure queue length, peak memory, missed simulation steps, waits for collision and the last stable ground. If ground is unavailable, provide a safe waiting point and record the interruption. Falling through or silently moving the player back fails the test.

Centre the map on a selected address and scale. Show local surroundings, known routes and the vertical profile separately. Keep the ground destination selected when changing height. Render from the world's own location and route data. Store private markers separately from public changes. Directions must never reveal someone else's hidden discoveries.

### T-04 · Causality, handoff and world memory

A traveller releases a counterweight on Kite's End. A bronze weight drops down its sealed shaft and lifts a platform from the surface. In the depths, dust rises as the brake catches. Explicit mechanical links connect each step. Damage cannot travel from a protected height. An unrelated fire at the same map point stays in its own layer.

- The server assigns the impulse an ID, cause, start time, direction, target, expiry and permitted effect under S-02. Check current protection again when a delayed effect arrives. A response in the opposite direction has its own cause linked to the same sequence. Break feedback at a step already processed. Repeated delivery can never move the weight twice.
- Hand over the carrier, passengers, grips, wagon and cargo in one simulation step. The sender proposes a new owner and step number. The receiver confirms the supporting terrain. The heart records the transfer. Discard messages with obsolete ownership versions. Resume from the last confirmed step after a crash.
- Generated terrain may leave memory. The world's local database must retain a toppled bridge, paid construction, lost cargo, a tamed animal and a recovery timer. Store event ID and outcome together. Check ownership and pending effects before compacting history into a new snapshot. Save only data needed for play.
- Simulation uses active world time under G-06. Siege notices use a separate clock under S-06. Test shutdown during travel, during a temporary agreement and between opening a passage and descending. Server downtime must never grant free cargo or cost someone their home.

### T-05 · Migrating old worlds and recording measurements

Keep the old client and server together. Open the old world with the matching version. Shut it down or take a consistent copy of the entire database before conversion. Test a new file with versioned coordinates, saved landmarks and older item IDs. Preserve the visited core at its original scale wherever a change would move a home. Test the connection to new terrain at its boundary separately. Document changed routes, conflicts with new handmade geography and every affected owner. Never silently choose a replacement location. If validation fails, use the original with its previous version.

Run [W-12](WORLD.md) in both a new world and a migrated copy. Vary offline solo travel, two clients moving in opposite directions and simultaneous crowds under [Goals](GOAL.md). Terminate the process before and after a handoff. Log locally with player consent. Report every combination of seed, version, machine and travel mode.

| Measurement | Required evidence |
|---|---|
| Journey | Actual distance by layer, longest uninterrupted leg, stops, missing routes, seams and position errors on return. |
| Cost | Median, p95, p99 and worst simulation step and frame times. CPU, GPU, network, peak memory, memory retained after returning and storage per thousand regions visited. |
| Persistence | Compare possessions, individuals, bases, ships, map marks, connections and active agreements before and after. Also verify export, import and rollback to the older copy. |
| Experience | Directions from three travelling parties, recognisable places, destinations passed over and actual return visits. Generating more land alone cannot satisfy W-12. |

The figures in this proposal are planning parameters. Measured performance is reported separately.

<a id="t-06"></a>

### T-06 · One world on three computers

**Target.** Windows, Linux and macOS must start the client and a self-hosted server offline. Steam should deliver equivalent packages for each platform. Share rules, world format, version checks and protections. Players should be able to move a closed world between two systems, retain the English interface and rebind controls on the new machine.

**Stage 1.5 baseline.** At the time, [bygg.sh](../tools/bygg.sh) supported Linux and Windows. Its second branch also treated unknown targets as Windows. Never run that revision with the argument `macos`. The [export presets](../spel/export_presets.cfg) and [GDExtension](../spel/klient.gdextension) lacked Mac support. [huvud.gd](../spel/skript/huvud.gd) looked for the server beside the application first. Keep extension registration before first import on new build machines too.

| Target | Proposed package and launch test | Common false positive |
|---|---|---|
| Windows x86-64 | `breathing.exe`, separate PCK, `klient.dll`, `server.exe`. Install in a directory with spaces. Launch on a machine without Rust or Godot. | It finds a local development server in the source tree. |
| Linux x86-64 | `breathing.x86_64`, separate PCK, `libklient.so`, executable `server`. Test case-sensitive paths, a read-only installation and real graphics. | The file exists but lacks execution permission after unpacking. A headless test cannot establish frame rate. |
| macOS | Proposed universal `.app`. Build the server and `libklient.dylib` for `aarch64-apple-darwin` and `x86_64-apple-darwin` on Mac. Merge each pair with `lipo`. Place the server beside the client in `Contents/MacOS/`, the extension in `Contents/Frameworks/` and the PCK in `Contents/Resources/`. Verify Godot's actual paths from the packaged app. | Running in the editor hides missing binary slices, paths or signatures in a downloaded app. Apple Silicon testing leaves physical Intel Macs unverified. |

**Build work proposed at that stage.** Validate target names before removing old build directories. Give Mac its own export preset and matching debug and release libraries. Replace Linux-specific tools and flags for Mac. Check both architectures in all three binaries. Finish content, including the server, libraries and licences, before signing. Sign from the inside out and verify the actual delivery path. Test download, first launch, relaunch, server shutdown and saving on a clean machine. Follow [Godot's macOS export guide](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_macos.html) and verify options against the pinned engine version. This work was outstanding at the time of the proposal.

**Test matrix.** Have each of the three systems host in turn. Connect all three clients to every host. Move cargo and cross a cell boundary during shared travel. Shut down cleanly while another client leaves. Load a copy on the next system and compare world version, character, owner, state, protection and English interface. Then run privately on each system without a network or Steam. Repeat on delivered packages after updates, with a controller and with a reconnected display. Keep local worlds in a writable user directory. Transfer a consistent copy of a closed database. Never sync an open world file through a store service.

Report the exact revision, OS, processor, graphics, control method, direct or Steam launch, loaded extension, running server version, shutdown and subsequent load. Record file creation, package structure validation, startup and gameplay separately. Mark untested combinations explicitly. [EC-14](EXPERIENCE_CONTRACTS.md) and [Goal 2](SENARE.md) apply to store delivery too.

**Model branch 1.5.1 addendum.** The [desktop tools](../tools/desktop/README.md) introduced a first Mac implementation using a temporary project copy. The regular export presets in `spel/` and the regular build script remained unchanged. Check each package structure with `check.py` and inspect three separate deliveries with `steam_preview.py`. Verification on real target systems remained outstanding.
