"""Lossless source-reviewed split of four original Hearthbound/Merefolk adult
Birdfolk rigs, using the previously verified compact partition algorithm."""
import sys
import refine_birdfolk_material as split

SPECS={
'631':('ca17af322bfa66174ca89d5ba71f846ebab60e43ba268fddbda24ec6d504de7e',
 {'464322':556,'9e4023':64,'fbdfad':860},{'946b36':982,'875538':412,'b48c69':384},'linen','linen'),
'632':('eb530e8e1c556b01cafd007acfb7ab70e689f0ac9b25e488370b9696660ea735',
 {'842d1d':556,'a2441c':64,'303451':860},{'c8a572':918,'514a53':476,'866f73':448},'wool','linen'),
'641':('d831ebaf5e22548e005a92e25bfb5d207de67ec4afcc5c59a9548adadec0fa61',
 {'24263d':556,'ceb095':64,'f8e6d3':860},{'3e3236':854,'56403a':668,'81675a':640},'wool','linen'),
'642':('a401767546c77e23d59194660554ffe18766d68e1562b7771e6559aa1320e379',
 {'e0c7a6':556,'bf7952':64,'deccc1':860},{'ccab87':918,'8d654c':476,'bf9166':448},'silk','silk')
}
def configure():
    split.SPECS=SPECS
if __name__=='__main__':
    configure()
    for id in sys.argv[1:] or SPECS:split.run(id)
