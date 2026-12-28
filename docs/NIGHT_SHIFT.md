# Veyr · continuation notes

28 December 2026 · [Milestones](ETAPPER.md) · [Current evidence](STAGE2_ACCEPTANCE.md) · [Desktop tests](../tools/desktop/README.md)

Work on `development/veyr-stage-2` only. Fetch the tip before starting, preserve other changes and use a normal fast-forward push. Check the branch list for the promised additional reference images and design language. At 21:54 Stockholm time the only other heads were the Stage 1 and 1.5 design branches and an older field-guide branch at `7984034`. Review new references as art direction before adapting them. Record the revision and the specific image or document behind a change.

The current overnight session uses command-line tools and headless tests only. Leave desktop apps alone. No external costs, release, store changes or merges to main. Work in English. A traveller uses tools and the physics of the world. The pressure cycle belongs to Veyr.

## In progress

- **Stage 2.** Verify single press, receipt and restart on fresh profiles. Keep game time, elapsed time and completed frames separate. Run one Mac test world at a time. Preserve archive 28 until a newer ZIP is independently verified.
- **Stage 3.** Test the Crucible’s pressure shutters and attack coverage against the actual hit geometry. Include standing and airborne cases. The two large groups each took 36 falls, which merits a visual review even though the bosses died.
- **Stage 4.** Follow the original casting crew’s motifs up to the roof of the workshop. Keep the 70, 130 and 170 m visibility survey, routes underneath and below the eaves and reduced-motion behaviour intact. Capture the next graphical comparison when the desktop is available again.
- **Stage 5.** The offline ZIP check passed on archive 28 with its recorded digest. Repeat the check on each candidate and upgrade an isolated copy of the old save. Keep release and storefront work separate.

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
