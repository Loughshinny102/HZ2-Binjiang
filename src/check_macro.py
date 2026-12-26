"""Check leaf surfaces, veins, and occlusion using the actual waterlily lens."""
import json
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon
from macro_placement import _macro_leaf_moves

root=Path(__file__).resolve().parents[1]
data=root/'work/campus.npz'
db=json.loads(data.with_suffix('.json').read_bytes())
raw=np.load(data)
def layer(material):
    g=next(q for q in db['groups'] if material in q['mats'])
    v,f,m=[raw[g['key']+t] for t in 'vfm']
    # Match the world coordinates of the origin-rebased vertices in assemble.py.
    orig=(v.max(0)+v.min(0))*.5
    orig[2]=v.min(0)[2]
    orig=orig.round(3)
    v=(v-orig).astype('f8')+orig
    slots=np.full(len(v),-1,dtype='i4')
    slots[f[f>=0]]=np.repeat(m,(f>=0).sum(axis=1))
    mats=np.array(g['mats'])
    return v,f,mats[m],np.where(slots<0,'',mats[slots])
v,f,m,vm=layer('lilypad')
a,af,am,av=layer('lilyvein')
ids=np.flatnonzero(np.isin(m,['lilypad','lilypale','lilyolive','lilygreen']))
quad=ids[f[ids,3]>=0]
tri=np.concatenate((f[ids,:3],f[quad][:,[0,2,3]]))
tri_material=m[np.r_[ids,quad]]
centres=np.unique(f[ids[f[ids,3]<0],0])
cam=next(k for k in db['cameras'] if k['key']=='waterlily')
eye=np.array(cam['pos'])
front=np.array(cam['look'])-eye
front/=np.linalg.norm(front)
right=np.cross(front,[0.,0.,1.])
right/=np.linalg.norm(right)
up=np.cross(right,front)
def ray(x,y):
    direction=front+(right*(x-512)-up*(y-288-.015*1024))/(1024*104/36.)
    face=v[tri]
    p=face[:,0];t,u=face[:,1]-p,face[:,2]-p
    d=np.cross(direction,u);det=(t*d).sum(1);s=eye-p
    h=np.cross(s,t)
    with np.errstate(invalid='ignore',divide='ignore'):
        w1=(s*d).sum(1)/det;w2=(h@direction)/det
        depth=(u*h).sum(1)/det
    hit=np.flatnonzero((w1>=0)&(w2>=0)&(w1+w2<=1)&(depth>0))
    return [(str(tri_material[k]),float(round(depth[k],6))) for k in hit[np.argsort(depth[hit])]]
edits=_macro_leaf_moves(v,a,vm,av)
assert len(edits)==4
changed=[sl.start for obj,sl,delta in edits if obj==0]
def report(label):
    print(label)
    visible=[]
    for point in [(210,505),(180,489),(432,418),(432,441)]:
        hits=ray(*point)
        visible.append(hits[0][0])
        print('ray',point,hits)
    clearance=[]
    for i in changed:
        nearby=centres[np.linalg.norm(v[centres]-v[i],axis=1)<.48]
        def contour(j):
            faces=ids[f[ids,0]==j]
            n=int(np.sum(f[faces,3]<0))
            return Polygon(np.vstack((v[j,:2],v[j+2:j+2*n+1:2,:2]))).buffer(0)
        p=contour(i);others=[contour(j) for j in nearby if i!=j]
        overlap=sum(p.intersection(q).area for q in others)
        distance=min(p.distance(q) for q in others)
        print(f'{vm[i]} vertex {i}, overlap {overlap*1e4:.3f} cm2, nearest gap {distance*1e3:.3f} mm')
        clearance.append(distance)
    return visible,clearance
before,_=report('BEFORE')
assert before==['lilypale','lilypad','lilypad','lilyolive']
for obj,sl,delta in edits:
    layer_xyz=(v,a)[obj]
    layer_xyz[sl]+=delta
    print('pad' if obj==0 else 'veins',sl.start,sl.stop)
after,gaps=report('AFTER')
assert after==['lilypad']*4 and min(gaps)>.006
print('PASS: both crossings have cleared, including the adjacent pads.')

