"""Generate two independent inspection sheets from source and variant geometry."""
from pathlib import Path
import sys
from proof import init,load,frame,Image

def sheet(mode,source,variant,out,k=1):
    if mode=='portrait':
        state=init(1620*k,578*k)
        model=load(state[0],variant)
        original=load(state[0],source)
        views=[(m,a,4,(.008,1.66,(.052 if a==81 else .018)),.249) for m,a in [(original,-8),(model,-8),(model,81)]]
    elif mode=='turn':
        state=init(1864*k,800*k)
        model=load(state[0],variant)
        views=[(model,yaw,0,(0,.926,-.039),.995) for yaw in [-7,-95,178,88]]
    else: raise ValueError(mode)
    Image.fromarray(frame(state,views)).save(out)
if __name__=='__main__':sheet(sys.argv[1],*map(Path,sys.argv[2:5]),int(sys.argv[5]))
