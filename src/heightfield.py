"""Vertical surface visibility for the winter shaders. No terrain imagery.
World grid origin south-west, 12.5 cm samples, height in millimetres; 0 = clear.
"""
from pathlib import Path
import numpy as np,sys,json,hashlib,time
from PIL import Image
R=Path(__file__).resolve().parents[1]
W=R/'work'
sys.path.insert(0,str(W/'geo_deps'))
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
def groups():
    return json.loads((W/'campus.json').read_text('utf8'))['groups']
def triangles(g,v,f):
    tri=f[:,:3]
    quads=f[f[:,3]>=0]
    return np.vstack([tri,quads[:,[0,2,3]]]).astype('i4')
def mesh_scene(limit=15):
    v=[];f=[];offset=0
    with np.load(W/'campus.npz') as z:
        for g in groups():
            if int(g['col'][:2])>limit:continue
            k=g['key']
            p=z[k+'v'];fs=triangles(g,p,z[k+'f'])
            if not len(p):continue
            v.append(p);f.append(fs+offset);offset+=len(p)
    scene=EmbreeScene();t=TriangleMesh(scene,np.vstack(v).astype('f4'),np.vstack(f).astype('i4'))
    return scene,t,sum(map(len,f))
def sky():
    start=time.time()
    s,t,n=mesh_scene()
    ox,oy=-208.,-32.;dx=.125;nx,ny=3584,2304
    a=np.zeros((ny,nx),'u2')
    for j in range(0,ny,64):
        y2=min(ny,j+64)
        pts=np.empty((y2-j,nx,3),'f4')
        pts[:,:,0]=ox+(np.arange(nx)[None,:]+.5)*dx
        pts[:,:,1]=oy+(np.arange(j,y2)[:,None]+.5)*dx
        pts[:,:,2]=81.
        p=pts.reshape(-1,3)
        d=np.zeros_like(p);d[:,2]=-1.
        h=81.-s.run(p,d,query='DISTANCE')
        a[j:y2]=(1000.*h.clip(0,65.)).round().astype('u2').reshape(y2-j,nx)
    dst=R/'assets/snow_height.png'
    Image.fromarray(a[::-1]).save(dst,optimize=True)
    rep=dict(bounds_xy_m=[ox,oy,ox+dx*nx,oy+dx*ny],pixel_m=dx,unit='mm',ray_count=int(a.size),triangles=n,maximum=int(a.max()),exposed=float((a<310).mean().round(5)),sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),method='Vertical visibility on the exterior meshes without foliage. Used as a shelter mask for winter materials. Heights are relative to the model datum.')
    print(rep,'seconds',round(time.time()-start,2))
    assert 44000<rep['maximum']<59000
    (R/'evidence/snow-field.json').write_text(json.dumps(rep,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':sky()
