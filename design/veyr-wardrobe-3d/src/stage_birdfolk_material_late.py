"""Independent staged rebind for the four later Birdfolk partitions."""
from refine_birdfolk_material_late import configure,SPECS
import stage_birdfolk_material as stage
if __name__=='__main__':
    configure()
    stage.SPECS=SPECS
    stage.main()
