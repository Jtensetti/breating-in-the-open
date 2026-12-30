"""Build the standalone V115 art study from the immutable wardrobe rig."""
from pathlib import Path
import sys
import numpy as np
from build import arr,glb_read,pad,pack,writer,extra_view
import fox,paint,tail,outfit,goggles

def compile_study(src,out):
    d,b,sha=glb_read(src)
    assert sha=='4a399f44fa1f6cf222160840c37ecdddc31ee7aa19707fcad54f0b7dcae33650',sha
    buf=bytearray(pad(b))
    def dye(name,png,rough=.91,metal=0.,masked=False):
        imgs=d.setdefault('images',[]);imgs.append(dict(name=name,mimeType='image/png',bufferView=extra_view(d,buf,png)))
        tex=d.setdefault('textures',[]);tex.append(dict(source=len(imgs)-1))
        m=dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(baseColorTexture=dict(index=len(tex)-1),metallicFactor=metal,roughnessFactor=rough))
        if masked:m.update(alphaMode='MASK',alphaCutoff=.45)
        d['materials'].append(m)
        return len(d['materials'])-1
    head=fox.make()
    hair=dye('Sable and chalk',paint.atlas(),.91,0.,True)
    clothing,swatch=outfit.make(d,b)
    cloth=dye('Sulphur, carmine and leather',swatch,.84)
    t,ti,tmap=tail.make(d,b);brush=dye('Winter brush',tmap,.88,0.,True)
    g,gi,gmap=goggles.make(d,b);visor=dye('Enamel and sky',gmap,.45,.10)
    change={name:(v,f,hair) for name,(v,f) in head.items()}
    change.update({'White tipped brush':(t,ti,brush),'Ice goggles':(g,gi,visor)})
    for n in d['nodes']:
        if 'mesh' not in n:continue
        name=n['name'];m=d['meshes'][n['mesh']]
        if name in change:
            v,f,mat=change.pop(name)
            m['primitives']=[dict(material=mat)]
            v['JOINTS_0'][v['WEIGHTS_0']==0]=0
            writer(d,buf,m['primitives'][0],v,f)
        else:
            for j,p in enumerate(m['primitives']):
                v,f=clothing.pop((name,j))
                writer(d,buf,p,v,f)
                if d['materials'][p['material']]['name']=='Dyed surfaces':p['material']=cloth
                else:del p['attributes']['TEXCOORD_0']
    assert not change and not clothing
    d['asset']['generator']='Veyr / Snowdrift painted study 01'
    out.parent.mkdir(parents=True,exist_ok=True)
    print(pack(d,buf,out),sum(d['accessors'][p['indices']]['count']//3 for m in d['meshes']for p in m['primitives']),'triangles')
if __name__=='__main__':compile_study(*map(Path,sys.argv[1:]))
