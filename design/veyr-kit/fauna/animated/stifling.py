"""The Stifling, a small Hush hunter. Run with python3 stifling.py.

The forked chitin crest reaches 1.2 m in bind. Four legs solve in sagittal
planes. Paired, jointed shears separate from the walking silhouette. A closed
throat fan and the pause at full extension warn of the snap. Hit tests stay
with KLOR in karna/src/data.rs.
"""
from math import atan2, cos, sin, sqrt, pi
import numpy as np
from skin import Rig, Pose
from forms import blade, loft, oval

SIDES=((1,'L'), (-1,'R'))  # Actor left is +X when facing +Z.
DARK='172031'
BLUE='254254'
TEAL='387A85'
LIGHT='7CBEAF'
RUST='B94B30'
AMBER='FFB449'
BONE='F5E0B5'
ASH='9B735B'
ONYX='171424'
P=2*pi

def mask(r):
    r.joint('Mask',(0,.727,.198),'Thorax')
    # A deep blue hollow within a pale split hood.
    loft(r,'Mask',[(0,.608,.298,.055,.058),(0,.698,.29,.135,.117),
        (0,.786,.265,.182,.148),(0,.884,.218,.153,.143),
        (0,.908,.172,.087,.095)], [DARK,ONYX,DARK,BLUE,TEAL],16)
    loft(r,'Mask',[(0,.637,.411,.006,.008),(0,.71,.415,.029,.026),
        (0,.795,.406,.046,.026),(0,.889,.327,.072,.036),
        (0,.911,.228,.045,.02),(0,.886,.161,.014,.006)],
        [ASH,BONE,'FFF3CF',BONE,'DEAB70',ASH],9)
    # The unpaired amber spot above the eye line sits in a dark chitin socket.
    blade(r,'Mask',(0,.834,.371),(0,.94,.229),(0,.86,1),.061,BLUE,.66)
    blade(r,'Mask',(0,.847,.389),(0,.931,.266),(0,.86,1),.029,AMBER,.61)
    for s,k in SIDES:
        def curve(points,col,n=10):
            loft(r,'Mask',[(s*x,y,z,a,b) for x,y,z,a,b in points],col,n)
        curve([(.055,.638,.35,.008,.01),(.102,.696,.347,.026,.032),
            (.154,.775,.318,.041,.046),(.146,.837,.28,.044,.059),
            (.131,.886,.242,.043,.058),(.158,.97,.184,.028,.045),
            (.212,1.076,.071,.023,.034),(.221,1.144,-.015,.014,.021),
            (.201,1.197808,-.073,.002,.003)],
            [ASH,'D89D5D',BONE,'E9BC80',BONE,'D8B17B',BONE,'FCDFA0',ASH])
        curve([(.023,.8,.411,.013,.012),(.073,.833,.383,.032,.029),
            (.157,.866,.308,.038,.033),(.202,.902,.223,.017,.024),
            (.238,.953,.128,.002,.003)],['D5A16D',BONE,'F9E9CB','E4B379',ASH])
        # Counter-curve on the inner side of the horn.
        curve([(.149,.926,.225,.008,.01),(.154,.967,.204,.013,.012),
            (.189,1.04,.132,.007,.01),(.208,1.081,.089,.002,.003)],
            [ASH,'AB683C','CE8549','DFA053'],6)
        for j in range(3):
            blade(r,'Mask',(s*(.026+.017*j),.852-.012*j,.352),
                 (s*(.03+.048*j),.93-.018*j,.192),
                 (s*.4,.65,1),.021,['487F80',BLUE,'437073'][j])
        # Bright eye slits and a separate pair of smaller lens pits.
        loft(r,'Mask',[(s*.03,.759,.42,.005,.006),(s*.066,.772,.404,.013,.018),
            (s*.108,.791,.387,.01,.016),(s*.14,.816,.367,.002,.004)],
            AMBER,9,'Coal',axis=(0,1,0))
        oval(r,'Mask',(s*.117,.747,.377),(.014,.012,.014),AMBER,8,'Coal')
        for j in range(3):
            blade(r,'Mask',(s*.11,.724+.029*j,.306),
                  (s*(.22+.029*j),.608+.055*j,.189-.043*j),
                  (s*.45,.1,1),.052,[RUST,TEAL,LIGHT][j])
        # The shorter interior tine repeats the fork in the game's landmark language.
        blade(r,'Mask',(s*.16,.967,.17),(s*.082,1.098,.124),(.01,.1,1),.025,'E4B379')
        for j in range(2):
            oval(r,'Mask',(s*(.062+.028*j),.86+.012*j,.385-.025*j),
                 (.008,.01,.009),DARK,7)
        r.joint('Mandible'+k,(s*.083,.698,.338),'Mask')
        loft(r,'Mandible'+k,[(s*.08,.707,.338,.031,.033),(s*.101,.66,.393,.025,.02),
             (s*.082,.622,.429,.016,.018),(s*.029,.61,.45,.002,.004)],
             [RUST,ASH,'FBC884',BONE],8)

def body(r):
    r.joint('Root',(0,0,0))
    r.joint('Carapace',(0,.39,-.06),'Root')
    r.joint('Thorax',(0,.467,.039),'Carapace')
    loft(r,'Carapace',[(0,.461,-.537,.025,.04),(0,.46,-.389,.174,.149),
         (0,.483,-.22,.252,.209),(0,.482,-.067,.257,.206),
         (0,.463,.101,.224,.165),(0,.498,.215,.105,.111)],
         [DARK,BLUE,TEAL,BLUE,DARK,ONYX],16)
    for i in range(5):
        z=-.128-i*.082
        y=.645-.008*i*i
        w=.222-.009*i*i
        loft(r,'Carapace',[(0,y-.045,z+.02,w*.73,.071),(0,y,z-.016,w,.092),
             (0,y+.016,z-.068,w*.85,.066),(0,y+.019,z-.098,w*.39,.026)],
             [BLUE,TEAL,'4B9393',LIGHT],12)
        blade(r,'Carapace',(0,y+.062,z-.004),(0,y+.095,z-.147),
              (0,1,.1),.024,'E3B76D')
    loft(r,'Thorax',[(0,.394,.071,.107,.116),(0,.49,.108,.188,.139),
         (0,.604,.097,.241,.15),(0,.699,.062,.269,.181),
         (0,.78,.059,.21,.169),(0,.82,.055,.147,.106)],
         [DARK,BLUE,DARK,TEAL,BLUE,TEAL],16,blend=('Carapace',[1,.57,.13,0,0,0]))
    # Each overlapping segment cups the soft underside of the throat.
    for j in range(4):
        y=.365+.053*j
        z=.176+.014*j
        w=.103+.018*j
        loft(r,'Thorax',[(0,y-.037,z-.014,w*.4,.023),
             (0,y+.004,z,w,.049),(0,y+.016,z+.003,w*1.04,.048),
             (0,y+.05,z-.024,w*.89,.027)],
             [DARK,BLUE,'5E9792',TEAL],12)
    blade(r,'Thorax',(0,.389,.24),(0,.565,.302),(0,0,1),.04,'D08240')
    for s,k in SIDES:
        for j in range(4):
            z=-.08-.085*j
            x=.244-.01*j*j
            blade(r,'Carapace',(s*(x-.027),.586-.016*j,z+.031),
                 (s*(x+.022),.389-.015*j,z-.138),
                 (s,.11,-.15),.066,['2B5667','315C6A','396578','3C707C'][j],.62)
            blade(r,'Carapace',(s*x,.566-.016*j,z-.01),
                 (s*(x+.031),.421-.015*j,z-.113),
                 (s,.1,-.15),.017,'84B7A1',.79)
        r.joint('Fan'+k,(s*.118,.564,.164),'Thorax')
        for j in range(6):
            # Two rows of pleated throat vanes, with pale edges around a copper core.
            a=(s*(.053+.008*j),.465+.048*j,.217)
            b=(s*(.206+.025*j),.512+.069*j,.087-.041*j)
            blade(r,'Fan'+k,a,b,(s*.54,.28,1),.055,
                  [ASH,'E0823C',RUST,'EA6933',AMBER,'DF8F46'][j])
            blade(r,'Fan'+k,a,(b[0]+s*.02,b[1]+.009,b[2]-.015),
                  (s*.52,.28,1),.015,'F0CF95',1.8)
        for j in range(4):
            blade(r,'Thorax',(s*.123,.548+j*.051,.023),
                (s*(.265+.025*j),.62+.092*j,-.246-.036*j),(s*.5,1,.1),
                .098,['224457','376C7A','38848A','5AA697'][j])
    mask(r)

def pincers(r,s,k):
    arm,elbow,claw,thumb=[role+k for role in ('Arm','Elbow','Claw','Thumb')]
    r.joint(arm,(s*.2,.652,.083),'Thorax')
    r.joint(elbow,(s*.405,.414,.275),arm)
    r.joint(claw,(s*.445,.49,.517),elbow)
    r.joint(thumb,(s*.422,.499,.597),claw)
    def curve(name,rows,colors,n=10,**kw):
        loft(r,name,[(s*x,y,z,a,b) for x,y,z,a,b in rows],colors,n,**kw)
    curve(arm,[(.18,.647,.077,.054,.084),(.27,.613,.149,.117,.127),
        (.342,.527,.185,.092,.098),(.389,.437,.24,.062,.069),
        (.406,.414,.281,.055,.049)], [DARK,TEAL,BLUE,DARK,ONYX],
        blend=('Thorax',[.62,.21,0,0,0]))
    blade(r,arm,(s*.258,.573,.149),(s*.472,.714,.063),
          (s*.2,.2,1),.096,'5FADA5')
    for j in range(3):
        blade(r,arm,(s*(.197+.015*j),.668-.011*j,.18+.024*j),
              (s*(.361+.028*j),.607-.056*j,.213+.016*j),
              (s*.54,.17,1),.048,[LIGHT,TEAL,'416E78'][j],.76)
    curve(elbow,[(.405,.414,.25,.04,.063),(.413,.407,.336,.077,.069),
        (.43,.444,.428,.059,.084),(.445,.49,.521,.048,.045)],
        [DARK,BLUE,TEAL,RUST],blend=(arm,[.45,.08,0,0]))
    curve(claw,[(.439,.49,.481,.044,.044),(.46,.51,.562,.104,.116),
        (.492,.539,.623,.096,.138),(.506,.548,.68,.054,.091),
        (.502,.533,.715,.032,.063)],
        ['772D2E','BF4730','E36735','ED8D42','F7C575'],12)
    for j in range(3):
        blade(r,claw,(s*(.405+.008*j),.595+.014*j,.548+.031*j),
              (s*(.477+.015*j),.644+.01*j,.519+.045*j),
              (s*.4,1,.3),.028,['9D3429','CA4B2D','FEAA4E'][j])
    # Large tapered upper hook and an independent closing lower jaw.
    curve(claw,[(.506,.563,.658,.046,.061),(.511,.596,.747,.053,.058),
        (.493,.597,.826,.04,.043),(.439,.555,.898,.025,.027),
        (.379,.49,.93,.003,.004)],['D58245',BONE,'FFF1CC','F1C887',ASH],10)
    curve(thumb,[(.436,.477,.565,.046,.043),(.412,.418,.654,.044,.043),
        (.392,.388,.735,.039,.036),(.374,.395,.802,.024,.025),
        (.357,.428,.852,.003,.003)],[RUST,'F5934B',BONE,'F7D49D',ASH],9)
    for j in range(3):
        blade(r,claw,(s*(.48-.012*j),.561,.724+.041*j),
            (s*(.461-.015*j),.493+.011*j,.758+.035*j),
            (s,.1,0),.02,'F8D593')
    for j in range(3):
        blade(r,claw,(s*.505,.508,.524+.052*j),
            (s*(.591+.024*j),.707+.011*j,.4+.06*j),
            (s*.4,.66,.72),.053,[ASH,'EFA34D','FDBD5B'][j])
    r.sockets['ClawTip'+k]=(claw,np.array((s*.379,.49,.93)))

def legs(r,s,k,front):
    # The rear pair is offset laterally so opposing feet can pass at speed.
    z=1 if front else -1
    x=s*(.193 if front else .289)
    tag=('Fore' if front else 'Hind')+k
    hip,knee,foot=['Hip'+tag,'Knee'+tag,'Foot'+tag]
    r.joint(hip,(x,.39,z*.092-.062),'Carapace')
    r.joint(knee,(x,.243,z*.365-.062),hip)
    r.joint(foot,(x,.048,z*.229-.062),knee)
    def point(b):return r.bind[b]
    h,m,f=map(point,(hip,knee,foot))
    def section(name,a,b,t,radii,col):
        loft(r,name,[(*(a+(b-a)*t0),w,w*.87) for t0,w in zip(t,radii)],col,9)
    section(hip,h,m,[-.09,.24,.66,1.08],[.084,.097,.069,.043],[BLUE,TEAL,BLUE,DARK])
    section(knee,m,f,[-.1,.11,.29,.83,1.14],[.052,.063,.056,.028,.027],
            ['DE9C4B',ASH,BLUE,TEAL,DARK])
    blade(r,hip,h*.26+m*.74,m+np.array((s*.035,.014,z*.119)),(s,.3,.2),.061,'51978C')
    footz=f[2]
    loft(r,foot,[(x,0,footz+.017,.032,.051),(x,.022,footz+.017,.047,.061),
         (x,.047,footz,.046,.047),(x,.067,footz-.009,.024,.025)],[ONYX,DARK,BLUE,TEAL],9)
    for off in (-.023,.023):
        loft(r,foot,[(x+off,.023,footz+.042,.019,.02),
             (x+off,.02,footz+.076,.014,.016),(x+off,.006,footz+.109,.003,.003)],
             [ASH,BONE,'D4A56F'],7)
    return hip,knee,foot

def solve(o,r,chain,delta):
    hip,knee,foot=chain
    h,m,f=[r.bind[b][1:] for b in chain]
    a=m-h
    b=f-m
    reach=f-h+delta
    length=np.linalg.norm(reach)
    d=(a@a-b@b+length*length)/(2*length)
    assert a@a>d*d
    side=np.sign(a[1])
    knee_delta=(d*reach+side*sqrt(a@a-d*d)*np.array([reach[1],-reach[0]]))/length
    def angle(v):return atan2(v[1],v[0])
    x=angle(knee_delta)-angle(a)
    y=angle(reach-knee_delta)-angle(b)
    def wrap(t):return (t+pi)%P-pi
    o.turn(hip,wrap(x))
    o.turn(knee,wrap(y-x))
    o.turn(foot,wrap(-y))

def build():
    r=Rig('Stifling')
    body(r)
    chains=[]
    for s,k in SIDES:
        pincers(r,s,k)
        for front in (False,True):
            chains.append((legs(r,s,k,front),.5 if (s==1)==front else 0))
    def pose(u,mode):
        o=Pose()
        attack=mode=='claw'
        rush=mode=='rush'
        t=u*1.95
        def ease(a,b):
            x=min(1,max(0,(t-a)/(b-a)))
            return x*x*(3-2*x)
        def beat(a,b,c,d):
            return ease(a,b)-ease(c,d) if attack else 0.
        draw=beat(.0,.285,.34,.45)
        cut=beat(.34,.45,.525,.94)
        settle=beat(.55,.93,.99,1.6)
        wave=sin(P*u) if not attack else 0
        bob=.017*sin(2*P*u-.6) if rush else .009*wave
        dy=bob+.034*draw-.058*cut+.013*settle
        dz=-.079*draw+.128*cut-.017*settle
        o.shift('Carapace',0,dy,dz)
        o.turn('Thorax',.052*wave-.206*draw+.297*cut-.057*settle)
        o.turn('Mask',-.054*wave+.15*draw-.23*cut,.095*wave)
        for chain,offset in chains:
            lift=travel=0
            if rush:
                f=(u+offset)%1
                stance=.28
                distance=5*.32*stance
                if f<=stance:
                    travel=distance*(.5-f/stance)
                else:
                    x=(f-stance)/(1-stance)
                    travel=distance*(x*x*(3-2*x)-.5)
                    lift=.105*sin(pi*x)**2
            solve(o,r,chain,np.array((lift-dy,travel-dz)))
        for s,k in SIDES:
            sway=wave*s*(.21 if rush else .052)
            o.turn('Fan'+k,.12*wave,s*(.05*wave+.40*draw-.2*cut),s*(.26*draw-.35*cut))
            o.turn('Mandible'+k,.1*wave+.35*draw,s*(.42*draw-.13*cut))
            o.turn('Arm'+k,sway-.23*draw-.54*cut,s*(.34*draw-.285*cut),s*.13*draw)
            o.turn('Elbow'+k,-.79*draw+.32*cut+.3*sway,s*(.16*draw-.056*cut))
            o.turn('Claw'+k,.13*draw-.047*cut+.42*sway,s*(-.2*draw-.013*cut))
            o.turn('Thumb'+k,.08*wave+.18*draw-.27*cut)
        return o
    r.clip('Idle',2.45,lambda u:pose(u,'idle'))
    r.clip('Claw',1.95,lambda u:pose(u,'claw'),loop=False,rate=120,
           windup_s=.45,contact_s=.45,recovery_s=1.5)
    r.clip('Rush',.32,lambda u:pose(u,'rush'),rate=300,travel_m=1.6)
    r.save()

if __name__=='__main__':
    build()
