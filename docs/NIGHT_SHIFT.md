# Veyr · continuation notes

28 December 2026 · [Milestones](ETAPPER.md) · [Current evidence](STAGE2_ACCEPTANCE.md) · [Desktop tests](../tools/desktop/README.md)

Work on `development/veyr-stage-2` only. Fetch the tip before starting, preserve other changes and use a normal fast-forward push. The [reference study](REFERENCE_STUDY.md) covers the 397 images on `docs/wow-botw-spatial-references` at `ab71ded` and the follow-up at `c334cd7`. Check for new revisions. Use the images for composition only. Keep the game original.

The current overnight session uses command-line tools and headless tests only. Leave desktop apps alone. No external costs, release, store changes or merges to main. Work in English. A traveller uses tools and the physics of the world. The pressure cycle belongs to Veyr.

## Handover at 22:28 Stockholm time

[Split sails results by archive](stage2/mac-sails-20261228.txt) · [Earlier package results](stage2/mac-routes-20261228.txt)

- **Stage 2.** Archive 30 is at `build/macos-30/Veyr-Stage-2-macOS.zip`. Keep 28 for comparison. Check for an active test first. One Mac world at a time. Next unduplicated package test is the full journey on 30. From the repository run `python3 -B tools/desktop/prova_macos.py --bara-genomspelning build/macos-30/Veyr-Stage-2-macOS.zip`. Allow at least 20 minutes. Inspect the final objective and any failures. This archive predates the new pilot fall counter.
- **Stage 3.** A separate experiment on the Mac is testing a grounded jump at 0.50 seconds in the Crucible with the real group runner. The Mac series began at 22:29. Read the sibling `work/approach-results.log` for the eight, sixteen and solo-with-eight results. The experiment is isolated in the temporary directory recorded by `work/approach-path` and is absent from archive 30. Leave that experiment and the shared brain file alone while active. Avoid concurrent game tests. Check whether the loss of vent pressure, the dodge or another attacker causes the earlier 36 falls. Preserve the actual encounter timing, damage and completion rules.
- **Stage 4.** Both sails now fill downwind. The next comparison needs actual frames from the return walk, the earlier outward walk, rain and reduced motion. Leave that until graphical access returns. In the meantime examine whether two travellers can pass each other beside the offcuts at Sawtooth Quarry. Preserve wading and freezing the stream.
- **Stage 5.** The offline return rehearsal from archive 12 into a separate home passed on 29. Repeat on the next release candidate, then test two profiles, a transfer and a restart without touching a real save. The release scope is provisional.

## Reproduction

Use the repository root with its locked Rust toolchain, Godot 4.8 and Python 3. The Mac development workspace also has a toolchain environment in the sibling work folder. Use a fresh clone outside a synchronised folder if files are unavailable. Keep the original working files intact.

```sh
cargo test --frozen --workspace --no-fail-fast -- --test-threads=2
python3 -B tools/textprov.py
python3 -B tools/takprov.py
python3 -B design/boards.py --check
python3 -B -m unittest discover -s tools/desktop
git diff --check
```

The [route gallery](STAGE2_ROADS.md) and [streaming notes](STREAMING.md) identify what needs visual verification. A headless game can demonstrate a completed journey, a conserved balance and the dimensions of a model. It cannot certify composition or frame pacing. Add the next result here with its revision and the next unresolved question.
