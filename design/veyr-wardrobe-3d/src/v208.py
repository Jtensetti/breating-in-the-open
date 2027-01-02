"""Winter well keeper. Stripe bands on separate riding skirts and a trailing cap."""
from bear_dress import *


def build():
    fur='a85427'
    head(1,(fur,'c57839','653420','d59760'),964,2.25,61)
    lower(1,'d6ae81','f7e0c3','775336',87)
    body=torso(1,NAVY,'c63d28',fur)
    skirt(1,NAVY,'191a32',GOLD,176,213,167,461,fur)
    section('Navy cap')
    pipe([(0,2,861),(0,11,883),(0,26,909),(0,52,925),(0,79,919),
          (0,95,896),(0,115,868),(0,120,846),(0,127,815)],
         [72,71,64,46,34,27,19,12,2],NAVY,14)
    section('Rolled fleece')
    cord(lambda u:(78*sin(u*tau),-80*cos(u*tau),860+35*cos(u*tau)),24,19,CREAM)
    for i in range(15):
        a=tau*i/15
        orb((83*sin(a),-87*cos(a),861+35*cos(a)),(21,19,21+3*sin(a*5)),SILK if i%2 else CREAM,7,4)
    for s,side in SIDES:
        section(side+' cap ear')
        orb((s*64,-33,899),(17,14,19),fur,11,6)
        orb((s*65,-44,900),(12,7,13),CREAM,8,4)
        section(side+' striped lapel')
        def braid(t,v):return on(body,s*(79+12*(1-t)+21*(v-.5)),496+t*202,4)
        sheet(braid,17,2,lambda i,j:('d54a34',CREAM,'3c5180',CREAM)[(i+j)%4])
        section(side+' winter clasps')
        for z in (492,555,616,668):
            x=s*(90-9*(z-495)/179)
            cord(lambda t:on(body,x+36*(t-.5),z,8),3,4,b.brass)
            orb(on(body,x,z,12),(7,5,8),b.brass,6,3)
        section(side+' riding cuff')
        shape([(z,w,d,s*188,-15) for z,w,d in [(467,52,54),(480,56,57),(497,59,61)]],
              lambda i,j:('324d7d',CREAM,'bd482e',CREAM)[(i+j)%4],20,cap=False)
        section(side+' sleeve bloom')
        bloom((s*143,-70,655),20,'d54929')
        pipe([(s*134,-78,676),(s*144,-74,658),(s*163,-66,609)],2,FLAX)
    section('Shawl')
    for i in range(3):
        cord(lambda t:((108-i*6)*sin(t*tau),-118*cos(t*tau)-14,722+12*i-46*max(0,cos(t*tau))),
             24,13,CREAM if i!=1 else 'e6bf95')
    section('Fringed front')
    def fold(t,v):
        x=v*2-1
        return 62*x*(1-.32*t),-149-8*sin(t*pi)+4*sin(13*x),684-372*t+94*t*abs(x)+31*x*x+22*t*x
    sheet(fold,12,14,lambda i,j:CREAM if j%3 else 'e7bb8d')
    for i in range(12):
        x,y,z=fold(1,i/11)
        pipe([(x,y,z),(x+3,y,z-15),(x-3,y,z-34)],[2.5,2,.4],CREAM)
    for s in (-1,1):
        for j in range(4):
            x,y,z=fold(.55+.06*j,.50+.08*j*s)
            petal((x,y-6,z),13*s,18,4,'5e7194')
    clearance(19)
