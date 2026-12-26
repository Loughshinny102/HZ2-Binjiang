"""Measure the sports canopy, stand and support clearances from the built meshes.

No Blender, photographs, source model imports or group indices are needed.
Call check() from a sibling check script, or run with --root <project>.
"""
import argparse
import json
from pathlib import Path
import numpy as np
import shapely as shp

COURTS='六片篮球场与球架'
TRUSS='拱形桁架'
FABRIC='白色张拉膜'
ROOF='司令台 · 卷边雨篷及照明'

def require(ok,message):
    if not ok:raise ValueError('Covered court: '+message)

def frame(p,m):
    # Select the two large horizontal faces of the rectangular base.
    n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    slab=p[(m=='courtR')&(abs(n[:,2])>1000.)&(np.ptp(p[:,:,2],axis=1)<.0001)]
    require(len(slab)==2,'cannot locate playing slab')
    top=slab[np.argmax(slab[:,0,2])]
    edges=np.roll(top,-1,axis=0)-top
    north=edges[np.argmax(np.linalg.norm(edges,axis=1))].copy()
    if north[1]<0:north*=-1
    north/=np.linalg.norm(north)
    west=np.cross([0.,0.,1.],north)
    return top.mean(axis=0),np.column_stack((north,west,[0.,0.,1.]))

def cross_section(p):
    # The canopy extrusion has a constant cross-section. Its long faces
    # provide one edge each at the south end, including both round returns.
    q=p[np.ptp(p[:,:,0],axis=1)>90.]
    indices=np.argsort(q[:,:,0],axis=1)[:,:2]
    ends=q[np.arange(len(q))[:,None],indices,1:]
    rings=shp.polygonize(shp.linestrings(ends))
    require(len(rings.geoms)==1 and rings.area>20,'open or missing rolled-roof section')
    return rings.geoms[0]

def clearance(section,q):
    # The hull of the projected vertices contains either diagonal of each
    # quad. Ignoring the finite length of the extrusion is conservative.
    # Cull only faces more than 3 m from the section on a single axis.
    lo,hi=np.reshape(section.bounds,(2,2))
    yz=q[:,:,1:]
    sel=((yz.min(axis=1)<=hi+3.)&(yz.max(axis=1)>=lo-3.)).all(axis=1)
    require(sel.any(),'structure missing near the stand')
    hulls=shp.convex_hull(shp.linestrings(yz[sel]))
    d=shp.distance(hulls,section)
    require(np.isfinite(d).all() and d.min()<3.,'section distance out of range')
    require(d.min()>.01,'roof touches a truss, membrane, seam or attachment')
    return round(float(d.min()),5)

def sole(p,m,material,tri=False):
    # Downward-facing foot plates are quads. Round fence caps are fans
    # of triangles, represented by repeating the first vertex at the end.
    a=p[m==material]
    z=a[:,:,2]
    nz=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0])[:,2]
    small=(a[:,0]==a[:,3]).all(axis=1)
    keep=(np.ptp(z,axis=1)<.0001)&(z[:,0]<.05)&(nz<-.000001)&(small==tri)
    return a[keep]

def check(root=None):
    root=Path(root) if root else Path(__file__).resolve().parents[1]
    w=root/'work'
    db=json.loads((w/'campus.json').read_text(encoding='utf-8-sig'))
    with np.load(w/'campus.npz') as data:
        def get(name,lod=0):
            hits=[g for g in db['groups'] if g['name']==name and g['lod']==lod]
            require(len(hits)==1,f'expected one {name} at LOD {lod}')
            g=hits[0]
            k=g['key']
            faces=data[k+'f'].copy()
            tr=faces[:,3]<0
            faces[tr,3]=faces[tr,0]
            p=(data[k+'v']-origin)@axes
            return p[faces],np.asarray(g['mats'])[data[k+'m']]
        origin,axes=np.zeros(3),np.eye(3)
        origin,axes=frame(*get(COURTS))
        court,cm=get(COURTS)
        roof=cross_section(get(ROOF)[0])
        truss,tm=get(TRUSS)
        gaps={'truss':clearance(roof,truss),'truss_detail':clearance(roof,get(TRUSS,1)[0]),
              'membrane':clearance(roof,get(FABRIC)[0]),'membrane_detail':clearance(roof,get(FABRIC,1)[0])}
    bases={'arch':sole(truss,tm,'slate'),'practice':sole(court,cm,'sportgreen'),
           'regular':sole(court,cm,'zinc'),'fence_foot':sole(court,cm,'gun',True),
           'fence_post':sole(court,cm,'courtFence',True)}
    counts={}
    embed={}
    slab=court[(cm=='courtR')&(np.ptp(court[:,:,0],axis=1)>90.)
               &(np.ptp(court[:,:,1],axis=1)>30.)]
    lo=slab[:,:,:2].min(axis=(0,1))
    hi=slab[:,:,:2].max(axis=(0,1))
    for k,pts in bases.items():
        n=6 if k.startswith('fence') else 1
        require(len(pts)>0 and len(pts)%n==0,k+' foot plates missing')
        counts[k]=len(pts)//n
        require((pts[:,:,:2]>lo-.0001).all() and (pts[:,:,:2]<hi+.0001).all(),k+' outside the slab')
        depth=-pts[:,:,2]*1000.
        require(depth.min()>=-.01 and depth.max()<15.,k+' floating or buried')
        embed[k]=[round(float(depth.min()),2),round(float(depth.max()),2)]
    require([counts[k] for k in ('arch','practice','regular')]==[28,6,12],'support count changed')
    require(counts['fence_post']==counts['fence_foot']>=80,'missing fence foot or post')
    shoes=bases['arch'].reshape(-1,3)
    posts=bases['fence_foot'].reshape(-1,3)
    practice=bases['practice'][:,:,0]
    pairs=np.argsort(practice.mean(axis=1))
    adjacent=practice[pairs[1:]].min(axis=1)-practice[pairs[:-1]].max(axis=1)
    # These are separating-axis bounds, not distances between nominal centres.
    sides={'east':posts[:,1].min()-shoes[shoes[:,1]<0,1].max(),
           'west':shoes[shoes[:,1]>0,1].min()-posts[:,1].max()}
    end=posts[abs(posts[:,1])<3.,0]
    courts={'north_fence':end[end>0].min()-practice.max(),
            'south_fence':practice.min()-end[end<0].max(),
            'adjacent':adjacent.min()}
    require(min(sides.values())>.005,'arch and fence bases intersect')
    require(min(courts.values())>.01,'practice base overlaps fence or adjacent base')
    def metres(d):return {k:round(float(v),5) for k,v in d.items()}
    return {'roof_lower_bound_m':gaps,'fence_to_arch_min_m':metres(sides),
            'practice_base_min_m':metres(courts),'supports':counts,
            'embed_range_mm':embed,'slab_top_world_m':round(float(origin[2]),5)}

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path)
    print(json.dumps(check(cli.parse_args().root),ensure_ascii=False,indent=2))

