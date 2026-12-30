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

The client and host share the same ground, slope and weather rules. Packed paths support weight. A bridge carries the rider above its bed and ice on water stays level over a sloped channel. During the first simulated hour the weather test records 1,408 seconds of steady liquid rain in Wispwater Fen, 209 in Copper Basin and none on Harp Spine. The roof test checks cover at the point of contact. The client estimates visible rain around the player, so the visual edge at shelter is approximate. Weather wetness tracks the passing front. The table gives persistence for water applied by a tool.

## Reproduce the checks

Use matching client and server builds (protocol 9). Existing terrain tags keep their numbers. The five added tags follow the original ten.

```sh
cargo test --frozen -p karna --lib kropp::ground::tests -- --nocapture
cargo test --frozen -p karna --lib varld::soil:: -- --nocapture
cargo test --frozen -p server --bin server -- ground::
cargo test --frozen -p klient --lib
cargo test --frozen -p server --test wayside
```

The tests sample all eight beds under live controls. They compare the eight home rivers and 39 island springs, revisit the same horizontal address on separate floors, and check wet peat under both walker and mount in the Reach, High Drift and Underfold. Host trials use actual tool portions and record the first impact. Check the same routes after a restart.

## Mac verification · 30 December 2026

The core passed 247 tests, the host 178, the client 109 and the packaged host 16 integration tests. The 25 opt-in stress and endurance cases remain separate. Godot 4.8 passed 12,382 atlas checks and the three-layer relief survey. The near terrain samples used 13.6% more vertices on average across eleven tiles to isolate material edges. Triangle counts stayed fixed. Frame time still needs a rendered crossing.

Two local exports have byte-identical server and client libraries. The second includes the new player help. On the first, the interface passed 1,225 checks, the spring bridge journey passed four and the quarry flight passed six. On the second, pace and stamina passed eight checks, tool use passed nine and the four starts passed 39, including settlement of each task and re-entry as the first traveller. These runs used the local host, automated input and fresh saves.

For visual review, open **Terrain** with **F8** and press **C** for bed colours. Compare near and distant terrain on each layer. Return to play for rain, sounds, tracks and tool effects. Headless checks cannot assess the final image or mix. Watercourses used here belong to the existing terrain. Stage 2.4 covers their sources, outlets and flow along with the other natural processes.
