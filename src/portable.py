"""Standard glTF 2.0 without optional extensions.

The HTML uses shared instance buffers for speed. Other editors receive the
same placements as ordinary nodes with shared meshes, byte-identical textures
and the same material indices. Validate the source arrays as part of unpacking.
"""
from pathlib import Path
import numpy as np, struct, gzip, json, hashlib
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
def standard():
    raw=gzip.decompress((ROOT/'work/model.glb.gz').read_bytes())
    magic,ver,total,ns,kind=struct.unpack_from('<4s4I',raw)
    assert magic==b'glTF' and ver==2 and total==len(raw) and kind==0x4e4f534a
    g=json.loads(raw[20:20+ns])
    nb,t=struct.unpack_from('<I4s',raw,20+ns)
    buf=memoryview(raw)[28+ns:]
    assert t==b'BIN\0' and len(buf)==nb and len(g['buffers'])==1
    ext='EXT_mesh_gpu_instancing'
    assert g.pop('extensionsUsed')==[ext]
    g.pop('extensionsRequired',None)
    nodes=g['nodes'];zones={n['extras']['zone']:i for i,n in enumerate(nodes) if 'extensions' not in n}
    views,acc=g['bufferViews'],g['accessors']
    remove=set();drop=set();n=0;qerr=0.;sites=[]
    def fetch(idx,cols):
        a=acc[idx];view=views[a['bufferView']]
        remove.add(idx);drop.add(a['bufferView'])
        assert a['componentType']==5126 and a['type']=='VEC'+str(cols)
        assert 'byteStride' not in view and view['byteLength']==a['count']*cols*4
        vec=np.frombuffer(buf,'<f4',count=a['count']*cols,offset=view.get('byteOffset',0)+a.get('byteOffset',0)).reshape((-1,cols))
        assert np.isfinite(vec).all()
        return vec.astype('f8')
    instances=[]
    for id,nd in enumerate(nodes.copy()):
        if 'extensions' not in nd:continue
        at=nd.pop('extensions')[ext]['attributes']
        p=fetch(at['TRANSLATION'],3);q=fetch(at['ROTATION'],4);s=fetch(at['SCALE'],3)
        assert len(p)==len(q)==len(s)==nd['extras']['number'] and s.min()>.0001
        qerr=max(qerr,np.max(np.abs(np.linalg.norm(q,axis=1)-1)))
        assert qerr<1e-5
        mesh=nd.pop('mesh')
        nd['children']=[]
        zone=nd['extras']['zone']
        g['scenes'][0]['nodes'].remove(id)
        nodes[zones[zone]].setdefault('children',[]).append(id)
        for j in range(len(p)):
            nd['children'].append(len(nodes));n+=1
            nodes.append({'name':nd['name']+' '+str(j+1).zfill(3),'mesh':mesh,'translation':p[j].round(6).tolist(),
            'rotation':(q[j]/np.linalg.norm(q[j])).round(9).tolist(),'scale':s[j].round(6).tolist()})
            sites.append([float(p[j][0]),float(-p[j][2]),float(p[j][1])])
        instances.append([nd['name'],len(p)])
    source=[v[1:4]for v in json.loads((ROOT/'work/campus.json').read_text('utf8'))['plants']if int(v[-1][:2])<=14]
    assert len(source)==n
    from scipy.spatial import cKDTree
    discrepancy=max(float(cKDTree(b).query(a)[0].max())for a,b in [(sites,source),(source,sites)])
    assert discrepancy<.0001
    def reindex(a,exclude):
        out=[];remap={}
        for old,v in enumerate(a):
            if old not in exclude:remap[old]=len(out);out.append(v)
        return out,remap
    g['accessors'],amap=reindex(acc,remove)
    g['bufferViews'],bmap=reindex(views,drop)
    binary=bytearray()
    for v in g['bufferViews']:
        offset=v.get('byteOffset',0)
        v['byteOffset']=len(binary)
        binary.extend(buf[offset:offset+v['byteLength']])
        binary.extend(bytes(-len(binary)%4))
    for i in [*g['images'],*g['accessors']]:i['bufferView']=bmap[i['bufferView']]
    for m in g['meshes']:
        for p in m['primitives']:
            if 'indices' in p:p['indices']=amap[p['indices']]
            p['attributes']={k:amap[v] for k,v in p['attributes'].items()}
    g['buffers'][0]['byteLength']=len(binary)
    g['asset']['generator']='杭州二中 · 滨江校区 / portable.py'
    g['scenes'][0]['extras']={'unit':'metre','east':'+X','north':'-Z','up':'+Y','origin_wgs84':[120.1332,30.1786]}
    header=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    output=ROOT/'model/HZ2_Binjiang.glb'
    output.parent.mkdir(exist_ok=True)
    target=output.with_suffix('.glb.part')
    with target.open('wb')as f:
        f.write(struct.pack('<4s4I',b'glTF',2,28+len(header)+len(binary),len(header),0x4e4f534a))
        f.write(header);f.write(struct.pack('<I4s',len(binary),b'BIN\0'));f.write(binary)
    target.replace(output)
    summary={'standard_GLTF':'2.0','optional_extensions':[],'zones':len(zones),'nodes':len(nodes),'placements':n,'plant_groups':instances,
             'max_quaternion_error':qerr,'max_source_position_error_m':discrepancy,'embedded_in_preview_SHA256':hashlib.sha256(raw).hexdigest(),
             'standard_GLB_SHA256':hashlib.sha256(output.read_bytes()).hexdigest()}
    (ROOT/'evidence/instancing.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
    print('Portable GLB',n,'placements, max diff',round(discrepancy,8),output.stat().st_size)
if __name__=='__main__':standard()
