"""Project the area on the campus datum inside each evaluated camera frustum."""
from pathlib import Path
import numpy as np, json, math, html
from ink import frame,cams,load
from shapely.geometry import shape,Polygon,box
from shapely.affinity import affine_transform
geometry=load('evidence/geometry.json')
x0,y0=geometry['origin_lon_lat'];sx,sy=geometry['per_degree']
def local(v):
    return affine_transform(shape(v),[sx,0,0,sy,-sx*x0,-sy*y0])
def polygons():
    field=[]
    for f in load('evidence/campus.geojson')['features']:
        p=f['properties'];layer=p['layer']
        if layer not in ('模型投影','OSM 场地'):continue
        if layer=='OSM 场地':
            cl='parcel' if p['osm']==388703034 else 'west'
        else:
            name=p['name']
            cl=('pond'if '水面' in name else 'turf'if '草坪'in name else
                'track' if '田径场'in name else 'court' if '排球区'in name else 'square' if '广场'in name else
                'reference' if '西区'in name else 'school')
        geom=local(f['geometry']).simplify(.28)
        pieces=[geom] if geom.geom_type=='Polygon'else list(geom.geoms)
        def coords(ring):
            return 'M'+' '.join('%.1f,%.1f'%(x,-y)for x,y,*_ in list(ring.coords)[:-1])+'Z'
        path=''.join(coords(q.exterior)+''.join(coords(r)for r in q.interiors)for q in pieces if q.geom_type=='Polygon')
        field.append({'layer':cl,'d':path})
    return field
def clip(polygon,eq):
    out=[]
    if not polygon:return out
    for a,b in zip(polygon,polygon[1:]+polygon[:1]):
        p,q=eq[:2]@a+eq[3],eq[:2]@b+eq[3]
        if p>=0:out.append(a)
        if (p>=0)!=(q>=0):out.append(a+(b-a)*p/(p-q))
    return out
def camera(key,spec):
    # Intersect x,y,z clip-space half planes with z=0. Includes lens shift.
    m=np.array(spec['clip_from_world'],dtype='f8')
    p,f,r,u=frame(cams[key])
    x,y,z=p.astype('f8')
    a,b=min(-251.,x-24.),min(-34.,y-24.)
    c,d=max(301.,x+24.),max(257.,y+24.)
    patch=list(np.array([(a,b),(c,b),(c,d),(a,d)],'f8'))
    for i in range(3):
        for sign in [1,-1]:patch=clip(patch,m[3]+sign*m[i])
    assert patch and len(patch)>2,key
    pts=np.array(patch);plane=np.c_[pts,np.zeros(len(pts)),np.ones(len(pts))]@m.T
    assert min(plane[:,3])>0 and np.max(np.abs(plane[:,:3]/plane[:,3:]))<=1.00001,key
    return {'viewBox':[round(float(t),2)for t in (a,-d,c-a,d-b)],
            'field':[[round(float(t),3)for t in pair]for pair in patch],
            'pos':p.tolist(),'forward':f.tolist(),'right':r.tolist(),'up':u.tolist(),
            'width':cams[key]['ortho'],'shift':cams[key]['shift'],'mm':cams[key]['lens']}
