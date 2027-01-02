# Rig validator handoff check

[Base register](index.md) · [Acceptance criteria](HANDOFF.md) · [Tool notes](../FINISHING.md)

Reviewed the tools introduced by commit `207a2be2523fce42fe1df52ab38d9cb5312c240c` against the 68 studies in `2fd3a09b520241b1a2cd55c1d626d67c7134014a`. Blender 4.3.2 and Godot 4.8 stable (6b1d9928d) ran outside the client. The Python suite passed all 25 tests, including the static GLB controls. Three temporary exports used the same V108 bear study. No source study was saved with a rig. No finishing stage has been credited.

| Temporary export | Python validator | Godot importer and motion check | Combined decision |
| --- | --- | --- | --- |
| Moving control | 11 joints, 99,327 vertices, five clips measured | 11 bones, 27 meshes, five moving clips | Accept as a tool control |
| Constant walk | No weighted vertex moves during the walk | 0° walk, one failure | Reject |
| Missing weights | 20 of 2,612 exported vertices on the first head and ruff surface assigned to neutral_bone | 12 bones and moving clips, no engine failure | Reject |

The engine smoke test can pass a mesh with missing weights because it checks mesh binding and skeleton motion. Require both checks. The extra neutral bone in the third export concealed unweighted vertices from the engine check. The export can split vertices at seams, so the count above refers to exported vertices.

| Moving control clip | Python deformation (m) | Godot reported angle |
| --- | ---: | ---: |
| idle-loop | 0.0108 | 2° |
| walk-loop | 0.4912 | 40° |
| run-loop | 0.7654 | 109° |
| turn | 0.3174 | 89° |
| action_v108_reach | 0.6803 | 69° |

## Reproduce outside the client

From the [study directory](../), run the tests and temporary exports below. Both tools must accept the moving control. Both should reject the constant walk. The Python test must reject the missing weights. A future engine check that also catches missing weights would improve this result.

```sh
python3 -m unittest discover -s src -p 'test_validate_rig.py'
d="$(mktemp -d)"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/rig_fixture.py -- blend/V108.blend "$d/positive"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/rig_fixture.py -- blend/V108.blend "$d/still" still
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/rig_fixture.py -- blend/V108.blend "$d/unweighted" unweighted
for kind in positive still unweighted
do
    python3 src/validate_rig.py "$d/$kind" --json "$d/$kind.json"
    godot --headless --script "$PWD/rig_smoke.gd" -- "$d/$kind"
done
```

The [production procedure](README.md) keeps eventual deliverables in `finished/<ID>/`. The `rigged/` directory in the validator examples can serve as temporary staging. The tools accept a directory argument. Preserve the source studies and wait for all 213 to pass before starting the finishing stages. Neither tool certifies anatomy, joint stress, foot planting, cloth dynamics or the plate action.
