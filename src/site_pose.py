"""Exact camera matrices and centre rays of the ten perspective studies.
The eye, lens, shift and orientation are native scene data. The rotation
pivot is a navigation aid. No image is needed to reproduce these data.
"""
import json,math,sys
import numpy as np
from site_angles import ROOT,VIEWS,TITLES,dimensions
NEAREST={'heqin':'trackside','westcourt':'skywalk','grandstand':'trackside','canopy':'trackside',
         'courts':'layup','forecourt':'natatorium','poolvault':'natatorium','timing':'trackside',
         'gym':'gum','redbrick':'trackside'}
DIST={'heqin':59,'westcourt':22,'grandstand':34,'canopy':33,'courts':37,'forecourt':20,
      'poolvault':83,'timing':11,'gym':25,'redbrick':56}
def lens_rotation(basis, centre):
    """Quaternion xyz from the centre-ray control rig to the optical frame.

    Both bases use camera-local X right, Y up and Z backwards. The resulting
    relative rotation also works after converting the world from Z-up to Y-up.
    The positive scalar component is recoverable from the unit norm.
    """
    forward=np.asarray(centre,dtype=float)
    forward=forward/np.linalg.norm(forward)
    right=np.cross(forward,[0.,0.,1.])
    assert np.linalg.norm(right)>.0001
    right/=np.linalg.norm(right)
    rig=np.column_stack((right,np.cross(right,forward),-forward))
    model=np.asarray(basis,dtype=float)
    assert model.shape==(3,3) and np.max(np.abs(model.T@model-np.eye(3)))<1e-4
    d=rig.T@model
    s=2*math.sqrt(1+np.trace(d))
    q=np.array([d[2,1]-d[1,2],d[0,2]-d[2,0],d[1,0]-d[0,1]])/s
    assert float(q@q)<.25
    return [round(float(c),9)for c in q] if np.linalg.norm(q)>1e-7 else []


def pose(key):
    (w,h),world,ev,values=VIEWS[key]
    *xyz,az,el,roll,f,sx,sy=values
    a,b,g=map(math.radians,[az,el,roll]);s=math.sin;k=math.cos
    i=np.array([k(a),-s(a),0.])
    j=np.array([-s(a)*s(b),-k(a)*s(b),k(b)])
    d=np.array([s(a)*k(b),k(a)*k(b),s(b)])
    right,up=i*k(g)+j*s(g),j*k(g)-i*s(g)
    view=np.eye(4)
    view[:3,:3]=np.array([right,up,-d])
    view[:3,3]=-view[:3,:3]@xyz
    n=.055;far=14500.
    # Horizontal sensor fit. The final long edge is exact, short edge rounded
    # to a pixel. Reuse real export dimensions for the vertical film gate.
    W,H=dimensions(key,3840);h=w*H/W
    lens=np.array([[2*f/w,0.,-2*sx/w,0.],[0.,2*f/h,2*sy/h,0.],[0.,0.,-(far+n)/(far-n),-2*far*n/(far-n)],[0.,0.,-1.,0.]])
    ray=d-right*sx/f+up*sy/f
    ray=ray/np.linalg.norm(ray)
    return dict(view=view.tolist(),clip_from_world=(lens@view).tolist(),centre_ray=ray.tolist(),
             aim=(np.array(xyz)+DIST[key]*ray).tolist(),station=NEAREST[key],film=W/H,ortho=0,ev=ev)
def entries():
    cameras={c['key']:c for c in json.loads((ROOT/'assets/cameras.json').read_bytes())['cameras']}
    assert set(NEAREST.values())<={p['key']for p in json.loads((ROOT/'assets/panorama.json').read_bytes())}
    result=[]
    for k in VIEWS:
        world=cameras[VIEWS[k][1]]
        shot=dict(**pose(k),sun=world['sun'],rot=world['rot'],gold=False)
        result.append(dict(key='site-'+k,name=TITLES[k],shot=shot))
    return result
def projection_error(scene,key):
    # Compare independently against Blender's evaluated data in a reopened .blend.
    import bpy
    q=pose(key)
    inv=np.linalg.inv(q['clip_from_world'])
    w,h=dimensions(key,3840)
    camera=scene.camera
    proj=camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=w,y=h,scale_x=1.,scale_y=1.)
    actual=np.array(proj,dtype=float)@np.linalg.inv(np.array(camera.matrix_world,dtype=float))
    offsets=[]
    for i in np.linspace(-.95,.95,7):
        for j in np.linspace(-.95,.95,7):
            v=actual@inv@np.array([i,j,.996,1.])
            offsets.append(float(np.linalg.norm((v[:2]/v[3]-[i,j])*[w*.5,h*.5])))
    err=max(offsets)
    assert err<.1,(key,err)
    return round(err,6)
def audit():
    from check_cameras import check
    plants=json.loads((ROOT/'work/campus.json').read_bytes())['plants']
    poses=[]
    for k in VIEWS:
        a,b,c=pose(k)['centre_ray']
        poses.append((k,*VIEWS[k][-1][:3],math.atan2(a,b),math.asin(c)))
    result=check(poses,plants,True)
    groups=result.pop('panoramas')
    for row in groups:
        assert row['nearest']>.1 and row['axis']>1 and row['trunk_distance_xy']>.45,row
    result['cameras']=groups
    result['reference']='Site views, including film shift. Numbers describe the model only. No source images are required.'
    result['data']=entries()
    out=ROOT/'evidence/site-cameras.json'
    out.write_bytes(json.dumps(result,ensure_ascii=False,indent=1).encode('utf8'))
    print(len(groups),'site cameras',out.name)
if __name__=='__main__':audit()
