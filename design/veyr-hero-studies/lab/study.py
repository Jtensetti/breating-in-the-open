"""Create independent raw shape and material studies on GPU, in the study directory."""
import os, sys
os.environ.update(HF_HUB_ENABLE_HF_TRANSFER="0", PYTORCH_CUDA_ALLOC_CONF="expandable_segments:True")
sys.path.insert(0,"trellis")
import torch, numpy as np, cv2
from PIL import Image
from encoder import Encoder
from trellis2.pipelines import Trellis2ImageTo3DPipeline as Pipeline
from trellis2.pipelines import trellis2_image_to_3d as mod
import o_voxel

def source(name):
    if name == 'Orrek':
        return Image.open('Orrek.webp').convert('RGBA')
    if name != 'V417': raise ValueError(name)
    # First camera on the four-view plate. Estimate a coverage channel for conditioning only.
    a = np.asarray(Image.open("V417.png").convert("RGB"))[:,:439]
    assert a.shape == (941,439,3)
    margin = np.median(a[:,:8],axis=(0,1))
    dist = np.linalg.norm(a.astype(np.float32)-margin,axis=-1)
    alpha = np.clip((dist-22)*6,0,255).astype(np.uint8)
    n, labels, stat, _ = cv2.connectedComponentsWithStats((alpha>0).astype(np.uint8))
    alpha[stat[labels,cv2.CC_STAT_AREA]<8]=0
    return Image.fromarray(np.dstack((a,alpha)))

def main():
    mod.image_feature_extractor.DinoV3FeatureExtractor = Encoder
    mod.rembg.BiRefNet = lambda **kwargs: None # both sources supply alpha
    pipe=Pipeline.from_pretrained('microsoft/TRELLIS.2-4B')
    pipe.low_vram=False
    pipe.cuda()
    for name in sys.argv[1:]:
        img = source(name)
        print(name,img.size,flush=True)
        mesh=pipe.run(img,seed=417 if name=='V417' else 17,
                      pipeline_type='1024_cascade',max_num_tokens=49152)[0]
        print('raw faces',mesh.faces.shape,flush=True)
        mesh.simplify(16777216)
        model=o_voxel.postprocess.to_glb(vertices=mesh.vertices, faces=mesh.faces,
            attr_volume=mesh.attrs, coords=mesh.coords, attr_layout=mesh.layout,
            voxel_size=mesh.voxel_size, aabb=[[-.5,-.5,-.5],[.5,.5,.5]],
            decimation_target=98000,texture_size=2048,remesh=True,remesh_band=1,
            remesh_project=0,verbose=True)
        model.export(name+'-pbr.glb')
        # UniRig sees the exact mesh used for the GLB comparison.
        model.export('unirig/examples/'+name+'.glb')
        print('baked',name,model.vertices.shape,model.faces.shape,flush=True)
        del model,mesh
        torch.cuda.empty_cache()

if __name__=='__main__': main()
