"""Procedural cut-out shoots for the real-time model. The textures contain no photos."""
import math,random
import numpy as np,cv2
from PIL import Image
from palette import color
from math import sin,cos
def sprigs():
    # 4 procedural canopy/shrub silhouettes with bent stems, twigs and leaves.
    size=512;im=np.zeros((size*2,size*2,4),np.uint8)
    r=random.Random(513);U=r.uniform
    def leaf(im,x,y,a,length,w,c):
        p=[]
        for t in [-1,-.83,-.52,0,.43,.88,1,.76,.36,0,-.4,-.82]:
            q=t*length*.51;sg=1 if len(p)<6 else -1
            d=(1-abs(t)**1.9)**.75*sg*w*.515
            p.append([round(x+q*cos(a)+d*sin(a)),round(y+q*sin(a)-d*cos(a))])
        cv2.fillConvexPoly(im,np.array(p,'i4'),c)
    for row in range(2):
        for col in range(2):
            tex=np.zeros((size,size,4),'u1')
            # Model an irregular cloud, denser at its foot.
            tips=[]
            for i in range(11):
                t=i/10;dx=U(-25,27)
                endpoint=np.array([56.+397*t+dx,24.+246*(2*t-1.05)**2+U(-10,107)])
                base=np.array([254,448.])
                if i==0 or i==10:base[1]-=78
                prev=base
                for j in range(1,8):
                    f=j/7;v=endpoint*f+base*(1-f)
                    v[0]+=math.sin(f*math.pi)*dx
                    cv2.line(tex,tuple(np.int32(prev)),tuple(np.int32(v)),(107,100,79,255),max(2,6-j))
                    prev=v
                    for side in [-1,1]:
                        u=v+np.array([U(29,72)*side,-U(12,52)])*(1.31-.726*f)
                        cv2.line(tex,tuple(np.int32(v)),tuple(np.int32(u)),(129,125,96,255),2)
                        tips.append((u,math.atan2(u[1]-v[1],u[0]-v[0])))
            tips.sort(key=lambda t:-t[0][1]+U(-70,70))
            for (x,y),ang in tips:
                power=U(.79,1.)*(1.1-.27*y/size)
                for k in range(10 if row==0 else 7):
                    q=U(-2.669,2.669);a=ang+q
                    l=U(18,37) if row==0 else U(29,49)
                    c=min(255,max(46,round(253*power*U(.77,1.176))))
                    px=x+cos(a)*l*.379+U(-12,12);py=y+sin(a)*l*.421+U(-11,11)
                    leaf(tex,px,py,a+U(-.6,.6),l,l*U(.36,.709),(c,c,max(0,int(c*.94)),255))
            # Color-dilate the cutout under antialiased edges without changing coverage.
            colorpad=cv2.dilate(tex[:,:,:3],np.ones((7,7),'u1'))
            sel=tex[:,:,3]==0
            tex[sel,:3]=np.maximum(140,colorpad[sel])
            tex[:8,:,3]=0;tex[-8:,:,3]=0;tex[:,:8,3]=0;tex[:,-8:,3]=0
            im[row*size:(row+1)*size,col*size:(col+1)*size]=tex
    return Image.fromarray(im)
def norm(v):
    return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-7)
def cluster(t,km,verts,faces,mat):
    if t=='palm':return None
    rng=np.random.default_rng(8742+sum(map(ord,t)))
    # Sample on the outside of the opaque proxy, aligning the vertex normals to the crown.
    sel=np.array([k.startswith(('leaf','willow','ever','petal')) for k in km])[mat]
    if not sel.any():return None
    f=faces[sel];km=np.array(km)[mat[sel]]
    A,B,C=[verts[f[:,j]] for j in range(3)]
    D=verts[np.where(f[:,3]<0,f[:,0],f[:,3])]
    w=np.cross(B-A,C-A)+np.cross(C-A,D-A)
    area=np.linalg.norm(w,axis=1)
    big=t.startswith('cam') or t in ['platanus','orange','oak','cherry','willow','bamboo','conifer']
    n=314 if big else (47 if t=='flowers' else 56)
    id=rng.choice(len(f),size=n,replace=True,p=area/area.sum())
    u=rng.random((n,1));v=rng.random((n,1))
    p=((1-u)*A[id]+B[id]*u)*(1-v)+((1-u)*D[id]+C[id]*u)*v
    axis=norm(w[id])
    scale=rng.uniform(.154,.285,(n,1)) if big else rng.uniform(.324,.526,(n,1))
    tangent=norm(np.cross(axis,rng.normal(0,1,(n,3))))
    normal=norm(axis*.774+tangent*rng.uniform(-.975,1.08,(n,1)))
    side=norm(np.cross(normal,rng.normal(0,1,(n,3))))
    up=norm(np.cross(normal,side))
    dx=side*scale*.57
    dy=up*scale*.59
    q=p+axis*scale*.063
    V=np.stack([q-dx-dy,q+dx-dy,q+dx+dy,q-dx+dy],1)
    norms=norm(.82*axis[:,None,:]+.18*normal[:,None,:]+2*(V-q[:,None,:]))
    # Rotate the foliage texture while avoiding bleeding between tiles.
    tid=rng.integers(0,2,n)+2*int(not big)
    uv=(np.array([[.014,.985],[.985,.985],[.985,.014],[.014,.014]])[None,:,:]+np.stack([tid%2,tid//2],1)[:,None,:])*.5
    tint=np.array([color(k) for k in km])[id].astype('f4')
    # Vary hue, sun-facing tips and the small sprigs hiding the proxy.
    tint=tint*.88+.12*colorbase(t)
    gain=rng.uniform(1.08,1.78,(n,1))
    tint*=gain*(.53+.56*p[:,2,None]+.13*axis[:,2,None])
    tint=tint[:,None,:]*np.array([.74,.81,1.21,1.13])[None,:,None]
    rgb=np.uint8(np.clip(tint*255+.5,0,255)).reshape(-1,3)
    rgba=np.column_stack([rgb,np.full(len(rgb),255,'u1')])
    indices=(np.arange(n)[:,None,None]*4+np.array([[0,1,2],[2,3,0]])[None,:,:])
    return tuple(a.reshape(-1,3).astype('f4') for a in (V,norms))+(rgba,uv.reshape(-1,2).astype('f4'),indices.reshape(-1,3).astype('i4'))
def colorbase(t):
    return np.array(color('leaf' if t not in ['cherry','flowers'] else 'petal2'),'f4')
def leaves_map():
    # A small seamless, mipmapped density texture on the interior hull.
    rng=np.random.default_rng(407)
    n=512;noise=np.zeros((n,n),'f4')
    for size,amp in [(7,.075),(19,.071),(36,.085),(67,.066),(128,.062),(256,.065),(512,.051)]:
        a=rng.standard_normal((size,size)).astype('f4')
        ax=(np.arange(n,dtype='f4')+.5)*size/n
        xx,yy=np.meshgrid(ax,ax)
        noise+=amp*cv2.remap(a,xx,yy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
    c=np.uint8(np.clip(219+noise*257.,82,255))
    return Image.fromarray(c).convert('RGB')

