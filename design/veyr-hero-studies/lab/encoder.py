import timm,torch
import torch.nn.functional as F
import numpy as np
from PIL import Image
from torchvision.transforms import Normalize
class Encoder:
    def __init__(self,*args,**kwargs):
        self.model = timm.create_model('hf-hub:timm/vit_large_patch16_dinov3.lvd1689m',pretrained=True,dynamic_img_size=True).eval()
        self.model.norm=torch.nn.Identity()
        self.image_size = 512
    def to(self,device): self.model.to(device)
    def cpu(self): self.to('cpu')
    def cuda(self): self.to('cuda')
    @torch.no_grad()
    def __call__(self, images):
        x=torch.stack([torch.from_numpy(np.array(im.resize((self.image_size,)*2,Image.Resampling.LANCZOS).convert('RGB'))).permute(2,0,1).float()/255 for im in images]).cuda()
        x=Normalize([.485,.456,.406],[.229,.224,.225])(x)
        y=self.model.forward_features(x)
        assert y.shape[-1]==1024 and y.shape[1]==5+(self.image_size//16)**2, y.shape
        return F.layer_norm(y,(1024,))
if __name__=='__main__':
    net=Encoder()
    net.cuda()
    for res in (512,1024):
        net.image_size=res
        print(res,net([Image.open('V417.png')]).shape)
