#!/usr/bin/env python3
"""Build labelled concept and exact authored/fail-closed V120 review sheets."""
from __future__ import annotations
import json, shutil, sys
from pathlib import Path
from PIL import Image, ImageDraw

if len(sys.argv)!=4: raise SystemExit("usage: V120_make_comparison.py concept.png visual-dir evidence-dir")
concept_path,visual_dir,evidence_dir=map(Path,sys.argv[1:]); evidence_dir.mkdir(parents=True,exist_ok=True)
def labelled(path,label,width=440):
    image=Image.open(path).convert("RGB"); image.thumbnail((width,470)); canvas=Image.new("RGB",(width,image.height+38),(28,29,32)); canvas.paste(image,((width-image.width)//2,38)); ImageDraw.Draw(canvas).text((12,12),label,fill=(245,245,245)); return canvas
names=[("rest-front.jpg","Exact GLB · rest front"),("rest-quarter.jpg","Exact GLB · rest quarter"),("rest-rear.jpg","Exact GLB · rest rear"),
       ("crosswind-front-authored.jpg","Authored crosswind · front"),("crosswind-front-failclosed.jpg","Fail-closed no-op · same camera"),("crosswind-quarter.jpg","Authored crosswind · quarter"),("crosswind-points-close.jpg","Authored points / inner cape close")]
tiles=[labelled(visual_dir/name,label) for name,label in names]; row_height=max(tile.height for tile in tiles)
sheet=Image.new("RGB",(440*4,row_height*2),(25,26,29))
for index,tile in enumerate(tiles): sheet.paste(tile,((index%4)*440,(index//4)*row_height))
sheet.save(evidence_dir/"V120_authored_motion_montage.jpg",quality=90)
concept=Image.open(concept_path).convert("RGB"); concept.thumbnail((1320,760)); comparison=Image.new("RGB",(1320,concept.height+row_height),(24,25,28)); comparison.paste(concept,((1320-concept.width)//2,0))
for index,tile in enumerate(tiles[:3]): comparison.paste(tile,(index*440,concept.height))
comparison.save(evidence_dir/"V120_concept_comparison.jpg",quality=90)
for name,_ in names: shutil.copy2(visual_dir/name,evidence_dir/name)
shutil.copy2(visual_dir/"V120_visual.json",evidence_dir/"V120_visual.json")
result={"id":"V120","concept":str(concept_path),"concept_comparison":"V120_concept_comparison.jpg","authored_motion_montage":"V120_authored_motion_montage.jpg","live_pose":False,
        "identical_camera_pair":["crosswind-front-authored.jpg","crosswind-front-failclosed.jpg"],
        "review":[
            "The exact model retains the hornfolk woman, orange-banded ridged horns, high angular storm collar, diagonal grey facing and zip, square field pocket, orange lining, six pointed side layers, quilted upper back, and dark boots.",
            "Against the concept, anatomy and face are substantially rounder and more cartoon-like; horn, hair, eye and boot construction is simpler; cape folds, weathering, seams, zip and pocket hardware, orange lining transitions, layered tailoring, and material boundaries lose detail.",
            "The authored action visibly lifts the six outer points sequentially while the nine-island inner-cape assembly retains its authored closure. The paired fail-closed view is an identical no-op, not live physics: point0.L and every other visibly weighted joint are keyed in every clip."
        ],"limits":"Offline Blender Workbench proxy only; no accepted live response, continuous collision, Godot GPU, hardware performance, crowd, LOD, portrait, registry, or global claim."}
(evidence_dir/"V120_visual_review.json").write_text(json.dumps(result,indent=2)+"\n"); print(json.dumps(result,separators=(",",":")))
