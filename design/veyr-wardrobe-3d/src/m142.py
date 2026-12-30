"""142 · Bells of Remembrance, a Willowmere elf in Merefolk dress."""
from court import *


def build():
    blue=mat('Midnight broadcloth','253554',0,.76)
    border=mat('Blue silk','344c73',.09,.46)
    cream=mat('Willow fibre','ddbb8e',.05,.55)
    silver=mat('Chased silver','f1d0a6',.72,.24)
    pewter=mat('Silver in shadow','b89269',.55,.32)
    boot=mat('Dyed hide','392c2a',.03,.44)
    band='c4996a'
    skin=portrait(1.622,True)
    # Centre-plait with three alternating swells and a loose tassel
    section('Silver plait')
    ball((0,.121,1.692),(.068,.063,.078),'d4bc9e')
    for strand,tone in enumerate(('e5ceb1','fff1d9','cdbba6')):
        vs=[];rs=[]
        for i in range(80):
            f=i/79
            a=5.25*pi*f+tau*strand/3
            vs.append((.037*(1-f*.46)*sin(a),.16+.013*cos(a*2)+.026*sin(f*pi),1.743-.377*f))
            rs.append((.027-.013*f)*(1+.08*cos(4*a)))
        tube(vs,rs,tone,9)
    for i in range(3):ring((0,.157,1.363-i*.01),.035,.035,.006,pewter,24)
    ball((0,.16,1.317),(.034,.031,.034),mat('Lake jade','75ae93',.15,.22))
    ring((0,.16,1.291),.027,.023,.004,silver)
    for i in range(9):
        x=.018*cos(i*tau/9)
        curve([(x,.16,1.292),(x*1.5,.165+.021*sin(i*tau/9),1.237),(x*.8,.159,1.161+.016*sin(i))],[.008,.015,.001],'f0d8bc' if i%2 else 'bfa88d',7)
    for s in (-1,1):
        section('Left shoe and gaiter' if s==1 else 'Right shoe and gaiter')
        x=s*.112
        loft([(a,r,q,x,b) for a,r,q,b in [(.002,.055,.139,-.066),(.021,.062,.144,-.066),(.028,.06,.142,-.066),(.053,.056,.132,-.064),(.076,.048,.095,-.032),(.114,.042,.062,0),(.19,.049,.058,0),(.242,.057,.061,0),(.303,.061,.061,.01),(.65,.078,.079,.005)]],boot,22)
        ring((x,-.066,.022),.061,.144,.0038,pewter,32)
        loft([(a,r,r*1.06,x,b) for a,r,b in [(.089,.055,-.008),(.111,.059,-.007),(.13,.053,0),(.154,.060,0),(.173,.054,0),(.245,.069,.004),(.294,.072,.008),(.45,.065,0),(.71,.079,0),(.88,.085,0)]],blue,22,6,.037)
        ring((x,-.008,.091),.055,.058,.003,band,24)
        tube([(x,-.056,.182),(x,-.066,.245),(x,-.066,.29),(x,-.065,.404)],.0024,pewter,6)
        for t in [-1,1]:
            curve([(x,-.195,.044),(x+.019*t,-.156,.069),(x+.022*t,-.121,.075),(x,-.082,.091)],.0024,cream,6)
        section('Left arm' if s==1 else 'Right arm')
        sleeves=[(.929,.041,.045,.268,-.035),(.977,.044,.049,.263,-.028),(1.088,.053,.058,.252,-.014),(1.164,.052,.054,.246,-.01),(1.196,.06,.067,.24,-.005),(1.234,.053,.058,.233,-.005),(1.35,.067,.073,.22,0),(1.427,.075,.082,.201,0),(1.493,.071,.074,.181,0),(1.529,.041,.049,.176,0)]
        loft([(a,b,c,x0*s,y) for a,b,c,x0,y in sleeves],blue,24,7,.035)
        for h in (.936,.948,1.012):
            ring((s*(.268-.05*(h-.93)),-.033+.11*(h-.93),h),.042+.08*(h-.93),.046+.1*(h-.93),.0025,cream,28)
        tendril(lambda dx,t:(s*(.266-t*.008)+dx,-.082,.95+.11*t),4,cream,.0019,.016)
        hand(.27*s,-.035,.938,s,skin)
    section('Double vent coat')
    loft([(.358,.22,.141),(.69,.204,.124),(1.16,.124,.119)],'182131',48)
    def skirt(u,v):
        t=.092*(1-v)+.014+u*(tau-.184*(1-v)-.028)
        q=1+(.05-.031*v)*sin(t*12-.3)
        return ((.273-.133*v)*sin(t)*q,-(.219-.105*v)*cos(t)*q,.355+.779*v+.005*(1-v)*cos(t*6))
    grid(skirt,120,14,blue)
    tube([skirt(i/124,.007) for i in range(125)],.0035,pewter,7)
    for s in (1,-1):
        for a,w in [(.0,.0045),(.011,.0023),(.128,.0022),(.355,.0024),(.483,.0023)]:
            tube([skirt(a if s==1 else 1-a,i/17) for i in range(18)],w,pewter,6)
        for u in [.065,.409]:
            def embroidery(x,t):
                k=u+x*.91
                a,b,c=skirt(k if s==1 else 1-k,.048+.78*t)
                return a*1.018,b*1.021,c
            tendril(embroidery,15,cream,.0027,.025)
    section('Standing collar and chest')
    chest=[(1.097,.142,.118),(1.162,.138,.101),(1.23,.155,.105),(1.36,.196,.137),(1.444,.209,.132),(1.514,.212,.109),(1.562,.09,.09),(1.576,.083,.086),(1.627,.082,.09)]
    loft(chest,blue,48)
    for a,b in [(1.622,.089),(1.567,.086)]:ring((0,0,a),.086,b,.004,cream)
    for s in [-1,1]:
        tube([(s*.007,-d-.001,z) for z,w,d in chest[:-2]]+[(s*.028,-.085,1.594),(s*.047,-.076,1.627)],.0036,cream,7)
    section('Five memorial clasps')
    for i,(z,y) in enumerate([(1.209,-.111),(1.285,-.13),(1.361,-.141),(1.437,-.138),(1.512,-.117)]):
        link((-.063,y,z),(.063,y,z),.0064,.0064,silver)
        for s in [-1,1]:
            box((.061*s,y,z),(.024,.012,.024),silver,.003,(0,pi/4,0))
            ball((.061*s,y-.006,z),.0053,pewter,9,6)
            for x in range(3):ball((s*(.011+x*.016),y-.003,z),.0042,pewter,7,5)
    section('Lake fibre sash')
    loft([(1.102,.15,.123),(1.124,.152,.126),(1.18,.15,.115),(1.19,.146,.11)],cream)
    for j in range(5):
        tube([(.151*sin(t),-(.124-.001*j)*cos(t),1.119+j*.013-.014*sin(2*t+j*.55)) for t in [tau*i/48 for i in range(48)]],.0085,cream if j%2 else 'd3ae80',9,True)
    ball((.091,-.113,1.136),(.043,.027,.039),cream)
    for j in range(2):
        end=.638+.155*j
        x=.104+.058*j
        def tail(u,v):
            return (.101+v*(x-.101)+.044*(u-.5),-.13-v*(.064-.025*j)+.005*sin(u*15),1.137-(1.137-end)*v)
        grid(tail,14,12,cream)
        for i in range(8):
            a=tail(i/7,1)
            link(a,(a[0]+.003,a[1]+.002,end-.025-.012*cos(i*8)),.0023,.0017,cream,6)
    section('Single shoulder mantle')
    # The outer edge passes behind the forearm and descends in a broad arc.
    def cape(u,v):
        a=u*pi
        x0=-.07-.122*sin(a)
        y0=-.101*cos(a)
        x1=-.154-.247*sin(a)+.023*sin(v*11+u*5)
        y1=-.238*cos(a)+.051+.048*sin(3*a)*sin(v*3)
        bend=sin(v*pi)
        drop=.43+.904/(1+exp((u-.36)*19))+.053*sin(a*2)
        return (x0*(1-v)+x1*v-.058*sin(a)*bend,
                y0*(1-v)+y1*v-.082*cos(a)*bend,
                (1.552-.012*sin(a))*(1-v)+drop*v)
    grid(cape,48,30,border)
    for j in (0,.029,.971,1):
        tube([cape(j,i/44) for i in range(45)],.0045 if j in (0,1) else .002,cream)
    for t in (1,.977):tube([cape(i/64,t) for i in range(65)],.0035,cream,7)
    for a in [.135,.335,.65,.875]:
        tendril(lambda x,t:cape(a+x,.04+t*.89),9 if a<.35 else 17,cream,.0035,.079)
    ball((-.079,-.112,1.535),(.029,.013,.028),silver)
    ball((-.079,-.124,1.535),.012,mat('Willow clasp','638681',.3,.24))
