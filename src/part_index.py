"""Triangle runs for the offline surface inspector. No collision surrogate.
Recompute the very same face order as web_model.split() and compare all three
positions of every triangle with the actual decoded web mesh. The hit map
does not rely on object names preserved by a glTF loader.
"""
from pathlib import Path
import io, json, struct, hashlib
from collections import defaultdict
import numpy as np
from web_model import ROOT, W, loadgeom, clip, xy, kind

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def build():
    p=W/'browser.glb'
    with p.open('rb') as f:
        magic,v,size,n,t=struct.unpack('<4s4I',f.read(20))
        assert (magic,v,size,t)==(b'glTF',2,p.stat().st_size,0x4e4f534a)
        gltf=json.loads(f.read(n));offset=f.tell()+8
    data=np.memmap(p,mode='r',offset=offset,dtype='u1')
    def arr(i):
        a=gltf['accessors'][i]
        v=gltf['bufferViews'][a['bufferView']]
        assert not v.get('byteStride')
        dtype={5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        components={'SCALAR':1,'VEC3':3}[a['type']]
        return np.ndarray((a['count'],components),dtype=dtype,buffer=data,
                          offset=a.get('byteOffset',0)+v.get('byteOffset',0))
    actual={}
    zones={}
    for node in gltf['nodes']:
        spec=node.get('extras',{})
        if spec.get('kind')!='architecture':continue
        z=int(spec['zone'])
        zones[z]=node['name'].split('  ',1)[-1]
        for prim in gltf['meshes'][node['mesh']]['primitives']:
            mat=gltf['materials'][prim['material']]['name']
            assert (z,mat) not in actual
            actual[z,mat]=(arr(prim['attributes']['POSITION']),arr(prim['indices']).reshape(-1,3))
    names=[];runs=defaultdict(list);count=defaultdict(int);labels=[]
    wnames={42:'北端低楼',43:'东侧方楼',45:'西侧方楼',53:'北侧白屋面',54:'南侧白屋面',55:'连廊北楼',58:'雨棚北楼',60:'南侧长楼',66:'入口塔与西翼'}
    for j,(col,mats,v,f,m,s) in enumerate(loadgeom(names)):
        assert len(names)==j+1
        k,name=names[j];z=int(col[:2])
        if z==14 and name.split(' · ')[-1].isdigit():
            num=int(name.split(' · ')[-1])
            name='西区 · '+wnames.get(num,'旧校舍')+'  W'+str(num)
        labels.append([name,z,k])
        f,m,_,_=clip(v,f,m,s)
        two=f[:,3]!=-1
        tris=np.vstack([f[:,:3],f[two][:,[0,2,3]]])
        keys=[kind(x)for x in mats]
        m=np.concatenate([m,m[two]])
        points=xy(v)
        for typ in sorted(set(keys)):
            choose=np.asarray([a==typ for a in keys])[m]
            if not choose.any():continue
            part=tris[choose]
            key=(z,typ);source,index=actual[key]
            start=count[key]
            end=start+len(part)
            assert np.array_equal(points[part],source[index[start:end]]),(j,k,z,typ,name)
            count[key]=end
            runs[str(z)+'/'+typ].append([end,j])
    assert set(count)==set(actual)
    assert all(count[t]==len(idx) for t,(_,idx)in actual.items())
    assert set(range(len(names)))=={i for row in runs.values()for _,i in row}
    result=dict(zones=zones,names=labels,runs=runs,faces=sum(count.values()))
    dst=W/'part-index.json'
    dst.write_text(json.dumps(result,ensure_ascii=False,separators=(',',':')),'utf8')
    receipt=dict(components=len(names),zones=len(zones),faces=result['faces'],corners=result['faces']*3,
         partitions=len(count),runs=sum(len(r)for r in runs.values()),mesh_sha256=sha(p),table_sha256=sha(dst),
         method='All corners compared in array order with decoded browser mesh, by zone, material and geometry group. No tree instances, city or render-only details. Heights are measured from the local model plane.')
    assert receipt['mesh_sha256']==json.loads((ROOT/'evidence/browser-pack.json').read_text('utf8'))['welded_sha256']
    (ROOT/'evidence/part-index.json').write_text(json.dumps(receipt,indent=1),'utf8')
    print(receipt)
if __name__=='__main__':build()
