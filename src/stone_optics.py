"""Optional four-view surface optimization. This prints the proposed coefficients.
The accepted rounded design is stored in quarry.chosen for deterministic builds."""
import sys,json,numpy as np,math,time
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'src'))
import reverse as v
import quarry as q
from scipy.optimize import least_squares
views=json.loads((root/'evidence/pool-fit.json').read_text('utf8'))['views']
angles=np.linspace(0,math.tau,32,endpoint=False)
dirs=np.stack((np.cos(angles),np.sin(angles)))
# Original unscaled photo. Estimate the surface under the mantle of snow.
win=q.snow_profile
observed=np.array([(pts@dirs).max(0)for pts in q.profiles+[win]])
camera0=v.fit(model=v.initial)
s0=np.zeros(6)
q.std[2:4]=[.181,.147];q.std[14:20]=[.085,.019,.014,.051,.027,.037]
sig=np.array([.23,.21,.437,.025,.019,.012])
def calc(p,r,res=0):
 return q.silhouette(np.r_[p,r],84 if not res else 140,25 if not res else 45)
def measure(p,r,c,res=0):
 A=calc(p,r,res)
 flat=A.reshape(-1,3);N=v.well(A)
 views4=views+[dict(pose=c,camera_to_world=v.pose(*c[3:6]),size_px=[900,584])]
 dd=np.stack([(q.projected(flat,cam)@dirs).max(0)for cam in views4])-observed
 a=v.projection(c,v.frame,N[len(N)//2])
 b=v.projection(c,v.frame,N.reshape(-1,3))
 delta=v.project(c)-v.target
 delta[6]=a[a[:,0].argmin()]-v.target[6]
 delta[7]=a[a[:,0].argmax()]-v.target[7]
 delta[8]=b[b[:,1].argmin()]-v.target[8]
 delta[9]=b[b[:,1].argmax()]-v.target[9]
 return dd,delta
def parse(t):
 p0=q.three_view+t[:len(q.three_view)]*q.std
 r=s0+t[-15:-9]*sig
 c=camera0+t[-9:]*v.sigma
 return p0,r,c
def cost(t):
 p,r,c=parse(t);dd,delta=measure(p,r,c)
 return np.concatenate((.8*t[:-9],(c-v.prior)/v.sigma,(delta/v.scale).ravel(),
 (dd/np.array([1.78,3.51,3.26,5.26])[:,None]*.69).ravel()))
def show(x):
 p,r,c=parse(x)
 dd,delta=measure(p,r,c,1);delta[v.scale>500]=0
 print('P',p.round(6).tolist(),'R',r.round(6).tolist(),'C',c.round(6).tolist(),flush=True)
 print('rms per view',np.sqrt(np.mean(dd*dd,1)).round(3),'max abs',np.abs(dd).max(1).round(3),'reverse',np.linalg.norm(delta,axis=1).round(1),'rms',np.sqrt(np.mean((delta**2).sum(1))).round(3),flush=True)
t0=np.zeros(len(q.three_view)+15)
show(t0)
lo=np.full(len(t0),-2.5);hi=-lo
lo[[4,5,6,7,10,11]]=[-1.86,-1.05,-1.82,-1.47,-1.69,-1.45]
hi[[10,11]]=[1.6,1.83];lo[-9:]=-4;hi[-9:]=4
if __name__=='__main__':
    result=least_squares(cost,t0,bounds=(lo,hi),loss='soft_l1',f_scale=2.5,ftol=1.e-6,xtol=1.e-6,max_nfev=80)
    show(result.x)

