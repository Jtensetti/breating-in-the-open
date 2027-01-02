"""Actual reimport, exact world triangle multiset and equipment contacts by plate."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit_birdfolk_material as base
base.CHECKS={
'V106':(['Cropped vest','Plum storm collar','Thermal camera','Hip harness'],['Left cargo pocket','Right cargo pocket','Left ankle armour','Right ankle armour','Hip harness']),
'V206':(['Night jacket','Signal yellow','Left raised shoulder','Right raised shoulder','Left standing collar','Right standing collar'],['Left riding skirt','Right riding skirt','Left jacket vent','Right jacket vent']),
'V306':(['Laced bodice','Lace collar','Flowered bell skirt','Cream embroidered apron'],['Flowered bell skirt','Flower border','Cream embroidered apron','Gold tassel 0','Gold tassel 1','Gold tassel 2']),
'V114':(['Back battery','Battery straps','Pointed front','Shield collar','Storm flap','Coat belt'],['Left coat corner','Right coat corner','Left gaiter','Right gaiter','Left belt pouch','Right belt pouch']),
'V314':(['Flowered waistcoat','Shield collar','Floral apron','Woven sash','Left checked lining','Right checked lining'],['Left coat corner','Right coat corner','Left checked lining','Right checked lining','Left gaiter','Right gaiter','Back tuck']),
'V414':(['Naval bars','Insignia 0','Insignia 1','Insignia 2','Insignia 3','Shield collar','Officer braid'],['Left coat corner','Right coat corner','Fringe','Left back fringe','Right back fringe','Left anklet','Right anklet']),
'S106':(['Webbing','Flared collar','Left Braking guards','Right Braking guards','Cyan rescue lights','Case harness'],['Left rescue case','Right rescue case','Left shin shell','Right shin shell','Case harness','Tail socket'])
}
if __name__=='__main__':base.main()
