"""Harness, pear sleeve and membrane clearance in the standing fit."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from check_wing_cuts import contacts,run,LOWER,UPPER
TESTS={
    'S103':contacts([UPPER,LOWER,'Flight webbing','Power coil','Cold light','hand'],
                    [('hand','Power coil'),('Visor','Collar'),('Left greave','Right greave'),('greave','hand')]),
    'S303':contacts([UPPER,LOWER,'Striped girdle','Ribbon falls','pear spray','hand'],
                    [('Rosette','hand'),('Ribbon falls','hand')])
}
if __name__=='__main__':run(TESTS,'ORCHID')
