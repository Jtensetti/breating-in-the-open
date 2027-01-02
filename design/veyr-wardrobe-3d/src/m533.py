"""533 · On Bread Day. The open gusset, copper ticking and turn-up are editable."""
from math import sin, cos, tau, pi
import form
from form import section, loft, ball, mat, curve
from fox_men import SIDES, grid, patch, ellipse, stripe, ring, sprig, metres
from elf_children import lower, upper
from crag_child import head

FIR, MOSS, LEAF = '354126', '566038', 'd39944'
BRICK, COPPER, BIND, EDGE = '944025', 'c05d2e', '74321e', 'eeaa59'
LINEN, MILK, HIDE = 'eac899', 'ffedcb', '75422a'


def dressed(skin):
    metal=mat('Boot stud','bd833c',.68,.39)
    lower(133,'66412c',metal)
    # Reserve more room around the knees and cinch tightly above the stockings.
    v=form._parts['Joined seat and gathered legs'][0]
    for i,(x,y,z) in enumerate(v):
        q=max(0,1-abs(z-233)/119)
        v[i]=(x*(1+.095*q),y*(1+.17*q),z)
    for s,side in SIDES:
        section(side+' knit ribs and leather keeper')
        for j in range(14):
            a=tau*j/14
            stripe([(s*(57+w*sin(a)+d*.12*cos(a)), -d*cos(a)+.12*w*sin(a), z)
                    for z,w,d in [(72,24,27),(83,27,28),(98,24,26),(107,28,30),(116,24,27),
                                   (129,30,31),(135,26,27),(166,26,28)]],1.3,'c49a6a',4)
        strap=[(s*(57+x-y*.12),y+.12*x,z) for x,y,z in
               [(-32,-12,39),(-23,-35,55),(0,-44,59),(23,-36,53),(33,-13,36),(29,18,40)]]
        stripe(strap,7,HIDE,8)
        ball(strap[-2],8,metal,8,5)
    body=upper(113,skin,LINEN,LINEN)
    v,f,c,_=form._parts['Joined shoulders sleeves wrists and palms']
    # Tuck the shirt under a high trouser yoke. The shoulder cap beneath
    # each sleeve belongs to the outside of the jacket.
    for i,face in enumerate(f):
        x,y,z=[sum(v[j][k] for j in face)/len(face) for k in range(3)]
        if abs(x)>64 and z>592:
            c[i]=FIR
        if abs(x)<111 and 464<=z<=526:
            c[i]='66412c'
    for i,(x,y,z) in enumerate(v):
        if 468<=z<550 and abs(x)<111:
            v[i]=(x*(1-.06*min(1,(550-z)/70)),y*(1-.07*min(1,(550-z)/70)),z)
    section('Ruffled linen and pintucks')
    loft([(703,46,46),(716,43,43),(728,38,38),(741,44,43)],MILK,48,16,.077)
    for j in range(-2,3):
        stripe([ellipse(body,j*.09,z,1.3) for z in (552,575,600,619,642,664,686,703,716)],
               1.7,MILK,5)
    for z in (574,607,640,673,706):
        ball(ellipse(body,0,z,2),4,HIDE,7,5)
    for s,side in SIDES:
        section(side+' gathered undersleeve')
        loft([(431,21,22,s*152,-17),(443,23,23,s*151,-16),(452,34,32,s*149,-15),
              (470,40,41,s*146,-13),(493,39,42,s*142,-10),(535,35,39,s*134,-5),
              (560,31,34,s*129,0)],LINEN,36,9,.085)
        loft([(427,23,22,s*152,-17),(440,22,22,s*151,-16),(448,25,26,s*150,-15)],MILK,24,8,.06)
    return body


def bolero(body):
    section('Cropped fir jacket')
    def edge(a,z,r=0):
        rise=max(0,(594-z)/60)
        return ellipse(body,a,z,7+rise*7+r)
    heights=[544,551,561,575,600,619,642,664,686,703,716,723]
    def at(j,z):
        start=.305+.00095*(z-544)
        return edge(start+(tau-2*start)*j/48,z)
    rows=[[at(j,z) for j in range(49)] for z in heights]
    patch(rows,lambda i,j:MOSS if i==0 or j in (0,47) else FIR)
    for row in (rows[0],rows[1],rows[-1],[r[0] for r in rows],[r[-1] for r in rows]):
        stripe(row,2.1,LEAF)
    section('Gold grain on fir')
    for s,_ in SIDES:
        for j in range(3):
            sprig(lambda u,t:edge(s*(.55+.128*u),561+44*j+38*t,2),LEAF,.91,4)
        sprig(lambda u,t:edge(pi+s*(.31+.128*u),572+81*t,2),LEAF,.86)
    sprig(lambda u,t:edge(pi+.183*u,559+122*t,2),EDGE,1.35,8)
    for s,side in SIDES:
        section(side+' short bell sleeve')
        sleeve=[(536,48,48,s*133,-3),(546,47,47,s*131,-2),(572,44,46,s*126,0),
                (603,41,43,s*118,0),(641,39,42,s*109,0),(668,35,40,s*100,0),
                (690,29,36,s*89,0),(707,17,26,s*75,0),(713,8,14,s*61,0)]
        grid([[ellipse(sleeve,tau*j/24,z) for j in range(24)] for z,*_ in sleeve],
             lambda i,j:MOSS if i==0 else FIR,cap=False)
        ring(sleeve,536,2.6,LEAF,24)
        ring(sleeve,546,1.5,LEAF,24)
        for a in (.55,1.58,2.5):
            sprig(lambda u,t:ellipse(sleeve,s*(a+.31*u),550+94*t,1.8),LEAF,1,7)


def apron():
    section('Waist binding')
    loft([(519,96,81),(526,100,84),(546,95,81),(553,91,78)],BRICK,36,9,.015)
    for z in (524,531,545):
        stripe([((97-(z-524)*.16)*sin(tau*j/36),-(84-(z-524)*.14)*cos(tau*j/36),z)
                for j in range(36)],2.3,COPPER,5,True)
    section('Copper ticking')
    def sheet(u,t,d=0):
        roll=(1+.5*t)*cos(10*pi*u)
        return ((88+46*t)*u,-82-27*t-13*min(1,t*4)+(29+17*min(1,t*3))*u*u+roll+d,535-266*t+10*u*u)
    def line(t,d=0):
        return [sheet(j/27,t,d) for j in range(-27,28)]
    cloth=[line(i/16) for i in range(17)]
    patch(cloth,lambda i,j:[COPPER,BRICK,BRICK,EDGE,BRICK,BRICK][j%6])
    for j in (0,-1):
        stripe([r[j] for r in cloth],2,BIND)
    section('First winter return')
    patch([line(.987,-.4),line(1,-2),line(1.012,-1),line(1.015,3),line(1.006,6),
           line(.968,6),line(.92,6),line(.898,6)],lambda i,j:EDGE if i in (0,6) else COPPER)
    stripe(line(.984,-1),1.6,EDGE)
    section('Open bread pouch')
    # Sight the seams through the same coordinates as the apron. Both sides
    # and the bottom turn back into the ticking. Leave the mouth unbridged.
    def pouch(u,v):
        x,y,z=sheet(u*(.51-.037*v),.178+.351*v)
        return x,y+3-68*(1-u**4)*(1-v**5),z+14*v*u**4
    rows=[[pouch(j/12,i/14) for j in range(-12,13)] for i in range(15)]
    patch(rows,lambda i,j:BIND if i in (0,13) else COPPER if j%6 in (0,5) else 'ab4b27')
    stripe(rows[0],3.2,EDGE,6)
    stripe(rows[1],1.8,LEAF)
    outline=[r[0] for r in rows]+rows[-1][1:-1]+[r[-1] for r in rows[::-1]]
    stripe(outline,3,BIND,6)
    for u in (-.43,.43):
        stripe([pouch(u,i/14) for i in range(15)],1.7,EDGE)
    section('Double bow and tails')
    for s,_ in SIDES:
        curve([(0,83,535),(s*18,99,518),(s*39,107,487),(s*51,100,502),
               (s*32,89,524),(0,84,535)],7.2,COPPER,7,4)
        def end(u,t):
            return s*(6+16*t+u*11),87-5*t+2*cos(pi*u),535-t*(162-23*s)-u*4
        patch([[end(j/3,i/12) for j in range(-3,4)] for i in range(13)],
              lambda i,j:LEAF if j in (0,5) else BRICK)
    ball((0,91,534),(13,12,16),BIND,9,5)


def build():
    skin=head(533)
    body=dressed(skin)
    bolero(body)
    apron()
    metres(1.23)
