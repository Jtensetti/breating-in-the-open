"""513 Uphill. Split duffel coat and climbing trousers, in drawing units."""
from math import sin, cos, tau, pi
from form import section, loft, ball, box
from fox_men import SIDES, grid, stripe, patch, ellipse, metres, Panels
from crag_child import head

RED, WINE, CORD = 'ad3925', '812419', 'd19050'
FUR, HONEY, BONE = 'f7d8a4', 'd39034', 'ffdf9d'
OAK, SOLE, WOOL = '63402d', '38241d', '816146'
coat = [(368,129,104,0,0),(415,123,100,0,0),(461,115,91,0,0),
        (522,98,83,0,0),(571,95,80,0,0),(634,99,77,0,0),
        (674,105,73,0,0),(699,89,61,0,0),(719,48,48,0,0)]


def breeches():
    # A saddle gusset between gathered legs, narrow rise and bagged ankle.
    pants=Panels()
    for z,w,d in [(411,101,74),(433,103,76),(458,100,75),(481,94,71),(504,78,64)]:
        line=pants.loop((w*sin(tau*j/24),-d*cos(tau*j/24),z) for j in range(24))
        if z==411:
            hips=line
        else:
            pants.join(prev,line,WOOL)
        prev=line
    pants.face(line,WOOL)
    fork=pants.loop([(0,38,399),(0,0,391),(0,-38,398)])
    for s,side in SIDES:
        prev=[hips[s*j] for j in range(13)]+fork
        rows=[]
        for z,x,w,d in [(396,51,48,62),(369,54,51,63),(338,55,50,59),
             (299,59,52,59),(284,59,50,57),(245,62,54,58),(207,64,55,61),
             (195,65,57,58),(176,65,49,53),(154,65,54,58),(136,65,48,53),
             (129,65,34,36),(118,65,28,30),(99,65,25,26)]:
            def at(a):
                q=1+.052*cos(a*7-z*.034+s)+.044*sin(4*a+z*.06)
                return (s*max(2,x+w*q*sin(a)),-d*q*cos(a),z+sin(3*a+z*.035)*4)
            rows.append([at(tau*(j-2)/16) for j in range(16)])
            line=pants.loop(rows[-1])
            pants.join(prev,line,WOOL)
            prev=line
        pants.face(line,WOOL)
        section(side+' knee patch')
        panel=[[(x,-3+y,z) for x,y,z in row[:5]] for row in rows[3:7]]
        patch(panel,'303449')
        edge=panel[0]+[r[-1] for r in panel[1:-1]]+panel[-1][::-1]+[r[0] for r in panel[-2:0:-1]]
        stripe(edge,1.9,'513623',5,True)
        for x,y,z in edge:
            stripe([(x-2,y-2,z),(x+2,y-2,z+3)],1.2,CORD)
        stripe([row[6] for row in rows[1:-1]],1.7,'b99059')
        section(side+' lace boot')
        def foot(x,y,z):
            return s*(65+x-.105*y),y+.105*x,z
        shoe=[(0,30,69,-38,SOLE),(6,35,73,-38,SOLE),(13,36,74,-38,'a06c45'),
              (19,36,74,-38,SOLE),(31,36,70,-35,OAK),(39,33,59,-25,OAK),
              (49,30,45,-14,OAK),(58,27,34,-5,OAK),(69,26,30,-2,OAK),
              (74,27,30,-1,OAK),(85,31,33,-1,OAK),(96,30,34,0,OAK),
              (113,32,34,0,OAK),(118,34,36,0,SOLE)]
        grid([[foot(w*sin(j*tau/16),y-d*cos(j*tau/16),z) for j in range(16)] for z,w,d,y,_ in shoe],
             lambda i,j:shoe[i+1][-1])
        for k in (-1,1):
            points=[]
            for j,(z,y) in enumerate([(49,-60),(62,-38),(77,-33),(90,-34),(104,-35)]):
                p=foot(k*14*(-1)**j,y+3,z)
                ball(p,4,HONEY,6,4)
                if j:
                    points.append(foot(0,(y+last)/2-5,z-6))
                points.append(p)
                last=y
            stripe(points,2.6,'b64a20')
            stripe([points[-1],foot(0,-39,98),foot(k*22,-46,107),foot(k*24,-49,100),
                    foot(0,-42,98),foot(k*10,-52,75)],2.3,'b64a20')
    section('Joined seat and gathered legs')
    pants.emit()
    section('Saddle webbing')
    for s,side in SIDES:
        for h in [-1,1]:
            patch([[(s*x+j,h*y,z) for j in (-8,8)] for x,y,z in
                    [(65,68,404),(44,64,362),(30,55,343),(0,30,319),(0,9,307),(0,0,306)]],HONEY)
            box((0,h*33,319),(23,7,24),OAK,2)
            box((0,h*37,319),(14,4,15),HONEY,2)


def duffel():
    section('Ribbed undershirt')
    loft([(461,97,77),(503,89,71),(585,81,69),(679,91,61),(714,45,38),
          (721,40,41),(742,43,43),(749,40,40)],'998266',32,12,.035)
    for s,side in SIDES:
        section(side+' split forepart')
        def panel(front):
            rows=[]
            for z,*_ in coat:
                gap=max(0,(440-z)/72)
                start=.012+.18*gap if front else pi
                end=pi/2+(-1 if front else 1)*.28*gap
                rows.append([ellipse(coat,s*(start+(end-start)*k/12),z) for k in range(13)])
            patch(rows,RED)
            stripe(rows[0],3.1,WINE)
            stripe([(x,y,z+10) for x,y,z in rows[0]],1.9,CORD)
            stripe([r[-1] for r in rows[:3]],2,CORD)
            if front:
                stripe([r[0] for r in rows],3.7,WINE)
                stripe([ellipse(coat,s*(.064+.18*max(0,(440-z)/72)),z,1)
                        for z,*_ in coat],1.6,CORD)
        panel(True)
        section('Coat back')
        panel(False)
        section(side+' pocket')
        def pocket(a,z,depth):
            return ellipse(coat,s*a,z+27*(a-.55),depth)
        rows=[[pocket(.46+.14*j,z,depth) for j in range(6)]
              for z,depth in [(409,1),(417,4),(469,5),(486,3),(499,1)]]
        patch(rows,'9c301d')
        stripe([r[0] for r in reversed(rows)]+rows[0][1:]+[r[-1] for r in rows[1:]],1.8,CORD)
        flap=[[pocket(.45+.14*j,z,depth) for j in range(6)] for z,depth in [(468,9),(475,9),(494,5),(499,0)]]
        patch(flap,RED)
        stripe(flap[0],2.2,CORD)
        ball(pocket(.78,476,10),4,HONEY,7,4)
    for j,z in enumerate([422,479,537,593,648],1):
        y=ellipse(coat,0,z)[1]
        section('Toggle loop '+str(j))
        stripe([(-35,y+4,z+7),(-18,y-6,z+5),(1,y-14,z+5),(6,y-19,z),(1,y-16,z-5),
                (-18,y-6,z-6),(-35,y+4,z-6)],3.3,'e4b677',7,True)
        section('Toggle peg '+str(j))
        stripe([(35,y+4,z+5),(16,y-7,z+5),(0,y-12,z),(16,y-7,z-5),(35,y+4,z-5)],3.3,'e4b677',7,True)
        stripe([(-8,y-18,z-18),(-6,y-19,z-14),(0,y-19,z),(6,y-19,z+14),(8,y-18,z+18)],
               [3,8,6,8,3],BONE,10)
        for k in [-1,1]:
            section(('Left' if k==1 else 'Right')+' split forepart')
            ball((k*35,y+3,z),(7,5,11),WINE,8,5)


def build():
    head(513)
    breeches()
    duffel()
    sleeves()
    hood()
    metres(1.23)


def sleeves():
    for s,side in SIDES:
        section(side+' sleeve')
        sleeve=[(430,162,28,30),(443,160,40,44),(453,159,43,44),(475,157,36,39),
                (501,153,43,46),(524,147,38,42),(541,145,38,44),(562,140,43,45),
                (596,127,41,44),(643,108,39,45),(663,99,36,42),(686,83,29,30),(699,72,17,19)]
        def pt(z,x,w,d,a):
            q=1+.044*cos(6*a+.075*z)
            return s*(x+w*q*sin(a)),-max(0,565-z)*.12-d*q*cos(a),z+sin(a)*7
        grid([[pt(*row,tau*j/18) for j in range(18)] for row in sleeve],RED)
        edge=[pt(*sleeve[1],tau*j/26) for j in range(26)]
        stripe(edge,9,FUR,8,True)
        for k,p in enumerate(edge):
            ball(p,10+1.4*sin(k*7),FUR,6,4)
        section(side+' mitten')
        loft([(335,5,9,s*162,-28),(343,16,24,s*166,-25),(364,22,32,s*168,-23),
              (403,24,32,s*167,-22),(417,20,24,s*164,-19),(432,24,26,s*162,-18),
              (453,22,22,s*161,-15)],'93251c',16,6,.034)
        stripe([(s*157,-32,404),(s*143,-42,390),(s*141,-44,366),(s*143,-44,362)],
               [12,11,8,4],'93251c',9)
        stripe([(s*(164+21*sin(a*tau/16)),-19-25*cos(a*tau/16),418) for a in range(16)],
               3,WINE,6,True)
        section(side+' sleeve')
        for k in [-1,1]:
            stripe([(s*(77+14*i),k*(33+13*sin(i*.64)),692-13*i) for i in range(6)],2.3,CORD)
        stripe([(s*87,0,690),(s*107,0,678),(s*127,0,660),(s*143,0,643)],2.7,CORD)


def hood():
    section('Folded hood')
    rows=[(597,6,6,0,78),(608,26,10,0,82),(648,71,26,0,78),
          (689,89,43,0,65),(714,93,47,0,47),(731,84,38,0,44)]
    loft(rows,RED,24,6,.028)
    def pos(a):
        return 84*sin(a),7-78*cos(a),722-17*cos(a)
    for k in [-1,1]:
        pts=[pos(k*(.1+j*(pi-.1)/20)) for j in range(21)]
        stripe([(x,y,z-8) for x,y,z in pts],17,RED,10)
        stripe(pts,13,FUR,9)
        for j,p in enumerate(pts):
            ball(p,14+1.3*cos(4*j),FUR,7,5)
    stripe([ellipse(rows,pi,z,1) for z,*_ in rows],2.7,WINE)
    for k in [-1,1]:
        stripe([(k*5*(-1)**i,y,z) for i in range(16)
                for x,y,z in [ellipse(rows,pi,605+8*i,3)]],1.7,CORD)
