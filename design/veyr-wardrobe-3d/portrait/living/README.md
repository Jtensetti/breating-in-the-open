# Veyr · Living wardrobe

Open [V115.glb](V115.glb) and play **idle-loop** to see the reference performance. The earlier [painted study](../studies/v115/README.md) is on the left in both comparisons. The middle panel uses the same camera and animation phase. The last panel shows a second angle later in the new loop.

![Original and new V115 expressions with an angled view](face.jpg)

The driver's upper lids cover more of the iris. The eye whites are quieter, the lids differ slightly in height and the mouth lifts on one side. The eyes pick a point about 115 ms before the head follows in the 2.4 s loop. All four other clips clear the expression weights when they start.

![Original and new standing poses, followed by a three-quarter view](body.jpg)

The driver's weight settles to the left. The chest counters the pelvis, the arms drop and the wrists hang at different angles. The leg chains solve back to the original ankle transforms. This affects the playing idle. A viewer showing the static bind pose will miss the change.

## Shared character workflows

Use the [project router](../../../../.agents/skills/router/SKILL.md) and choose the matching row. The same six guides are checked into both project directories. After updating the design branch, open a fresh session in the checkout. For example, use `$veyr-facial-animation` in Codex or `/veyr-facial-animation` in Claude Code with Opus. A host without discovery can read the linked SKILL.md directly. Edit both copies together. Run `python3 portrait/living/verify.py` from the wardrobe directory to catch a difference.

| Task | Codex | Claude Code | Main tools |
| --- | --- | --- | --- |
| Silhouette, identity and stance | [veyr-character-design](../../../../.agents/skills/veyr-character-design/SKILL.md) | [Opus](../../../../.claude/skills/veyr-character-design/SKILL.md) | [Pose](pose.py), [contacts](feet.py) |
| Directional strokes, cheeks, feather and hair edges | [veyr-fur-grooming](../../../../.agents/skills/veyr-fur-grooming/SKILL.md) | [Opus](../../../../.claude/skills/veyr-fur-grooming/SKILL.md) | [Finish](finish.py), [tail](../studies/v115/tail.py) |
| Lids, gaze and clip transitions | [veyr-facial-animation](../../../../.agents/skills/veyr-facial-animation/SKILL.md) | [Opus](../../../../.claude/skills/veyr-facial-animation/SKILL.md) | [Expression](expression.py), [Godot](check_godot.gd) |
| Wind and textile response | [veyr-cloth-simulation](../../../../.agents/skills/veyr-cloth-simulation/SKILL.md) | [Opus](../../../../.claude/skills/veyr-cloth-simulation/SKILL.md) | [Cloth](cloth.py) |
| Surface profiles and colour | [veyr-material-library](../../../../.agents/skills/veyr-material-library/SKILL.md) | [Opus](../../../../.claude/skills/veyr-material-library/SKILL.md) | [Recipes](finish.py), [library](../../materials/README.md) |
| Roster, animation and visual checks | [veyr-character-audit](../../../../.agents/skills/veyr-character-audit/SKILL.md) | [Opus](../../../../.claude/skills/veyr-character-audit/SKILL.md) | [Build](actors.py), [review](review.py), [verify](verify.py) |

## Reproduce

Use the full design checkout with the original close rigs. The evidence run used Python 3.12.16, NumPy 2.3.5, Pillow 13.0.0, SciPy 1.17.0 and Godot 4.8 headless. Review images use Linux with EGL and GLES 3 on Mesa. The silent movie also needs FFmpeg with libx264. Keep Python assertions enabled.

Run this setup once per fresh output folder, starting at the repository root.

```sh
cd design/veyr-wardrobe-3d
export PYTHONPATH="$PWD/portrait/hero:$PWD/portrait/studies/v115:$PWD/portrait/living"
export OPENBLAS_NUM_THREADS=1
target="$(mktemp -d)"
echo "$target"
```

For a single character, pass the same ID list to both `build` and `check`. The output manifest describes that invocation. Use another location for a different selection.

```sh
python3 portrait/living/actors.py build "$target" V115
python3 portrait/living/actors.py check "$target" V115
python3 portrait/living/review.py face "$target/rigged" "$target/face.png" --scale 2
python3 portrait/living/review.py body "$target/rigged" "$target/body.png" --scale 2
python3 portrait/living/review.py movie "$target/rigged" "$target/idle.mp4"
```

For the complete set, use the commands in [the batch audit](../../../../.agents/skills/veyr-character-audit/SKILL.md) in a fresh folder. Finish with `python3 portrait/living/make_index.py "$target"` and open the resulting `index.html`. The offline contact sheets link to the animated exports. Filter by face or cloth status to find exceptions. Keep the rigged and views directories beside the index.

## What was measured

[Per-ID build manifest](build.json) · [Verification summary and exception IDs](evidence.json) · [Production criteria](../../production/QUALITY-GATE.md)

- Two complete runs produced identical export SHA-256 values for 213 characters across eight peoples and four factions. Close meshes range from 12,276 to 18,000 triangles. Original nodes, inverse bind matrices and non-idle motion samples are preserved.
- All 213 idles changed. The largest displacement of the sampled foot contacts relative to the source was 0.00451 mm rounded up over 15,597 keys and 15,384 midpoints. This measures joint transforms relative to the original animation.
- V115 has nine facial shapes across two eyes and a mouth. Another 155 actors have paired blink and glance controls. The other 57 keep their existing facial geometry where reliable regions could not be separated.
- The shared pass processed 7,310 sections on 212 actors. It added or reshaped 39,356 tapered details on 148 actors, including reshaped cheek or neck tufts on 11 foxes. V115 uses its own four painted maps and 314 tail cutouts. V108 retains its authored atlas.
- 177 actors received 559 additive idle tracks. Another 35 have only textile probes, including the driver's lightly weighted vent. V108 has no textile binding. The offline solver checks dry, wet, reversed and frozen controls. Only dry motion is baked.
- Godot imported 213 GLBs and sampled 1,065 clips at 26,625 poses. All 1,248 transitions out of a blink or glance cleared the old expression. No headless test failed.

## Review boundary

V115 sets the visual direction. The remaining bodies have shared passes with per-ID variation and still need individual art review. The studio shader, headless animation checks and offline textile probes do not establish gameplay appearance, live chemistry, terrain contact, cloth collisions, LOD continuity or crowd frame time on hardware. Check those against the exported hashes before promotion. Original rigs, production registries and the client remain unchanged.
