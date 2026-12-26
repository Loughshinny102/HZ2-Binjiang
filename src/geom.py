"""Campus model in metres, Z up. Shared geometry for the editable scene and the browser model."""
from math import *
from contextlib import contextmanager
from pathlib import Path
import shapely as sh
from shapely.geometry import Polygon,MultiPolygon,LineString,Point,box as rect
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from collections import defaultdict
from itertools import pairwise
import numpy as np
import json, random as rand, time
ROOT=Path(__file__).resolve().parents[1]
facing=(0.,0.,0.,1.,0.)
GROUPS=defaultdict(lambda:[[],[],[],[]])
UVSETS=defaultdict(list)
def mapped_mesh(v,f,m,sm,uv):
    assert len(v)==len(uv)
    UVSETS[current].extend(uv)
    mesh(v,f,m,sm)
PLANTS=[];LABELS=[];CAMERAS=[]
current=('A','test',0,0.)
def part(col,name,lod=0,bevel=0):
    global current
    current=(col,name,lod,bevel)
def detail(lod=1):
    global current
    current=(*current[:2],lod,current[3])
@contextmanager
def zone(lod=None,suffix=None,bev=None):
    global current
    was=current
    part(was[0],was[1]+(' · '+suffix if suffix else ''),lod if lod!=None else was[2],bev if bev!=None else was[3])
    try:yield
    finally:current=was
def xf(x,y,z=0):
    a,b,h,c,s=facing
    return (a+x*c-y*s,b+x*s+y*c,z+h)
@contextmanager
def local(x=0,y=0,theta=0,z=0):
    global facing
    old=facing; a,b,h=xf(x,y,z)
    t=radians(theta)+atan2(old[4],old[3])
    facing=(a,b,h,cos(t),sin(t))
    try:yield
    finally:facing=old
def segment(p,q,z=0):return local(*p,degrees(atan2(q[1]-p[1],q[0]-p[0])),z)
def mesh(v,f,m,sm=False):
    a,b,c,d=GROUPS[current]
    offset=len(a);tx,ty,h,co,si=facing
    if facing==(0.,0.,0.,1.,0.):a.extend(v)
    else:a.extend((tx+x*co-y*si,ty+x*si+y*co,h+z) for x,y,z in v)
    b.extend(tuple(i+offset for i in face) for face in f)
    if isinstance(m,str):c.extend([m]*len(f))
    else:c.extend(m)
    if isinstance(sm,(bool,int)):d.extend([sm]*len(f))
    else:d.extend(sm)
def Q(p,q,r,s,m):mesh([p,q,r,s],[(0,1,2,3)],m)
def tri(p,q,r,m):mesh([p,q,r],[(0,1,2)],m)
BOXF=((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))
def B(x,X,y,Y,z,Z,m):
    if x>X:x,X=X,x
    if y>Y:y,Y=Y,y
    if z>Z:z,Z=Z,z
    if min(X-x,Y-y,Z-z)<.00001:return
    mesh([(x,y,z),(X,y,z),(X,Y,z),(x,Y,z),(x,y,Z),(X,y,Z),(X,Y,Z),(x,Y,Z)],BOXF,m)
def b(x,y,z,w,d,h,m):
    B(x-w/2,x+w/2,y-d/2,y+d/2,z-h/2,z+h/2,m)
def slab(x,y,z,w,d,m):Q((x-w/2,y-d/2,z),(x+w/2,y-d/2,z),(x+w/2,y+d/2,z),(x-w/2,y+d/2,z),m)
def strip(x,y,z,w,h,m):Q((x-w/2,y,z-h/2),(x+w/2,y,z-h/2),(x+w/2,y,z+h/2),(x-w/2,y,z+h/2),m)
def multi(poly):
    if poly.is_empty:return
    if poly.geom_type=='Polygon':
        if not poly.is_valid:
            yield from multi(poly.buffer(0))
        elif poly.area>1e-6:yield poly
    elif hasattr(poly,'geoms'):
        for g in poly.geoms:yield from multi(g)
def P(poly,m,z=0,h=0,side=None):
    if not hasattr(poly,'geom_type'):poly=Polygon(poly)
    for p in multi(poly):
        p=orient(p)
        vv=[];ids={};ff=[];mm=[]
        def idx(x,y,Z):
            k=(x,y,Z)
            if k not in ids:ids[k]=len(vv);vv.append(k)
            return ids[k]
        for t in sh.constrained_delaunay_triangles(p).geoms:
            pts=list(t.exterior.coords)[:-1]
            if not t.exterior.is_ccw:pts=pts[::-1]
            ff.append(tuple(idx(x,y,z+h) for x,y in pts));mm.append(m)
            if h:ff.append(tuple(idx(x,y,z) for x,y in pts[::-1]));mm.append(side or m)
        if h:
            for ring in (p.exterior,*p.interiors):
                for (x,y),(X,Y) in pairwise(ring.coords):
                    if x==X and y==Y:continue
                    ff.append((idx(x,y,z),idx(X,Y,z),idx(X,Y,z+h),idx(x,y,z+h)));mm.append(side or m)
        mesh(vv,ff,mm)
def ribbon(ps,w,z,m,loop=False):
    if loop:ps=list(ps)+[ps[0]]
    if len(ps)<2:return
    vv=[];ff=[];hw=w*.5
    for i,(x,y) in enumerate(ps):
        px,py=ps[i-1] if i else (ps[-2] if loop else ps[0])
        nx,ny=ps[i+1] if i+1<len(ps) else (ps[1] if loop else ps[-1])
        d=max(hypot(nx-px,ny-py),1e-7);ux=(ny-py)/d*hw;uy=(px-nx)/d*hw
        vv.extend([(x+ux,y+uy,z),(x-ux,y-uy,z)])
        if i:ff.append((2*i-2,2*i,2*i+1,2*i-1))
    mesh(vv,ff,m)
def ln(x,y,X,Y,w,z,m):ribbon([(x,y),(X,Y)],w,z,m)
def arc(x,y,rx,ry=None,a=0,t=360,n=48):
    if ry==None:ry=rx
    return [(x+rx*cos(radians(a+(t-a)*i/n)),y+ry*sin(radians(a+(t-a)*i/n))) for i in range(n+1)]
def cyl(x,y,z,Z,r,m,n=16,rt=None):
    if Z<=z:return
    if rt==None:rt=r
    pts=[(cos(t*tau/n),sin(t*tau/n)) for t in range(n)]
    v=[(x+r*u,y+r*w,z) for u,w in pts]+[(x+rt*u,y+rt*w,Z) for u,w in pts]
    f=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    for i in range(1,n-1):f.extend([(0,i+1,i),(n,n+i,n+i+1)])
    mesh(v,f,m,[1]*n+[0]*(len(f)-n))
def rod(p,q,r,m,n=7,rt=None,caps=False):
    if rt==None:rt=r
    x,y,z=p;X,Y,Z=q;dx,dy,dz=X-x,Y-y,Z-z;h=hypot(dx,dy);l=hypot(h,dz)
    if l<.00001:return
    if h<1e-7:ux,uy=1,0
    else:ux,uy=-dy/h,dx/h
    vx,vy,vz=-uy*dz/l,ux*dz/l,h/l
    v=[];f=[]
    for i in range(n):
        a=tau*i/n;ca,sa=cos(a),sin(a)
        ex,ey,ez=ux*ca+vx*sa,uy*ca+vy*sa,vz*sa
        v.extend([(x+ex*r,y+ey*r,z+ez*r),(X+ex*rt,Y+ey*rt,Z+ez*rt)])
        j=2*((i+1)%n)
        f.append((2*i,j,j+1,2*i+1))
    if caps:
        for i in range(1,n-1):f.extend([(0,2*i+2,2*i),(1,2*i+1,2*i+3)])
    mesh(v,f,m,[1]*n+[0]*(len(f)-n))
def pipe(path,r,m,n=7):
    for p,q in pairwise(path):rod(p,q,r,m,n)
def revolve(x,y,profile,m,n=32):
    vs=[];fs=[]
    for j,(r,z) in enumerate(profile):
        for i in range(n):
            a=tau*i/n
            vs.append((x+cos(a)*r,y+sin(a)*r,z))
            if j:
                a0=n*(j-1)+i;a1=n*(j-1)+(i+1)%n
                fs.append((a0,a1,a1+n,a0+n))
    mesh(vs,fs,m,True)
def ell(x,y,z,rx,ry,rz,m,n=12,h=7,func=None,smooth=True):
    vs=[];fs=[];ms=[]
    for j in range(h+1):
        t=pi*(j/h-.5)
        for i in range(1 if j in (0,h) else n):
            a=i*tau/n
            u,v,w=cos(t)*cos(a),cos(t)*sin(a),sin(t)
            if func:u,v,w=func(u,v,w)
            vs.append((x+rx*u,y+ry*v,z+rz*w))
    for j in range(h):
        for i in range(n):
            k=(i+1)%n;l=1+(j-1)*n
            if j==0:fs.append((0,1+k,1+i))
            elif j==h-1:fs.append((l+i,l+k,len(vs)-1))
            else:fs.append((l+i,l+k,l+k+n,l+i+n))
            if callable(m):ms.append(m(vs[fs[-1][0]]))
    mesh(vs,fs,ms if ms else m,smooth)
def ringwall(x,y,r,a,e,z,Z,m,n=28):
    p=arc(x,y,r,r,a,e,n);v=[];f=[]
    for i,(u,w) in enumerate(p):
        v.extend([(u,w,z),(u,w,Z)])
        if i:f.append((i*2-2,i*2,i*2+1,i*2-1))
    mesh(v,f,m,True)
def rock(x,y,z,rx,ry,rz,m,seed=7,f=.14,n=14,h=9,smooth=False):
    p=seed*1.321
    def distort(u,v,w):
        k=1+f*(.51*sin(u*5+v*3+p)*sin(v*6+w*5)+.29*cos(w*8-p+2*u)+.32*sin(9*u-3*w+p)+.09*cos(17*w+7*u+p))
        t=lambda a:copysign(abs(a)**.84,a)
        return k*t(u)+w*.1,k*t(v)-.14*w,k*t(w)+.06*u-.13*v
    ell(x,y,z,rx,ry,rz,m,n,h,distort,smooth)
def plant(typ,x,y,h,w=None,z=0,seed=None,angle=None,group=None):
    if w==None:w=h*.82
    if seed==None:seed=rand.randrange(1<<28)
    if angle==None:angle=rand.uniform(0,tau)
    PLANTS.append([typ,*(round(float(v),4) for v in xf(x,y,z)),round(h,4),round(w,4),angle,seed,group or current[0]])
def label(text,x,y,z,w,h,m='ink',font='kai',depth=.034,flat=False):
    LABELS.append([text,*xf(x,y,z),atan2(facing[4],facing[3]),w,h,m,font,depth,flat,current[0]])
def camera(key,title,xyz,look,lens=35,shift=0,sun='sky',rot=0,ev=0,focus=0,ortho=0):
    CAMERAS.append(dict(key=key,title=title,pos=xyz,look=look,lens=lens,shift=shift,sun=sun,rot=rot,ev=ev,focus=focus,ortho=ortho))
def save(tag='campus'):
    fmeta=[];data={};total=0
    allm=set()
    for j,((col,name,level,bev),(v,f,m,sm)) in enumerate(GROUPS.items()):
        if not f: continue
        if not (len(f)==len(m)==len(sm)):raise ValueError([name,len(f),len(m),len(sm)])
        mlist=list(dict.fromkeys(m));allm.update(mlist);dct={k:i for i,k in enumerate(mlist)}
        mi=np.fromiter((dct[k] for k in m),dtype='u2')
        va=np.array(v,dtype='<f4')
        assert np.isfinite(va).all()
        fa=np.array([t if len(t)==4 else (*t,-1) for t in f],dtype='<i4')
        assert np.max(fa)<len(va)
        total+=len(fa)
        prefix='g%03d_'%j
        data.update({prefix+'v':va,prefix+'f':fa,prefix+'m':mi,prefix+'s':np.array(sm,'u1')})
        if (col,name,level,bev) in UVSETS:
            coord=UVSETS[(col,name,level,bev)]
            assert len(coord)==len(v)
            data[prefix+'uv']=np.asarray(coord,dtype='<f4')
        fmeta.append(dict(key=prefix,col=col,name=name,lod=level,bevel=bev,mats=mlist,faces=len(f)))
    W=ROOT/'work'
    (W/(tag+'.json')).write_text(json.dumps(dict(groups=fmeta,plants=PLANTS,labels=LABELS,cameras=CAMERAS,materials=sorted(allm)),ensure_ascii=False),'utf8')
    np.savez(W/(tag+'.npz'),**data)
    print('mesh groups',len(fmeta),'faces',total,'plants',len(PLANTS),'materials',len(allm),flush=True)
