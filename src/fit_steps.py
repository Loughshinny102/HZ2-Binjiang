"""Approximate the two flights at 蕙兰之厅 from an elevated panorama.
Image points are measured on a 1880 x 1280 rectilinear view cropped at x=570.
No panorama pixels are needed to run this calculation.
"""
from fit_entry import pose,projection
from pathlib import Path
from scipy.optimize import least_squares
import numpy as np, math,json
ROOT=Path(__file__).resolve().parents[1]
def frame(x,y,ang):
    a=math.radians(ang);t=np.array([x,y,0.])
    R=np.array([[math.cos(a),-math.sin(a),0.],[math.sin(a),math.cos(a),0.],[0.,0.,1.]])
    return lambda p:t+p@R.T,lambda p:(p-t)@R

hall,local=frame(-62.85,31.91,46.06)
pool,_=frame(6.25,35.63,.52)
gate,_=frame(4.05,6.08,.85)
source='https://www.720yun.com/t/dfvksyqms2y?scene_id=46373557'
world={
'poolNW':pool([-7.55,7.55,.443]),'poolNE':pool([7.55,7.55,.443]),
'poolSE':pool([7.55,-7.55,.443]),'poolSW':pool([-7.55,-7.55,.443]),
'gateW':gate([-4.34,1.18,2.84]),'gateE':gate([4.34,1.18,2.84]),
'bedW':gate([-6.32,2.96,.239]),'bedE':gate([6.32,2.96,.239]),
'towerW':hall([39.98,-3.41,1.02]),'towerE':hall([46.9,-3.41,1.02]),
'towerCorniceW':hall([39.98,-3.41,20.1]),'towerCorniceE':hall([46.9,-3.41,20.1]),
'stairwell':hall([1.66,-2.65,1.02]),'clock':hall([5.92,-.115,18.18]),
'porticoCorner':hall([9.1,0,1.02]),'porticoTop':hall([9.1,0,6.94]),
**{'pot'+str(i+1):hall([x,-.83,1.06])for i,x in enumerate([15.1,18.37,31.35,34.57])}}
markers=np.array([[594,376],[708,419],[664,517],[551,470],[515,600],[588,627],[494,599],[599,638],[433,219],[481,205],[441,107],[495,92],[177,300],[184,178],[225,268],[220,237],[267,261],[285,255],[374,230],[394,225]],'f8')
offset=np.array([570,0])
sigma=np.r_[[3.5]*4,[6]*4,[4]*4,[7,7,6,6],[5]*4]
view=dict(w=1880,h=1280)
prior=np.array([23.,-79.,179.,-26.,-53.,0.,1614.,0.,0.])
spread=np.array([60,75,90,13,18,1.1,620.,.01,.01])
def fit(exclude=()):
    a=sigma.copy()
    for i in exclude:a[i]=1.e6
    def fun(x):
        return np.r_[x,((project(prior+x*spread)-markers)/a[:,None]).ravel()]
    r=least_squares(fun,np.zeros(len(prior)),loss='soft_l1',f_scale=2.05,max_nfev=260)
    return prior+r.x*spread
def project(cam):return projection(cam,view,list(world.values()))-offset
def lift(camera,x,y,z):
    x0,y0,h,a,e,r,f,u,v=camera
    d=pose(a,e,r)@np.array([x+offset[0]-940-u,640-y+v,-f])
    return local(camera[:3]+d*(z-h)/d[2])
# Visible kinks. South side of the lower flight is partly under the canopy.
corners={
'upperWest':(235,284,1.03),'upperSW':(336,314,1.03),'upperSE':(491,269,1.03),'upperEast':(533,197,1.03),
'middleSW':(336,326,.49),'middleSE':(496,280,.49),
'lowerSW':(308,354,.49),'lowerSE':(487,302,.49),
'toeSW':(308,365,.064),'toeSE':(493,310,.064),
'planterL':(347,326,.49),'planterR':(388,314,.49)}
def record():
    from terrace import edge,outline
    c=fit()
    names=list(world)
    residual=project(c)-markers
    err=np.linalg.norm(residual,axis=1)
    summary=dict(source=source,title='蕙兰之厅前 · 两段石阶',image='1880 x 1280 rectilinear view from the aerial panorama, crop offset (570,0). Screen coordinates are for the crop.',
          assumptions='Estimate the breaklines by intersecting the viewing rays with three ground elevations. Four risers per flight inferred from SC33. Upper hall floor 1.027 m, middle landing 0.545 m and plaza 0.063 m. The west return is partly under a tree. Boundaries and the welcome display are approximations. Monocular view with no surveyed control; samples from the same frame do not establish independent accuracy.',
          hall_origin=[-62.85,31.91,0],east_to_local_x_deg=46.06,pose=c.round(7).tolist(),
          marks=[dict(key=k,xyz=pt.round(4).tolist(),observed_xy=uv.tolist(),residual_px=e.round(3).tolist())for k,pt,uv,e in zip(names,world.values(),markers,residual)],
          median_px=round(float(np.median(err)),3),rms_px=round(float(np.mean(err*err)**.5),3),
          edges={},points={})
    for name in ('upper','lower'):
        for i in range(4):
            summary['edges'][name+str(i+1)]=np.round(edge(name,i),4).tolist()
    for k,v in corners.items():
        vals=np.stack([lift(fit(ex),*v)[:2]for ex in ([j]for j in range(len(names)))])
        t=lift(c,*v)
        summary['points'][k]={'screen':v[:2],'local_xyz':t.round(3).tolist(),'omit_one_anchor_max_shift_m':round(np.linalg.norm(vals-t[:2],axis=1).max(),3)}
    assert outline('upper',3).difference(outline('lower',0)).area<.001
    (ROOT/'evidence/terrace-fit.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
    print('20 terrace anchors, median',summary['median_px'],'px')
if __name__=='__main__':record()

