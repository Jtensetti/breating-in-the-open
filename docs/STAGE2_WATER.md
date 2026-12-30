# From the spring to the sea · Stage 2.4

30 December 2026 · [Production order](ETAPPER.md) · [Ground audit](STAGE2_GROUND.md) · [Island crossings](STAGE2_ISLES.md)

## Try the river preview

At Kite’s End, start between the stepping stones near (120, 307). The upwelling sends water in opposite directions. Each arm ends at a curved lip. The water gathers speed over the last few metres, reaching 1.15 m/s at the falls. The brook is only 12 cm deep, so a traveller feels a small fraction of that pull.

On the surface, follow the Pip from the Hollow Pear to Windfall Cove. On the towpath side, walk downstream from the bridge to the first wide patch of shoal. Stand in the shallows, release the controls and watch the bank. Step farther in to feel the current strengthen. Freeze the path of a floating chip with the ice scoop. When the ice melts, the chip should set off again from the edge.

On Sawtooth Quarry, compare the neck under the bridge with the broad pools at each end. The surface pattern slows with the current. The water in the flooded Inkwell workings below the Reach remains still.

## Scope of this pass

- Eight home rivers have a sloping underwater shelf below their bridges. Bank friction reduces flow on both sides, with a gentler approach on the towpath side. The current fades beyond the spring and as it meets the sea. Sediment uses the speed in the channel so slow water at the edge can still leave shingle beside a fast run.
- Client and host share motion from wading to swimming at 1.1 metres of depth. The actual supporting height keeps boots steady on ice or a deck.
- The 39 island springs carry their own flow into the water mesh at both distances. The spring on Kite’s End has two exits and a separate flow profile.
- Surface chips follow the swimming profile while their river is in view. Each keeps its own progress through a freeze and thaw. These visual traces reset when unloaded and have no inventory or save data.

The outer chart still needs catchments, traceable tributaries and named outlets. Water falling off Kite’s End has no simulated receiving basin below. This pass leaves wider sea and lake behaviour, wetland drainage, snow, glaciers, lava and hot springs open. The natural processes stage remains in progress.

## Regression checks

The Rust workspace passed 582 regular tests. A further [shoreline integration test](../karna/tests/shoreline.rs) repeats the original 118,510 contact probes across river, mine and coast. It passed after the shoals changed. The 25 opt-in stress and endurance cases are separate.

```sh
cargo test --frozen --workspace
cargo test --frozen -p karna --test shoreline -- --nocapture
cargo test --frozen -p karna --lib kropp::current
cargo test --frozen -p karna --lib varld::rivers
```

Godot 4.8 headless checks passed for waterline (467), river shoal (131), atlas (12,382) and the three-layer relief survey. The freeze test injects a narrow ice band into the real tracer update. In play, the client queries the local two-metre ice cells. A separate mesh probe measured 50 pairs along the two waterfall seams with a maximum offset below 0.1 mm. The Mac preview passed 1,225 interface checks, eight pace checks and nine tool checks. These tests do not establish rendered quality or the final sound mix.
