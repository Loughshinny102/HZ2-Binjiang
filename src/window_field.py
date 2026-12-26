"""Local room projections and measured glazing planes for the offline Three.js view.
The extra attributes are keyed by primitive and triangle corner. Confirm the exact
winding and original position stream before exporting. Never modify the GLB.
"""
from pathlib import Path
import os,sys,json,struct,hashlib,zlib,math,gzip
from collections import defaultdict,Counter
import numpy as np
from PIL import Image
from encode_orbit import read,h,spec,cols,W,ROOT
def rgb_half(p):
    # Only the 3-channel, linear, half-precision ZIP scanlines made by
    # src/interior.py. Refuse any other EXR layout.
    raw=p.read_bytes()
    assert raw[:4]==b'v/1\x01'and raw[4]==2
    t={};a=8
    while raw[a]:
        u=raw.index(b'\0',a)
        v=raw.index(b'\0',u+1)
        l=struct.unpack_from('<I',raw,v+1)[0]
        t[raw[a:u].decode()]=raw[v+5:v+5+l]
        a=v+5+l
    assert t['type']==b'scanlineimage'and t['compression']==b'\3'and t['lineOrder']==b'\0'
    assert t['channels']==b''.join(k+b'\0'+struct.pack('<4i',1,0,1,1)for k in [b'B',b'G',b'R'])+b'\0'
    x0,y0,x,y=struct.unpack('<4i',t['dataWindow'])
    assert (x0,y0,x,y)==(0,0,1535,767)
    w=x+1;ht=y+1
    output=np.empty((ht,3,w),'<f2')
    for r,base in enumerate(struct.unpack_from('<%dQ'%(ht//16),raw,a+1)):
        yy,n=struct.unpack_from('<ii',raw,base)
        assert yy==r*16
        enc=raw[base+8:base+8+n]
        if n==w*3*16*2:data=enc
        else:
            # Undo the ZIP byte predictor and its odd/even reordering.
            code=np.frombuffer(zlib.decompress(enc),np.uint8)
            step=code-np.uint8(128)
            step[0]=code[0]
            packed=np.cumsum(step,dtype='u1')
            data=packed.reshape(2,-1).T.copy().tobytes()
        output[yy:yy+16]=np.frombuffer(data,'<f2').reshape(16,3,w)
    rgb=output.transpose(0,2,1)[:,:,::-1].astype('f4')
    assert np.isfinite(rgb).all() and np.mean(rgb)>0.
    return rgb
def make_map():
    # The window ray always enters the front half of the equirectangular room.
    # Two square crops occupy one small sampler. Gamma is decoded by the shader.
    rows=[];report={}
    for name in ['class','office']:
        src=ROOT/'assets/rooms'/('room_'+name+'.exr')
        rgb=rgb_half(src)[:,384:1152]
        factor=2.25
        dat=(np.sqrt(np.clip(rgb/factor,0,1))*255).round().astype('u1')
        rows.append(dat)
        report[name]={'source':h(src),'radiance_median':round(float(np.median(rgb)),4),
                  'clip_fraction':round(float((rgb>factor).mean()),5)}
    dst=W/'interiors.webp'
    Image.fromarray(np.concatenate(rows,axis=1)).save(dst,format='WEBP',quality=94,method=6)
    return {'rooms':report,'sha256':h(dst),'bytes':dst.stat().st_size,'size':[1536,768]}

def export():
    from web_model import loadgeom,clip,kind,xy
    shade=['','glass','glass2','glass3','glassTint','glaze','glassSky']
    pieces=defaultdict(list);planes=defaultdict(list);used=Counter()
    counts=Counter()
    for col,km,v,f,m,s in loadgeom():
        region=int(col[:2])
        if not any(k in shade for k in km):continue
        f,m,s,_=clip(v,f,m,s)
        codes=np.array([shade.index(k)if k in shade else 0 for k in km])[m]
        for mat,codesKept in [('glass',[1,2,3]),('blueglass',[4,5,6])]:
            ii=np.flatnonzero(np.isin(codes,codesKept))
            if not len(ii):continue
            k=codes[ii];faces=f[ii];quad=faces[:,3]>=0
            p=v[faces]
            n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
            a=np.linalg.norm(n,axis=1)
            n=n/a[:,None]
            center=p.mean(axis=1)
            valid=quad&(a>.254)&(np.abs(n[:,2])<.27)&(k!=6)
            w=np.clip(np.linalg.norm(p[:,1]-p[:,0],axis=1)*.89,.42,5.82)
            ht=np.clip(np.linalg.norm(p[:,3]-p[:,0],axis=1)*.93,.52,2.94)
            x,y,z=center.T
            u=np.sin(np.floor((x+1.45)/6.8)*942.187+np.floor(y/6.35)*259.72+np.floor(z/3.65)*18.374)*7387.75
            power=np.mod(u,1.)
            glow=np.where(valid,np.where(power>.29,.54+.46*power,.036),.003)
            projected=np.zeros((len(ii),4,4),'<i2')
            for d,(r,b)in enumerate([(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]):
                projected[:,d,0]=np.rint(r*w*10000)
                projected[:,d,1]=np.rint(b*ht*10000)
                projected[:,d,2]=np.where(valid,k,0)
                projected[:,d,3]=np.rint(glow*10000)
            counts.update(shade[code]for code in k[valid])
            for i in np.flatnonzero(quad&(a>.1)&(abs(n[:,2])<.01)):
                norm=n[i].astype('f8')
                # Canonical orientation in the ground plane. Ignore which side the camera sees.
                norm*=np.sign(norm[0] if abs(norm[0])>.277 else norm[1])
                bearing=round(math.atan2(norm[1],norm[0]),4)
                normal=np.array([math.cos(bearing),math.sin(bearing),0.])
                height=float(center[i]@normal)
                key=(region,bearing,round(height/.12))
                planes[key].append((p[i],a[i],height))
            def tri(x):return np.vstack([x[:,:3],x[quad][:,[0,2,3]]])
            pts=xy(tri(p).reshape(-1,3)).reshape(-1,3,3)
            data=tri(projected)
            good=np.linalg.norm(np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]),axis=1)>1e-8
            pieces[(region,mat)].append((pts[good],data[good]))
    mesh=W/'browser.glb'
    doc,raw=read(mesh)
    def arr(i):
        a=doc['accessors'][i];q=doc['bufferViews'][a['bufferView']]
        return np.frombuffer(raw[q['byteOffset']:q['byteOffset']+q['byteLength']],spec[a['componentType']]).reshape(a['count'],cols[a['type']])
    meta={};body=bytearray()
    for mesh0 in doc['meshes']:
        for primitive in mesh0['primitives']:
            key=doc['materials'][primitive['material']]['name']
            if key not in ('glass','blueglass'):continue
            region=int(mesh0['name'][:2])
            pair=pieces.pop((region,key))
            geom=np.vstack([p[0]for p in pair]).reshape(-1,3)
            payload=np.vstack([p[1]for p in pair]).reshape(-1,4)
            ix=arr(primitive['indices']).ravel()
            pos=arr(primitive['attributes']['POSITION'])[ix]
            assert np.array_equal(geom,pos),(mesh0['name'],key,geom.shape,pos.shape)
            local=str(region)+'/'+key
            assert local not in meta
            meta[local]=[len(body)//2,len(payload)]
            body.extend(payload.tobytes())
    assert not pieces
    desc=[]
    for (region,angle,offset),panes in sorted(planes.items()):
        tot=sum(float(q[1])for q in panes)
        if tot<2:continue
        pts=xy(np.vstack([q[0]for q in panes])).astype('f8')
        lo=np.round(pts.min(0),3).tolist()
        hi=np.round(pts.max(0),3).tolist()
        d=sum(float(q[1])*q[2]for q in panes)/tot
        normal=np.array([math.cos(angle),0.,-math.sin(angle)])
        delta=abs(pts@normal-d)
        desc.append([region,angle,round(d,4),round(tot,2),*lo,*hi,len(panes),round(float(delta.max()),4)])
    rec=json.dumps({'groups':meta,'planes':desc},ensure_ascii=False,separators=(',',':')).encode()
    rec+=b' '*(-len(rec)%4)
    payload=struct.pack('<I',len(rec))+rec+body
    output=W/'window-field.gz'
    output.write_bytes(gzip.compress(payload,compresslevel=8,mtime=0))
    profile=dict(scheme='Aperture-centred UVs, one 4-vector per triangle vertex. Same pane dimensions, room surrogate, brightness assignment and box geometry as the native Blender shader. Group visible planes for perspective-correct reflections.',
     sha256=h(output),browser_sha256=h(mesh),corner_count=len(body)//8,
     triangles=len(body)//24,primitives=len(meta),openings=sum(counts.values()),materials=dict(counts),planes=len(desc),
     plane_max_m=max(q[-1]for q in desc),bytes=output.stat().st_size,atlas=make_map())
    (ROOT/'evidence/window-field.json').write_text(json.dumps(profile,indent=1,ensure_ascii=False),'utf8')
    print('Glazing',profile['openings'],'rooms',profile['triangles'],'triangles',len(desc),'surfaces',profile['plane_max_m'],'max distance',profile['bytes'],'bytes',flush=True)
    print(profile['materials'])
if __name__=='__main__':export()

