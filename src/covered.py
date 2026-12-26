"""Current covered courts. Local north, west, up relative to the podium.

The compound trusses, supported half-bays and the service strip at the back
of the upper classroom wall follow school gallery 30 and the two 2026
basketball views. No identities, photographs or typed advertisements.
"""
from architecture import *
from sports import COURTS
from grandstand import ORIGIN
# Calibrated from the convergence of the crown and the two lines of eaves.
END=53.13
PITCH=7.46
N=14
SOUTH=END-PITCH*N
AXIS=31.595
HALF=18.075
HEIGHT=15.341
HEEL=7.548
FENCE=14.045
NORTH_FENCE=52.57
def sweep(path,r,m,n=8):
    """Single, smooth tube around each rib. Parallel-transport the seam."""
    P0=np.asarray(path,float)
    D=np.gradient(P0,axis=0)
    D/=np.linalg.norm(D,axis=1)[:,None]
    U=np.eye(3)[np.argmin(abs(D[0]))]
    ring=np.arange(n)*tau/n
    c,s=np.cos(ring)[:,None],np.sin(ring)[:,None]
    verts=[];faces=[]
    for i,(origin,t) in enumerate(zip(P0,D)):
        U=U-t*np.dot(t,U)
        U/=np.linalg.norm(U)
        V=np.cross(t,U)
        verts.extend(origin+r*(c*U+s*V))
        if i:
            for j in range(n):
                a=(i-1)*n+j;k=(i-1)*n+(j+1)%n
                faces.append((a,k,k+n,a+n))
    mesh(verts,faces,m,True)
def profile(t):
    # Nearly circular segment, continuous through the crown.
    return HEEL+(HEIGHT-HEEL)*(1.-.893*t*t-.107*t**4)
def arch(t,x,depression=0.):
    return (x,AXIS+t*HALF,profile(t)-depression)
def truss(x,number):
    # Top chord and underslung chord with alternating bracing and hanger plates.
    for z,r in [(0.,.121),(.878,.115)]:
        sweep([arch(v,x,z)for v in np.linspace(-1,1,65)],r,'canopyF',9)
    for i in range(24):
        t=i/12-1;t1=t+1/12
        near,far=(.017,.875)if i%2==0 else(.875,.017)
        rod(arch(t,x,near),arch(t1,x,far),.065,'canopyF',7)
        rod(arch(t,x),arch(t,x,.888),.051,'canopyF',6)
    rod(arch(1.,x),arch(1.,x,.888),.051,'canopyF',6)
    for sg in (-1,1):
        # A folded seat at the heads and two crossed cable stays beneath.
        y=AXIS+sg*HALF
        rod((x,y,HEEL-.922),(x,y,HEEL+.051),.213,'canopyF',10)
        b(x,y,HEEL-.052,.477,.517,.16,'silver')
        with zone(1):
            for sign in [-1,1]:
                b(x+sign*.136,y,HEEL-.411,.027,.436,.771,'roofedge')
                for z in [HEEL-.655,HEEL-.216]:
                    rod((x+sign*.144,y,z),(x+sign*.171,y,z),.045,'gun',6)
    if number%2==0:
        rod((x,AXIS,HEIGHT-.899),(x,AXIS,HEIGHT-2.692),.067,'canopyF',7)
        rod((x-.388,AXIS,HEIGHT-2.716),(x+.388,AXIS,HEIGHT-2.716),.057,'silver',7)
        for s in (-1,1):
            b(x+s*.209,AXIS,HEIGHT-2.795,.362,.297,.181,'gun')
            b(x+s*.209,AXIS,HEIGHT-2.892,.326,.26,.04,'light')
            with zone(1):rod((x,AXIS,HEIGHT-2.29),arch(.776*s,x,.79),.01,'gun',4)
def foot(x,sg):
    y=AXIS+sg*(HALF-.176)
    # Seat each plate in the playing slab, without lifting the head of the V.
    b(x,y,.103,.92,.487,.207,'slate')
    b(x,y,.222,.844,.447,.083,'gun')
    b(x,y,.356,.613,.374,.303,'canopyF')
    for sx in [-1,1]:
        path=[]
        for u in np.linspace(0,1,16):
            path.append((x+sx*(.118+.5*PITCH*(u**1.391)-.118*u),y+sg*.176*u,.232+(HEEL-.333)*u))
        sweep(path,.17,'canopyF',10)
        with zone(1):
            for dy in (-.148,.148):cyl(x+sx*.352,y+dy,.248,.336,.035,'silver',6)
            # The small plate links the pair close to their spring point.
            b(x+sx*.096,y,.652,.172,.322,.695,'canopyF')
def weave(x0,i):
    def curve(s,t):
        # The arc openings curve in and rise between consecutive steel ribs.
        v=sin(pi*s)**.683
        k=abs(t)**7
        y=t*(1-.089*v*k)
        return (x0+s*PITCH,AXIS+y*HALF,profile(y)+.132+v*(.111+.861*k))
    verts=[];faces=[]
    m,n=42,16
    for j in range(n+1):
        for k in range(m+1):
            verts.append(curve(j/n,k*2/m-1.))
            if j*k:
                u=len(verts)-1
                faces.append((u-m-2,u-1,u,u-m-1))
    mesh(verts,faces,'canopy',True)
    for sg in (-1,1):
        pp=[curve(s,sg)for s in np.linspace(0,1,28)]
        sweep(pp,.103,'canvasRim',8)
        with zone(1):
            sweep([(x,y,z-.095)for x,y,z in pp],.032,'silver',5)
            for x,y,z in pp[1:-1:2]:b(x,y,z-.072,.059,.115,.143,'roofedge')
    with zone(1):
        for j in np.linspace(1/6,5/6,5):
            pp=[curve(j,t)for t in np.linspace(-1.,1.,36)]
            sweep([(x,y,z-.022)for x,y,z in pp],.012,'canvasSeam',4)
def beamwork():
    part(COURTS,'拱形桁架')
    for k in range(N+1):truss(END-k*PITCH,k)
    for sg in [-1,1]:
        y=AXIS+sg*HALF
        b((END+SOUTH)/2,y,HEEL-.213,END-SOUTH+.37,.333,.423,'canopyF')
        for i in range(N):
            x=END-(i+.5)*PITCH
            foot(x,sg)
            # Rectangular floodlight over each side aisle.
            b(x,y-sg*.118,HEEL-.442,.132,.277,.221,'zinc')
            b(x,y-sg*.24,HEEL-.511,.488,.343,.198,'gun')
            b(x,y-sg*.245,HEEL-.613,.429,.31,.029,'light')
        for t in [0.,.451]:
            if t==0 and sg<0:continue
            for z in [.058,.868]:
                rod(arch(t*sg,SOUTH,z),arch(t*sg,END,z),.064 if z<.45 else .078,'canopyF',7)
            for i in range(N):
                x=END-i*PITCH
                for j in range(4):
                    rod(arch(t*sg,x-PITCH*j/4,.058 if j%2==0 else .868),
                        arch(t*sg,x-PITCH*(j+1)/4,.868 if j%2==0 else .058),.044,'canopyF',5)
    part(COURTS,'白色张拉膜')
    for i in range(N):weave(END-(i+1)*PITCH,i)
    for x in [END,SOUTH]:
        sweep([arch(t,x,-.132)for t in np.linspace(-1,1,72)],.102,'canvasRim',9)
def basket(x,y,sg,practice):
    # North and south baseline. Regulation rim centre 3.05 m above the surface.
    with local(x,y,90.*sg):
        top=3.05
        bx=-1.42 if practice else -1.028
        if practice:
            b(0,bx,.1255,1.46,1.34,.247,'sportgreen')
            b(0,bx,.249,1.376,1.224,.092,'sportgreen')
            for side in [-1,1]:
                for k in [-1,1]:
                    rod((side*.516,bx+k*.486,.216),(side*.096,bx,2.57),.041,'sportgreen',7)
            with zone(1):
                for i in range(7):b((i-3)*.119,bx-.673,.128,.062,.018,.093,'gun')
        else:
            b(0,bx,.035,.648,.682,.071,'zinc')
            cyl(0,bx,.069,.132,.235,'sportgreen',10)
        # SC30 shows the arm under the target rectangle. Two bent struts
        # return to the upper corners, with a padded lower frame only.
        arm=3.018
        b(0,bx,1.588,.229,.25,3.,'sportgreen')
        b(0,(bx+1.124)/2,arm,.145,1.124-bx,.142,'sportgreen')
        b(0,1.057,arm,.214,.096,.164,'sportgreen')
        rod((0,bx,2.401),(0,bx+.769,arm),.059,'sportgreen',8)
        for u in [-1,1]:
            sweep([(0,-.172,arm),(u*.773,.906,3.942),(u*.799,.946,3.966),
                   (u*.815,.984,3.966),(u*.831,1.016,3.938),
                   (u*.866,1.086,3.804),(u*.896,1.098,3.781)],.032,'sportgreen',8)
        strip(0,1.128,3.445,1.811,1.04,'clearblue')
        for u in (-1,1):
            b(u*.902,1.108,3.636,.044,.062,.696,'white')
            b(u*.902,1.108,3.108,.067,.089,.407,'sportgreen')
            b(u*.284,1.143,3.288,.045,.053,.444,'white')
        b(0,1.133,2.914,1.858,.096,.069,'sportgreen')
        b(0,1.126,3.983,1.844,.062,.045,'white')
        for z in (3.075,3.512):b(0,1.151,z,.612,.054,.046,'white')
        b(0,1.24,3.027,.164,.224,.071,'orange')
        sweep([(a,b1,top)for a,b1 in arc(0,1.542,.238,n=28)],.021,'orange',7)
        with zone(1):
            for i in range(12):
                u=i*tau/12
                for d in (-1,1):
                    knots=[]
                    for j in range(5):
                        t=u+d*j*pi/12;radius=[.232,.181,.153,.141,.155][j]
                        knots.append((cos(t)*radius,1.542+sin(t)*radius,3.042-j*.106))
                    sweep(knots,.0068,'white',4)
def longcourt(x,y):
    # 28 m x 15 m. +y across the two courts. Red lateral keys have an actual arc.
    lx=14.;ly=7.5
    slab(x,y,.011,lx*2,ly*2,'court')
    def draw(pts,closed=False,z=.0185):
        ribbon(pts,.056,z,'white',closed)
    draw([(x-lx,y-ly),(x+lx,y-ly),(x+lx,y+ly),(x-lx,y+ly)],True)
    ln(x,y-ly,x,y+ly,.053,.019,'white')
    P(Polygon(arc(x,y,1.782,n=40)),'courtR',.016)
    draw(arc(x,y,1.80,n=48))
    for side in (-1,1):
        a=x+lx*side
        basket(a,y,side,False)
        with local(a,y,90.*side):
            slab(0,2.91,.015,4.90,5.82,'courtR')
            P(Polygon(arc(0,5.82,1.796,1.796,0,180,32)),'courtR',.016)
            for sx in (-1,1):
                ln(sx*2.45,0,sx*2.45,5.82,.064,.018,'white')
                ln(sx*6.6,0,sx*6.6,2.96,.056,.018,'white')
                for d in (1.76,2.681,3.08,3.99,4.903):
                    ln(2.45*sx,d,2.61*sx,d,.054,.018,'white')
            ln(-2.45,5.82,2.45,5.82,.056,.018,'white')
            draw(arc(0,5.82,1.8,1.8,0,180,32))
            for i in range(9):
                draw(arc(0,5.82,1.8,1.8,182+20*i,192+20*i,3))
            draw(arc(0,1.542,1.247,1.247,0,180,22))
            draw(arc(0,1.542,6.75,6.75,12.1,167.9,64))
def guard(a,b0,h,opening=False,*,shared_start=False,shared_end=False):
    with segment(a,b0):
        w=dist(a,b0)
        posts=np.linspace(.0,w,ceil(w/3.504)+1)
        # A corner or hinge joins two panels on one physical post.
        if opening or shared_start:posts=posts[1:]
        if shared_end:posts=posts[:-1]
        for x in posts:
            cyl(x,.0,.002,h,.045,'courtFence',8)
            cyl(x,.0,h-.012,h+.057,.052,'zinc',8)
            cyl(x,.0,.002,.156,.079,'gun',8)
        for z in [.089,2.168,h-.03]:b(w/2,0,z,w,.064,.046,'courtFence')
        with zone(1):
            for u in np.arange(.073,w,.124):b(u,0,h*.5,.009,.009,h-.174,'courtFence')
            for z in np.arange(.198,h,.132):b(w*.5,0,z,w,.009,.01,'courtFence')
        if opening:
            rod((.018,0,.176),(w-.018,0,2.126),.025,'courtFence',6)
def fieldfloor():
    part(COURTS,'六片篮球场与球架')
    B(SOUTH+.08,END-.32,13.02,50.014,-.106,.004,'courtR')
    # The central red band has six further training baskets in the school photograph.
    for x in [-29.011,3.349,35.709]:
        for sg in [-1,1]:longcourt(x,AXIS+sg*9.001)
        for sg in [-1,1]:basket(x+sg*14,AXIS,sg,True)
    # Single perimeter fence, with discrete passages at the cross-aisles.
    for u in [FENCE,AXIS+HALF-.567]:
        for l,r in [(SOUTH+1.13,-46.672),(-44.41,-14.163),(-11.526,17.426),(19.026,NORTH_FENCE)]:
            guard((l,u),(r,u),3.73)
    for a in [SOUTH+1.13,NORTH_FENCE]:
        guard((a,FENCE),(a,18.74),3.73,shared_start=True)
        guard((a,20.81),(a,30.396),3.73)
        guard((a,32.672),(a,AXIS+HALF-.567),3.73,shared_end=True)
        guard((a,18.74),(a-copysign(1.148,a),18.025),2.28,True)
def build_covered():
    with local(*ORIGIN):
        fieldfloor()
        beamwork()

