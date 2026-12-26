"""Quick ray-traced geometry overlay for photographic alignment. No texture/photos are loaded."""
from pathlib import Path
import math,sys,numpy as np,json
from PIL import Image
from palette import P
from fit_entry import pose as orientation, views, aligned
root=Path(__file__).resolve().parents[1]
w=root/'work'
sys.path.insert(0,str(w/'geo_deps'))
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
def prepare(dbname='campus'):
    meta=json.loads((w/(dbname+'.json')).read_text('utf8'))
    raw=np.load(w/(dbname+'.npz'))
    v=[];f=[];c=[];o=0
    for g in meta['groups']:
        if int(g['col'][:2])not in [1,2,3,4,10,11,15,16]:continue
        k=g['key']
        vv=raw[k+'v'];ff=raw[k+'f'];m=raw[k+'m']
        ix=ff[:,3]>=0
        tri=np.vstack([ff[:,:3],ff[ix][:,[0,2,3]]])+o
        rows=np.array([list(bytes.fromhex(P[j][0]))for j in g['mats']],'f4')[np.r_[m,m[ix]]]
        v.append(vv);f.append(tri);c.append(rows);o+=len(vv)
    V,F,C=np.vstack(v),np.vstack(f),np.vstack(c)
    raw.close()
    T=V[F];N=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    N/=np.maximum(1e-7,np.linalg.norm(N,axis=1,keepdims=True))
    scene=EmbreeScene();geo=TriangleMesh(scene,V.astype('f4'),F.astype('i4'))
    return geo,scene,C,N
def trace(obj,par,size=1280,h=960):
    geo,scene,C,N=obj
    x,y,z,az,el,roll,f,sx,sy=par
    mat=orientation(az,el,roll)
    output=np.zeros((h,size,3),'uint8')
    for y0 in range(0,h,144):
        y1=min(y0+144,h)
        b,u=np.meshgrid(np.arange(y0,y1),np.arange(size),indexing='ij')
        dirs=np.stack(((u+.5)-size/2-sx,h/2+sy-(b+.5),np.full_like(u,-f,dtype=float)),axis=-1).reshape(-1,3)@mat.T
        D=np.ascontiguousarray(dirs,dtype=np.float32)
        O=np.tile(np.array([x,y,z],'f4'),(len(D),1))
        hit=scene.run(O,D).astype('int32')
        n=N[hit]
        rgb=C[hit]*np.clip(.65+.18*abs(n[:,2:3])+.34*abs(n@np.array([-.6,-.6,.55]))[:,None],.44,1.3)
        rgb[hit<0]=[163,205,229]
        output[y0:y1]=np.clip(rgb,0,255).astype('uint8').reshape((y1-y0,size,3))
    return Image.fromarray(output)
if __name__=='__main__':
    tag=sys.argv[1] if len(sys.argv)>1 else 'campus'
    obj=prepare(tag)
    for j,(cam,v) in enumerate(zip(aligned(),views)):
        trace(obj,cam,v['w'],v['h']).save(w/('pose-'+str(j)+'.png'))
