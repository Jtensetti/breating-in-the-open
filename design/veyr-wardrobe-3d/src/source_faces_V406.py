"""Blender: regenerate the exact authored torso/wing-root polygon identities.
No mesh is saved or altered. Metres converted from Blender to glTF axes."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import bird_women as b
b.b.unit=b.UNIT[3]
b.section=lambda _:None
def emit(self):
    out=Path(sys.argv[sys.argv.index('--')+1])
    json.dump({'v':[[v.x,v.z,-v.y] for v in self.v],'f':self.f,'c':self.c},out.open('w'))
b.Panels.emit=emit
b.body(3)
