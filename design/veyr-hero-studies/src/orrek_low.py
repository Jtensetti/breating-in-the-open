"""L3 low-angle study. Run as a Blender script from the GLB directory."""
import sys
from pathlib import Path
from math import radians
sys.path.insert(0,str(Path(__file__).resolve().parent))
if '--' not in sys.argv:sys.argv.append('--')
import orrek_camera as studio

look=studio.target
def tilted(camera,at):
    look(camera,at)
    camera.rotation_euler.rotate_axis('Z',radians(-12.))
studio.target=tilted
studio.frame('bell',(.491,-.868,4.369),42,-24,5.08,70,1.,'Draw',.336)
