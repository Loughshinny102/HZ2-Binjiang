"""Reproject the fixed design against the snow view in the school's gallery.
Gate and pool basin geometry stay fixed. This view informs the final stone. Unknown crop and snow cover.
"""
import numpy as np,math,json
from scipy.optimize import least_squares
from fit_entry import pose,projection
from quarry import detailed,silhouette,chosen,three_view,snow_profile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
frame={'w':900,'h':584}
prior=np.array([8.,51.,1.74,185.,-.8,.0,1574.,0.,0.])
sigma=np.array([7.,4.,.35,9.,4.,.73,252.,11.,13.])
def local(x,y,ang):
    a=math.radians(ang)
    def calc(v):
        return v@np.array([[math.cos(a),math.sin(a),0.],[-math.sin(a),math.cos(a),0.],[0.,0.,1.]])+[x,y,0.]
    return calc
panel=local(4.05,6.08,.85)
well=local(6.25,35.63,.52)
p=panel(np.array([[4.34,1.21,2.83],[-4.34,1.21,2.83],[-6.08,1.064,2.33],[-7.20,.74,3.06],[-7.20,.74,.05],[0,2.95,.24]]))
full=well(detailed(chosen,140,45))
initial=well(silhouette(three_view,140,45))
# Points on the near and far inner edges (the top of the dark curb).
coping=well(np.array([[-7.37,7.367,.443],[7.37,7.367,.443],[-7.37,-7.367,.443],[7.37,-7.367,.443]]))
target=np.array([[486,275],[736,274],[788,288],[823,270],[823,355],[615,357],[84,313],[469,311],[223,181],[373,406],[90,516],[878,535],[468,384],[870,387]],float)
scale=np.array([[3,3],[3,3],[4,4],[4,6],[4,5],[10000,6],[5,3],[4,3],[10000,13],[10000,6],[10000,5],[10000,5],[10000,6],[10000,6]],float)
labels='mottoL mottoR wing post_top post_base bed joinL joinR crown base nearL nearR farL farR'.split()
def project(camera,model=full):
    def pr(s):return projection(camera,frame,s)
    a=pr(model[45]);b=pr(model.reshape(-1,3)[::4]);c=pr(coping).reshape(-1,2,2)
    result=[*pr(p),a[a[:,0].argmin()],a[a[:,0].argmax()],b[b[:,1].argmin()],b[b[:,1].argmax()]]
    for x,(q,r) in zip(target[-4:,0],np.repeat(c,2,axis=0)):
        result.append(q+(r-q)*(x-q[0])/(r[0]-q[0]))
    return np.asarray(result)
def fit(excluded=(),model=full):
    m=scale.copy()
    for i in excluded:m[i]=1.e9
    def err(t):
        d=project(prior+t*sigma,model)-target
        return np.r_[t,(d/m).ravel()]
    s=least_squares(err,np.zeros(9),loss='soft_l1',f_scale=2.,max_nfev=160)
    return prior+s.x*sigma
def joint(model):
    # Fit the same camera to all the manually marked points and to
    # the estimated underlying profile. We retain a separate landmarks-only
    # fit for comparisons withholding a single point.
    theta=np.linspace(0,math.tau,32,endpoint=False)
    axes=np.stack([np.cos(theta),np.sin(theta)])
    surface=(snow_profile@axes).max(0)
    def cost(t):
        c=prior+t*sigma
        err=(project(c,model)-target)/scale
        e=(projection(c,frame,model.reshape(-1,3)[::4])@axes).max(0)-surface
        return np.r_[t,err.ravel(),e*.69/5.26]
    c=prior+least_squares(cost,np.zeros(9),loss='soft_l1',f_scale=2.5,max_nfev=85).x*sigma
    e=(projection(c,frame,model.reshape(-1,3))@axes).max(0)-surface
    return c,round(np.sqrt(np.mean(e*e)),3)
def main():
    c,profile=joint(full)
    delta=project(c)-target;delta[scale>500]=0.
    omitted=np.vstack([project(fit([i]))[i] for i in range(len(scale))])-target;omitted[scale>500]=0.
    print(c.round(3),c[6]*36/900)
    def describe(d):
        q=np.linalg.norm(d,axis=1)
        return dict(rms=np.sqrt(np.mean(q*q)).round(3),median=np.median(q).round(3),max=np.max(q).round(3))
    previous,profile0=joint(initial)
    pre=project(previous,initial)-target;pre[scale>500]=0.
    print('Original, current, camera-only holdout',describe(pre),describe(delta),describe(omitted))
    for tag,a,b in zip(labels,delta,omitted):print(tag,a.round(2),b.round(2))
    info={'title':'SC42 · 涌泉池向南 · 2013-01-04','time':'2013-01-04 14:45:06','size_px':[900,584],
          'assumptions':'Points and estimated profile inform the camera fit. The camera-only holdout comparison omits one point and all silhouette data from the camera fit, keeping the shape fixed. The final stone uses this additional view. Dimensions and offsets of the gate and pool are fixed. The missing axes only identify heights and the crown mark lies underneath the observed snow cap. No calibration of radial distortion. The frame predates the other views by several years. Unknown crop.',
          'profile_rms_px':profile,'previous_profile_rms_px':profile0,'previous_pose':previous.tolist(),'previous_summary':describe(pre),'previous_residuals_px':pre.round(3).tolist(),'camera_to_world':pose(*c[3:6]).tolist(),'pose':c.tolist(),'horizontal_shift':-c[7]/900,'vertical_shift':c[8]/900,'lens_mm_at_36mm':c[6]*36/900,'observed':dict(zip(labels,target.tolist())),'weights_px':scale.tolist(),'residuals_px':delta.round(3).tolist(),'fitted':describe(delta),'held_residuals_px':omitted.round(3).tolist(),'point_withheld':describe(omitted)}
    (root/'evidence/reverse-fit.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':main()
