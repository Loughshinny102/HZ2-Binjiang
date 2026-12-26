"""West precinct. Reference period: the former school visible in 720yun scene 46373557.
Refine the earlier OSM volumes after the streets are placed, preserving the random
streams of the other sixteen collections. This is a reconstruction of an old view.
"""
from architecture import *
from sitework import way,WEST,west
import context as base
rng=rand.Random(9025)
choice=rng.choice
U=rng.uniform
WALL='westBrick'
additional=[]
def bush(x,y,z,h,w,t='boxwood'):
    X,Y,Z=xf(x,y,z)
    additional.append((t,X,Y,Z,h,w))
FRAME='limestone'
# Rounded roof-edge heights in metres. Compare src/west_fit.py.
from west_specs import EAVES as eaves,HALLS,ARC,REAR,TOWER
def name(k):
    part(WEST,'西区 · %02d'%k)
def mass(p,top,body=WALL,depth=.42,cornice=True):
    P(p,body,-.026,top-depth+.017)
    P(p.buffer(.075,join_style=2),'stone',0,.62)
    if cornice:
        P(p.buffer(.12,join_style=2),'stoneCap',top-depth,.083)
        P(p.buffer(.082,join_style=2).difference(p.buffer(-.25,join_style=2)),body,top-depth+.071,depth-.093)
        P(p.buffer(.132,join_style=2).difference(p.buffer(-.3,join_style=2)),'plaster',top-.045,.071)
        inside=p.buffer(-.24,join_style=2)
        P(inside,'flat',top-depth+.09)
        for a,t,d in base.edges(inside):
            with segment(a,t):
                b(d*.5,.106,top-.235,d,.07,.26,'roofedge')
                if d>6:
                    for i in range(1,ceil(d/2.7)):b(i*d/ceil(d/2.7),.146,top-.213,.082,.14,.312,'stone')
    else:
        P(p,'plaster',top-depth,depth)
    P(p.buffer(.046,join_style=2).difference(p.buffer(-.02,join_style=2)),'archstone',.64,.095)
def pattern(x,y,z,w,h,div=3,frame='frame',light=False):
    win(x,y,z,w,h,div,choice(['glass','glassTint','glass3'])if not light else 'glassTint',frame,False,.76,.106,.055)
    b(x,y-.04,z-.038,w+.12,.24,.076,'stoneCap')
def joints(length,H,step=1.12):
    for i in np.arange(1.08,H-.35,step):b(length*.5,-.009,i,length,.021,.021,'stone')
    for i in np.arange(.85,length-.5,2.65):b(i,-.011,H*.5,.024,.023,H-.2,'stone')
def stripbay(length,y,bottom,top,s=1.12):
    z=.5*(top+bottom)
    b(length*.5,y-.041,z,length,.064,top-bottom,'glassTint')
    for i in np.linspace(.044,length-.044,max(2,round(length/s)+1)):
        b(i,y-.084,z,.059,.109,top-bottom,'gun')
    for h in [bottom,top-.51,top]:b(length*.5,y-.099,h,length+.06,.124,.051,'gun')
def acbox(x,y,z):
    b(x,y-.317,z,.953,.506,.637,'ac')
    b(x,y-.581,z,.72,.031,.512,'gun')
    for i in range(7):b(x,y-.609,z-.248+.081*i,.717,.031,.019,'silver')
    for s in [-1,1]:b(x+.335*s,y-.293,z-.373,.054,.63,.082,'darkmetal')
def main_wing():
    # Inward-facing returns and glistening east stair ends on the long block.
    name(60)
    g=way(544755060);h=eaves[60]
    mass(g,h,depth=.71)
    for a,t,d in base.edges(g):
        with segment(a,t):
            x,y,z=xf(.5*d,0)
            joints(d,h-.7)
            facingEast=abs(a[1]-t[1])>.75*d and x>-139.4
            if facingEast and d>5.5:
                # White-edged, nearly fully glazed end bays, set forward of the brick.
                b(d/2,-.06,8.4,d,.12,16.5,'stone')
                n=max(4,round(d/1.14))
                for r in range(4):
                    bot=.88+4.15*r
                    stripbay(d,-.078,bot,bot+3.74)
                    b(d/2,-.18,bot,d+.28,.77,.49,'plaster')
                    for i in (0.,d):b(i,-.151,bot+1.78,.287,.57,4.12,'plaster')
                    if d>10:b(d*.74,-.242,bot+1.78,.33,.56,4.12,'plaster')
                b(d*.5,-.27,17.1,d+.61,.81,.63,'plaster')
                continue
            if d<2.15:continue
            isfront=y<37.2 and d>10.
            isrear=y>97.8 and d>8.
            stepside=-149.7<x<-148.1 and 62.<y<72. and d>3.
            n=4 if isfront else max(1,round(d/3.685))
            step=(d-.82)/n
            if stepside:
                for k in range(6):
                    pattern(d*.5,0,.7+2.726*k,d-.6,2.1,2,'gun')
                    b(d*.5,-.219,.54+2.726*k,d,.41,.187,'plaster')
                continue
            for i in range(n):
                px=.41+(i+.5)*step
                for r in range(4):
                    z=4.13*r
                    deckbay=r==0 and ((x<-164 and y<74.8)or(y<48.1 and x<-155.7 and y>46.8))
                    if r==0 and i==n//2 and (d>9.9 or isrear):
                        doubleDoor(px,0,DECK+.018 if deckbay else .14,step*.86,2.416 if deckbay else 3.23,2)
                    else:
                        w=step*(.538 if isfront else .681)
                        pattern(px,0,DECK+.591 if deckbay else z+1.31,w,1.661 if deckbay else 1.831,2,'gun')
                        if (isfront and i in [0,1,3] and r>0)or(d>12.9 and i%2==1 and r in [1,2,3]):
                            acbox(px-.04,0,z+1.)
            if d>8:
                for xx in [.38,d-.38]:
                    pipe([(xx,-.21,.1),(xx,-.21,h-.56),(xx,.05,h-.56)],.063,'acdark',7)
    # Penthouse access, rooftop planters and dark top to the projecting stair.
    for x,y,w,d,h0 in [(-146.,44.58,5.02,3.73,1.54),(-155.2,86.08,4.7,3.7,1.75),(-142,92,6.9,2.2,1.35)]:
        b(x,y,h-.59+h0/2,w,d,h0,WALL)
        b(x,y,h-.51+h0,w+.14,d+.16,.15,'flat')
        for k in (-1,1):b(x,y+k*d*.43,h+h0-.42,w+.08,.135,.22,'limestone')
    for i in range(9):b(-160.68,52.54+i*3.71,h-.555,6.56,.046,.011,'roofedge')
def warehouses():
    # Two unequal sports roofs. Both ridgelines run to the north.
    for k,(w,d,x,y,raiseZ) in HALLS.items():
        top=eaves[k]
        name(k)
        with local(x,y,.27):
            b(0,0,top/2-.22,w,d,top-.38,'plaster')
            b(0,0,.59,w+.052,d+.053,1.21,'stone')
            for sign in [-1,1]:
                # Corrugated metal skin with standing seams.
                span=.5*w+.61
                for v in [0,-.116]:
                    Q((0,-d/2-.55,top+v+raiseZ),(sign*span,-d/2-.55,top+v),(sign*span,d/2+.55,top+v),(0,d/2+.55,top+v+raiseZ),'canopyF')
                b(sign*span,0,top-.012,.124,d+1.09,.182,'zinc')
                for yy in np.arange(-.5*d-.41,d*.5+.53,.954):
                    rod((0,yy,top+raiseZ+.041),(sign*span,yy,top+.044),.027,'zinc',6)
                yy=sign*.5*d
                tri((-w*.5,yy,top-.43),(w*.5,yy,top-.43),(0,yy,top+raiseZ-.038),'plaster')
                for sx in [-1,1]:rod((sx*span,yy+.54*sign,top),(0.,yy+.54*sign,top+raiseZ),.118,'plaster',6)
                b(0,yy,top-.28,w+.02,.16,.58,'plaster')
            b(0,0,top+raiseZ+.08,.55,d+1.22,.142,'plaster')
            for dx,dy,rot,L in [(-w/2,-d/2,0,w),(w/2,-d/2,90,d),(w/2,d/2,180,w),(-w/2,d/2,-90,d)]:
                with local(dx,dy,rot):
                    if k==54:
                        b(.5*L,-.119,4.171,L+.21,.34,.23,'stoneCap')
                        if rot%180:
                            for px in [4.09,10.15,16.29,22.43,28.39]:
                                pattern(px,0,6.88,4.94,1.88,4,'gun')
                                pattern(px,0,1.2,4.1,1.72,4,'gun')
                            b(L*.5,-.68,4.16,L-.56,1.56,.25,'plaster')
                        else:
                            pattern(L*.5,0,5.4,L*.362,5.4,9,'gun')
                            for px in [3.08,L-3.08]:pattern(px,0,6.83,2.36,1.938,2,'gun')
                            doubleDoor(.5*L,0,.13,6.3,3.61)
                    else:
                        for i in range(ceil(L/4.9)):
                            w1=L/ceil(L/4.9);xx=w1*(i+.5)
                            for r in (0,1):
                                if r==0 and i==1:doubleDoor(xx,0,.08,w1*.63,3.05,2)
                                else:pattern(xx,0,r*3.61+.884,w1*.56,1.94,3,'gun')
                            b(i*w1,-.149,3.45,.202,.42,6.81,'stone')
                        b(L/2,-.088,3.58,L,.21,.18,'limestone')
                    for xx in [.28,L-.28]:
                        b(xx,-.1,top/2,.14,.19,top-.36,'stone')

# The broad stair runs up from the drop-off to a raised open court, not
# directly into the tower.  The 11 upper and 10 lower nosing lines come
# from the side view.  Width, rise and the partly hidden landing are inferred.
# Keep the measured eastern cheek and clear the circular drive on the west.
# The hidden western edge is bounded by the mapped drop-off, not a photo point.
STEP_X,STEP_Y,STEP_A,STEP_W=-187.36803,41.01855,.412,11.49
RISE,RUN,MIDDLE=.1163,.3615,.424
DECK=.068+21*RISE
PORTAL=(-190.10,50.85,48.25)
COURT_W=(-186.584,53.77)
COURT_N=(-186.724,73.117)
def tower_door():
    with local(*PORTAL,z=DECK):
        # A two-leaf glass door, fixed sidelights and a curtain behind the transom.
        # Slightly offset trims keep the deep reveals behind the projecting canopy.
        w=2.722
        b(0,-.017,1.428,w+.044,.066,2.856,'glass3')
        for x in [-1.361,-.808,0,.808,1.361]:
            b(x,-.087,1.426,.041,.075,2.85,'silver')
        for z in [.042,2.074,2.846]:b(0,-.091,z,w+.073,.122,.058,'silver')
        for x in (-1.094,-.404,.404,1.094):
            wid=.498 if abs(x)>1 else .754
            b(x,-.063,2.454,wid,.014,.712,'linen')
            b(x,-.067,1.018,wid,.019,.125,'soffit')
            with zone(1):
                for k in range(7):
                    b(x+(k-3)*wid/7,-.075,2.45,.018,.019,.707,'blind')
        for s in (-1,1):
            x=.094*s
            b(x,-.229,1.046,.033,.043,1.026,'silver')
            for z in (.601,1.493):b(x,-.152,z,.034,.173,.036,'silver')
        # Fine steel grids and white panels below both tall windows.
        for z in (4.225,7.648):
            win(0,.002,z,2.722,2.244,4,'glassSky','gun',False,.61,.082,.052)
            b(0,-.078,z-.372,2.73,.167,.674,'plaster')
            b(0,-.108,z-.074,2.85,.275,.102,'stoneCap')
            b(0,-.115,z+1.126,.066,.092,2.266,'gun')
            for i in (1,2,3,5,6):
                b(0,-.128,z+.315*i,2.744,.043,.026,'gun')
        # Brick piers to either side have narrow return faces at the outer corners.
        for s in (-1,1):
            b(s*2.119,-.113,6.167,1.411,.286,12.334,WALL)
            b(s*2.78,-.279,6.177,.355,.389,12.354,WALL)
            for h in [3.667,7.091,10.612]:
                b(s*2.189,-.298,h,1.574,.107,.168,'pier')
        # The lower canopy is clear, with five projecting white steel cantilevers.
        for i in range(4):
            b((i-1.5)*.964,-1.028,3.342,.957,2.007,.029,'clearblue')
        for x in np.linspace(-1.928,1.928,5):
            b(x,-1.047,3.26,.095,2.036,.127,'plaster')
            B(x-.058,x+.058,-.387,-.054,2.944,3.23,'plaster')
            with zone(1):
                rod((x,-.285,2.973),(x,-1.741,3.237),.041,'plaster',6)
        for y in (-.115,-2.04):b(0,y,3.301,3.989,.087,.116,'silver')
        b(0,-2.084,3.358,3.992,.072,.044,'gun')
        # Keep the aerial study's simplified shield on the upper storey.
        b(0,-.112,14.71-DECK,4.413,.226,3.821,'plaster')
        path=[(0,-.74),(-.716,-.17),(-.863,.615),(-.488,.766),(-.176,.638),(0,.183),(.176,.638),(.488,.766),(.863,.615),(.716,-.17),(0,-.74)]
        pipe([(i,-.273,15.14+j-DECK)for i,j in path],.122,'roofblue',9)
        for dx in [-1.09,0,1.09]:b(dx,-.231,13.735-DECK,.555,.043,.264,'roofblue')
def west_slits(d):
    # Upper rows of narrow two-part lights on the east face, with a door below.
    for x in (3.23,10.419,16.67):
        n=6 if x<16 else 3
        for k in range(n):
            u=x+.801*(k-(n-1)*.5)
            for z in [3.52,7.016]:
                win(u,.005,DECK+z,.493,2.472,1,'glass3','gun',False,.218,.055,.039)
            if x<4:
                win(u,.005,DECK+.505,.465,1.964,1,'glass','gun',False,.189,.05,.035)
        if n==6 and x>4:
            doubleDoor(x,-.021,DECK+.012,4.55,2.907,4,'silver','glass3')
            b(x,-.346,DECK+3.071,5.36,.781,.182,'stoneCap')
    doubleDoor(d-1.713,-.018,DECK+.008,2.145,2.788,2,'silver','glass3')
    for z in [2.961,6.398]:
        b(d/2,-.03,DECK+z,d,.068,.148,'pier')
def west_front(d):
    # The southern return shows paired casements over sets of four narrow vents.
    for j in range(4):
        x=d-3.566-j*3.15
        win(x,0,DECK+4.21,1.458,1.551,2,'glassSky','gun',True,.325,.096,.053)
        for k in range(4):
            u=x+(k-1.5)*.58
            win(u,.006,DECK+.849,.167,1.604,1,'glass3','gun',False,0,.038,.027)
    for z in [3.272,7.16]:
        b(d-.5*14.322,-.024,DECK+z,14.338,.061,.231,'pier')
    # The far side stays at the old lawn grade.
    for i in range(3):
        x=2.28+i*3.83
        for z in (1.145,5.145,9.145):
            win(x,0,z,2.818,2.19,3,'glass','frame',True,.76,.106,.055)
    for z in [4.,8.04]:b(6.135,-.18,z,12.26,.57,.192,'stoneCap')
def wing_mass():
    old=way(544755066)
    coords=list(old.exterior.coords)
    # The east wall is set back from the older mapped line. The corresponding
    # strip forms part of the glazed courtyard and stays under its roof.
    body=Polygon([*coords[:3],(-193.546,55.173),(-193.546,73.16),COURT_N,COURT_W,
                  (-193.14,53.77),(-193.14,46.49),*coords[10:13]])
    assert body.is_valid
    h=eaves[66]
    mass(body,h,depth=.56)
    for a,t,d in base.edges(body):
        if d<2.32:continue
        with segment(a,t):
            x,y,_=xf(.5*d,0)
            if abs(x+186.654)<.05 and d>18:
                west_slits(d)
                continue
            if y<47 and d>21:
                west_front(d)
                continue
            if y<54 and x>-195:continue
            joints(d,h-.64)
            count=max(1,round(d/4.75))
            for i in range(count):
                for z in [0,4.,8.]:
                    if z==0 and i==0 and d>11:
                        doubleDoor(.5*d/count,0,.1,3.4,3.41,3)
                    else:
                        pattern((i+.5)*d/count,0,z+1.148,.726*d/count,2.19,3)
            for j in [4.,8.04,12.]:
                b(d*.5,-.18,j,d+.22,.57,.192,'stoneCap')

def open_court():
    # Rib lines run west-east across the gap. Both ends of the vaulted
    # passage are open and the trees behind it are visible through the court.
    a,b0=COURT_W
    u,v=COURT_N
    right=-164.98
    spring=eaves[70]
    n=24
    def pt(j,k):
        t=k/12
        left=a+(u-a)*t
        east=right-.17*t
        x=(left+east)/2+(east-left)*.5*sin((j/n-.5)*1.527)/sin(.7635)
        y=b0+(v-b0)*t
        z=spring+4.03*(cos((j/n-.5)*1.527)-cos(.7635))/(1-cos(.7635))
        return (x,y,z)
    for k in range(13):
        for j in range(n):
            p,q=pt(j,k),pt(j+1,k)
            if k<12:
                Q(p,q,pt(j+1,k+1),pt(j,k+1),'clearblue')
            rod(p,q,.086 if k%3==0 else .039,'silver',6)
            if k%3==0:
                r,s=(p[0],p[1],p[2]-.482),(q[0],q[1],q[2]-.482)
                rod(r,s,.049,'plaster',6)
                if j%2==0:rod(r,p,.025,'zinc',5)
                rod(r if j%2 else p,q if j%2 else s,.021,'zinc',5)
        if k%3==0:
            for j in (0,n):
                x,y,z=pt(j,k)
                b(x,y,12.951,.216,.399,1.503,'silver')
                if j==n:
                    # Reach back to the slightly splayed eastern wall.
                    b(x+.161,y,12.426,.396,.357,.177,'silver')
            rod((a+(u-a)*k/12,pt(0,k)[1],spring-.52),
                (pt(n,k)[0],pt(n,k)[1],spring-.52),.035,'zinc',6)
    for j in range(0,n+1,2):rod(pt(j,0),pt(j,12),.057,'silver',6)
    # Shallow tiled return by the entrance, visible to the east in both views.
    with local(-181.31,51.15):
        for y in [0.,2.12]:
            for x in [0.,2.892,5.73,8.68,11.7,15.23]:
                b(x,y,DECK+1.441,.14,.154,2.88,'timber')
            b(7.64,y,DECK+2.807,15.48,.22,.214,'timber')
        for s in [-1,1]:
            def tile(t,k):
                return (k,1.06+s*1.476*t,DECK+3.216-.651*t+.289*t*t+.154*t**5)
            for i in range(8):
                p,r=tile(i/8,-.354),tile((i+1)/8,-.354)
                q,u=tile(i/8,15.87),tile((i+1)/8,15.87)
                Q(*( (p,q,u,r) if s>0 else (p,r,u,q) ),'brickwalk')
            for j in [-.354,15.87]:pipe([tile(i/8,j)for i in range(9)],.063,'brickP',7)
            with zone(1):
                for j in np.arange(-.29,15.85,.251):
                    pipe([tile(i/4,j)for i in range(5)],.032,'brickP',5)
        rod((-.41,1.06,DECK+3.23),(15.91,1.06,DECK+3.23),.09,'brickD',8)

def cycad(x,y,ang):
    # Two small planters flank the door. Keep these fixed to their landing.
    with local(x,y,ang,z=DECK):
        cyl(0,0,.003,.427,.246,'charcoal',16,.338)
        cyl(0,0,.397,.477,.36,'gun',18,.347)
        cyl(0,0,.473,.485,.305,'joint',18)
        rod((0,0,.48),(.049,0,1.606),.136,'timber',10,.102,True)
        for i in range(12):
            z=.626+.075*i
            cyl(.019,0,z,z+.055,.124,'joint',10,.148)
        for i in range(23):
            phi=i*2.39996
            ca,sa=cos(phi),sin(phi)
            spread=.671+.151*cos(i*4.01)
            rise=.574+.187*sin(i*4.01)
            def at(t,s=0):
                f=t*spread
                return (.049+ca*f-sa*s,sa*f+ca*s,1.541+rise*(1.858*t-1.23*t*t))
            for k in range(7):
                r,t=k/7,(k+1)/7
                w=.009+.057*sin(pi*r);v=.009+.057*sin(pi*t)
                Q(at(r,-w),at(t,-v),at(t,v),at(r,w),'leaf2' if i%3==0 else 'leaf4')
                with zone(1):
                    rod(at(r),at(t),.007,'leaf3',4)
                    for s in (-1,1):
                        rod(at(r+.045),at(t,w*1.55*s),.009,'leaf',4,.003)
def arrival():
    # Keep the stair and trees in the landscape layer, outside the roof outlines.
    angle=radians(STEP_A);c,s=cos(angle),sin(angle)
    def site(u,v):
        return (STEP_X+u*c-v*s,STEP_Y+u*s+v*c)
    l,h=STEP_W*-.5,STEP_W*.5
    slabtop=Polygon([site(l,.04),site(h+.214,.04),(-181.39,37.957),(-164.56,38.371),
                     (-164.53,73.475),(-186.98,73.475),(-186.88,53.693),
                     (-193.558,53.42),(-193.55,46.16),site(l,5.13)])
    assert slabtop.is_valid
    P(slabtop,'stone',-.028,DECK-.060)
    P(slabtop,'apron',DECK-.088,.088,'steps')
    with local(STEP_X,STEP_Y,STEP_A):
        for i in range(21):
            v=-RUN*i-MIDDLE*(i>10)
            dep=RUN+(MIDDLE if i==11 else 0.)
            if i==0:dep=.04
            z=DECK-RISE*i
            # A rounded nosing over a dark recessed riser, individually cut treads.
            B(l,h,v+.018,v+dep,.044,z-.034,'stone')
            B(l-.002,h+.002,v,v+dep,z-.034,z,'steps')
            with zone(1):
                rod((l,v+.006,z-.011),(h,v+.006,z-.011),.011,'stoneCap',6)
                for j in range(8):
                    u=l+(j+.82+.307*(i%2))*STEP_W/8.71
                    ln(u,v,u,v+dep,.005,z+.0013,'grout')
        for sign in (-1,1):
            for i in range(21):
                z=DECK-RISE*i+.119
                v=-RUN*i-MIDDLE*(i>10)
                dep=RUN+(MIDDLE if i==11 else 0.)
                u=sign*(h+.095)
                B(u-.095,u+.095,v,v+dep,.055,z-.045,'pier')
                B(u-.116,u+.116,v,v+dep,z-.045,z,'stoneCap')
        # Shallow retaining faces protect the raised platform at the west edge.
        B(l-.19,l,0,5.09,.037,DECK+.074,'pier')
        B(l-.20,l+.018,0,5.09,DECK+.075,DECK+.143,'stoneCap')
    # The low horizontal rail at the back of the raised court.
    with local(-186.522,73.338):
        rail(.05,21.174,0,DECK,.829,'silver',1.75)
    for x,y in [(-192.376,47.704),(-186.85,51.26)]:cycad(x,y,13 if x<-190 else 49)
    # Reuse the old instance count for the courtyard tree and container plants.
    for x in (-179.27,-176.05,-172.83,-169.61,-166.39):
        for y in (43.13,70.18):
            if x<-179 and y<50:
                cyl(-181.94,47.892,DECK+.001,DECK+.211,.813,'pier',28)
                cyl(-181.94,47.892,DECK+.188,DECK+.273,.854,'stoneCap',28)
                cyl(-181.94,47.892,DECK+.269,DECK+.281,.753,'turf',27)
                bush(-181.94,47.892,DECK+.253,5.8,4.451,'cam0')
                continue
            cyl(x,y,DECK+.002,DECK+.576,.343,'iron',14,.456)
            bush(x,y,DECK+.527,1.16,1.39)
    for x,y in [(-192.376,47.704),(-186.85,51.26)]:
        bush(x+.033,y-.087,DECK+.434,.501,.681)


def southwest():
    name(66)
    # Preserve the pre-survey tint stream for buildings north of the court.
    # The old wing and tower sampled 95 + 6 window colours before block 68.
    state=rng.getstate()
    wing_mass()
    h=eaves[66]
    x,y,a,w,d,top=ARC
    with local(x,y,a):
        # Louvered hood. The shallow vault is extruded east-west.
        b(0,0.,top-.28,w*2-1.18,2*d-3.02,1.92,'glassTint')
        for s in [-1,1]:
            b(0,s*(d-1.509),top-.27,2*w-1.12,.18,1.82,'glass2')
            for u in np.linspace(-w+.56,w-.56,17):b(u,s*(d-1.427),top-.31,.062,.067,2.07,'silver')
        def pt(x,t):return (x,d*t,top+1.172*(1-t*t))
        for i in range(20):
            v=i*.1-1.
            Q(pt(-w,v),pt(w,v),pt(w,v+.1),pt(-w,v+.1),'plaster')
            for sx in [-1,1]:rod(pt(sx*w,v),pt(sx*w,v+.1),.105,'plaster',6)
        for sx in (-1,1):
            b(0,sx*d,top-.06,2*w,.137,.16,'zinc')
            for xx in np.linspace(-w,w,17):
                for i in range(10):
                    u=i*.1
                    rod(pt(xx,sx*u),pt(xx,sx*(u+.1)),.042,'plaster',5)
                rod((xx,sx*(d-1.54),12.75),(xx,sx*(d-.03),top-.035),.046,'zinc',5)
            for t in np.linspace(.03,1.38,5):b(0,sx*(d+t),top-.493*t,2*w,.185,.049,'zinc')
            for xx in np.linspace(-w,w,9):rod((xx,sx*d,top),(xx,sx*(d+1.46),top-.75),.054,'silver',6)
        b(-2.314,-5.17,4.02,2*w-5.628,.463,.322,'limestone')
        for i in range(27):
            xx=-w+.6+(2*w-1.2)*i/26
            bush(xx,-6.18-.073*cos(i),.075,1.49+.168*sin(i),1.94,'privet')
            if i<=20 and i%4==0:b(xx,-4.741,2.,.426,.626,4.,'limestone')
    # Rear parapet and a short return over the tall brown wing.
    x,y,w,d,top=REAR
    return_leg=rect(x+w*.5-.44,55.2-1.159,-194.67,55.2)
    high=rect(x-w*.5,y-d*.5,x+w*.5,y+d*.5).union(return_leg)
    P(high,WALL,h-.71,top-h+.127)
    P(high,'flat',top-.574)
    P(high.difference(high.buffer(-.277,join_style=2)),WALL,top-.578,.58)
    P(high.buffer(.096,join_style=2).difference(high.buffer(-.34,join_style=2)),'plaster',top,.074)
    for dx in (-1.16,0,1.16):acbox(x+dx,61.91,top-.04)
    x,y,r,top=TOWER
    with local(x,y):
        # Face the main entrance south-east. The stamped shield is abstract.
        u,v,deg=PORTAL
        slope=tan(radians(deg))
        left=(u-x+(-r+y-v)/slope,-r)
        right=(r,v-y+(x+r-u)*slope)
        poly=Polygon([(-r,r),(-r,-r),left,right,(r,r)])
        mass(poly,top,depth=.49)
        for a,t,d in base.edges(poly):
            with segment(a,t):
                diag=abs(a[0]-t[0])>.5 and abs(a[1]-t[1])>.5
                if diag:
                    for k in (0.,d):b(k,-.042,15.916,.362,.35,2.956,WALL)
                    for k in (12.59,16.93):b(.5*d,-.14,k,d-.57,.33,.77,'stoneCap')
                else:
                    joints(d,17.18)
                    if d>4.5:
                        for j in [1,2]:pattern(d*.5,0,j*4.226+.97,.5*d,2.61,3,'gun')
                stripbay(d,-.164,17.31,top-.342,.972)
                b(d/2,-.158,17.169,d+.257,.57,.32,'stoneCap')
                b(d/2,-.158,top-.356,d+.27,.51,.139,'zinc')
        for dz,w,m in [(-.285,2*r+.22,'zinc'),(-.167,2*r+.07,'flat')]:b(0,0,top+dz,w,w,.246,m)
        with local(0,0,42.):
            b(0,0,top+.18,2.821,2.821,.518,'zinc')
            b(0,0,top+.465,2.61,2.61,.152,'glassSky')
            for u in [-1.293,0,1.293]:
                b(0,u,top+.543,2.611,.043,.086,'silver')
                b(u,0,top+.543,.043,2.611,.086,'silver')
    tower_door()
    rng.setstate(state)
    for _ in range(101):choice(['glass','glassTint','glass3'])
    name(68)
    g=way(544755068);mass(g,eaves[68],depth=.45)
    for a,t,d in base.edges(g):
        with segment(a,t):
            for i in range(2):pattern(.5*d,0,i*3.314+1.05,d-.85,1.92,max(4,round(d/1.55)),'gun')
    name(70)
    open_court()
def north_blocks():
    name(42)
    g=way(544755042)
    h=eaves[42]
    mass(g,h,depth=.756)
    for a,t,d in base.edges(g):
        if d<1.61:continue
        with segment(a,t):
            n=max(1,round(d/3.6))
            for i in range(2):
                if d<7.1:
                    stripbay(d,0.,1.23+4.31*i,3.69+4.31*i)
                else:
                    for j in range(n):
                        pattern(d*(.5+j)/n,0,1.262+4.31*i,.772*d/n,2.34,3,'gun')
                b(.5*d,-.14,4.326*(1+i),d+.35,.48,.192,'limestone')
    b(-147.65,216.22,10.17,8.12,6.04,2.,WALL)
    b(-147.65,216.22,11.27,8.58,6.36,.23,'stoneCap')
    for a,t,d in base.edges(g.buffer(-2.87,join_style=2)):
        if d>4:
            with segment(a,t):b(.5*d,.1,h-.245,d,.263,.91,'sand')
    for k in [43,45]:
        name(k)
        g=way(544755000+k);h=eaves[k]
        mass(g,h,'stone',.67)
        for a,t,d in base.edges(g):
            if d<1.15:continue
            with segment(a,t):
                n=max(1,round(d/3.6))
                for i in range(4):
                    z=i*3.738
                    for j in range(n):
                        if i==0 and j==0 and 9<d<13:doubleDoor(d/2/n,0,.12,d/n-.25,3.18,2)
                        else:pattern(d*(.5+j)/n,0,z+.61,.824*d/n,2.7,3,'plaster')
                    b(.5*d,-.32,z+3.51,d+.31,.78,.37,'plaster')
                    if d<9. and i>=1:
                        b(d*.5,-.516,z+.166,d,.071,.76,'glassTint')
                        b(d*.5,-.531,z+.6,d,.113,.071,'iron')
                for px in [0,d]:b(px,-.233,7.569,.34,.464,15.16,'plaster')
        x,y=g.centroid.coords[0]
        b(x,y,h+.21,7.62,6.32,1.76,WALL)
        b(x,y,h+1.16,7.88,6.55,.22,'limestone')
        b(x,y,h+1.31,7.38,6.11,.125,'flat')
        for i in (-1,1):b(x+i*3.87,y,h+.43,.115,5.62,.78,'gun')
    # Tan rear block with an open bridge on the east side.
    name(55)
    g=way(544755055);h=eaves[55]
    mass(g,h,depth=.713)
    for a,t,d in base.edges(g):
        if d<2.2:continue
        with segment(a,t):
            joints(d,h-.22)
            n=max(1,round(d/4.64))
            for j in range(4):
                for i in range(n):
                    pattern(d*(i+.5)/n,0,j*3.748+.927,.651*d/n,1.701,2,'gun')
            if d<7.1:
                for k in range(4):
                    b(d*.5,-.23,3.5+k*3.76,d+.17,.58,.247,'plaster')
    b(-161.2,135.72,16.39,5.54,4.79,2.13,WALL)
    b(-161.2,135.72,17.52,5.8,5.05,.196,'stoneCap')
    name(58)
    g=way(544755058);h=eaves[58];mass(g,h,depth=.61)
    for a,t,d in base.edges(g):
        with segment(a,t):
            for x in np.linspace(1.121,d-1.121,5):
                pattern(x,0,1.93,.828,4.27,1,'gun')
    name(62)
    g=way(544755062)
    P(g,'stone',-.08,7.803)
    P(g.buffer(.112,join_style=2),'limestone',7.72,.27)
    P(g,'paving',8.013)
    with local(-151.52,98.394,1.08):
        for i in range(10):
            y=i*3.257
            for s in [-1,1]:
                b(s*1.785,y,9.48,.123,.137,3.05,'roofedge')
                if i>0:
                    for h in (8.545,8.89,10.855):b(s*1.796,y-1.631,h,.081,3.265,.1,'darkmetal')
                    for h in (2.41,5.69):
                        for k in (0,1):
                            for j in (0,1,2):
                                b(s*1.821,y-1.-.875*j,h+.838*k,.516,.622,.62,'glass2')
            b(0,y,10.88,3.813,.174,.236,'timber')
        for u in np.arange(.18,29.1,.528):b(0,u,11.026,3.83,.129,.192,'timber')
    name(64)
    g=way(544755064)
    # A flat, greenish surface can be seen behind the walkway. Keep the OSM
    # shape for this largely hidden low building, without assigning a use.
    mass(g,eaves[64],'stone',.42)
    P(g.buffer(-.39,join_style=2),'turf',4.477)
    for a,t,d in base.edges(g):
        with segment(a,t):
            for x in np.arange(1.6,d-1.,3.76):pattern(x,0,.89,2.,2.57,2,'gun')
def precinct():
    part(WEST,'西区 · 花坛与小球场')
    # The old blue canopy is on the east side of the long gallery. Corners
    # back-projected assuming a 5.4 m beam. Its crossfall is interpretive.
    P(rect(-150.41,98.48,-135.63,122.77),'courtR',-.029,.101)
    with local(-143.06,110.34,0):
        ribbon([(-5.73,-10.9),(5.73,-10.9),(5.73,10.9),(-5.73,10.9)],.079,.085,'numberRed',True)
        ln(-5.7,.26,5.7,.26,.074,.086,'numberRed')
        ribbon(arc(0,.26,1.67),.072,.087,'numberRed',True)
        for s in (-1,1):
            for i in range(3):
                y=1.39+4.746*i
                cyl(6.739*s,y,.08,5.471,.095,'plaster',8)
                rod((6.73*s,y,4.15),(5.8*s,y,5.78),.062,'zinc',7)
            pipe([(6.73*s,y,5.42)for y in [1.1,11.33]],.087,'zinc')
        for i in range(19):
            def beam(i,y):return (-7.06+14.12*i/19,y,5.361+1.25*sin(i*pi/19))
            Q(beam(i,1.126),beam(i+1,1.126),beam(i+1,11.46),beam(i,11.46),'blueWall')
            for y in [1.11,3.73,6.35,8.97,11.48]:
                rod(beam(i,y),beam(i+1,y),.047,'zinc',6)
    # Strip of blue paving along the eastern edge.
    P(rect(-136.21,19.9,-134.61,156.22),'seaWall',-.031,.121)
    for y in np.arange(22.61,152.36,4.8):ln(-136.21,y,-134.64,y,.096,.114,'plaster')
    plaza=unary_union([rect(-223.,16.24,-137.,31.82),rect(-215.62,25.14,-181.1,46.71),rect(-194.1,28.,-154.8,55.1)])
    plinth=plaza.difference(rect(-149.75,35.36,-133.,81.)).difference(Point(-205.66,27.16).buffer(7.18,quad_segs=28))
    P(plinth,'apron',-.033,.101)
    for x in np.arange(-198.46,-182.87,1.281):ln(x,28.1,x,45.7,.036,.076,'pier')
    for y in np.arange(30,44.8,1.281):ln(-198.434,y,-182.81,y,.044,.076,'pier')
    # Small freestanding tablet at the edge of an open circular lawn.
    with local(-205.66,31.77,2.):
        b(0,0,.404,8.7,1.17,.393,'stone')
        b(0,0,1.341,8.518,.482,1.627,'limestone')
        b(0,0,2.18,8.63,.71,.125,'plaster')
        for x in np.linspace(-3.6,3.6,6):bush(x,1.026,.071,1.28,1.98,'privet')
    # Geometric planted terraces. Their projected end caps sit between the
    # drop-off loop and the south face of building 60.
    with local(-164.96,26.54,1.42):
        for k in range(3):
            w=30.91-k*.81;h=.55+k*.443
            y=1.815+3.27*k;d=3.62 if k<2 else 5.34
            if k==2:y+=.721
            b(0,y,h*.5,w,d,h,'brickwalk')
            b(0,y,h,w+.186,d+.171,.161,'stoneCap')
            b(0,y,h+.128,w-.571,d-.471,.164,'turf')
            b(0,y-d*.5,h-.218,w,.103,.165,'stone')
        for i in range(7):
            b(14.93,4.63+.372*i,.081+i*.083,1.28,.388,.125+i*.157,'steps')
        for x in (-13.82,-8.26,8.28,13.27):
            cyl(x,-.61,.06,.41,.366,'stone',12)
            bush(x,-.61,.36,.951,1.21)
    arrival()
    for y in (48.43,71.17):
        b(-146.63,y,.064,13.,1.37,.184,'limestone')
        for x in np.linspace(-151.,-140.1,6):bush(x,y,.097,1.033,1.76)
def clear_west_lane(trees):
    # The former school photograph shows a paved run between the two white
    # roofs and an open lawn. OSM 544755072 puts its centre on that alignment.
    # Correct only the older stochastic placements that conflict with the road
    # or white walls. Reuse existing instances and their orientation and seeds.
    lane=way(544755072).buffer(2.39,quad_segs=5)
    blocked=sorted((p for p in trees if 84<p[2]<152 and lane.contains(Point(*p[1:3]))),key=lambda p:p[2])
    # Small beds at the two ends of the lawn. Counts are illustrative.
    edges=[('boxwood',-181.76+i*1.228,114.46+.076*i,1.038+.212*sin(i*1.47),1.633)
           for i in range(7)]
    edges+=[('boxwood',-182.47+i*1.124,131.52+.066*i,1.36+.163*cos(i*1.81),1.536)
            for i in range(5)]
    edges+=[('cam2',-181.48,133.63,3.94,3.54),('cam0',-178.49,134.11,3.61,2.93)]
    for i,t in enumerate(blocked):
        label,x,y,h,w=edges[i] if i<len(edges) else ('boxwood',-172.33,114.46+(i-len(edges))*1.26,1.12,1.33)
        t[:6]=[label,round(x,4),round(y,4),-.012,round(h,4),round(w,4)]
    # Bound the crowns at the narrow service gaps. No road or building moves.
    for t in trees:
        x,y=t[1:3]
        if -191.22<x<-188.78 and 102.<y<111.1:t[0],t[4],t[5]='boxwood',1.18,1.774
        if -211.<x<-192. and 111.92<y<113.36:t[0],t[4],t[5]='boxwood',.972,1.109
        if -200.<x<-193. and 147.37<y<150.57:t[4:6]=[2.541,2.773]
def plants():
    # Keep types, instancing count and random seeds stable. Thin generic
    # grove samples inside the entrance court and re-use them along the street.
    items=[t for t in PLANTS if t[-1]==WEST]
    box=[t for t in items if t[0]=='privet']
    assert len(box)==29
    for i,t in enumerate(box):
        if i<16:
            u=-179.21+i*1.899;y=27.97+(u+164.96)*.025;z=.669;ht=.892;w=2.261
        elif i<23:
            u=-178.37+(i-16)*4.334;y=31.45+(u+164.96)*.025;z=1.099;ht=1.462;w=2.432
        else:
            u=-177.22+(i-23)*4.954;y=36.47+(u+164.96)*.025;z=1.565;ht=.995;w=1.94
        t[1:6]=[round(u,4),round(y,4),z,ht,w]
    trees=[t for t in items if t[0]!='privet']
    reloc=[t for t in trees if (-224<t[1]<-136 and 13.26<t[2]<45.92)or(-156.<t[1]<-134 and 95.4<t[2]<124)or(-189.<t[1]<-163.8 and 54<t[2]<80)]
    for i,t in enumerate(reloc):
        if i<14:
            x=-227.55+i*6.73;y=5.473+U(-.87,.95)
        elif i<25:
            x=-228.61+U(-.63,.67);y=39.61+(i-14)*9.11
        else:
            x=-185.1+U(-.98,.98);y=87.62+4.85*(i-25)
        t[1:3]=[round(x,4),round(y,4)];t[4]=round(t[4]*.867,4);t[5]=round(t[5]*.816,4)
    clear_west_lane(trees)
def remodel():
    # Retain the unaltered first pass for the roads, pitch, gate and plant list.
    for token in list(GROUPS):
        col,label,level,bevel=token
        if col!=WEST:continue
        tag=label.split(' · ')[1]
        if (tag.isdigit() and int(tag)in eaves)or tag=='风雨场地及小球场':
            del GROUPS[token]
    additional.clear()
    main_wing()
    southwest()
    warehouses()
    north_blocks()
    precinct()
    plants()
    assert len(additional)==61
    for t,x,y,z,h,w in additional:
        plant(t,x,y,h,w,z,seed=rng.randrange(1<<28),angle=U(0,.104) if t=='privet' else U(0,2*pi),group=WEST)
