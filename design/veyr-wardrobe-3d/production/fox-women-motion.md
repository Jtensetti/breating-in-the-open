# Foxfolk women in motion

[Static studies and drawing choices](foxfolk.md) · [Rig builder](../src/finish_vixens.py) · [Export review](../src/review_vixens.py)

The builder reads the saved adult studies in Blender and reduces the geometry on temporary copies. Each near model has UVs, corner colour and two opaque materials. The ear roots and tips have independent controls. Seven bones carry the brush from the spine. The feet move in place and the hips carry the 90° turn. The panel, hem and brush movements are baked. The exports contain no live cloth solver, wind field, surface chemistry or impact audio.

| Model | Triangles | Joints | Exported vertices | Action | Review |
| --- | ---: | ---: | ---: | --- | --- |
| [711](../rigged/711.glb) | 15,296 | 45 | 29,324 | `action_711_balance` | [Sheet](poses/711.png) · [Contacts](poses/711.json) |
| [721](../rigged/721.glb) | 17,453 | 45 | 29,979 | `action_721_listen` | [Sheet](poses/721.png) · [Contacts](poses/721.json) |
| [731](../rigged/731.glb) | 16,994 | 47 | 28,925 | `action_731_pick` | [Sheet](poses/731.png) · [Contacts](poses/731.json) |
| [741](../rigged/741.glb) | 17,124 | 46 | 27,386 | `action_741_signal` | [Sheet](poses/741.png) · [Contacts](poses/741.json) |

## What the action clips show

The measurements below use the exported animation tracks. Positions compare frame 0 with frame 32 of each 64-frame action.

- **711 · Snow tracker** shifts her hips 72 mm towards her right. The chest leans back towards her left and the brush swings to the right. The last brush joint travels about 331 mm laterally. The diamond flap rises on a separate hinge and stays clear of the brush and coat. The action assumes a planted foot. Friction on an actual slope remains untested.
- **721 · Salt courier** listens with staggered ear turns. Both ear roots reach 180° while the head rotation stays fixed. The original reduction cut across the hatband, so I rebuilt the band from four strips of the original weave and narrowed the lower ear profile. The crown, brim, band and scarf all clear the turning ears.
- **731 · Cherry picker** raises both grip sockets to 1.815 m. A central lip vertex drops 11.6 mm and advances 20.6 mm as she reaches. Its nearest back-cloth vertex moves from about 110 to 125 mm away. This measures a sample of the opening. The centre load is represented by a keyed fold, with no fruit simulation. I retained the original stripe boundaries and added an independent load pivot after the pocket crossed the apron. The first reach crossed the wrists in front of her face. The revised path leaves the hands apart above the ears.
- **741 · Pilot** extends her left arm near shoulder level while the left foot moves out by 205 mm. The left grip rises to 1.267 m against a shoulder height of 1.329 m. The two coat points open around the brush. The mantle stays on the right, clear of the sleeves. The near-level studio views show the gesture from front, side and back. Visibility in mist or from an actual boat remains untested.

## Verification and limits

Blender 5.3.1 re-imported the GLBs and evaluated all 227 integer frames per figure, including both endpoints of each clip. The 27 named contact pairs across the four outfits recorded zero intersecting triangle pairs. Each sheet shows idle, walk, run, turn and three views of the work pose at frame 32. I reviewed those seven views per figure. I saw no obvious tearing, clipping or anatomical faults in the revised sheets. The smaller raised seams, weave and embroidery lose detail under reduction, especially around the underside of the courier's brim. The studio sheets cover selected moments. They cannot establish all possible contacts, between-frame motion or foot sliding under a game controller.

All four GLBs passed the Python rig validator and Godot 4.8 headless smoke check. Godot recognised three looping clips, a 90° turn and a moving action on each model.

Run from the wardrobe studio directory.

```sh
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/finish_vixens.py -- 711 721 731 741
blender -t 1 -b --factory-startup --disable-autoexec --python-exit-code 1 -P src/review_vixens.py -- 711 721 731 741 --every-frame --fast
python3 src/validate_rig.py rigged/711.glb rigged/721.glb rigged/731.glb rigged/741.glb
godot --headless --script "$PWD/rig_smoke.gd" -- "$PWD/rigged"
```
