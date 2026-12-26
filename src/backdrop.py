"""Off-campus context for the viewer. Compact an optional derived layer from
the master meshes. All coordinates are local metres. Colours refer to the same
palette used by the Cycles build. The ground under the 3D campus is retained.
"""
import sys,gzip,struct,hashlib,json,math
import numpy as np,cv2
from pathlib import Path
from palette import P
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'work'
def pack():
    blob=bytearray()
    names=[]
    chunks=[]
    def encode(arr):
        delta=np.diff(arr.astype('<i4').reshape(-1),prepend=np.int32(0)).astype('<i4')
        blob.extend(delta.view('u1').reshape(-1,4).T.tobytes())
    def append(name,v,f,m,scale):
        mask=f[:,3]>=0
        faces=np.vstack([f[:,:3],f[mask][:,[0,2,3]]])
        mat=np.r_[m,m[mask]]
        if len(faces)==0:return
        # Preserve the topology and decimetre detail at the river, millimetre detail close up.
        p=np.rint(v[:,[0,2,1]]/scale*np.array([1,1,-1])[None,:]).astype('i4')
        chunks.append(dict(group=name,n=len(p),f=len(faces),scale=scale))
        encode(p.T);encode(faces)
        blob.extend(mat.astype('u1').tobytes())
    meta=json.loads((W/'campus.json').read_text('utf8'))
    with np.load(W/'campus.npz')as z:
        for group in meta['groups']:
            zone=int(group['col'][:2])
            if zone<15:continue
            if '山脚 · 林冠' in group['name']:continue
            k=group['key'];v=z[k+'v'];f=z[k+'f'];mat=z[k+'m']
            ids=[]
            for value in group['mats']:
                if value not in names:names.append(value)
                ids.append(names.index(value))
            m=np.int32(ids)[mat]
            if zone>16:
                active=((v[:,0]-36.)**2+(v[:,1]-108.)**2<5535**2)[f[:,:3]].any(axis=1)
                f=f[active];m=m[active]
                if not len(m):continue
                valid=f>=0
                vertex_ids=f[valid].ravel()
                vr,ix=np.unique(vertex_ids,return_inverse=True);v=v[vr];f[valid]=ix.reshape(-1)
            scale=.001 if zone<=16 else .01 if '塔' in group['name']or '桥' in group['name'] else .05
            append(zone,v,f,m,scale)
    assert len(names)<256
    trees=[]
    for t,x,y,z,h,w,ang,seed,col in meta['plants']:
        if int(col[:2])<15:continue
        if (x-60)**2+(y-110)**2>1340**2:continue
        kind=0 if t in ('privet','hedge','boxwood','redtip') else 1 if t=='conifer' else 2 if t=='grove' else 3
        trees.append([round(x,2),round(z,2),round(-y,2),round(h,2),round(w,2),round(ang,3),kind,int(seed%1024)])
    info=dict(parts=chunks,palette=[[q,P[q][0]]for q in names],treeCount=len(trees),length=len(blob))
    data=json.dumps([info,trees],separators=(',',':'),ensure_ascii=True).encode()
    blob2=struct.pack('<I',len(data))+data+blob
    output=gzip.compress(blob2,compresslevel=7,mtime=0)
    (W/'city.bin.gz').write_bytes(output)
    info=dict(parts=len(chunks),triangles=sum(p['f']for p in chunks),vertices=sum(p['n']for p in chunks),trees=len(trees),materials=len(names),bytes=len(output),sha256=hashlib.sha256(output).hexdigest())
    print(info)
    (ROOT/'evidence/backdrop.json').write_text(json.dumps(info,indent=1),'utf8')
def skies():
    cv2.setNumThreads(3)
    for j,name in enumerate(('kloofendal_48d_partly_cloudy_puresky','qwantani_late_afternoon_puresky','qwantani_sunset_puresky','qwantani_dusk_2_puresky')):
        f=ROOT/'assets/light'/(name+'.hdr')
        tex=cv2.imdecode(np.fromfile(f,'u1'),cv2.IMREAD_UNCHANGED)[:,:,:3]
        h,w,_=tex.shape
        t=cv2.resize(tex[:h//2],(2560,640),interpolation=cv2.INTER_AREA)[:,:,::-1]
        # Store an LDR upper hemisphere with a broad highlight shoulder. The
        # solar disc for arbitrary dates is supplied in the fragment shader.
        exposure=[1.34,1.31,1.03,.38][j]
        l=np.maximum(t*exposure,0.)
        gray=l.mean(axis=2,keepdims=True)
        l=np.maximum(l+(l-gray)*[.176,.227,.119,.253][j],0.)
        l=np.clip((l*(2.51*l+.03))/(l*(2.43*l+.59)+.14),0.,1.)
        l=np.where(l<.0031308,l*12.92,1.055*np.power(l,1./2.4)-.055)
        rgb=np.clip(l*255.+.5,0.,255.).astype('u1')
        Image.fromarray(rgb).save(W/('hemi'+str(j)+'.jpg'),quality=90,subsampling=0,optimize=True)
if __name__=='__main__':
    pack();skies()

