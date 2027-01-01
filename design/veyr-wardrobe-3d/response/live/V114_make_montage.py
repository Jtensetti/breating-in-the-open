"""Build deterministic review sheets from the exact V114 inspection renders."""
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageFont

concept,render_dir,out_dir=map(Path,sys.argv[1:]);out_dir.mkdir(parents=True,exist_ok=True)
font=ImageFont.load_default(size=20)

def fit(path,size):
    image=Image.open(path).convert("RGB");image.thumbnail(size,Image.Resampling.LANCZOS)
    canvas=Image.new("RGB",size,(35,37,42));canvas.paste(image,((size[0]-image.width)//2,(size[1]-image.height)//2));return canvas
def label(image,text):
    d=ImageDraw.Draw(image);d.rectangle((0,0,image.width,34),fill=(15,17,20));d.text((12,8),text,font=font,fill=(245,245,245));return image

views=["front","quarter","rear","crest-close","battery-collar","tail-coat"]
cell=(520,554);sheet=Image.new("RGB",(cell[0]*2,cell[1]*len(views)),(25,27,31))
for row,view in enumerate(views):
    for col,take in enumerate(("Authored","Live")):
        image=label(fit(render_dir/f"{view}-{take}.jpg",(520,520)),f"{view} - {take}")
        sheet.paste(image,(col*cell[0],row*cell[1]+34))
sheet.save(out_dir/"V114-authored-live-montage.jpg",quality=94)

comparison=Image.new("RGB",(1560,760),(25,27,31))
for col,(path,title) in enumerate(((concept,"Exact concept plate"),(render_dir/"front-Authored.jpg","Exact GLB - authored"),(render_dir/"front-Live.jpg","Exact GLB - live crest"))):
    image=label(fit(path,(520,726)),title);comparison.paste(image,(col*520,34))
comparison.save(out_dir/"V114-concept-comparison.jpg",quality=94)
(out_dir/"V114-montage.json").write_text(json.dumps({
    "id":"V114","concept":str(concept),"views":views,
    "authored_live_same_pose":True,
    "note":"Exact concept plate beside exact captured GLB proxy renders; no image registration, GPU, Godot shader, or hardware claim."
},indent=2)+"\n")
