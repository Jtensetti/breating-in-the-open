"""Build review sheets without altering source images."""
from pathlib import Path
from PIL import Image,ImageDraw
import json,sys
visual,concept,out=map(Path,sys.argv[sys.argv.index("--")+1:]);out.mkdir(parents=True,exist_ok=True)
def cell(path,label,size=(560,560)):
    im=Image.open(path).convert("RGB");im.thumbnail((size[0],size[1]-38));canvas=Image.new("RGB",size,(30,32,36));x=(size[0]-im.width)//2;y=36+(size[1]-38-im.height)//2;canvas.paste(im,(x,y));ImageDraw.Draw(canvas).text((12,10),label,fill="white");return canvas
rows=[]
for view in ("action-front","action-quarter","action-rear","feeler-close","wing-root-close"):
    a=cell(visual/(view+"-Authored.jpg"),view+" — authored");b=cell(visual/(view+"-Live.jpg"),view+" — live");row=Image.new("RGB",(1120,560));row.paste(a,(0,0));row.paste(b,(560,0));rows.append(row)
montage=Image.new("RGB",(1120,560*len(rows)));[montage.paste(row,(0,560*i)) for i,row in enumerate(rows)];montage.save(out/"V111-authored-live-montage.jpg",quality=91)
concept_cell=cell(concept,"Exact concept plate",(1120,760));front=cell(visual/"neutral-front-Neutral.jpg","Exact GLB neutral — front",(560,640));rear=cell(visual/"neutral-rear-Neutral.jpg","Exact GLB neutral — rear",(560,640));sheet=Image.new("RGB",(1120,1400));sheet.paste(concept_cell,(0,0));sheet.paste(front,(0,760));sheet.paste(rear,(560,760));sheet.save(out/"V111-concept-comparison.jpg",quality=92)
(out/"V111-visual-review.json").write_text(json.dumps({"id":"V111","concept_sha256":"e0a93cff65a0f091dc41d30328d3f5284e5d4f17d30c46b6a8d18ae01769c178","comparison":"Exact plate plus exact-GLB neutral front/rear proxy; action montage uses identical cameras for authored/live.","approval":"Response-only comparison, not visual approval of the source model.","known_deviations":["Source model anatomy/proportion is markedly shorter, broader and more stylized than the tall, narrow concept figure.","Wing membranes read opaque white in this offline proxy instead of amber translucent with visible veins; this sheet does not validate Godot alpha ordering.","Jacket, collar, face, moustache, instrument, cloth wear and piping are substantially simplified relative to the concept.","Model regularizes collar vents, boot straps and jacket piping.","Profiles on the plate disagree with front/rear sleeve asymmetry; model follows dark anatomical-left sleeve from front/rear."],"review_targets":["paired wing silhouette","topknot and feeler clearance from brow instrument and hair","wing-root/back-socket and collar clearance","orange cropped jacket and dark left chart sleeve"]},indent=2)+"\n")
