# Ground underfoot · Stage 2.3

30 December 2026 · [Production order](ETAPPER.md) · [Player controls](HJALP.md#read-the-ground)

## Read a bank

Walk a few metres north-east on the Merrowen bank, from sand at (−641, −69) to clay at (−637, −73). Run the same way twice and release the controls. Wet both patches with the bottle before the second run. Sand firms up. Clay loses grip. A rider leaving the firm cart track for the Fenmarket peat pays for that shortcut in speed and stamina.

Upstream of the island bridges, the current leaves shingle. On the lower banks, fines collect where the water slows. The same change distinguishes the steep Adze from the sheltered Bobbin. Peat fills the low ground above pools. The line of a mineral seam follows the rock where it is exposed in a cut or a working. A mine below a wet meadow can have a dry, conductive floor.

## Contact at 30 ticks per second

These are gameplay measurements in metres. Starting at 2.5 m/s (9 km/h), release movement and measure horizontal travel over the next 30 ticks on a clear patch. Compare a walker and a Copperjaw at the same entry speed. Both have the same braking distances at this speed. The mount loses more pace in soft ground. An actual gallop needs more room to stop.

| Bed | Sample X, Z (m) | Dry (m) | Soaked (m) | Poured water (s) | Frozen film (s) | Burn (s) |
|---|---|---:|---:|---:|---:|---:|
| Stone | 21, −19 | 0.140 | 0.375 | 11 | 16 | — |
| Sand | −641, −69 | 0.238 | 0.169 | 14 | 18 | — |
| Clay | −637, −73 | 0.216 | 0.588 | 36 | 31 | — |
| Soil | −597, −43 | 0.154 | 0.317 | 26 | 22 | — |
| Gravel | 49, −641 | 0.248 | 0.281 | 7 | 10 | — |
| Peat | −2061, −71 | 0.205 | 0.350 | 48 | 34 | 12 |
| Grass | 27, −25 | 0.154 | 0.261 | 20 | 25 | 6 |
| Exposed mineral | 1047, −41 | 0.188 | 0.753 | 9 | 13 | — |

The three timers assume no further interaction. A bottle leaves water on a patch. An ice scoop freezes that film. Embers on soaked peat make steam. Rain can cut a burn short. A charged capacitor can arc through a connected wet strip or an exposed seam. Test a dry break, a wall, ice and a jump before relying on that path.

The client and host share the same ground, slope and weather rules. Packed paths support weight. A bridge carries the rider above its bed and ice on water stays level over a sloped channel. During the first simulated hour the weather test records 1,408 seconds of steady liquid rain in Wispwater Fen, 209 in Copper Basin and none on Harp Spine. The roof test checks cover at the point of contact. The shader samples a 21 × 21 metre shelter mask in one-metre cells. An eave can look soft at its edge. Foot contact and tools still check exact cover. Weather wetness tracks the passing front. The table gives persistence for water applied by a tool.

## Reproduce the checks

Use matching client and server builds (protocol 9). Existing terrain tags keep their numbers. The five added tags follow the original ten.

```sh
cargo test --frozen --workspace
cargo test --frozen -p karna --lib every_outer_island_on_foot -- --ignored --nocapture
cargo test --frozen -p karna --lib kropp::ground::tests -- --nocapture
cargo test --frozen -p karna --lib varld::soil:: -- --nocapture
cargo test --frozen -p server --bin server -- ground::
cargo test --frozen -p klient --lib
cargo test --frozen -p server --test wayside
```

The tests sample all eight beds under live controls. They compare the eight home rivers and 39 island springs, revisit the same horizontal address on separate floors, and check wet peat under both walker and mount in the Reach, High Drift and Underfold. Host trials use actual tool portions and record the first impact. Check the same routes after a restart.

## Audit and retest · 30 December 2026

The original build at `e53a12c` failed the gameplay gate. The corrected build passed the following tests.

| Check | Observation and correction |
|---|---|
| Shoreline | A four-corner average crossed the collision diagonal at banks. A two-metre cell could also be wet at only one foot. The material now follows the terrain triangle at the contact point. A separate sweep found 1,716 mismatches before the fix and zero afterwards across 49,002 river, 21,108 flooded mine and 48,400 coastal positions. |
| Placement | A separate terrain sweep sampled 102,400 surface, 102,400 underground and 317,460 sky points. It found no burnable deposits on the steep faces tested. These are samples of the shared 800 × 800 km footprint. |
| Braking | Previously, coasting uphill and downhill on dry shingle at (−1103, −899) took 0.248 m each way. The same 9 km/h test now gives 0.248 m uphill and 0.349 m downhill. Wet results are 0.280 and 0.393 m for both boots and hooves. Ash again costs stamina off the road. |
| Support | Four stone and four wooden spans retain the grip of their decks above frozen water. The same support drives steps and splashes. Ice follows the water level at each corner. Entering shelter no longer dries the surrounding view. |
| Tools | Walls block heat spreading to other patches or vines and block arcs between bodies. Airborne targets neither absorb a ground hit nor spend its target budget. Steam has a vertical limit. Immersion extinguishes creatures in all eight rivers, including reaches above sea level. |
| Clock | The accelerated local host and the test client now advance at the same rate. The packaged trial measured 4.98, 8.93 and 23.88 km/h for walk, jog and sprint. Normal connections stay at real time. Speed thresholds are unchanged. |

All 576 regular Rust tests passed across the core (251), host (184), client (111) and integration suites (30). An additional endurance run completed low-route round trips on foot and on Copperjaw on all 1,468 outer islands. Direct climbs worked on 1,453. The other 24 opt-in load and endurance cases were outside this retest.

## Mac verification

The ad hoc signed archive `Veyr-2.3.1-macOS.zip` passed unpacking, structure and signature checks. With fresh saves and a local host, the packaged trials passed all 1,225 interface checks, eight pace checks, nine tool checks, four bridge checks, six quarry flight checks and 39 checks for the four starts, quests and re-entry. Godot 4.8 passed 12,382 atlas checks and the three-layer relief survey. The audio probe found 12 distinct step buffers with no clipped samples.

The windowed run could not start in the test environment. Headless results establish behaviour and sample generation. Image quality, frame time at a crossing and the in-game mix still need a rendered and audible pass. In **Terrain** (F8), press **C** for bed colours. Compare near and distant terrain on each layer, then return to play for rain, sounds, tracks and tool effects.
