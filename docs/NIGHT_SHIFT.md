# Veyr · continuation notes

28 December 2026 · [Milestones](ETAPPER.md) · [Current evidence](STAGE2_ACCEPTANCE.md) · [Desktop tests](../tools/desktop/README.md)

Work on `development/veyr-stage-2` only. Fetch the tip before starting, preserve other changes and use a normal fast-forward push. The [reference study](REFERENCE_STUDY.md) covers the 397 images on `docs/wow-botw-spatial-references` at `ab71ded` and the follow-up at `c334cd7`. Check for new revisions. Use the images for composition only. Keep the game original.

The current overnight session uses command-line tools and headless tests only. Leave desktop apps alone. No external costs, release, store changes or merges to main. Work in English. A traveller uses tools and the physics of the world. The pressure cycle belongs to Veyr.

## Handover at 22:38 Stockholm time

[Split sails and Crucible by archive](stage2/mac-sails-20261228.txt) · [Earlier package results](stage2/mac-routes-20261228.txt)

The Mac started a sequential batch on archive 31 at 22:35. Check `../work/night31-status.log` and individual files in `../work/night31/`. A RUN line alone gives no verdict. Results belong to revision `40efa05` only. If the last log stops mid-route, check for the matching process before repeating anything. Use `python3 -B tools/desktop/prova_macos.py --route NAME build/macos-31/Veyr-Stage-2-macOS.zip` for one missing route. Do not start a second world while the batch is live. It takes over an hour to finish the long journeys.

- **Stage 2.** Archive 31 passed the 1,205 client, 11 crew and five return checks. The four-pillar run started at 22:37. Verify the last objective and recovery observations. Keep 28 for graphical comparison. If a repeat fails, keep both records. During the batch, work in an isolated checkout on source tests and original environments.
- **Stage 3.** See [jumping the shock](STAGE2_SIM.md#jumping-the-shock). The 0.50 second grounded jump is in 31. The delayed vent acknowledgement fix at `375ce7d` is newer. After the batch, retest the eight, sixteen and assisted parties. Include Icefather and the First Breath. The server fight and rewards should stay independent of the client pilot.
- **Stage 4.** Both sails now fill downwind. The [quarry passage](REFERENCE_STUDY.md#leave-room-to-meet-at-sawtooth-quarry) has physical clearance on two tested paths. Camera coverage of the forge trail after passing another traveller remains open. Actual frames of both approaches to the foundry in rain and reduced motion also need the next graphical session.
- **Stage 5.** The offline return rehearsal from archive 12 into a separate home passed on 29 and 31. Next test two profiles, a transfer and a restart without touching a real save. The release scope is provisional.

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
