"""Straight-on exterior elevations from the production mesh, in metres.
No FOV, perspective taper, horizontal rearrangement or vertical exaggeration.
The transparent background is suitable for placing the plates on drawings.
"""
from ink import Building,basis,ROOT,W,db,digest,Image,cv2,np
from pathlib import Path
import sys,math,os,json,hashlib,gc,time
H=ROOT/'drawings'/'elevations'
# from, min-horizontal, max-horizontal, image top relative to origin, px/m,
# included campus layers, caption. The horizontal coordinate follows screen right.
SPEC={
 '01_admin':('S',-128,58,32,30,[2,3],'行政楼、仲云楼和希文楼'),
 '02_library':('S',-134,52,25,30,[4,5],'箴华音乐厅、钱宁楼和达夫图书馆'),
 '03_north':('S',24,210,52,30,[10,11],'游泳馆、教师公寓和教学综合楼'),
 '04_south':('S',-237,283,54,16,list(range(1,15)),'南立面'),
 '05_east':('E',-15,245,54,24,list(range(1,15)),'东立面'),
 '06_north':('N',-283,237,54,16,list(range(1,15)),'北立面'),
 '07_west':('W',-245,15,54,24,list(range(1,15)),'西立面')}
BOTTOM=-.5
def selection(tag,zones):
    def select(g,v,f):
        k=int(g['col'][:2])
        if k not in zones:return False
        if tag=='03_north' and k==10:
            if v[:,1].max()<130:return False
            if v[:,1].min()<130:return v[f[:,0],1]>130
        return True
    return select
def orient(k,x0,x1,top):
    c=(x0+x1)/2;z=(top+BOTTOM)/2
    r=np.float64(dict(S=(1,0,0),N=(-1,0,0),E=(0,1,0),W=(0,-1,0))[k])
    v=np.cross([0.,0.,1.],r)
    A=c*r+np.float64([0.,0.,z])
    pos=A-v*450
    return {'pos':pos.tolist(),'look':A.tolist(),'ortho':x1-x0,'shift':0.},r,v
def make(tag,quick,folder):
    t=time.perf_counter()
    k,lo,hi,top,px,zones,title=SPEC[tag]
    if quick:px=6 if hi-lo<=260 else 4
    w,h=round((hi-lo)*px),round((top-BOTTOM)*px)
    assert w/(hi-lo)==h/(top-BOTTOM)
    cam,right,fw=orient(k,lo,hi,top)
    offsets=[]
    aa=1 if quick else 2
    for y in [0,h*aa//2,h*aa-1]:
        points,d=basis(cam,w*aa,h*aa,y,y+1)
        assert np.linalg.norm(d-fw,axis=1).max()<1e-7
        s=points@right;z=points[:,2]
        err=np.maximum(abs((s-lo)*px-(np.arange(w*aa)+.5)/aa),abs((top-z)*px-(y+.5)/aa))
        offsets.append(float(err.max()))
    assert max(offsets)<.002
    model=Building(select=selection(tag,zones))
    allpoints=model.xyz[np.unique(model.tris)]
    pos=allpoints@right
    boundary=[float(pos.min()),float(pos.max()),float(allpoints[:,2].max())]
    assert lo<boundary[0]and boundary[1]<hi and top>boundary[2],(tag,boundary)
    nfaces=model.faces;groups=len(model.objs)-1
    del allpoints,pos
    rgb,labels=model.draw(cam,w*aa,height=h*aa,parallel=True)
    del model
    # Downsample premultiplied pixels. Keep edges free of the paper background.
    a=np.where(labels>0,255,0).astype('u1');del labels
    rgb[a==0]=0
    if aa>1:
        a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
        rgb=cv2.resize(rgb,(w,h),interpolation=cv2.INTER_AREA)
        edge=(a>0)&(a<255)
        rgb[edge]=np.clip(255*rgb[edge].astype('f4')/a[edge,None]+.5,0,255).astype('u1')
    pix=np.dstack([rgb,a])
    mask=a>100;vj,vi=np.nonzero(mask)
    assert len(vj)>w*h*.021 and vi.min()>0 and vi.max()<w-1 and vj.min()>0
    assert abs(top-vj.min()/px-boundary[2])<.58,(tag,top-vj.min()/px,boundary)
    target=folder/(tag+'.png')
    tmp=target.with_suffix('.tmp')
    Image.fromarray(pix).save(tmp,format='PNG',compress_level=5)
    tmp.replace(target)
    print(tag,w,h,groups,nfaces,tuple(round(x,3)for x in boundary),'%.1f s'%(time.perf_counter()-t),flush=True)
    return dict(id=tag,title=title,file=target.relative_to(ROOT).as_posix(),sha256=digest(target),size=[w,h],pixels_per_m=px,
        direction=k,zones=zones,groups=groups,triangles=nfaces,origin_E_N_U=cam['pos'],view=fw.tolist(),right=right.tolist(),
        left=lo,right_m=hi,top=top,bottom=BOTTOM,highest_z=round(boundary[2],4),limits=[round(t,4)for t in boundary[:2]],offset_px=max(offsets))
def main():
    quick='test'in sys.argv
    dest=W/'elevation-tests'if quick else H
    dest.mkdir(exist_ok=True,parents=True)
    records=[]
    for tag in SPEC:
        records.append(make(tag,quick,dest));gc.collect()
    if not quick:
        data=dict(study='Orthographic projections from the same model. Eye faces north in 01–04, west in 05, south in 06 and east in 07. No plants or off-campus context. 03 excludes the gym. Subgrade geometry below -0.5 m is clipped. Sizes in metres of the local model. No measured-height claim.',
         units='metres',face_sha256=digest(W/'campus.npz'),text_sha256=digest(W/'glyphs.npz'),plates=records)
        (ROOT/'evidence/elevations.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':main()
