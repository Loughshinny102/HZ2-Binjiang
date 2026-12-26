"""Detail displacement for the two halves of the fountain stone.

Ray/edge intersections retain the shallower ridgelines lost by a convex hull.
The four views share one deformation. A Gaussian vector field warps the
analytic mesh in pool-local metres. No image colour or texture is used.
"""
import json,sys,math
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from scipy.linalg import solve
from quarry import silhouette,chosen,projected,profiles,snow_profile

ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'evidence'
# (u,v) in crop pixels at width 5200 (SC35), width 2384 (SC39), 1080
# (SC12) and 900 (SC42). SC42 adds a wide uncertainty for snow thickness.
observations=[
  (np.array([(55,183),(74,147),(90,117),(119,84),(149,62),(181,47),(206,39),(227,39),(249,37),(259,44),(277,71),
              (317,103),(340,121),(353,137),(363,160),(374,185),(371,229),(361,249),(339,263),(307,265),(276,266),
              (222,272),(171,276),(102,281),(76,278),(62,266),(52,241),(49,216)])+[2250,1540])/4,
  (np.array([(42,223),(65,174),(96,130),(144,83),(163,73),(184,70),(219,67),(253,69),(292,77),(327,71),(368,62),(401,60),
              (430,65),(460,69),(495,64),(538,56),(594,48),(643,47),(670,51),(705,69),(750,107),(800,167),(822,202),(857,234),
              (890,271),(883,295),(871,334),(850,346),(818,381),(794,390),(751,408),(709,409),(656,425),(596,432),(492,439),
              (420,441),(357,437),(302,430),(244,411),(174,396),(109,370),(83,339),(61,294),(53,262)])+[358,475])*(940/2384),
  (np.array([(32,151),(34,132),(41,117),(58,80),(77,50),(87,46),(102,45),(114,47),(131,44),(150,40),(170,40),(187,42),
              (201,50),(222,69),(246,97),(264,119),(264,137),(243,166),(222,175),(197,180),(134,183),(88,179),
              (60,170),(40,161)])+[404,346])*(860/1080),
  snow_profile
]
def load_views():
    return json.loads((D/'pool-fit.json').read_text('utf8'))['views']+[json.loads((D/'reverse-fit.json').read_text('utf8'))]

def field(x,centres,rad=.45):
    y=cdist(x,centres,'sqeuclidean')
    y*=(-.5/rad**2);np.exp(y,out=y)
    y/=np.maximum(1.e-10,np.linalg.norm(y,axis=1))[:,None]
    return y

def wts(x):
    m=abs(x[:,2]-1.565)
    return np.stack([.77+.23*np.minimum(m/.41,1),.77+.23*np.minimum(m/.41,1),np.minimum(m/.55,1)],axis=-1)*.092

def cross(a,b):
    return a[...,0]*b[...,1]-a[...,1]*b[...,0]

def edges(u,shape):
    # Adjacent cells with different signs of screen winding form the silhouette.
    ix=np.arange(len(u)).reshape(shape[:2])
    v=u[ix]
    s=cross(np.roll(v[1:],-1,1)-v[:-1],np.roll(v[:-1],-1,1)-v[1:])>=0
    a=ix[:-1][s!=np.roll(s,1,1)]
    b=ix[np.r_[np.ones_like(s[:1]),s[1:]!=s[:-1],np.ones_like(s[:1])]]
    return np.r_[a,b],np.r_[a+shape[1],b+np.where(b%shape[1]==shape[1]-1,1-shape[1],1)]

def radii(u,d,e):
    a,b=e;v=u[a];s=u[b]-v
    # t d_i = v_j + w s_j ; t = det(v,s)/det(d,s)
    den=cross(d[:,None],s)
    den=np.where(np.abs(den)<1.e-10,1.e-10,den)
    t=cross(v,s)/den
    w=cross(v,d[:,None])/den
    t[(w<-1e-6)|(w>1.000001)]=-1.e8
    k=t.argmax(1);rows=np.arange(len(k))
    assert t[rows,k].min()>0
    normal=np.column_stack([s[k,1],-s[k,0]])/den[rows,k,None]
    return t[rows,k],(a[k],b[k],w[rows,k],normal)

def flatten(m):return m.reshape(-1,3)
def data_for(v,ref,n,phase):
    anchor=projected(np.array([[1.08,-.122,1.565]]),v)[0]
    theta=(np.arange(n)+phase)*math.tau/n
    d=np.column_stack((np.cos(theta),np.sin(theta)))
    rows=np.arange(len(ref))
    obs=radii(ref-anchor,d,(rows,np.roll(rows,-1)))[0]
    return anchor,d,obs
def residual(q,v,target,fields=None,taper=None):
    anchor,d,obs=target
    pts=flatten(q)
    u=projected(pts,v)
    pred,(a,b,w,normal)=radii(u-anchor,d,edges(u,q.shape))
    r=pred-obs
    if fields is None:return r
    # First variation for the outermost edge crossing. Damped for nearly
    # tangential intersections and reselected on each outer iteration.
    normal/=np.maximum(1.,np.linalg.norm(normal,axis=1)/2.65)[:,None]
    def jac(index):
        grad=np.stack([(projected(pts[index]+step*.0001,v)-u[index])/.0001 for step in np.eye(3)],axis=-1)
        f=np.einsum('ni,nij->nj',normal,grad)*taper[index]
        return (f[:,None,:]*fields[index,:,None]).reshape(len(index),-1)
    return r,jac(a)*(1.-w[:,None])+jac(b)*w[:,None]

def control(pts,spacing):
    out=[]
    for p in pts[::2]:
        if not out or np.sum((np.array(out)-p)**2,axis=1).min()>spacing**2:
            out.append(p)
    return np.asarray(out)

def calibrated(src,views,steps=24,n=117,radius=.46,spacing=.434):
    x=flatten(src)
    targets=[data_for(v,ref,n,.613)for v,ref in zip(views,observations)]
    centre=control(x,spacing)
    print('controls',len(centre))
    basis=field(x,centre,radius);wt=wts(x)
    coef=np.zeros(3*len(centre))
    def apply(beta):
        return (x+basis@beta.reshape(-1,3)*wt).reshape(src.shape)
    def objective(beta):
        arr=apply(beta);values=[];mats=[]
        for k,(v,t)in enumerate(zip(views,targets)):
            raw,J=residual(arr,v,t,basis,wt)
            sigma=[1.11,1.83,1.73,4.62][k]
            values.append(raw/sigma);mats.append(J/sigma)
        z=np.concatenate(values)
        w=(1.+(z/3.4)**2)**-.25
        return z,np.vstack(mats),w
    beta=coef.copy()
    for step in range(steps):
        z,J,w=objective(beta)
        M=J*w[:,None]
        lam=1.25
        H=M.T@M+np.eye(len(beta))*lam
        diff=solve(H,-(M.T@(z*w)+beta*lam),assume_a='pos')
        step_size=.588 if step<10 else .33 if step<18 else .186
        if step%4==0:print('iter',step,'shape loss',np.round(np.mean(z*z)**.5,3),'field norm',np.round(np.linalg.norm(beta),3),flush=True)
        beta+=step_size*diff
    return apply(beta),dict(radius=radius,centres=centre.round(8).tolist(),coefficients=beta.reshape(-1,3).round(8).tolist())
def stats(x):
    return [round(float(n),3)for n in (abs(x).mean(),np.sqrt((x*x).mean()),abs(x).max())]
def test(q1,q2,views):
    results=[]
    for k,(v,obs) in enumerate(zip(views,observations)):
        t=data_for(v,obs,160,.361)
        a={}
        for name,q in [('initial',q1),('detailed',q2)]:
            r=residual(q,v,t)
            theta=np.arange(32)*math.tau/32
            d=np.stack((np.cos(theta),np.sin(theta)))
            ref=(profiles+[snow_profile])[k]
            support=(projected(flatten(q),v)@d).max(0)-(ref@d).max(0)
            boundary=t[0]+t[1]*(t[2]+r)[:,None]
            a[name]=dict(radial=stats(r),support=stats(support),boundary_px=boundary.round(4).tolist())
        print(v['title'],a)
        results.append(dict(title=v['title'],outline_px=obs.round(4).tolist(),**a))
    return results
def record():
    from quarry import polish
    views=load_views()
    old=views[:-1]+[json.loads((ROOT/'assets/polish-seed.json').read_text('utf8'))]
    src=silhouette(chosen,140,45)
    if '--fit'in sys.argv:
        # This optional command writes a candidate field into work/. The seed
        # precedes the final winter-camera fit, so the operation is non-circular.
        m,new=calibrated(src,old)
        test(src,m,old)
        (ROOT/'work/polish-fit.json').write_text(json.dumps(new,ensure_ascii=False,separators=(',',':')),'utf8')
        return
    m=polish(src)
    a=test(src,m,views)
    shake=np.linalg.norm(flatten(m-src),axis=1)
    j=np.stack([flatten(polish(src+v*.0001)-m)*1.e4 for v in np.eye(3)],axis=1)
    det=np.linalg.det(j)
    assert det.min()>.32
    q=dict(method='Manually marked perimeters in the same four study views. Compare the distances from the projected centre along 160 equally spaced rays, using the last projected edge on each ray. The initial coefficients are the 32-direction support fit. The detailed relief is a Gaussian displacement field fitted to 117 rays per image before re-estimating the winter camera. The displayed distances use the final four cameras for both meshes. The snow profile estimates the bare stone. The silhouettes are part of the fit and cannot measure independent accuracy.',
           metrics=['mean absolute px','RMS px','max absolute px'],field='assets/polish-fit.json',directions=160,profiles=a,
           sampled_vertices=int(len(det)),sampled_jacobian=[round(float(d),6) for d in (det.min(),det.max())],
           mean_displacement_m=round(shake.mean(),5),max_displacement_m=round(shake.max(),5))
    print('determinant',q['sampled_jacobian'],'maximum deformation',q['max_displacement_m'])
    (D/'stone-radial.json').write_text(json.dumps(q,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':record()
