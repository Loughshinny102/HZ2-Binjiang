"""Gate metalwork. Drawn in a vertical plane with a dry-brushed edge, as in
the CC0 February 2025 photograph. Sub-centimetre bars are visual estimates.
"""
from geom import *

def strip(p,y,w,deep,m='iron'):
    P0=np.asarray(p,dtype=float)
    d=np.diff(P0,axis=0)
    lens=np.linalg.norm(d,axis=1)
    if np.any(lens<.00001):
        P0=P0[np.r_[True,lens>.00001]]
        if len(P0)<2:return
        d=np.diff(P0,axis=0)
    n=np.stack((-d[:,1],d[:,0]),axis=1)
    n/=np.linalg.norm(n,axis=1)[:,None]
    off=n[:-1]+n[1:]
    off/=np.maximum(.61,(off*n[:-1]).sum(axis=1))[:,None]
    norm=np.vstack((n[0],off,n[-1]))*w/2
    vs=[];fs=[]
    for i,(a,b) in enumerate(zip(P0-norm,P0+norm)):
        vs.extend([(a[0],y-deep/2,a[1]),(b[0],y-deep/2,b[1]),(b[0],y+deep/2,b[1]),(a[0],y+deep/2,a[1])])
        if i:
            for k in range(4):
                r=(i-1)*4+k;s=(i-1)*4+(k+1)%4
                fs.append((r,r+4,s+4,s))
    last=len(vs)-4
    fs.extend([(0,1,2,3),(last,last+3,last+2,last+1)])
    mesh(vs,fs,m)

def fret(path,y,n):
    loop=[(0,.18),(.16,.18),(.16,.86),(.86,.86),(.86,.398),(.49,.398),(.49,.576),(.675,.576)]
    for k in range(n):
        strip([path((k+x)/n,z) for x,z in loop],y,.0112,.018,'gun')
        strip([path((k+x)/n,z)for x,z in [(.36,.673),(.36,.18),(1.,.18)]],y,.0112,.018,'gun')

def flower(cx,cz,r,y):
    strip(arc(cx,cz,r,r,0,360,23),y,.01,.021)
    for k in range(5):
        a0=k*tau/5
        def petal(t):
            a=a0+.63*t+.18*sin(3*t);q=r*(.14+.87*t**1.8)
            return cx+cos(a)*q,cz+sin(a)*q
        strip([petal(t)for t in np.linspace(0,1,7)],y,.012,.017,'gun')
    ell(cx,y-.017,cz,.021,.013,.021,'gun',7,4)
def curl(x,z,angle,w,h,y,reverse=False):
    pts=[]
    for t in np.linspace(.0,1.,21):
        a=tau*1.304*t-.26
        u=w*(1-.836*t)*cos(a)*(-1 if reverse else 1)
        v=h*(1-.836*t)*sin(a)
        pts.append((x+cos(angle)*u-sin(angle)*v,z+sin(angle)*u+cos(angle)*v))
    strip(pts,y,.0123,.021,'iron')
    ell(pts[-1][0],y,pts[-1][1],.014,.013,.014,'gun',7,4)

def iron_rail(x0,x1,height,y,short):
    length=abs(x1-x0)
    def x(t):return x0+(x1-x0)*t
    for dz,th in [(0,.038),(-.129,.025),(-.338,.029)]:
        strip([(x(t),height(t)+dz)for t in np.linspace(0,1,55)],y,th,.075)
    # Open fret, with the masonry visible behind the pattern.
    with zone(1,'回纹与团花',0):
        n=round(length/.112)
        fret(lambda t,k:(x(t),height(t)-.13+.123*k),y-.02,n)
        for t in np.linspace(.06,.94,round(length/.297)):
            flower(x(t),height(t)-.231,.095,y)
        for i in [0,1]:
            k=x(i)
            b(k,y,height(i)-.91,.044,.085,1.82,'iron')
            q=1 if (x(1)>x(0))==(i==0) else -1
            fret(lambda t,u:(k+q*(.016+u*.104),height(i)-.123-t*1.62),y-.025,15)
        for t in np.linspace(.12,.87,round(length/.61)):
            zz=height(t)+.052
            curl(x(t)-.052,zz,.48,.115,.088,y)
            curl(x(t)+.056,zz,-.48,.115,.088,y,True)
    count=round(length/.151) if short else 32
    for k in range(1,count):
        t=k/count;top=height(t)-.33
        xx=x(t);low=1.69 if short else .153
        b(xx,y,(top+low)/2,.027,.047,top-low,'iron')
    with zone(1,'回纹与团花',0):
        for sy in ((1,) if short else (-1,)):
            for j in range(20):
                u=7.2*sy-.062;z=.21+j*.128
                if j>17 and sy>0:continue
                fret(lambda t,k:(u+k*.12,z+t*.128),.566,1)
        for t in [.05,.95]:
            xx=x(t)
            for j in range(4):
                zz=1.84+j*.191
                curl(xx,zz,-1.48,.115,.103,y,reverse=bool(j%2))
def finials(s):
    with zone(1,'矛尖与花扣',0):
        for i in range(7):
            xx=s*(5.974+i*.178)
            for k,z in enumerate((.297,.775,1.493)):
                for q in (-1,1):
                    strip(arc(xx+q*.053,z,.039,.054,n=11),.89,.012,.017)
            for z in (.39,.632,.83,1.02,1.237,1.443,1.581,1.711):
                cyl(xx,.908,z,z+.036,.038,'iron',7)
            if i%2==0:
                revolve(xx,.911,[(.037,1.632),(.061,1.696),(.041,1.715),(.039,1.746),(.072,1.761),(.006,1.919)],'iron',7)
                for side in (1,-1):curl(xx+side*.068,1.732,.84*side,.056,.047,.894,side==1)
