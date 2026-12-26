"""Lossless packing for the self-contained browser model. This is separate from
the unrestricted glTF export. Faces, winding, texture names, UV and vertex values
must survive bit-for-bit. Coalesce identical corners, including all attributes,
and use a reversible byte shuffle for the embedded gzip stream.
"""
from pathlib import Path
import numpy as np,json,struct,gzip,zlib,hashlib,time,sys
ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'work'
sig=struct.Struct('<4s4I')
def read(p):
    raw=memoryview(p.read_bytes())
    magic,version,size,n,js=sig.unpack_from(raw)
    assert magic==b'glTF' and version==2 and size==len(raw)
    doc=json.loads(bytes(raw[20:20+n]))
    return doc,raw[28+n:]
def h(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
spec={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}
cols={'VEC2':2,'VEC3':3,'VEC4':4,'SCALAR':1}
def write(dest,doc,views):
    offset=0
    for v,b in zip(doc['bufferViews'],views):
        v['byteOffset']=offset
        v['byteLength']=len(b)
        offset+=len(b)+(-len(b)%4)
    doc['buffers'][0]['byteLength']=offset
    head=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    head+=b' '*(-len(head)%4)
    with dest.open('wb')as f:
        f.write(sig.pack(b'glTF',2,28+len(head)+offset,len(head),0x4e4f534a))
        f.write(head)
        f.write(struct.pack('<II',offset,0x4E4942))
        for b in views:f.write(b);f.write(bytes(-len(b)%4))
    return 28+len(head)
def weld():
    src=W/'instanced.glb';dst=W/'browser.glb'
    doc,raw=read(src)
    views=[raw[q['byteOffset']:q['byteOffset']+q['byteLength']] for q in doc['bufferViews']]
    acc=doc['accessors']
    def arr(a):
        return np.frombuffer(views[a['bufferView']],spec[a['componentType']]).reshape(a['count'],cols[a['type']])
    def put(a,b):
        views[a['bufferView']]=memoryview(b.tobytes())
        a['count']=len(b)
    prior=after=faces=0
    seen=set()
    for mesh in doc['meshes']:
        for part in mesh['primitives']:
            refs=list(part['attributes'].values())
            assert not seen.intersection(refs)
            seen.update(refs)
            attrs=[acc[i] for i in refs]
            n=attrs[0]['count']
            prior+=n
            blobs=np.concatenate([arr(a).view('u1')for a in attrs],axis=1)
            row=np.ascontiguousarray(blobs).view('V'+str(blobs.shape[1])).ravel()
            unique,at,rev=np.unique(row,return_index=True,return_inverse=True)
            order=np.argsort(at)
            m=len(order);after+=m
            back=np.empty(m,'u4');back[order]=np.arange(m,dtype='u4')
            new=back[rev.ravel()]
            delta=at[order]
            assert np.array_equal(row,row[delta][new])
            idx=acc[part['indices']]
            orig=arr(idx).ravel()
            faces+=len(orig)//3
            for a in attrs:put(a,arr(a)[delta])
            ids=new[orig]
            assert np.array_equal(row[orig],row[delta][ids])
            idx['componentType']=5123 if len(delta)<65535 else 5125
            put(idx,ids.astype(spec[idx['componentType']]))
    write(dst,doc,views)
    print('Weld',prior,'to',after,faces,'triangles,',dst.stat().st_size,'bytes',flush=True)
    return dict(input_sha256=h(src),welded_sha256=h(dst),raw=src.stat().st_size,welded=dst.stat().st_size,
        corners_before=prior,corners_after=after,triangles=faces,policy='Merge byte-identical vertices within one primitive. Re-index without changing triangle order. Byte-exact comparison of all rendered triangle attributes, including color, UV and normals.')
def pack(report):
    src=W/'browser.glb';dst=W/'browser.payload.gz'
    doc,raw=read(src)
    head=src.stat().st_size-len(raw)
    attrs={q['bufferView']:q for q in doc['accessors']}
    table=[];mode=[0,0,0,0]
    def transform(data,n,kind):
        a=np.frombuffer(data,'u1').reshape(-1,n)
        if kind==0:return data
        if kind==1:return a.T.tobytes()
        if kind==2:
            return np.subtract(a,np.roll(a,1,axis=0),dtype='u1').T.tobytes()
        assert kind==3
        b=a.view('<u'+str(n)).ravel()
        return np.subtract(b,np.roll(b,1)).view('u1').reshape(-1,n).T.tobytes()
    for i,buf in enumerate(doc['bufferViews']):
        if i not in attrs or buf['byteLength']<160:continue
        a=attrs[i]
        start=buf['byteOffset'];size=buf['byteLength'];d=size//a['count']
        assert d in (2,4,8,12,16) and size==d*a['count']
        if a['type']=='SCALAR' and d in (2,4):
            predictor=3
        else:
            test=raw[start:start+d*min(14448,a['count'])]
            predictor=min([0,1,2],key=lambda k:len(zlib.compress(transform(test,d,k),3)))
        mode[predictor]+=1
        if predictor:table.append([start+head,size,d,predictor])
    # Predictor differences are modulo an unsigned byte or index. First value is absolute.
    # Header remains separate from the glTF, which is restored before GLTFLoader receives it.
    manifest=json.dumps(table,separators=(',',':')).encode()
    with dst.open('wb') as sink, gzip.GzipFile(fileobj=sink,filename='',mode='wb',compresslevel=6,mtime=0) as z,src.open('rb')as fp:
        z.write(b'HZO1'+struct.pack('<I',len(manifest))+manifest)
        for start,size,d,k in table:
            assert start>=fp.tell()
            z.write(fp.read(start-fp.tell()))
            b=fp.read(size)
            if k==1:v=transform(b,d,1)
            else:
                a=np.frombuffer(b,'u1').reshape(-1,d)
                if k==2:
                    u=np.empty_like(a);u[0]=a[0];np.subtract(a[1:],a[:-1],out=u[1:])
                else:
                    c=a.view('<u'+str(d)).ravel()
                    v0=np.empty_like(c);v0[0]=c[0];np.subtract(c[1:],c[:-1],out=v0[1:])
                    u=v0.view('u1').reshape(-1,d)
                v=u.T.tobytes()
            z.write(v)
        z.write(fp.read())
    print('Stored',mode,dst.stat().st_size,'bytes')
    report.update(gzip_before=(W/'model.glb.gz').stat().st_size,gzip_after=dst.stat().st_size,packed_sha256=h(dst),reversible_transforms=mode)
    (ROOT/'evidence/browser-pack.json').write_text(json.dumps(report,indent=1),'utf8')
if __name__=='__main__':
    pack(weld())

