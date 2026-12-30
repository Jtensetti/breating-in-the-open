"""Night Courier. Six yellow cases, hard ivory guards and a cyan direction mark."""
from fox_womenswear import *


def build():
    alloy=mat('Blackened steel','69584a',.67,.33)
    rim=mat('Guard trim','ddb279',.43,.34)
    black,coal,lemon,straw='251f20','3a3131','fec728','bd7d19'
    face(47,54,94,734,'eaac22',-1)
    brush(105,183,51,2)
    shape=tights(black,71,coal,224,IVORY)
    body,seam=bodice(black,black,coal,153,gloves='302626')
    section('Left ear receiver')
    for y,r,col in ((-1,12,black),(-8,9,alloy),(-12,6,BLUE),(-15,3,INK)):
        ball((56,y,856),(r,5,r),col,10,5)
    section('Night collar')
    collar(black,alloy)
    foil([ellipse(body,0,z,2) for z,*_ in body],2.1,rim)
    # Warm lining is visible inside the open upper zipper.
    rows=[[ellipse(body,min(.39,.014*i)*u,z,4.2) for u in (-1,-.53,0,.53,1)]
          for i,z in enumerate(range(655,744,4),1)]
    patch(rows,lambda i,j:FOX if j in (0,3) else 'e6ad7c')
    for j in (0,-1):
        foil([row[j] for row in rows],2.7,alloy)
    section('Cyan Y harness')
    for s,side in SIDES:
        path=[(0,57,665),(s*20,55,689),(s*44,41,724),(s*58,0,741),
              (s*58,-37,721),(s*54,-57,697),(s*51,-66,677)]
        stripe(path,10,coal,7)
        stripe([(x*1.07,y*1.11,z+4) for x,y,z in path],6.1,'0ae8ff',6)
        foil([(x*1.13,y*1.16,z+6) for x,y,z in path],1.7,'cdffff')
        stripe([(s*51,-66,680),(s*48,-64,656),(s*44,-48,619),
                (s*44,-29,592)],8,coal,6)
    stripe([(0,50,608),(0,56,644),(0,58,669)],10,black,7)
    stripe([(0,57,608),(0,62,644),(0,65,667)],6.5,'18edff',6)
    section('Chest webbing')
    belt(616,64,59,coal,alloy,19)
    buckle((0,-61,617),14,9,alloy)
    for s,side in SIDES:
        patch([[ellipse(body,s*(.76+.145*cos(i*.66)+.14*j),536+9*i,2)
                for j in (-1,0,1)] for i in range(10)],
              lambda i,j:'a4618a' if j==0 else '648aaf')
    section('Case belt')
    belt(523,78,67,coal,alloy,24)
    buckle((0,-71,523),17,10,rim)
    for s,side in SIDES:
        section(side+' ivory pauldron')
        rows=[(642,20,20,110),(660,28,30,105),(679,33,39,99),
              (705,30,38,92),(723,20,31,86),(731,8,19,84)]
        grid([[(s*(x+w*sin(a)),-d*cos(a),z+8*sin(a)) for a in [tau*i/10 for i in range(10)]]
             for z,w,d,x in rows],lambda i,j:rim if i==0 else IVORY,smooth=False)
        foil([(s*83,-25,728),(s*110,-40,704),(s*119,-34,670),(s*116,-24,648)],
             [1.4,6,5,1.4],coal)
        pip((s*115,-32,698),4.6,rim)
        pip((s*102,-31,716),4.6,rim)
        section(side+' forearm guard')
        for q,col,w in ((2,lemon,12),(5,alloy,10),(10,'5699bb',5)):
            stripe([seam(s,j,2,q) for j in (6,8,10,13,16)],[2,w,w,w*.6,2],col,5)
        section(side+' knee shield')
        x=s*67
        loft([(244,14,10,x,-39),(269,28,15,x,-43),(291,31,14,x,-43),(312,20,9,x,-38)],
             IVORY,7,smooth=False)
        foil([(x,-50,252),(x,-61,284),(x,-48,310)],[2,11,4],rim)
        for k in (-1,1):
            pip((x+k*22,-51,289),3.7,alloy)
        section(side+' boot detail')
        foil([(s*79,-92,28),(s*75,-61,39),(s*72,-34,53),(s*71,-28,98)],[16,15,12,7],IVORY)
        for k in (-1,1):
            stripe([(s*71+k*14,22,121),(s*71+k*24,25,82),(s*71+k*29,10,61),
                    (s*71+k*18,-9,45)],3.8,BLUE)
        foil([(s*91,-18,116),(s*95,-20,168),(s*101,-20,189),(s*96,-19,221)],
             [3,12,16,2],IVORY)
        foil([(s*95,-22,115),(s*99,-23,174),(s*106,-24,187),(s*100,-24,213)],
             [1,6,8,1],'538cab')
        section(side+' trousers piping')
        for ang,c in ((.42,lemon),(.60,'4d9ddd'),(.81,'9d6592')):
            pts=[ellipse(shape,ang+(z-305)*.006,z,1.6) for z in range(306,400,15)]
            foil([(s*x,y,z) for x,y,z in pts],2.1,c)
        for label,a in (('front',.63),('side',1.50),('rear',2.30)):
            section(side+' '+label+' case')
            def case(u,v,z):
                t=(518-z)/80
                depth=10*t+v
                return (s*((86+depth)*sin(a)+u*cos(a)),-(77+depth)*cos(a)+u*sin(a),z)
            grid([[case(u*w,d*v,z) for u,v in ((-1,-1),(.98,-1),(1,.78),(.88,1),(-.88,1),(-1,.78))]
                  for z,w,d in ((430,27,13),(437,30,15),(504,26,15),(512,25,12))],
                 lambda i,j:lemon if i==1 else straw,smooth=False)
            patch([[case(w,d,z) for w in (-23,23)] for z,d in ((508,13),(503,19),(488,22),(481,20))],
                  'ffe472')
            stripe([case(0,19,z) for z in (450,478,490)],6.7,coal,5)
            pip(case(0,26,484),5,alloy)
    metres(1.798)
