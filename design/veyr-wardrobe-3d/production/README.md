# Wardrobe production

[Current register and next group](index.md) · [Elves and Knytlings](comparisons.md) · [Fox cubs](fox-cubs.md) · [Wingfolk](wingfolk.md) · [Orchard children](orchard-children.md) · [Three wing fittings](flight-studies.md) · [Dawn wings](dawn-wings.md) · [Orchard men](loft-men.md) · [Dry Nave masks](nave-court.md) · [Dry Nave men](nave-men.md) · [Final four masks](last-masks.md) · [Dry Nave children](nave-children.md) · [Rookery children](rook-children.md) · [Young Hornfolk](crag-children.md) · [Harbour children](harbour-children.md) · [Rider, founder and singer](rider-founder-singer.md) · [From the stable to the shaft](stable-to-shaft.md) · [Winter and water](winter-and-water.md) · [From the well to the ropewalk](well-to-ropewalk.md) · [Harbour and sky](harbour-and-sky.md) · [From Hushfell to Leth](hushfell-to-leth.md) · [Forest guardians](forest-guardians.md) · [Bearfolk](bearfolk.md) · [Adult Foxfolk](foxfolk.md) · [Birdfolk](birdfolk.md) · [Hornfolk](hornfolk.md) · [Shadowfolk](shadowfolk.md) · [Verified assets](status.json) · [Illustrated sources](../../veyr-wardrobe/index.md) · [Finishing brief](HANDOFF.md) · [Rig validator controls](validator-check.md)

Work from the current tip of `design/veyr-kit-1.5.1` in `Jtensetti/breating-in-the-open`. Keep source plates, high-detail studies and playable project files separate. The original eight figures remain the reference cast for the linked display case. New releases go in the same model directories and the [production register](index.md).

## Current continuation

The full close-model motion roster has reached 213 of 213. Continue with the [production quality gate](QUALITY-GATE.md) and [measured queue](quality-status.json); the motion register alone does not establish distance LODs, live collision-aware garment response or rendering performance.

## Pass 1 · 213 individual studies

The roster in [plates.json](plates.json) is a compact index of the 213 original atlas IDs. Each plate stands for one person in one outfit, across all collections. The twelve forest guardians belong to the hornfolk. Preserve their women-only lineage. All 32 children have age-appropriate proportions and clothing.

Read the next plate page and inspect all four views in the corresponding PNG. Follow its habitat, anatomy, cut, materials and movement brief. Reuse shared anatomy where appropriate, then adapt posture, proportions, features, fit, equipment and the back silhouette. A colour swap or four flat planes cannot pass. Record material deviations. Inspect the render at full size for gaps, clipping and clearance at the soles, shoulders and tail.

Use Blender 5.3.1 for the collection audit. Blender 4.3 can build the earlier studies but cannot reopen the newer Salt Hoof files. Set `BLENDER` to the 5.3.1 executable when both are installed.

Run from the [3D directory](../). The example builds one figure. Use the actual pending ID or several IDs with the catalogue and verification commands.

```sh
python3 production/run.py next
blender -b --python-exit-code 1 -P src/build.py -- 111 proof
blender -b --python-exit-code 1 -P src/build.py -- 111 final
python3 src/catalogue.py 111
python3 production/run.py verify 111
```

A numeric ID uses `src/m111.py`, a lettered ID uses `src/v108.py` or `src/s101.py`. Each defines `build()`. Use [form.py](../src/form.py) and the existing figures as examples. The source axes are in metres, Z up, face towards −Y. Use a new named section for each independently editable part. Blender writes proof images and measurements to the sibling work directory. The optional [lineup script](../src/lineup.py) takes an angle in degrees followed by up to eight IDs.

Check the four views visually before recording a batch. The verification command reopens every selected native file, loads the GLB with Godot and records actual checksums for mesh sources, editable files, exports and sheets. The command keeps previously verified records. `python3 production/run.py audit` rechecks every registered model against the stored digests, including earlier batches. A partial working copy may run targeted checks. A full checkout is required for a collection audit.

Publish the updated sources, `blend/`, `glb/`, `renders/`, catalogue, per-plate links, English notes, status and index together. Check the latest branch tip before publishing. Reconcile concurrent additions by ID, never by replacing another batch. Verify the resulting tree and commit on GitHub. Do not treat unsent output as complete.

### Fit checks in the base audit

The selected checks use saved Blender meshes. Run a focused check with the same IDs passed to the relevant script, for example `blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_foxfolk.py -- 721`. Both `verify` and `audit` compare the recorded measurements with the script output. Only update a measurement after inspecting the corresponding change in the model.

| Plates | Coverage | Measurements |
| --- | --- | --- |
| 112, 122, 132, 212 | Waist ties, winter overlap, horse panels, beard, apron, braces and tail opening | [From Hushfell to Leth](travellers-checks.json) |
| 222, 232, 242, 312 | Tail openings, closures, hood, harness and ten rigid wing orientations | [Harbour and sky](harbour-checks.json) · [Pilot membranes](pilot-checks.json) |
| 322, 332, 342, 412 | Wing sweeps, embroidery height, apron, cape, braces and eleven rigid mask inclinations | [The well and the ropewalk](ropewalk-checks.json) |
| 413, 423, 433, 443 | Mask clearance, attachments, hood keys at 21 weights | [Fittings](nave-checks.json) · [Godot](nave-godot.json) |
| 613, 623, 633, 643 | Wing and tail clearances, fastenings and web contact | [Fittings](rook-checks.json) |
| V103, V203, V403, V119, V219, V319, V419 | Paired wing excursions and tailoring | [Fittings](flight-checks.json) · [Membranes](flight-film-checks.json) · [Godot](flight-godot.json) |
| V111, V211, V311, V411 | Wing travel and garment fastenings | [Fittings](loft-checks.json) · [Membranes](loft-film-checks.json) · [Godot](loft-godot.json) |
| V104, V204, V404, V112, V212, V312, V412, V121, V221, V321, V421 | Mask sightlines, tailoring and import | [Fittings](court-checks.json) · [Godot](court-godot.json) |
| 513, 523, 533, 543 | Horn clearance at 27 head poses per child, fastenings and pouch gauge | [Fittings](crag-checks.json) |
| 313, 323, 333, 343 | Slot contacts, rigid wing arcs, material alpha | [Fittings](orchard-checks.json) · [Membranes](young-wings-checks.json) · [Godot](young-wings-godot.json) |
| 322, 332, 342 | Wing surface separation, opaque veins, exported and imported alpha | [Membranes](airmen-checks.json) · [Godot import](airmen-godot.json) |
| 311–341 and 312 | Godot wing transparency, alpha values and opaque surface counts | [Imported membranes](godot-membranes.json) |
| 311–341 | Transparent membranes and exported material settings | [Wingfolk](wing-checks.json) |
| 422, 432, 442, 512 | Mask and skirt fit, side lacing setback, reach, knee coverage and horn turns | [Winter and water](snow-checks.json) |
| 213, 223, 233, 243 | Tail ports, hood opening, fasteners, apron ties and ferry bag | [Harbour children](port-checks.json) |
| 522, 532, 542, 612 | Embroidery above belt, arm guards, signing cuffs, folded wings and latch offsets | [From the stable to the shaft](shaft-checks.json) |
| 622, 632, 642 | Folded feathers, apron, lapels, blue panel and eleven samples of throat expansion | [Rider, founder and singer](cliff-checks.json) |
| 611–641 | Specific surfaces near the harness, tail, coat, apron and crest | [Birdfolk](birdfolk-checks.json) |
| 711–741 | Tail openings, shoulder cloth and separate rigid ear rotations | [Foxfolk](foxfolk-checks.json) |
| 811–841 | Harness fit, hat and kerchief openings, gussets, clasps and rigid bell orientations | [Bearfolk](bearfolk-checks.json) |
| 911–941 | Rigid crown angles, braid and garment fit, seed pockets and hair clearance | [Forest guardians](guardian-checks.json) |

The listed surface tests exclude intentional contacts at selected seams and fasteners. Samples of rigid orientations cannot establish deformation, dynamics or uninterrupted clearance between samples. Preserve the motion checks on the original plates for the finishing pass.

## Pass 2 · Deformation and motion

Start finishing each reviewed group while work on other bases continues. Preserve the editable studies. Publish the animations separately in `rigged/<ID>.glb`. [The finishing brief](HANDOFF.md) sets out checks for every figure. See the [simulation notes](../MECHANICS.md) and [technical contract](../FINISHING.md).

The register has a `plate_status` entry for every atlas ID. **Missing** means there is no checked base. **Base done** means the static study passed. **Rigged** means a separate export has passed the Python and Godot checks with pose evidence available. A rig can still have fit or playback defects. **Verified** requires the final reviewed stages, including visual and engine acceptance. Counts of bases and rigs are cumulative.

Use `python3 production/register_rig.py 712` after rendering actual exported clips. This checks an isolated copy with both tools and records hashes for the tested file, measurements and pose sheet. Run `python3 production/run.py verify 712` to refresh both registers. A full audit requires all registered files and reruns the rig checks. For the final roster gate also run `python3 src/validate_rig.py rigged --catalog ../veyr-wardrobe/catalog.json` and inspect all poses.

### Ground contact across the entire mesh

[Ground measurements](ground.json) cover all 213 reviewed GLBs. [The sampler](../src/check_ground.py) re-imports the clips in Blender, evaluates all bound meshes at every other frame plus each endpoint and records the lowest point of each clip in millimetres. This includes shoes, brush tips, hems and rigid fittings. A negative value means a vertex fell below the studio floor. An airborne frame can have a positive minimum. The lowest sample alone cannot prove foot planting or exclude sliding.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_ground.py -- --json /tmp/wardrobe-ground.json
```

[Delivery checks](check_delivery.py) compare the actual GLBs with the 213 atlas entries, six review records per character and the latest measurements. Run `python3 production/check_delivery.py` from the 3D directory. It checks UV area and bounds, normal and skin attributes, core joints, clip roles, file digests and the 18,000-triangle close limit. The current range is 12,150 to 17,988 triangles.

For flat ground the measured tolerance is 0.25 mm. The lowest flat-ground vertex belongs to the right boot on V121, 0.232 mm below zero. This is a geometric tolerance on the sampled poses. The controller still needs to provide foot planting and displacement. The following three actions use other supports.

The V107 action deploys its studs on a banked surface. Its lowest stud reaches 17.891 mm below the flat studio datum. In the [separate bank measurement](poses/V107-support.json), the lowest stud is 0.0032 mm below its moving support plane and the shoe is 0.0029 mm below it. Use this action with a matching slope.

Two [performer actions](elf-men-motion.md) need narrow supports. The toe hooks on [V109](poses/V109.json) descend 28.471 mm below the cable crown. The hooks wrap past the axis of the 16.41 mm radius wire without crossing it in the 65 sampled frames. On [V309](poses/V309.json) a shoe edge dips 12.678 mm below the rope crown as the sole rolls through ±11°. The lowest vertices of the supporting shoe stay within 0.001 mm of the moving tangent plane. Use the ordinary stance clips on flat ground.

[Wind measurements](wind.json) record the free-joint and clip playback checks by plate ID. The [bell test](../response/test_bell.gd) follows the imported 841 clapper and verifies the contact cues. See the [reproduction steps](../response/README.md).
