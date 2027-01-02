"""Four Knytling trades. Follow the drawing units and front view used for the women."""
from knyt_women import *
import knyt_women as w

# Hip, shoulder, elbow, wrist, neck seat, height adjustment, stance, boot pivot.
FIT={1:(393,(91,0,611),(137,-2,503),(164,-19,403),617,18,65,58),
     2:(357,(88,0,573),(129,0,473),(164,-11,364),564,-25,59,57),
     3:(413,(95,0,621),(137,1,527),(168,-11,456),608,5,68,88),
     4:(456,(88,0,615),(134,0,524),(191,-14,444),609,2,49,109)}
PLUM='6e2b42'
PRUNE='481f35'
TEAL='2c8787'
LAGOON='196761'
CURRY='e19d30'
GOLD='e1b061'
SKY='4775a8'
PEWTER='817465'
UMBER='564234'
CAPER='91a038'
IRIS='773967'
IVORY='f7e1b8'


def clear_layer(parts,code):
    name,color,alpha=('Breathing tube','Ice hose',.45) if code=='V123' else ('Lavender bell','Iris tulle',.62)
    shell=next(p for p in parts if p.name==name)
    fabric=shell.data.materials[0].copy()
    fabric.name=color
    node=fabric.node_tree.nodes.get('Principled BSDF')
    node.inputs['Alpha'].default_value=alpha
    node.inputs['Roughness'].default_value=.31
    fabric.surface_render_method='BLENDED'
    fabric.use_backface_culling=code=='V123'
    shell.data.materials[0]=fabric


def start(k):
    w.start(k)
    shift=FIT[k][5]-w.FIT[k][5]
    jaw=['e4bc73','f3cf95','f3c88a','f1d29a'][k-1]
    scale=['819533','8c9636','a8ac32','417665'][k-1]
    for name,(pts,_,cols,_) in form._parts.items():
        for i,col in enumerate(cols):
            if col in ('edbd65','f3cf95','e2c289','f5d399'):cols[i]=jaw
            if col in ('4b6b32','669952','889038','4b712f'):cols[i]=scale
            if col in ('9caa4a','526d39','919846') and k==4:cols[i]=GOLD if i%7==0 and name!='Skull' else '236863'
        for i,p in enumerate(pts):
            x,y,z=V(p)/U
            z+=shift
            if name=='Throat':z+=max(0,(687-z)*.005)*(FIT[k][4]-w.FIT[k][4]-shift)
            if name=='Cheek scales' and k in (1,2):
                height=(782-.3*y) if k==1 else (744-.37*y)
                if abs(z-height)<21:x,y=.89*x,.89*y
            if k==1 and name.endswith(' eye'):z+=2
            if k==4:
                # The jeweller peers over the high collar with a downturned mouth.
                if name in ('Smile','Skull') and y<-52:
                    z+=(12-31*(x/105)**2)*exp(-((z-711)/25)**2)
                if name.endswith(' eye'):z+=(abs(x)-54)*.28
            pts[i]=tuple(U*V((x,y,z)))
    if k==1:
        section('Cheek scales')
        for s,side in SIDES:
            orb((s*87,-45,732),(24,38,29),'325a36',10,5)
            for i in range(6):
                a=tau*i/6
                orb((s*(99+5*cos(a)),-60+17*cos(a),733+14*sin(a)),10,'426437',6,3)
    if k in (2,3):
        section('Crest')
        for i in range(-3,4):
            a=.338*i
            orb((88*sin(a),0,754+FIT[k][5]+85*cos(a)),11 if i else 15,TEAL if k==3 else CAPER,7,4)


def hand(k,s,side):
    x,y,z=FIT[k][3]
    m.hand(s,side,x,y,z)
    pts,_,col,_=form._parts[side+' hand']
    for i,c in enumerate(col):
        col[i]=('355281','888831','9a9f29','477568')[k-1] if c==m.LEAF else (SKY,LIGHT,LIGHT,'87a783')[k-1]
    if k!=1:
        for i,p in enumerate(pts):
            q=V(p)/U
            q.x=s*x+.88*(q.x-s*x)
            q.z=z+.9*(q.z-z)
            pts[i]=tuple(U*q)


def tail_path(k):
    # The first three points control the exit bearing, followed by a tapered helix.
    root,base,y,z,r,side,phase,sign,slope={
        1:(379,82,244,369,62,54,3.86,1,.052),
        2:(290,70,240,226,62,7,2.95,1,.056),
        3:(489,68,243,462,58,8,3.32,1,.06),
        4:(477,54,239,512,61,-4,3.5,-1,.05)}[k]
    points=[V((0,base,root)),V((0,base+29,root+(-6 if k==2 else 1))),
            V((side*.36,base+54,root+(-18 if k==2 else 0)))]
    radii=[21,19,17]
    for i in range(37):
        a=phase+sign*.252*i
        q=r*exp(-slope*i)
        x=side*min(1,.76+i*.05)-(.24 if k==1 else .47)*q*cos(a)
        points.append(V((x,y+q*cos(a),z+q*sin(a))))
        radii.append(15.7*exp(-.037*i))
    # Turn into the coil gradually. Keep the two root rings centred in the exit.
    if k==1:
        points[1]=V((26,120,366))
        points[2]=V((42,153,345))
    if k==2:
        points[1]=V((0,106,282))
        points[2]=V((2,145,262))
    if k==3:
        points[2]=V((8,152,482))
    if k==4:
        points[1]=V((0,100,475))
        points[2]=V((6,145,467))
    for j in (3,4):
        points[j]=points[j]*.5+(points[j-1]+points[j+1])*.25
    return points,radii


def tail(k):
    pts,r=tail_path(k)
    section('Grasping tail')
    pipe(pts,r,('799238','7b8324','a2a531','437e6b')[k-1],9)
    section('Tail scutes')
    for j in range(2,27,3):
        u=(pts[j+1]-pts[j-1]).normalized()
        n=u.cross(V((.91,.43,0))).normalized()
        orb(pts[j]+n*(r[j]*.93),r[j]*.26,LIGHT if k!=4 else GOLD,5,3)
    orb(pts[-1],r[-1],LIGHT,6,3)
    if k==4:
        for j in (4,11,18):
            section('Tail ring '+str(j))
            u=(pts[j+1]-pts[j-1]).normalized()
            a=u.orthogonal().normalized()
            v=a.cross(u)
            pipe([pts[j]+(r[j]+1.6)*(a*sin(i*pi/6)+v*cos(i*pi/6))
                  for i in range(12)],3,b.brass,5,True)


def legs(k,s,side):
    x=s*FIT[k][6]
    section(side+' leg')
    rows={1:[(78,24,29),(102,28,34),(119,34,41),(137,32,39),(170,40,47),
             (191,41,46),(210,37,44),(234,43,48),(267,47,57),(326,55,77),(369,59,83),(414,57,73)],
          2:[(64,29,36),(101,28,37),(127,39,45),(163,43,55),(180,42,53),(198,41,51),
             (230,43,52),(287,40,58),(331,34,57),(388,29,48)],
          3:[(94,24,31),(141,27,36),(184,36,47),(208,35,44),(241,32,39),(262,38,41),
             (290,43,47),(341,46,54),(396,51,54),(450,48,52)],
          4:[(93,20,28),(132,21,30),(170,24,32),(187,30,36),(199,30,36),(226,35,42),
             (258,37,45),(270,35,41),(296,38,49),(359,44,65),(435,44,60),(490,43,52)]}[k]
    def dye(i,j):
        if k==4:return '658477' if i<=2 else GOLD if i==3 else '683462'
        return PLUM if k==1 else '673f28' if k==2 else '2b2528'
    shape([(z,a,d,x-s*max(0,z-255)*.045,-5*exp(-((z-231)/45)**2)) for z,a,d in rows],dye,14)
    # A common sole profile under the sealer's steel toe, riding boots and skater.
    section(side+' shoe')
    rise=(0,0,38,66)[k-1]
    width=(1,.87,.86,.75)[k-1]
    upper=(106,109,107,48)[k-1]
    leather=('3a2a27','693b21','693d2b','85894a')[k-1]
    rows=[(0,42,78,-23),(7,44,80,-24),(13,43,79,-24),(22,42,76,-21),
          (30,39,65,-16),(42,34,41,-5),(upper,32,37,0)]
    shape([(z+rise,a*width,d*width,x,y) for z,a,d,y in rows],
          lambda i,j:BROWN if i==0 else GOLD if i==1 or k==4 and i==3 else leather,14,.8,
          lambda i,a,x,y,z:(x-s*min(0,y)*.14,y,z))
    if k==2 or k==1:
        section(side+' buckle')
        shape([(62,39,43,x,-2),(78,39,44,x,-2)],UMBER,12,.85,cap=False)
        b.buckle((x+s*17,-45,68),24,19,3,s*.43)
        if k==1:
            shape([(150,42,47,x),(174,44,51,x)],BROWN,14,cap=False)
            b.buckle((x-s*14,-48,164),33,22,4)
        section(side+' shoe')
