# Reproducible wardrobe crowd test

Run from the wardrobe directory with Python 3 and Godot 4.8 available on PATH. Pass `--godot /path/to/godot` to select an executable. Set `--rigged` to another close GLB directory if needed. The runner checks each model hash during import and fingerprints the material profiles, close bindings, texture maps, shader and test code. Rerun after changing these inputs.

## CPU animation test

```sh
python3 materials/tests/run_crowd.py
```

The default report is `materials/evidence/crowd-cpu.json`. This mode uses Godot headless with a fixed simulation step. Its timer covers each manual AnimationPlayer advance and forced skeleton pose evaluation. Import, shader setup, mesh consolidation, presentation, game logic, live physics, networking, audio and rendering fall outside that timer. The elapsed time includes scheduling stalls on the host. A single shared-host run cannot establish a CPU speedup.

The script loads 30, 100 and 213 distinct close rigs in nested cohorts. It selects a stable permutation of the roster, staggers the actors' starting phases and cycles through idle, walk and run. All three are set to loop on the diagnostic instances. Each cohort compares the same material-bound actors with their original surface layout and with optional skin consolidation. Each block resets the phases, verifies pose movement on every actor, warms up for 30 fixed 1/60 s steps and measures 90 more. Blocks run in original, merged, merged, original order. Each layout therefore contributes 180 samples per cohort. The reported p50 and p95 use nearest rank.

The scene intentionally keeps full close geometry for every actor. The inventory counts visible mesh nodes and surfaces, regardless of frustum or shadow passes. It verifies equal triangle count in all blocks. The optional merger retains hidden original meshes for reversible attachment. Process memory after each block includes a reused allocator, textures, scripts and all previously loaded cohorts. Do not interpret differences in resident memory as a direct estimate of the size of one mesh. On Linux the wrapper polls process RSS and high-water data approximately every 100 ms and stops above 2,800,000 KiB. See the input hashes and measured process peak in the report.

## Renderer test on a graphics workstation

```sh
python3 materials/tests/run_crowd.py --render
```

Choose a backend with `--rendering-method forward_plus`, `mobile` or `gl_compatibility` when evaluating each target. Run on a real display and inspect the reported adapter name. Software rendering can provide diagnostic coverage. For shipping tests, use target hardware. This mode refuses a headless display, missing adapter or missing draw-call telemetry. Record renderer-specific runs using different `--out` paths. The default destination is `materials/evidence/crowd-render.json`.

A 1280 × 720 orthographic view frames the standing crowd under ambient light and a shadow-casting directional light. The wrapper requests disabled vsync and records the actual setting. The report adds observed frame intervals, draw-call counters, adapter, driver, renderer, viewport and any nonzero renderer memory counters. Frame intervals include presentation, host scheduling and rendering stalls. A GPU profiler is needed for isolated GPU duration. Capture the normal game camera and realistic distance transitions as a separate acceptance test before making gameplay performance claims.
