"""Orthographic and perspective plates from the triangulated campus and label meshes.
Each pixel uses an Embree primary hit, material, normal and a direct-light ray.
No source photograph or rasterized Cycles image is used to generate a plate.
"""
from pathlib import Path
import sys,json,math,os,time,argparse,gc,hashlib
ROOT=Path(__file__).resolve().parents[1];W=ROOT/'work'
sys.path.insert(0,str(ROOT/'src'))
from heightfield import EmbreeScene,TriangleMesh
import numpy as np,cv2
from PIL import Image
cv2.setNumThreads(2)
def load(f):return json.loads((ROOT/f).read_text('utf8'))
def digest(p):
    with p.open('rb') as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
db=load('work/campus.json')
shots=load('assets/production.json')['stills']
cams={v['key']:v for v in load('assets/cameras.json')['cameras']}
def rgb(v):return tuple(bytes.fromhex(v))
def material_table(keys):
    t=dict.fromkeys(keys,'f6f3ed')
    for hexval,names in [
       ('f1d4c2','brick brickL brickP brickCool redstone'),
       ('e4c1af','brickD copper frameCu'),
       ('e5ccbc','westBrick aged brickwalk'),
       ('c4bcb0','bridgeGranite shoreRock stoneCap caprock pier'),
       ('ded2bf','bridgePale archstone granite mottoStone'),
       ('bfccd0','vaultPanel roofLine canopy canopyF awning balconyMesh louver roofedge zinc'),
       ('cddad0','lilyolive lilyvein stem leaf leaf2 leaf3 leaf4 leaf5 leaf6 willow bamboo'),
       ('a0bac6','blueWall ledJade teal'),
       ('ad9b89','bark frieze chestnut'),
       ('e6d7c3','blind curtain linen plaster soffit sand'),
       ('eab89f','flagGold lilyrose petal ledScroll ledPeak lilycoral'),
       ('9ba7ad','standLining charcoal punched'),
       ('cfcac1','roof limestone ash limestone path apron grain steps'),
       ('b4c8d2','roofblue ledMist ledMoon glaze'),
       ('a4c3ce','glass glass2 glass3 glassSky glassTint clearblue blueLite'),
       ('a79987','flat timber slate bridgeRock stone rock gun acdark boulder poolstone'),
       ('8eafbd','gloss nickel mirror darkmetal iron bronze solar'),
       ('6c8494','drainSlot ink bridgeInk scriptPaint joint bellType inside banner frame metal'),
       ('b75b47','flagRed seal red numberRed patina rust ledInk orange umbrella gold'),
       ('d2e7df','glassTint grass field field2 turf court sportgreen lilypad lilygreen'),
       ('f2bfa7','run courtR'),
       ('aed3d6','water stream river lake'),
       ('ece7df','paving piazza bayPave stonePath concrete bleacher ruleWall'),
       ('bcbdbe','road darkPave grout'),
       ('8195a0','greenSign numberOlive flagPine'),
       ('feffff','trackPaint white silver offwhite light jet foam flagIvory')]:
        for k in names.split():t[k]=hexval
    return np.array([rgb(t[k])for k in keys]+[rgb('faf9f6')],np.float32)
def unit(a):return a/np.maximum(np.sqrt((a*a).sum(axis=-1,keepdims=True)),1.e-15)
def frame(cam):
    p,L=map(lambda k:np.float32(cam[k]),['pos','look'])
    forward=unit(L-p)
    right=unit(np.cross(forward,np.float32([0,0,1])))if np.linalg.norm(forward[:2])>1e-6 else np.float32([1,0,0])
    up=np.cross(right,forward)
    return p,forward,right,up
def basis(cam,w,h,start=0,end=None):
    p,f,r,u=frame(cam)
    x=(np.arange(w,dtype='f4')+.5)/w-.5
    y=(np.float32(.5*h-.5)-np.arange(start,end or h,dtype='f4'))/w+cam['shift']
    q=(y[:,None,None]*u+x[None,:,None]*r).reshape(-1,3)
    if cam['ortho']:return p+q*cam['ortho'],np.tile(f,(len(q),1))
    return np.tile(p,(len(q),1)),f+q*(36./cam['lens'])
class Building:
    def __init__(self,select=None):
        t=time.perf_counter()
        self.objs=[('','')];self.names=sorted(set(db['materials']).union(a for v in load('work/glyphs.json').values()for a in v['mats']));self.names.append('_paper')
        pieces=[];fv=[];mat=[];names=[];offset=0
        def part(g,z):
            nonlocal offset
            i=int(g['col'][:2])
            if i>15:return
            k=g['key']
            v=z[k+'v'];f=z[k+'f'];m=z[k+'m']
            if select is not None:
                mask=select(g,v,f)
                if mask is False:return
                if mask is not True:f=f[mask];m=m[mask]
            if not len(v) or not len(f):return
            # Window panes and the water are solid surfaces in the diagram.
            masks=f[:,3]>=0
            tri=np.vstack([f[:,:3],f[masks][:,[0,2,3]]]).astype(np.int32)
            cols=np.array([self.names.index(a)for a in g['mats']],'u1')
            m=cols[np.r_[m,m[masks]]]
            oid=len(self.objs)
            self.objs.append((g['col'].split('  ')[-1],g['name']))
            pieces.append(v.astype('f4',copy=False));fv.append(tri+offset)
            mat.append(m);names.append(np.full(len(tri),oid,'u2'))
            offset+=len(v)
        with np.load(W/'campus.npz')as z:
            for g in db['groups']:part(g,z)
        with np.load(W/'glyphs.npz')as z:
            for k,v in load('work/glyphs.json').items():part(dict(v,key=k,name='建筑题字与标识'),z)
        self.colors=material_table(self.names)
        self.mid=np.concatenate(mat+[np.array([len(self.names)-1],dtype='u1')])
        self.oid=np.concatenate(names+[np.array([0],dtype='u2')])
        self.faces=sum(map(len,fv))
        self.xyz=np.vstack(pieces);del pieces
        self.tris=np.vstack(fv);del fv
        self.scene=EmbreeScene();self.handle=TriangleMesh(self.scene,self.xyz,self.tris)
        print('Scene',self.faces,len(self.objs),'%.1fs'%(time.perf_counter()-t),flush=True)
    def draw(self,key,width,shadow=True,*,height=None,parallel=False):
        cam=cams[key] if isinstance(key,str) else key
        w=width;h=height if height is not None else w*9//16
        cp,forward,right,up=frame(cam)
        # A drafting sun. The light comes from above and to the left of the viewer.
        L=unit(np.float32([0.,0.,.86])-right*.49-forward*.39)
        if parallel:L=unit(np.float32([0.,0.,.72])-right*.44-forward*.63)
        img=np.empty((h,w,3),'u1');obj=np.zeros((h,w),'u2')
        rows=max(12,150000//w)
        for v in range(0,h,rows):
            b=max(0,v-1);c=min(v+rows+1,h);l=c-b
            orig,ray=basis(cam,w,h,b,c)
            d=self.scene.run(orig,ray,query='INTERSECT',output=True)
            idx=d['primID'];hit=idx>=0
            dep=d['tfar'].clip(0,20000)
            nor=d['Ng'];nor[~hit]=0.
            nor=unit(nor)
            nor[np.sum(nor*ray,axis=-1)>0]*=-1.
            ndotl=np.maximum(0.,nor@L)
            sun=np.ones_like(dep)
            if shadow:
                sel=(ndotl>.001)&hit
                origin=orig[sel]+ray[sel]*dep[sel,None]+nor[sel]*np.float32(.0033)
                if len(origin):
                    blocked=self.scene.run(origin,np.tile(L,(len(origin),1)),query='INTERSECT')!=-1
                    sun[sel]=np.where(blocked,.0,1.)
            gid=self.oid[idx].reshape(l,w)
            mat=self.mid[idx].reshape(l,w)
            dst=dep.reshape(l,w)
            N=nor.reshape(l,w,3)
            if cam['ortho']:pixel=np.full((l,w),cam['ortho']/w,'f')
            else:pixel=np.maximum(.0004,dst*(36./cam['lens']/w))
            # Separate silhouettes, creases and material joints. A grazing ground
            # plane changes depth rapidly without having a silhouette.
            face=np.abs((ray*nor).sum(-1).reshape(l,w))
            edge=np.zeros_like(dst)
            for axis in (0,1):
                def roll(a):return np.roll(a,1,axis=axis)
                m=np.minimum(face,roll(face))
                step=np.abs(dst-roll(dst))*m/np.maximum(pixel,roll(pixel))
                ndiff=1.-(N*roll(N)).sum(axis=-1)
                boundary=(gid==0)^(roll(gid)==0)
                weight=np.where(boundary,1.,np.where((gid>0)&(roll(gid)>0),
                    np.maximum.reduce([np.clip((step-1.4)*.41,0,1),np.clip((ndiff-.052)*2.32,0,.9),
                     (mat!=roll(mat))*.42,(gid!=roll(gid))*.37]),0.)).astype('f4')
                if axis:weight[:,0]=0.
                else:weight[0,:]=0.
                edge=np.maximum(edge,weight)
                edge=np.maximum(edge,np.roll(weight,-1,axis=axis)*.345)
            # Gentle cool shadows keep the form legible without textures.
            amb=(.927+.031*nor[:,2]+(.071*sun-.105*(1.-sun))*ndotl).reshape(l,w)
            rgb=self.colors[mat]*amb[:,:,None]
            hue=(1.-sun).reshape(l,w)
            rgb[:,:,0]-=8.*hue;rgb[:,:,1]-=3.*hue;rgb[:,:,2]+=1.7*hue
            rgb[gid==0]=(248,247,244)
            e=.816*edge[:,:,None]
            ink=np.float32([35.,58.,76.])
            rgb+=e*(ink-rgb)
            # Fade the off-site approach roads at the study limits.
            x=(orig[:,0]+dep*ray[:,0]).reshape(l,w)
            y=(orig[:,1]+dep*ray[:,1]).reshape(l,w)
            fade=np.maximum(np.abs(x-21.)-270.,np.abs(y-109.)-138.)
            if parallel:fade.fill(0.)
            fade=np.clip(fade/69.,0.,1.)
            fade=fade*fade*(3.-2.*fade)
            rgb+=(np.float32([248,247,244])-rgb)*fade[:,:,None]
            gid[fade>.984]=0
            sub=slice(v-b,min(v+rows,h)-b)
            obj[v:v+rows]=gid[sub]
            img[v:v+rows]=np.clip(rgb[sub]+.5,0.,255.).astype('u1')
        return img,obj
def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--select')
    ap.add_argument('--size',type=int,default=3840)
    ap.add_argument('--aa',type=int,choices=[1,2,3],default=2)
    ap.add_argument('--proof',action='store_true')
    ap.add_argument('--force',action='store_true')
    opt=ap.parse_args()
    if not opt.proof and (opt.size!=3840 or opt.aa!=2):ap.error('Use --proof for different dimensions or AA')
    if opt.size<640 or opt.size%16:ap.error('Width must be divisible by sixteen and at least 640')
    out=W/('ink-proof' if opt.proof else 'ink')
    images=out if opt.proof else ROOT/'drawings'
    for d in {images,out}:d.mkdir(exist_ok=True,parents=True)
    model=Building()
    files={e['key']:e['file']for e in shots}
    keys=opt.select.split(',') if opt.select else list(files)
    results={}
    for k in keys:
        img=images/(k+'.png' if opt.proof else files[k])
        ids=out/(k+'.id.png')
        dim=opt.size,opt.size*9//16
        sample=min(1920,opt.size);low=(sample,sample*9//16)
        t=time.perf_counter()
        deps=[Path(__file__),W/'campus.npz',W/'campus.json',W/'glyphs.npz',ROOT/'assets/cameras.json']
        if not opt.force and not opt.proof and all(q.is_file()and q.stat().st_mtime>=max(v.stat().st_mtime for v in deps) for q in (img,ids)):
            print('Checking',k,flush=True)
        else:
            pix,comp=model.draw(k,opt.size*opt.aa)
            if opt.aa>1:pix=cv2.resize(pix,dim,interpolation=cv2.INTER_AREA)
            # Sample one visible face per pixel at the centre of each texel.
            step=comp.shape[1]//low[0]
            if comp.shape[1]%low[0]==0:comp=comp[step//2::step,step//2::step].copy()
            else:comp=cv2.resize(comp,low,interpolation=cv2.INTER_NEAREST_EXACT)
            assert comp.shape[::-1]==low
            for a,p in [(pix,img),(comp,ids)]:
                tmp=p.with_suffix('.tmp')
                Image.fromarray(a).save(tmp,format='PNG',compress_level=4);tmp.replace(p)
            del pix,comp,a
        with Image.open(img)as d:
            assert d.size==dim;d.verify()
        with Image.open(ids)as d:
            assert d.size==low
            hits=np.array(d)
        objects,counts=np.unique(hits,return_counts=True)
        assert objects.max()<len(model.objs)and counts[objects!=0].sum()>.12*hits.size
        results[k]={'path':img.relative_to(ROOT).as_posix(),'sha256':digest(img),'index_sha256':digest(ids),
                    'component_pixels':dict(zip(map(str,objects),map(int,counts)))}
        print('Drawing',k,'%.2fs'%(time.perf_counter()-t),len(objects),img.stat().st_size,flush=True)
    summary=dict(groups=model.objs,faces=model.faces,size=dim,index_size=low,samples=opt.aa**2,
                 method='Embree first intersection in the same pinhole or orthographic camera as the corresponding Cycles frame. Surface normals, depth discontinuities, material joints, direct light and a cast shadow. No off-site buildings, instanced plants, render-time surface relief, fog, refraction, optical blur or photographic textures. Names describe mesh groups. Index values are for inspection, not measurements.',
                 plates=results)
    (out/'components.json').write_text(json.dumps(summary,ensure_ascii=False),'utf8')
    if not opt.proof and not opt.select:
        (ROOT/'evidence/drawings.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':main()
