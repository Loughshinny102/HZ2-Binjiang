"""Campus light volume for the offline model. Compute only from local geometry and lights.
Voxel layer k covers height ((k + .5)/4)^2 m. Each wall hit is tested at the lamp centre.
The grid records approximate incident irradiance, before material response or gamma.
"""
from pathlib import Path
import sys,struct,json,math,gzip,time,hashlib
import numpy as np
from PIL import Image
R=Path(__file__).resolve().parents[1]
W=R/'work'
sys.path.insert(0,str(W/'geo_deps'))
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh
def occluders():
    with gzip.open(W/'model.glb.gz','rb') as f:
        magic,v,size,n,tag=struct.unpack('<4s4I',f.read(20))
        assert magic==b'glTF' and v==2
        doc=json.loads(f.read(n))
        n,typ=struct.unpack('<I4s',f.read(8));blob=f.read(n)
    def read(i):
        a=doc['accessors'][i];view=doc['bufferViews'][a['bufferView']]
        assert 'byteStride'not in view and 'sparse'not in a
        k={5126:'f4',5123:'u2',5125:'u4'}[a['componentType']]
        return np.frombuffer(blob,k,count=a['count']*(3 if a['type']=='VEC3'else 1),offset=view.get('byteOffset',0)+a.get('byteOffset',0))
    faces=[];pts=[];idx=0
    for ob in doc['nodes']:
        if ob.get('extras',{}).get('kind')!='architecture':continue
        for prim in doc['meshes'][ob['mesh']]['primitives']:
            m=doc['materials'][prim['material']]['name']
            if m in ['clear','light','water','glass','blueglass']:continue
            p=read(prim['attributes']['POSITION']).reshape(-1,3)
            f=read(prim['indices']).reshape(-1,3).astype('i4')
            p=p[:,[0,2,1]].copy();p[:,1]*=-1.
            pts.append(p);faces.append(f+idx);idx+=len(p)
    scene=EmbreeScene()
    obj=TriangleMesh(scene,np.vstack(pts),np.vstack(faces))
    assert idx>100000
    return scene,obj,idx
def field():
    lights=json.loads((R/'assets/luminaires.json').read_text('utf8'))['lights']
    when=time.time();scene,accel,n=occluders()
    ox,oy,spacing=-144.,-5.,.75
    nx,ny,nz=512,320,24
    X=ox+(np.arange(nx)+.5)*spacing;Y=oy+(np.arange(ny)+.5)*spacing;Z=((np.arange(nz)+.5)*.25)**2
    rgb=np.zeros((nz,ny,nx,3),'f4');records=[];rays=0;hit=0
    for i,d in enumerate(lights):
        p=np.array(d['pos'],'f4');axis=np.array(d['dir'],'f4')
        power=float(d['power']);radius=min(28,math.sqrt(power)*2.46+2)
        if d['name'].startswith(('六和路','东信大道')):continue
        ix,iy,iz=[np.nonzero(abs(q-c)<radius)[0] for q,c in zip((X,Y,Z),p)]
        if not len(ix)*len(iy)*len(iz):continue
        sl=tuple(slice(u.min(),u.max()+1) for u in (iz,iy,ix))
        xi=X[ix][None,None,:]-p[0];yi=Y[iy][None,:,None]-p[1];zi=Z[iz][:,None,None]-p[2]
        dsq=xi**2+yi**2+zi**2
        r=np.sqrt(dsq+.00001)
        align=(axis[0]*xi+axis[1]*yi+axis[2]*zi)/r
        if d['kind']=='AREA':
            end=math.cos(d['spread']*.52)
            flux=power/math.pi*np.clip((align-end)/(1-end),0,1)**.9/(dsq+.22+.27*d['width']*d['height'])
            # A little spill from frosted fixtures onto nearby walls.
            flux+=power*.005/(dsq+1)
        else:
            end=math.cos(d['cone']*.505)
            cone=np.clip((align-end)/max(.005,(1-end)*d['blend']),0,1)
            flux=power/(4*math.pi)*cone*cone*(3-2*cone)/(dsq+.37)
        flux*=np.minimum(1,np.maximum(0,2*(1-r/radius)))**2
        sel=flux>.008
        if not sel.any():continue
        directions=np.stack([np.broadcast_to(c,sel.shape)[sel]for c in (xi,yi,zi)],1).astype('f4')
        directions/=r[sel,None]
        src=np.asarray(p+directions*.047,'f4')
        dist=scene.run(src,directions,query='DISTANCE')
        stop=dist<r[sel]-.175
        rays+=len(dist);hit+=int(stop.sum())
        result=flux[sel]*np.where(stop,.069,1.)
        rgb[sl][sel]+=np.minimum(result,14)[:,None]*np.array(d['color'])[None,:]
        if d['kind']=='AREA' and not d['name'].startswith(('铭牌','校名','小食','达夫','迎宾','餐厅','转角','美食街','塔尖','檐下')):
            records.append([*p.round(4).tolist(),*d['color'],round(float(power),2)])
    rgb[:,0,:,:]=rgb[:,-1,:,:]=rgb[:,:,0,:]=rgb[:,:,-1,:]=0
    rgb[-1]*=0
    # Square-root encoding with a soft shoulder; sampling is bilinear per XY plane.
    packed=np.uint8(np.clip(np.sqrt(rgb/(rgb+2.5))*255+.5,0,255))
    tiles=packed.reshape(6,4,ny,nx,3).transpose(0,2,1,3,4).reshape(6*ny,4*nx,3)
    p=W/'irradiance.png'
    Image.fromarray(tiles).save(p,compress_level=8)
    (W/'fixtures.json').write_text(json.dumps(records,separators=(',',':')),'utf8')
    report={'source_lights':len(lights),'display_glows':len(records),'origin_EN':[ox,oy],'spacing_m':spacing,'samples':[nx,ny,nz],
            'z_m':Z.tolist(),'shadow_vertices':n,'rays':rays,'blocked':hit,'bytes':p.stat().st_size,
            'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
            'purpose':'Approximate local evening light and shadows in the orbit viewer. The campus model excludes roadside fixtures outside the grounds. Not a lux survey.'}
    print(report,round(time.time()-when,1))
    assert not np.isnan(rgb).any() and len(records)>90 and rays>100000 and hit>5000
    (R/'evidence/irradiance.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':field()

