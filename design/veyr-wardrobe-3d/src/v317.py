"""She Who Opens the Cones. The two turned sides are separate open wool troughs."""
from horn_garden import *


def build():
    k=2
    portrait(k)
    charcoal='372a2b'
    straw='c09167'
    def dye(i,j):
        n=min(j,31-j)
        return WOOL if n<3 or i<7 else charcoal
    body_rows=body(k,dye,WOOL)
    panel=skirt(k,WOOL,'dbb688')
    section('Rust placket')
    def edge(z):
        return 13 if z>546 else 20+(546-z)*.132
    def front(x,z):
        if z>579:return on(body_rows,x,z,4)
        return x,panel(0,z,9)[1]+.002*x*x,z
    rows=[130,141,174,237,301,355,413,469,502,537,562,579,594,618,639,655,670,685,706,716]
    patch([[front(edge(z)*(j/4-1),z) for j in range(9)] for z in rows],
          lambda i,j:'c35a30' if j in (0,7) else RUST)
    section('Placket stitch')
    for s,side in SIDES:
        pipe([front(5*s,z) for z in rows],2.2,OUTLINE,5)
        for z in (180,254,328,402):
            x=s*(edge(z)-13)
            for i in range(3):
                y=front(x,z)[1]-3
                leaf((x-9+i*1.6,y,z+i*7),(x,y-3,z+6+i*7),2.1,LINEN)
                leaf((x+9-i*1.6,y,z+i*7),(x,y-3,z+6+i*7),2.1,LINEN)
    section('Front buckles')
    for z in (176,247,319,386,442,491,536,613,659,695):
        x,y,h=front(0,z)
        band([(-16,y-3,z),(0,y-3,z),(16,y-3,z)],8,3,LEATHER)
        b.buckle((0,y-6,z),16,10,1.85)
    section('Geometric sash')
    shape([(547,64,61),(554,64,61),(578,62,57),(585,61,55)],
          lambda i,j:OUTLINE if i!=1 else '763423',24,cap=False)
    for j in range(16):
        a=tau*j/16
        def at(x,z):
            return 65*sin(a+x),-62*cos(a+x),z
        pipe([at(-.15,565),at(0,575),at(.15,565),at(0,555)],1.9,WHEAT,4,True)
    section('Hanging ties')
    for i in range(2):
        band([(53,-42,562),(66,-58,530),(73,-69,476),(72+i*13,-78,419-i*32)],
             12,4,OUTLINE)
        for j in range(-2,3):
            pipe([(72+i*13,-78,419-i*32),(72+i*13+j*3,-81,392-i*32)],2.8,
                 WHEAT if j%2 else RUST,4)
    for s,side in SIDES:
        section(side+' turned fold')
        # Hold a two-ridged pocket open along the entire curved upper hem.
        def cup(u,v):
            x=69+32*sin(pi*u)+28*sin(pi*v)+7*sin(3*pi*v)
            y=(u-.5)*(126+28*sin(pi*v))
            z=489-145*sin(pi*u)-v*(32+51*sin(pi*u))+13*sin(3*pi*v)
            return s*x,y,z
        sheet(cup,18,8,lambda i,j:LINEN if j in (2,7) else WOOL)
        pipe([cup(i/18,0) for i in range(19)],4.3,WOOL,5)
        section(side+' hip kerchief')
        sheet(lambda t,u:panel(s*(.55+1.93*u),552-t*(57+83*sin(pi*u)),4),6,9,LINEN)
        pipe([panel(s*(.55+1.93*u/9),495-83*sin(pi*u/9),6) for u in range(10)],2,RUST,5)
        legs(k,s,side,INK,LEATHER)
        arm=arms(k,s,side,lambda i,j:RUST if i<5 else WOOL if i<6 else LINEN if i==6 else charcoal,
             [1.32,1.28,1.25,1.25,1.17,1.12,1.63,1.51,1.45,1.31,1.18,1.11,1.1,1.08,1.04,1])
        section(side+' sleeve stitch')
        for z in (477,595,636):
            def face(t,x=0):
                return on(arm,b.sample(arm,t)[2]+s*x,t,2.1)
            pipe([face(z),face(z+13),face(z+26)],1.4,LINEN,4)
            for j in (-1,1):
                leaf(face(z+5),face(z+19,11*j),4.4,WHEAT)
            bloom(face(z+26),8,LINEN if z<480 else COPPER,False,5)
        section(side+' jacket edge')
        for rear in (False,True):
            facing(body_rows,s,[(41,591,3),(44,641,2),(39,687,2),(24,718,1.5)],1.7,LINEN,rear)
            facing(body_rows,s,[(40,591,3),(50,589,2),(55,587,2)],2,LINEN,rear)
    section('Hem flowers')
    for j in range(3,22):
        a=tau*j/24
        z=147+9*(j%3)
        p=panel(a,z,5)
        normal=(sin(a),-cos(a),0)
        pipe([panel(a,z+i,4) for i in (0,13,35)],1.65,'86522a',4)
        for s in (-1,1):
            leaf(panel(a,z+4,4),panel(a+s*.105,z+19,7),4,'967335',normal)
        for i in range(5):
            q=tau*i/5
            leaf(panel(a,z+35,5),panel(a+.08*sin(q),z+35+10*cos(q),7),3.7,COPPER,normal)
