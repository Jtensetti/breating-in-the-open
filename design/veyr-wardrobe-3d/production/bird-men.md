# Birdfolk men · Variations

[Patterns and anatomy](../src/bird_men.py) · [Neutral fit checks](../src/check_bird_men.py) · [Measurements](bird-men-checks.json)

The three cuts use the adult Birdfolk proportions from the plates. The scale reference is the head under the crest. Heights in the table include the crest. The wings grow from the torso in one continuous surface, with extra rings around the folded elbows and wrists. Each wing has five flight-feather groups, and the tail has three. The second body shell runs from the waistband across the inseam and through the knees and high ankles to the feet. Each foot has three front toes and a rear talon. The original V214 study and its separate animation remain unchanged.

| Pattern | Height | Triangles | Neutral study |
| --- | ---: | ---: | --- |
| [V114 · The Lookout](../src/v114.py) | 2.088 m | 15,382 | [Views](../renders/V114.png) · [GLB](../glb/V114.glb) |
| [V314 · The Chimney Sweep on His Way Home](../src/v314.py) | 2.002 m | 17,506 | [Views](../renders/V314.png) · [GLB](../glb/V314.glb) |
| [V414 · Honorary Admiral of the Fleet](../src/v414.py) | 2.042 m | 17,020 | [Views](../renders/V414.png) · [GLB](../glb/V414.glb) |

## Drawing decisions

- **[V114](../../veyr-wardrobe/plates/V114.md)**. The frontal drawing puts the brass sight over his left eye. The reverse profile shows the bare amber eye. I used the slotted case on his right and a brown pouch on his left. The raised collar shields the nape and a single battery sits centrally beneath it. The coat is split high at the back, with a flap over the blue tail and a purple lining on each long outer panel.
- **[V314](../../veyr-wardrobe/plates/V314.md)**. I kept the apron and three hanging drops from the front view. Each red lining runs from the belt to the hem as a connected grid of checks. The neutral cut exposes more of the checks below the tan overcoat than the hitched profiles do. The soot mark sits above the black and cream tail bars. The long curved bill and black-tipped crest follow the profiles.
- **[V414](../../veyr-wardrobe/plates/V414.md)**. I followed the front view for the side of the award cluster, with five silver bars to his right. Four awards hang at different heights from the left breast. The longest ends in a silver and blue star with a red drop. The angled gold fringe crosses the ivory breeches. The back braid forks above the long black fan and the coat falls almost to the ankles.

These are simplified interpretations. Feather spacing, stitching, embroidery, soot and the number of medals differ from the drawings. Each neutral GLB has two opaque materials, one for the main surfaces and one for metal, with vertex colours. These files have no armature or animation.

## Review

I compared early four-view renders to the plates. I closed the gap in the middle of the swept crests, moved the sight away from the bill, lowered the battery under the collar, shortened the stand-off of the shirt laces and added a second fringe above the admiral's tail. I checked the final four views of each figure at 2120 × 840 with eight denoised Cycles samples. The lookout's front point and the sweep's back tuck stand away from the legs and tail in profile.

The checks reopened each saved Blender model. The selected surfaces had no triangle intersections across 49 tests on V114, 55 on V314 and 66 on V414. The six joined body meshes were connected and manifold, with no nonadjacent self-crossings. Every exported primitive had vertex colours and UVs in range, with no collapsed UV triangles. The GLB triangle counts agreed with the Blender assets. These tests cover the named pairs at rest. Layered feathers and applied trims deliberately overlap their supports.

```sh
for plate in V114 V314 V414
do
    blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/build.py -- "$plate" final
done
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/check_bird_men.py -- V114 V314 V414
```
