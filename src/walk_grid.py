"""Extract a ground-only walking surface for the orbit viewer from the actual mesh.
Coordinates are in metre ENU. This is a visual navigation aid, never a routing
or accessibility survey. No indoor routes. Supplied buildings stay closed.
"""
from heightfield import *
from osmdata import campus
import math,cv2,gzip,struct
from shapely.geometry import Polygon,box,Point
from shapely.ops import unary_union
from scipy.ndimage import distance_transform_edt
cv2.setNumThreads(2)
dx=.125
xmin,ymin=-136.,-16.
w,h=3360,2048
read=lambda x:json.loads((R/x).read_text('utf8'))
def ij(x,y):
    return round((x-xmin)/dx-.5),round((y-ymin)/dx-.5)
def xy(i,j):return round(xmin+dx*(i+.5),4),round(ymin+dx*(j+.5),4)
def ring(cs):
    return np.asarray([ij(x,y)for x,y in cs],np.int32)
def mask(poly,grid,color):
    if poly.is_empty:return
    if poly.geom_type!='Polygon':
        for p in poly.geoms:mask(p,grid,color)
        return
    cv2.fillPoly(grid,[ring(poly.exterior.coords)]+[ring(r.coords) for r in poly.interiors],color)
def files():
    return read('work/campus.json'),np.load(W/'campus.npz')
def projected_cuts(v0,f,planes,out):
    # Horizontal cross sections block even paper-thin fences or glass.
    v=v0[f]
    mi=v[:,:,2].min(1);ma=v[:,:,2].max(1)
    for z,dst in zip(planes,out):
        p=v[(mi<z)&(ma>=z)]
        if not len(p):continue
        ends=np.zeros((len(p),2,2),'f4')
        for k,l in [(0,1),(1,2),(2,0)]:
            a=p[:,k];b=p[:,l]
            for d,q in enumerate([(a[:,2]<z)&(b[:,2]>=z),(a[:,2]>=z)&(b[:,2]<z)]):
                if not np.any(q):continue
                r=(z-a[q,2])/(b[q,2]-a[q,2])
                ends[q,d]=a[q,:2]+(b[q,:2]-a[q,:2])*r[:,None]
        lines=np.rint((ends-np.array([xmin,ymin]))/dx-.5).astype('i4')
        cv2.polylines(dst,list(lines),False,1,thickness=1)
def layers(data):
    db,z=data
    vs=[];fs=[];off=0
    barrier=np.zeros((h,w),'u1')
    water_lake=np.zeros_like(barrier)
    planes=[.481,.91,1.349,1.634,1.913,2.277,2.71]
    cuts=[np.zeros_like(barrier)for _ in planes]
    for g in db['groups']:
        zone=int(g['col'][:2]);key=g['key']
        if zone>15 or zone==14:continue
        name=g['name']
        if any(x in name for x in ['睡莲与荷花','草茎','草缝','散叶','垂柳长枝','交织藤叶']):continue
        v=z[key+'v'];f=z[key+'f']
        if v[:,2].min()>4.689:continue
        # Water features and the garden cannot be entered from the shore.
        for mat in ('water','lake'):
            if mat in g['mats']:
                pf=f[z[key+'m']==g['mats'].index(mat)]
                for face in pf:
                    a=v[face[face>=0],:2]
                    if np.ptp(a[:,0])>.001 and np.ptp(a[:,1])>.001:cv2.fillPoly(water_lake if mat=='lake' else barrier,[ring(a)],1)
        tri=triangles(g,v,f)
        heights=v[tri,2]
        filtered=tri[(heights.min(1)<=4.68)&(heights.max(1)>=-.33)]
        if not len(filtered):continue
        projected_cuts(v,filtered,planes,cuts)
        vs.append(v);fs.append(filtered+off);off+=len(v)
    print('ground triangles',sum(map(len,fs)),flush=True)
    sc=EmbreeScene();M=TriangleMesh(sc,np.vstack(vs).astype('f4'),np.vstack(fs).astype('i4'))
    vs.clear();fs.clear();z.close()
    ground=np.empty((h,w),'f4')
    for j in range(0,h,64):
        a=np.empty((64,w,3),'f4')
        a[:,:,0]=xmin+(np.arange(w)[None,:]+.5)*dx
        a[:,:,1]=ymin+(np.arange(j,j+64)[:,None]+.5)*dx
        a[:,:,2]=2.663
        p=a.reshape(-1,3);d=np.zeros_like(p);d[:,2]=-1.
        z0=2.663-sc.run(p,d,query='DISTANCE')
        ground[j:j+64]=z0.reshape(-1,w)
        p[:,2]=np.maximum(-.01,z0)+.072;d[:,2]=1
        ceiling=sc.run(p,d,query='DISTANCE')
        barrier[j:j+64]|=(ceiling<1.688).reshape(-1,w).astype('u1')
    ok=np.zeros_like(barrier)
    extent=unary_union([campus,box(-23.,-13.61,23.1,17.),
        Polygon([(188,217.2),(211.3,225.1),(222.6,205.08),(194.74,192.66)]),
        box(-24,-1.,48,5.06)])
    mask(extent,ok,1)
    # Remove steep drops and planes at waist to head height. A stair riser that
    # terminates near the walking surface is not interpreted as a wall.
    barrier|=(1-ok)
    # Ignore the water below the stone bridge. The surrounding riprap
    # and the opening underneath remain non-walkable.
    from jade import atBridge
    crossing=Polygon([atBridge(x,y)for x,y in [(-3.16,-.74),(-3.16,.74),(3.16,.74),(3.16,-.74)]])
    deck_region=np.zeros_like(barrier);mask(crossing,deck_region,1)
    barrier|=water_lake&((deck_region==0)|(ground<.372))

    barrier|=((ground<-.235)|(ground>1.819))
    for dz,q in zip(planes,cuts):
        barrier|=q*((ground<dz-.284)&(ground>dz-1.884))
    for axis in [0,1]:
        delta=np.abs(np.diff(ground,axis=axis))>.29
        if axis==0:barrier[1:]|=delta;barrier[:-1]|=delta
        else:barrier[:,1:]|=delta;barrier[:,:-1]|=delta
    plants=np.zeros_like(barrier)
    for typ,x,y,z,ht,width,ang,seed,group in db['plants']:
        if int(group[:2])>13 or z>1.48 or ht<.83:continue
        rad=max(.102,min(.5,.021*width+.05)) if ht>3.1 else min(.921,.292*width)
        if typ in ['tulip','grass','twig','flowers','fern','bellflowers']:continue
        cv2.circle(plants,ij(x,y),max(1,round(rad/dx)),1,-1)
    return barrier,plants,ground
def solve(barrier,plants,ground,export=True):
    hard=cv2.dilate(barrier,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    block=hard|cv2.dilate(plants,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
    n,ids,stats,c=cv2.connectedComponentsWithStats(1-block,connectivity=4)
    names=read('assets/panorama.json')
    cams={x['key']:x['pos']for x in read('assets/cameras.json')['cameras']}
    order=np.r_[0,np.argsort(-stats[1:,4])+1]
    print('Free area m2',round((1-block).sum()*dx*dx),'components',n,[(i.item(),round(stats[i,4]*dx*dx,1)) for i in order[1:9]])
    majority=order[1]
    safe=(ids==majority)


    q=np.where(safe,np.round((ground.clip(-1.,3.)+.25)*100).clip(1,254),0).astype('u1')
    depth=cv2.distanceTransform(safe.astype('u1'),cv2.DIST_L2,3)
    def nearest(x,y):
        i,j=ij(x,y)
        r=152
        y0=max(0,j-r);x0=max(0,i-r)
        yy,xx=np.where(depth[y0:j+r,x0:i+r]>=3)
        if len(yy)==0:raise ValueError([x,y])
        yy+=y0;xx+=x0
        d=np.hypot(xx-i,yy-j)
        k=int(np.argmin(d))
        return xx[k],yy[k]
    starts=[];groups={}
    for v in names:
        key=v['key']
        if key=='skywalk':continue
        x,y,z=cams[key]
        if key=='corner':x,y=-5.39,66.45
        ii,jj=ij(x,y);i,j=(ii,jj) if key=='wisteria' and safe[jj,ii] else nearest(x,y)
        u,t=xy(i,j)
        row=dict(key=key,point=[u,t],ground=round(q[j,i]*.01-.25,3),yaw=v['yaw'],pitch=v['pitch'],title=v['title'],adjustment=round(math.hypot(u-x,t-y),3),component=int(ids[j,i]))
        starts.append(row)
        groups.setdefault(row['component'],[]).append(key)
        print(key, *row['point'],row['ground'],row['adjustment'],row['component'],int(ids[jj,ii]))
    print(groups)
    from jade import atBridge
    bridge=[q[ij(*atBridge(t))[1],ij(*atBridge(t))[0]].item()for t in np.arange(-4.5,4.51,.046)]
    assert min(bridge)>0,bridge
    assert len(starts)==25 and len(groups)==1
    assert max(k['adjustment'] for k in starts)<.55
    if not export:return
    debug=np.full((h,w,3),[31,33,36],'u1')
    debug[plants>0]=[22,93,29];debug[safe]=[110,125,222]
    debug[ids==majority]=[215,211,193]
    for k in starts:cv2.circle(debug,ij(*k['point']),8,(1,58,203),3)
    cv2.imencode('.png',debug[::-1])[1].tofile(W/'walk_debug.png')
    packed=gzip.compress(q.tobytes(),compresslevel=8,mtime=0)
    (W/'walk.bin.gz').write_bytes(packed)
    meta=dict(x0=xmin,y0=ymin,dx=dx,w=w,h=h,stops=starts,codes='0=blocked, 1-254=centimetres above -0.25m',active=int(safe.sum()),main=int((ids==majority).sum()),groups=groups,sha256=hashlib.sha256(packed).hexdigest())
    (R/'evidence/walk-grid.json').write_text(json.dumps(meta,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
    if 'cached' in sys.argv:
        a=np.load(W/'walk_cache.npz');layers0=[a['arr_'+str(j)]for j in range(3)]
    else:
        layers0=layers(files());np.savez(W/'walk_cache.npz',*layers0)
    solve(*layers0)
