"""Open glTF export of the campus and the separate western precinct. Metres, +X east, -Z north.
Build directly from the Cycles model's geometry, retaining readable labels, PBR and per-vertex
ambient occlusion. Plants use EXT_mesh_gpu_instancing. This glTF is embedded in the offline tour.
"""
from pathlib import Path
import sys,os,time,json,struct,io,math,hashlib,gzip
import numpy as np
from PIL import Image
from collections import defaultdict
from palette import P,color
ROOT=Path(__file__).resolve().parents[1];W=ROOT/'work';A=ROOT/'assets'
sys.path.insert(0,str(W/'geo_deps'))
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
import fast_simplification
from webflora import sprigs,cluster,leaves_map
start=time.time()
def log(*s):print('Web %.1f'%(time.time()-start),*s,flush=True)
db=json.loads((W/'campus.json').read_text('utf8'))
bin0=bytearray()
ext='EXT_mesh_gpu_instancing'
doc={'asset':{'version':'2.0','generator':'滨江 · 建筑复原 / web_model.py','copyright':'HZ2-Binjiang contributors (original model, CC BY 4.0). OpenFreeMap, OpenMapTiles and OpenStreetMap contributors (ODbL 1.0). Poly Haven assets (CC0). Gate photo by Huandy618 (CC0). Rights in the depicted calligraphy are separate.'},
     'scene':0,'scenes':[{'name':'浙江省杭州第二中学 · 滨江校区','nodes':[]}],
     'nodes':[],'meshes':[],'accessors':[],'bufferViews':[],'materials':[],
     'extensionsUsed':[ext],'textures':[],'images':[],'samplers':[{'magFilter':9729,'minFilter':9987,'wrapS':10497,'wrapT':10497}]}
def append(k,v):i=len(doc[k]);doc[k].append(v);return i
def view(data,target=0):
    assert len(bin0)%4==0
    e={'buffer':0,'byteOffset':len(bin0),'byteLength':len(data)}
    if target:e['target']=target
    bin0.extend(data);bin0.extend(bytes(-len(bin0)%4))
    return append('bufferViews',e)
def acc(a,typ,pos=False,attr=True,normal=False,instance=False):
    b=np.ascontiguousarray(a)
    k={np.dtype('f4'):5126,np.dtype('u1'):5121,np.dtype('u2'):5123,np.dtype('u4'):5125}[b.dtype]
    assert len(b)>0
    d={'bufferView':view(b.tobytes(),0 if instance else (34962 if attr else 34963)),'componentType':k,'count':len(b),'type':typ}
    if normal:d['normalized']=True
    if pos:d.update(min=b.min(0).tolist(),max=b.max(0).tolist())
    return append('accessors',d)
def xy(v):
    q=v[:,[0,2,1]].copy();q[:,2]*=-1
    return q.astype('<f4')
def normalize(v):
    return v/np.maximum(np.linalg.norm(v,axis=-1)[...,None],1e-13)
def kind(k):
    if k in ['lake','water','river']:return 'water'
    if k=='mirror':return 'chrome'
    if k in ['clearblue','clearCase']:return 'clear'
    if k in ['glass','glass3','glass2']:return 'glass'
    if k in ['glaze','glassTint','glassSky']:return 'blueglass'
    if k in ['solar','light','bellType']:return k
    if k=='canopy':return 'canopy'
    if P[k][3]:return 'tile_'+P[k][3]
    if P[k][2]>.27:return 'alloy'
    return 'paint'
texture={}
def tile(tex):
    if tex in texture:return texture[tex]
    raw=Image.open(A/'pbr'/(tex+'_Diffuse.jpg')).convert('RGB')
    raw.thumbnail((1024,1024) if 'brick_wall' in tex or tex in ('grey_roof_01','leafy_grass') else (512,512),Image.Resampling.LANCZOS)
    v=np.asarray(raw,'f4')/255.
    # Neutral chroma swatch. Geometry stores the measured tint and light occlusion.
    c=v/np.maximum(.015,v.mean((0,1)))
    l=(.257*c[:,:,0]+.667*c[:,:,1]+.076*c[:,:,2])
    rgb=np.uint8(np.clip((l[:,:,None]*.64+c*.36)*.69+.167,.025,.998)*255)
    out=io.BytesIO();Image.fromarray(rgb).save(out,'JPEG',quality=91,optimize=True)
    vi=view(out.getvalue())
    im=append('images',{'bufferView':vi,'mimeType':'image/jpeg','name':tex})
    kt=append('textures',{'source':im,'sampler':0})
    texture[tex]=kt
    return kt
materials={}
def mat(k):
    if k in materials:return materials[k]
    factor={'glass':(.205,.32),'blueglass':(.152,.52),'solar':(.19,.49),'light':(.32,.03),'bellType':(.29,.54),'alloy':(.39,.55),'chrome':(.14,.89),'clear':(.23,.17),'water':(.16,.24),'canopy':(.72,0.)}.get(k,(.777,.0))
    p={'roughnessFactor':factor[0],'metallicFactor':factor[1],'baseColorFactor':[1.,1.,1.,1.]}
    if k.startswith('tile_'):p['baseColorTexture']={'index':tile(k[5:])}
    m={'name':k,'pbrMetallicRoughness':p,'doubleSided':True}
    if k=='clear':
        m['alphaMode']='BLEND';p['baseColorFactor'][3]=.33
    if k=='canopy':m['emissiveFactor']=[.064,.061,.051]
    if k=='light':m['emissiveFactor']=[.41,.37,.29]
    if k=='crown':
        out=io.BytesIO();leaves_map().save(out,'JPEG',quality=94)
        im=append('images',{'bufferView':view(out.getvalue()),'mimeType':'image/jpeg','name':'foliage'})
        kt=append('textures',{'source':im,'sampler':0})
        p['baseColorTexture']={'index':kt}
    if k=='twigs':
        out=io.BytesIO();sprigs().save(out,'PNG',compress_level=7)
        vi=view(out.getvalue())
        im=append('images',{'bufferView':vi,'mimeType':'image/png','name':'branchlet'})
        kt=append('textures',{'source':im,'sampler':0})
        p['baseColorTexture']={'index':kt}
        m['alphaMode']='MASK';m['alphaCutoff']=.41;p['roughnessFactor']=.84
    materials[k]=append('materials',m)
    return materials[k]
def loadgeom(group_names=None):
    raw=np.load(W/'campus.npz')
    glyph=np.load(W/'glyphs.npz')
    for g in db['groups']:
        col=g['col'];id=int(col[:2])
        if id>14:continue
        name=g['name'];lod=g['lod'];k=g['key']
        cast='铜像' in name
        # Preserve the detailed bell, gate, stairs, roof seams, railings and
        # stalls in camera close-ups. Tiny repeated objects are for Cycles only.
        if lod and not cast and any(z in name for z in [
                '林下散叶','自行车棚 · 停放','常春藤','空调与栏罩','货架 · 餐盘与茶点','泉眼与细沫']):
            continue
        v=raw[k+'v'];f=raw[k+'f'];m=raw[k+'m'];s=raw[k+'s'].astype(bool)
        if cast:
            ids=f[:,3]<0
            verts,idx=fast_simplification.simplify(v.astype('f8'),f[ids,:3],target_count=6420)
            v=verts.astype('f4')
            f=np.column_stack([idx.astype('i4'),np.full(len(idx),-1,'i4')])
            m=np.full(len(f),g['mats'].index('aged'),'u2');s=np.ones(len(f),'?')
        if group_names is not None:group_names.append((k,name))
        yield col,g['mats'],v,f,m,s
    for k,g in json.loads((W/'glyphs.json').read_text('utf8')).items():
        f=glyph[k+'f']
        if group_names is not None:group_names.append((k,'建筑题字与标识'))
        yield g['col'],g['mats'],glyph[k+'v'],f,glyph[k+'m'],np.zeros(len(f),'?')
    raw.close();glyph.close()
def clip(v,f,m,s):
    face=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    live=np.linalg.norm(face,axis=1)>2.e-8
    return f[live],m[live],s[live],normalize(face[live])
def tri(f):
    return np.vstack([f[:,:3],f[f[:,3]!=-1][:,[0,2,3]]])
def buildScene(groups):
    global accel,scene
    scene=EmbreeScene()
    o=0;V=[];F=[]
    for col,km,v,f,m,s in groups:
        ids=np.array([k not in ['water','lake','clearblue','white','petal','foam','jet'] for k in km],bool)[m]
        V.append(v);F.append(tri(f[ids])+o);o+=len(v)
    accel=TriangleMesh(scene,np.vstack(V).astype('f4'),np.vstack(F).astype('i4'))
    log('ray scene',o)
def ao(p,n,mid):
    if 'draft' in sys.argv:return np.ones(len(p),'f4')
    M=len(p)
    O=p*.982+mid*.018+n*.016
    O=O.astype('f4',copy=False)
    jitter=np.random.default_rng(414).random((M,1),dtype='f4')
    occ=np.zeros(M,'f4')
    t=normalize(np.stack([-n[:,1],n[:,0],np.zeros(M,'f4')],1))
    t[abs(n[:,2])>.999]=[1,0,0]
    b=np.cross(n,t)
    count=17 if 'final' in sys.argv else 10
    theta=jitter*6.283185
    for j in range(count):
        z=math.sqrt(1.-(j+.5)/count)
        cosa=np.cos(theta);sina=np.sin(theta)
        r=(z*n+math.sqrt(1-z*z)*(cosa*t+sina*b)).astype('f4')
        d=scene.run(O,r,query='DISTANCE')
        occ+=1./(1.+.38*d)
        theta+=2.39996323
    return (1.-.847*occ/count).clip(.294,1.)
def split(km,v,f,m,s,leaves=False):
    f,m,s,fn=clip(v,f,m,s)
    normals=np.zeros_like(v)
    for j in range(4):
        mask=s&(f[:,j]>=0)
        if mask.any():np.add.at(normals,f[mask,j],fn[mask])
    normals=normalize(normals)
    # Index by polygon corners and collapse co-planar vertices of the same material.
    lens=3+(f[:,3]!=-1).astype('i4')
    first=np.cumsum(lens,dtype='i4')-lens
    ids=f[f>=0]
    faces=np.repeat(np.arange(len(f)),lens)
    verts=v[ids]
    mid=verts if leaves else (v[f[:,0]]+v[f[:,1]]+v[f[:,2]]+v[np.where(f[:,3]<0,f[:,0],f[:,3])])*.25
    nr=fn[faces]
    change=s[faces]&(np.linalg.norm(normals[ids],axis=1)>.01)
    nr[change]=normals[ids[change]]
    if leaves:
        oc=(.658+.328*verts[:,2].clip(.07,1.)).astype('f4')
    else:oc=ao(verts,nr,mid[faces])
    color0=np.array([color(k) for k in km],'f4')
    material=m[faces]
    col=color0[material]
    tex=np.array([bool(P[k][3]) for k in km])[material]
    col[tex]*=1.336
    if not leaves and 'bellType' in km:
        col[material==km.index('bellType')]*=.26
    col*=oc[:,None]
    if leaves:col*=.874
    col=np.uint8(np.clip(col*255+.5,0,255))
    rgba=np.column_stack([col,np.full(len(col),255,'u1')])
    kk=[kind(k) if not leaves else 'crown' for k in km]
    ftri=np.vstack([first[:,None]+[0,1,2],first[lens==4,None]+[0,2,3]])
    fm=np.concatenate([m,m[lens==4]])
    for type0 in sorted(set(kk)):
        use=np.array([k==type0 for k in kk])[fm]
        if not use.any():continue
        ts=ftri[use];V,I=np.unique(ts,return_inverse=True)
        p=verts[V];n=nr[V];rgba0=rgba[V]
        uv=None
        if type0=='crown':uv=np.stack([1.718*p[:,0]-.682*p[:,1],1.134*p[:,1]+1.218*p[:,2]],1).astype('f4')
        if type0.startswith('tile_'):
            flat=fn[faces[V]]
            u=normalize(np.stack([-flat[:,1],flat[:,0],np.zeros(len(p),'f4')],1))
            u[abs(flat[:,2])>.993]=[1,0,0]
            Q=np.cross(flat,u)
            size=np.array([P[k][4] for k in km],'f4')[material[V]]
            uv=np.stack([np.sum(p*u,axis=1)/size,-np.sum(p*Q,axis=1)/size],1).astype('f4')
        yield type0,(p,n,rgba0,uv,I.reshape(-1,3).astype('i4'))
def primitive(typ,groups):
    offset=0;inds=[]
    for g in groups:
        inds.append(g[4]+offset);offset+=len(g[0])
    pos=xy(np.vstack([g[0] for g in groups]))
    norm=xy(np.vstack([g[1] for g in groups]))
    col=np.vstack([g[2] for g in groups])
    ids=np.concatenate(inds,axis=0)
    vec1=pos[ids[:,1]]-pos[ids[:,0]];vec2=pos[ids[:,2]]-pos[ids[:,0]]
    use=np.linalg.norm(np.cross(vec1,vec2),axis=1)>1.e-8
    ids=ids[use]
    if not len(ids):return None
    a={'POSITION':acc(pos,'VEC3',True),'NORMAL':acc(normalize(norm).astype('<f4'),'VEC3'),'COLOR_0':acc(col,'VEC4',normal=True)}
    if groups[0][3] is not None:a['TEXCOORD_0']=acc(np.vstack([g[3]for g in groups]).astype('f4'),'VEC2')
    indices=ids.ravel().astype('u2' if len(pos)<65535 else 'u4')
    return {'attributes':a,'indices':acc(indices,'SCALAR',attr=False),'material':mat(typ)}
def meshobject(name,g):
    ps=[]
    for typ,pieces in g.items():
        p=primitive(typ,pieces)
        if p:ps.append(p)
    if not ps:return None
    return append('meshes',{'name':name,'primitives':ps})
def structure(groups):
    buildScene(groups)
    bycol=defaultdict(list)
    for g in groups:bycol[g[0]].append(g[1:])
    for col in sorted(bycol):
        objects=defaultdict(list)
        for data in bycol[col]:
            for typ,g in split(*data):objects[typ].append(g)
        mi=meshobject(col,objects)
        n=append('nodes',{'name':col,'mesh':mi,'extras':{'zone':int(col[:2]),'kind':'architecture'}})
        doc['scenes'][0]['nodes'].append(n)
        log(col,len(objects),round(len(bin0)/1.e6,1))
def plantset():
    geo=np.load(W/'saplings.npz')
    spec=json.loads((W/'saplings.json').read_text('utf8'))
    trees=defaultdict(list)
    for t,x,y,z,h,w,ang,seed,col in db['plants']:
        nr=int(col[:2])
        if nr>14:continue
        kt={'tulip':'flowers','bellflowers':'flowers','tree':'cam1','grass':'shrub','fern':'shrub','twig':'shrub','privet':'hedge','boxwood':'shrub'}.get(t,t)
        if kt not in spec:continue
        trees[(kt,nr==14)].append(([x,z,-y],[0,math.sin(.5*ang),0,math.cos(.5*ang)],[w,h,w*.947]))
    lookup={}
    for (t,western),data in sorted(trees.items()):
        if t not in lookup:
            mesh=defaultdict(list)
            v0=geo[t+'v'].copy()
            if t!='palm':
                select=np.array([k.startswith(('leaf','willow','ever','petal'))for k in spec[t]])[geo[t+'m']]
                ids=geo[t+'f'][select].ravel()
                ids=np.unique(ids[ids!=-1])
                if len(ids):
                    z0=np.mean(v0[ids,2])
                    v0[ids,:2]*=.921
                    v0[ids,2]=z0+(v0[ids,2]-z0)*.914
            for typ,g in split(spec[t],v0,*(geo[t+k]for k in 'fms'),leaves=True):mesh[typ].append(g)
            tips=cluster(t,spec[t],*(geo[t+k]for k in 'vfm'))
            if tips is not None:mesh['twigs'].append(tips)
            lookup[t]=meshobject('植物 · '+t,mesh)
        trans,rot,scale=zip(*data)
        at={}
        for name,values,typ in [('TRANSLATION',trans,'VEC3'),('SCALE',scale,'VEC3'),('ROTATION',rot,'VEC4')]:
            at[name]=acc(np.array(values,'f4'),typ,instance=True)
        ob={'name':'树木 · '+('西区 · 'if western else '')+t,'mesh':lookup[t],'extensions':{ext:{'attributes':at}},'extras':{'kind':'plant','zone':14 if western else 13,'number':len(data)}}
        doc['scenes'][0]['nodes'].append(append('nodes',ob))
    geo.close()
    log('trees',sum(len(t)for t in trees.values()))
def write(target):
    doc['buffers']=[{'byteLength':len(bin0)}]
    header=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    raw=struct.pack('<4s4I',b'glTF',2,28+len(header)+len(bin0),len(header),0x4e4f534a)+header+struct.pack('<I4s',len(bin0),b'BIN\0')+bin0
    target.parent.mkdir(exist_ok=True);target.write_bytes(raw)
    (W/'model.glb.gz').write_bytes(gzip.compress(raw,compresslevel=6,mtime=0))
    log(target.name,len(raw),'gzip',(W/'model.glb.gz').stat().st_size)
if __name__=='__main__':
    structure(list(loadgeom()));plantset()
    write(W/'instanced.glb')
    from portable import standard
    standard()
