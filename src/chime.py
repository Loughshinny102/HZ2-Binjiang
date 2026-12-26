"""Cast bronze bell, floral borders, crown and chain stanchions. Derived
from the silhouetted proportions in school photographs SC07 and SC31.
Only the four legible title characters are set as text. The lower panel is
represented by low relief alone, with no invented dedication.
"""
from geom import *
from math import copysign
def spline(ctrl,m='aged',n=7,N=5):
    # Variable-radius tube through Catmull-Rom control points, parallel
    # transported frames to keep the horns and tendrils continuous.
    A=np.array([ctrl[0]]+ctrl+[ctrl[-1]],'f8')
    out=[]
    for a,b1,c,d in zip(A,A[1:],A[2:],A[3:]):
        for t in np.arange(N)/N:
            out.append(.5*(2*b1+(-a+c)*t+(2*a-5*b1+4*c-d)*t*t+(-a+3*b1-3*c+d)*t**3))
    out.append(A[-2])
    F=np.array(out);D=np.gradient(F[:,:3],axis=0);D/=np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1e-9)
    u=np.array([0.,1.,0.])
    if abs(D[0,1])>.93:u=np.array([1.,0.,0.])
    verts=[];faces=[]
    for j,(p,g) in enumerate(zip(F,D)):
        u=u-g*np.dot(u,g);u/=max(1e-7,np.linalg.norm(u));v=np.cross(g,u)
        for i in range(n):
            a=i*tau/n
            verts.append(p[:3]+(u*cos(a)+v*sin(a))*max(.0007,p[3]))
            if j:
                x0=(j-1)*n+i;x1=(j-1)*n+(i+1)%n
                faces.append((x0,x1,x1+n,x0+n))
    mesh(verts,faces,m,True)

def crown(sign):
    def coil(ctrl,m='aged',n=9,N=5):
        spline([(sign*x,y,z,r)for x,y,z,r in ctrl],m,n,N)
    coil([(.0,.008,4.004,.055),(.172,.01,4.072,.047),(.135,-.041,4.132,.026),(.071,-.063,4.119,.004)])
    coil([(.012,.04,4.03,.045),(.096,.012,3.949,.048),(.187,.026,3.936,.038),(.092,.008,3.817,.065),(.135,-.01,3.704,.068),(.37,-.021,3.786,.053),(.50,-.007,3.757,.033),(.574,0,3.642,.025),(.657,0,3.662,.013),(.64,0,3.701,.003)])
    coil([(.102,-.007,3.785,.048),(.145,-.01,3.887,.056),(.219,-.013,3.874,.06),(.268,-.004,3.852,.039),(.327,-.014,3.851,.018)])
    coil([(.265,-.051,3.887,.016),(.321,-.049,3.945,.014),(.319,-.034,4.005,.009),(.35,-.03,4.021,.002)])
    coil([(.197,-.048,3.931,.02),(.221,-.055,3.997,.018),(.262,-.044,3.975,.007)])
    for side in (-1,1):
        coil([(.157,.025*side,3.753,.028),(.206,.057*side,3.681,.03),(.323,.102*side,3.636,.021)])
        coil([(.379,.0,3.78,.043),(.406,.056*side,3.711,.046),(.359,.155*side,3.634,.025)])
        coil([(.289,.034*side,3.864,.009),(.371,.067*side,3.817,.008),(.415,.047*side,3.861,.004),(.392,.027*side,3.852,.002)])
        ell(.226*sign,.051*side,3.898,.017,.016,.017,'bronze',8,6)
    for x,y,z in [(.098,-.058,3.787),(.157,-.047,3.941),(.425,-.068,3.749),(.115,-.043,4.079)]:
        coil([(x+.023*cos(t)*(1-t*.083),y,z+.023*sin(t)*(1-t*.083),.006)for t in np.arange(0,9,.63)],'patina',5,2)
    for j in range(14):
        x=.153+.021*j;z=3.694+.111*sin(j*.18)
        ell(x*sign,-.062,z,.022,.011,.014,'bronze',7,4)
def chain(a,b1,n):
    x,y=a;X,Y=b1;D=atan2(Y-y,X-x);l=hypot(Y-y,X-x)
    # Edges of the low enclosure use drooping, alternating oval links.
    with local(x,y,degrees(D)):
        for i in range(n):
            t=(i+.5)/n;z=1.213-.292*(1-(2*t-1)**2)
            angle=atan2(1.168*(2*t-1),l);r=l/n*.668/max(cos(angle),.25)
            A=.775 if i%2 else -.775
            pts=[]
            for j in range(11):
                u=r*cos(j*tau/10);v=.013*sin(j*tau/10)
                pts.append((t*l+u*cos(angle)-v*sin(angle)*cos(A),v*sin(A),z+u*sin(angle)+v*cos(angle)*cos(A)))
            pipe(pts,.0034,'aged',4)
def body(LAB):
    part(LAB,'赤子之钟 · 青铜钟体')
    # Keep the lip hollow and gently flare the bell at the foot.
    outline=[(.01,3.56),(.563,3.52),(.68,3.1),(.735,2.63),(.747,1.66),(.755,1.649),(.818,1.649),(.827,1.676),(.804,1.697),(.801,2.43),(.78,2.88),(.745,3.14),(.666,3.424),(.607,3.624),(.543,3.672),(.006,3.681)]
    revolve(0,0,outline,'patina',94)
    def rr(z):
        a,b1=next(((a,b1)for a,b1 in pairwise(outline[8:]) if a[1]<=z<=b1[1]),(outline[8],outline[9]))
        return a[0]+(z-a[1])*(b1[0]-a[0])/(b1[1]-a[1])
    def curve(a,z,e=.0):
        r=rr(z)+e
        return r*sin(a),-r*cos(a),z
    for z in [1.689,2.34,2.471,2.652,2.857,2.982,3.186,3.36,3.483,3.607]:
        q=.26 if 2.53<z<3.31 else 0.
        pipe([curve(a,z,.006)for a in np.linspace(q,tau-q,86)],.009 if z>2.5 else .013,'aged',6)
    for sign in (-1,1):
        pipe([curve(sign*.264,z,.005) for z in np.linspace(2.465,3.357,20)],.011,'aged',7)
    for j,C in enumerate('赤子之鐘'):
        z=3.208-.19*j
        label(C,0,-rr(z)-.016,z,.167,.169,'bellType','kai',.023)
    for s in [-1,1]:crown(s)
    cyl(0,.015,4.022,4.653,.069,'bronze',12)
    rod((0,-.119,4.061),(0,.118,4.061),.041,'bronze',13,caps=True)
    rod((-.145,.016,3.86),(.145,.016,3.86),.019,'aged',7)
    with zone(1,'卷草纹 · 花钉'):
        for z,n in [(3.422,19),(2.918,21),(2.409,23)]:
            for j in range(n):
                a=tau*j/n
                if z==2.918 and min(a,tau-a)<.32:continue
                for q in range(5):
                    theta=q*tau/5
                    pt=curve(a+.025*cos(theta),z+.021*sin(theta),.009)
                    ell(*pt,.014,.013,.014,'aged',6,4)
                ell(*curve(a,z,.016),.009,.009,.009,'bronze',6,4)
        for z in [2.744,3.085]:
            for j in range(18):
                a,b1=[.286+t*(tau-.572)/18 for t in (j,j+1)]
                ts=np.linspace(0,1,18)
                for sign in [-1,1]:
                    pipe([curve(a+(b1-a)*t,z+sign*.064*sin(pi*t),.009)for t in ts],.0063,'aged',5)
                    for side in [-1,1]:
                        pipe([curve((a+b1)/2+side*(.017+.048*cos(q)*exp(-q*.24)),z+sign*(.011+.029*sin(q)*exp(-q*.22)),.008) for q in np.linspace(0,6.3,13)],.005,'patina',5)
        # Tiny raised ridges suggest the unreadable lower inscription at distance.
        for j in range(-7,8):
            for k in range(8):
                x=j*.093;z=1.744+.071*k
                for p in range(3):
                    xx=x+.015*sin(1+4*j+2*k+p);zz=z+.012*p
                    rod(curve(xx-.013,zz,.002),curve(xx+.009,zz+.006,.003),.003,'aged',4)
    part(LAB,'赤子之钟 · 围链')
    posts=[(-.813,-.96),(.813,-.96),(.813,.977),(-.813,.977)]
    for x,y in posts:
        revolve(x,y,[(.237,.31),(.24,.333),(.143,.408),(.062,.431),(.036,.467),(.025,1.155),(.045,1.18),(.033,1.263)],'aged',20)
        ell(x,y,1.289,.054,.054,.059,'patina')
        for z in [.476,1.15,1.233]:cyl(x,y,z,z+.022,.049,'bronze',14)
    with zone(1):
        for a,b1 in pairwise(posts+posts[:1]):chain(a,b1,37 if a[1]==b1[1] else 45)
        for j in range(65):
            a=tau*j/65
            with local(3.955*cos(a),3.955*sin(a),degrees(a)+90):
                b(0,0,.311,.34,.257,.009,'bronze')
                for k in range(5):
                    t=k*tau/5
                    ell(.061*cos(t),.061*sin(t),.322,.041,.042,.015,'stone',7,4)
