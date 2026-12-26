"""Visible edges projected directly from the campus mesh into site cameras.
The transparent plates use no photographic pixels or data from the render.
"""
from pathlib import Path
import json,math,time,sys,gc
import cv2,numpy as np
from PIL import Image
from ink import Building,unit,digest
from site_angles import VIEWS,ROOT,dimensions
from site_pose import pose
cv2.setNumThreads(2)
def rays(key):
    q=pose(key)
    m=np.asarray(q['view'])
    rot=m[:3,:3]
    origin=-rot.T@m[:3,3]
    (W,H),_,_,p=VIEWS[key]
    w,h=dimensions(key,3840)
    focal,sx,sy=(np.array(p[-3:])*w/W).astype('f4')
    # Reuse actual integer render size after horizontal film fitting.
    x=(np.arange(w,dtype='f4')+.5-w/2-sx)/focal
    y=(-np.arange(h,dtype='f4')-.5+h/2+sy)/focal
    column=x[:,None]*rot[0].astype('f4')-rot[2].astype('f4')
    rows=y[:,None]*rot[1].astype('f4')
    check=np.asarray(q['clip_from_world'])
    deviations=[]
    for a,b in [(0,0),(w//2,h//2),(w-1,h-1),(w-1,0),(0,h-1)]:
        r=column[a]+rows[b]
        v=check@np.r_[origin+20*r,1.]
        deviations.append(float(np.linalg.norm((w*.5*(v[0]/v[3]+1)-a-.5,h*.5*(1-v[1]/v[3])-b-.5))))
    assert max(deviations)<.003,(key,deviations)
    return origin.astype('f4'),column,rows,focal,round(max(deviations),7)
def visor(key,p,vec,D,ids,mat,nor):
    if key not in ('grandstand','canopy'):return
    # Add the unobstructed face of the standby display put up for these two plates.
    a=math.radians(89.55)
    nx,ny=-math.sin(a),math.cos(a)
    u,v=p[0]-118.65,p[1]-106.42
    denom=vec[:,0]*nx+vec[:,1]*ny
    t=(6.57-u*nx-v*ny)/np.where(np.abs(denom)>1.e-7,denom,1.e-7)
    across=(u+t*vec[:,0])*ny-(v+t*vec[:,1])*nx
    z=p[2]+t*vec[:,2]-.149
    mask=(t>0)&(t<D)&(np.abs(across)<=9.548)&(z>=3.791)&(z<=9.869)
    ids[mask]=65534;mat[mask]=0;nor[mask]=[-nx,-ny,0.];D[mask]=t[mask]
    return int(mask.sum())
def edges(model,key):
    p,C,R,focal,error=rays(key);w,h=len(C),len(R)
    out=np.zeros((h,w),'u1')
    block=38;hits=0;covered=0
    for v in range(0,h,block):
        a=max(0,v-2);b=min(h,v+block+2);l=b-a
        d=(C[None,:,:]+R[a:b,None,:]).reshape(-1,3)
        res=model.scene.run(np.tile(p,(len(d),1)),d,query='INTERSECT',output=True)
        ix=res['primID'];hits+=int((ix>=0).sum())
        dist=res['tfar'].clip(0,20000);norm=res['Ng']
        norm[ix<0]=0.;norm=unit(norm)
        obj=model.oid[ix];mat=model.mid[ix]
        covered+=visor(key,p,d,dist,obj,mat,norm)or 0
        cos=(norm*d).sum(-1);norm[cos>0]*=-1
        dot=np.abs(cos).reshape(l,w)
        obj=obj.reshape(l,w);mat=mat.reshape(l,w);norm=norm.reshape(l,w,3);dist=dist.reshape(l,w)
        strength=np.zeros((l,w),'f4')
        for ax in (0,1):
            def prev(t):return np.roll(t,1,axis=ax)
            sign=(obj==0)^(prev(obj)==0)
            crease=1-(norm*prev(norm)).sum(axis=-1)
            # Offset in image pixels after correcting for surface incidence.
            step=np.abs(dist-prev(dist))*np.minimum(dot,prev(dot))*focal/np.maximum(.12,np.maximum(dist,prev(dist)))
            mark=np.maximum.reduce([np.clip((step-1.15)*.29,0,.97),np.clip((crease-.07)*1.26,0,.76),
                 (mat!=prev(mat))*.39,(obj!=prev(obj))*.59])
            mark=np.where(sign,1.,np.where((obj!=0)&(prev(obj)!=0),mark,0.))
            # Gradually remove remote context. Do not draw edges around plant cards.
            near=np.minimum(dist,prev(dist))
            mark*=np.clip((148-near)/73,.0,1.)
            if ax:mark[:,0]=0.
            else:mark[0,:]=0.
            strength=np.maximum(strength,mark)
            strength=np.maximum(strength,np.roll(mark,-1,axis=ax)*.6)
        out[v:min(v+block,h)]=np.uint8(strength[v-a:min(v+block,h)-a]*255+.5)
    if key=='grandstand':assert covered>10000,covered
    # A blue-black halo separates the clear cyan line from sky and glass.
    kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))
    border=cv2.GaussianBlur(cv2.dilate(out,kernel),(3,3),.66)
    mid=cv2.GaussianBlur(out,(3,3),.6)
    fg=np.maximum(mid,cv2.dilate(mid,np.ones((2,2),'u1')))
    # At normal viewing distance, several lines of a wire fence can
    # project within the same pixel. Keep the underlying scene visible.
    density=cv2.blur((fg>=32).astype('u1')*255,(27,27))
    gain=np.clip((228.-density.astype('f4'))/151.,.17,1.)
    idx=np.where(fg>=32,128+np.rint(fg*(127./255.)*gain),np.rint((border>>1)*gain)).astype('u1')
    im=Image.fromarray(idx)
    im.putpalette([q for k in range(256)for q in ([6,36,46]if k<128 else [130,250,255])])
    im.info['transparency']=bytes([min(156,round(k*1.28)) for k in range(128)]+[min(255,round(k*2.9))for k in range(128)])
    a=int((idx>=128).sum())
    assert .0006<a/(w*h)<.47,(key,a,w,h)
    return im,dict(size=[w,h],primary_hits=hits,standby_plate_samples=covered,line_px=a,max_projection_error_px=error)
def build():
    folder=ROOT/'drawings/site'
    folder.mkdir(exist_ok=True,parents=True)
    model=Building();stats={}
    for k in VIEWS:
        t=time.monotonic()
        im,rec=edges(model,k)
        dst=folder/(k+'.png')
        temp=dst.with_suffix('.tmp')
        im.save(temp,'PNG',compress_level=6)
        with Image.open(temp)as test:
            assert test.mode=='P' and 'transparency' in test.info
            test.verify()
        temp.replace(dst)
        stats[k]=dict(**rec,file=dst.relative_to(ROOT).as_posix(),sha256=digest(dst))
        print(k,rec['line_px'],rec['max_projection_error_px'],round(time.monotonic()-t,1),'s',flush=True)
        del im
        gc.collect()
    o=dict(triangles=model.faces,source_sha256=digest(ROOT/'work/campus.npz'),
      method='Primary ray hits on the physical scene. Visible part boundaries, material changes and depth and normal discontinuities. Excludes trees and city. Projection errors concern the camera transforms only.',
      plates=stats)
    (ROOT/'evidence/site-edges.json').write_bytes(json.dumps(o,ensure_ascii=False,indent=1).encode('utf8'))
if __name__=='__main__':build()
