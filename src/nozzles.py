"""Soft ellipse prior on individual fountain sprays. Two non-contemporaneous
exposures from 1 Dec 2021. Some jets may be off in one exposure and the smooth
prior need not represent any unobserved fixtures. Only visible estimates are used.
"""
import numpy as np,math,json
from pathlib import Path
loc=Path(__file__).resolve().parents[1]/'evidence'
from fit_entry import projection,pose
cameras=json.load(open(loc/'pool-fit.json',encoding='utf8'))['views']
origin=np.array([6.25,35.63,0.])
a=math.radians(.52);rot=np.array([[math.cos(a),math.sin(a),0.],[-math.sin(a),math.cos(a),0.],[0.,0.,1.]])
offsets=[([1280,1728],.75,1300./5616),([0,1834],1652./3776,940./5616)]
observed=[[[681,194],[748,196],[833,196],[929,199],[1032,196],[1125,196],[1281,184],[1291,182],[1254,175],[1217,171],[1164,169],[1106,169],[907,167],[845,167],[775,169],[724,172]],[[20,139],[266,124],[471,112],[1369,101],[1451,109],[1514,150],[1523,133]]]
from scipy.optimize import least_squares
def candidates(d):
 cx,cy,r,b,t,a=d
 cs,ss=np.cos(a),np.sin(a)
 g=np.column_stack((r*np.cos(t),b*np.sin(t)))
 return g@np.array([[cs,ss],[-ss,cs]]) + [cx,cy]
def proj(i,ls):
 c=cameras[i];w,h=c['size_px']
 o,s,r=offsets[i]
 ps=np.column_stack((ls,np.ones(len(ls))*.398))@rot +origin
 return (projection(c['pose'],dict(w=w,h=h),ps)/r-o)*s
base=np.array([.48,.15,4.91,4.76,-1.895,0])
st=np.array([.65,.68,.49,.52,.35,.38])
# arcs of near and far jets, indexed counter-clockwise
def angle(z,i,N):
 return (i*2*np.pi/N)+z[4]
def optimize(n,indices):
 def inp(d,i):
  return candidates([*d[:4],angle(d,indices[i],n),d[-1]])
 def err(v):
  d=base+v*st
  return np.r_[v,*[((proj(i,inp(d,i))-observed[i])/[17,3.1]).ravel() for i in range(2)]]
 res=least_squares(err,np.zeros(6),loss='soft_l1',f_scale=1.7,max_nfev=56)
 d=base+res.x*st
 ts=angle(d,np.arange(n),n)
 pts=candidates([*d[:4],ts,d[-1]])
 return res.cost,d,pts

A=np.r_[0:6,9:15,17:21].tolist()
B=[13,12,11,6,5,2,3]
def fit():
    d,z,p0=optimize(24,[np.asarray(A),np.asarray(B)])
    p=p0.copy(); rows=[]
    ids=sorted(set(A).union(B))
    for j in ids:
        def err(g):
            r=list((g-p0[j])/.39)
            for i,k in enumerate([A,B]):
                if j in k:
                    q=proj(i,g.reshape(1,2))[0]
                    r.extend((q-observed[i][k.index(j)])/[4.,6.2])
            return r
        p[j]=least_squares(err,p0[j]).x
        rows.append(p[j].round(3).tolist())
    items=[]
    for i,(k,idx) in enumerate([('sc35',A),('sc39',B)]):
        o,s,r=offsets[i]
        q=proj(i,p[idx])
        items.append(dict(id=k,crop_offset_original_px=o,rescale_after_crop=s,
            rows=[ids.index(u)for u in idx],observations_px=observed[i],projected_px=q.round(1).tolist()))
    doc=dict(note="Irregular active jets. Inferred associations and approximate water-plane heights. 24 angular slots are an interpolation prior. No claim of a particular equipment count. Only the 17 locations supported in at least one study are drawn.",offset_in_pool_m=rows,ellipse_prior=z.round(4).tolist(),projections=items)
    print(rows)
    (loc/'sprays.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':fit()
