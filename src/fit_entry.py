"""Robust shared-geometry fit to three entrance photographs and the façade view.
Pixel coordinates are on unmodified-aspect review planes. The back-to-front
metric scale comes from the site's mapped plan. Free parameters have priors.
"""
import math,sys,json
from pathlib import Path
from solar import sun_position,TIMES
import numpy as np
from scipy.optimize import least_squares
root=Path(__file__).resolve().parents[1]
def pose(az,el,roll):
    a,b,c=map(math.radians,[az,el,roll])
    u=np.array([math.cos(a),-math.sin(a),0.]);v=np.array([-math.sin(a)*math.sin(b),-math.cos(a)*math.sin(b),math.cos(b)])
    f=np.array([math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)])
    return np.stack((u*math.cos(c)+v*math.sin(c),v*math.cos(c)-u*math.sin(c),-f),axis=1)
def points(d):
    X,Y,rot,w,h,u,r,D,j,t,b,depth,A,B,theta,U,V,T,C,S,L,rake=d
    def local(x,y,a):
        co=math.cos(math.radians(a));si=math.sin(math.radians(a))
        return lambda i,j,z:[x+i*co-j*si,y+j*co+i*si,z]
    panel=local(X,Y,rot);admin=local(A,B,theta)
    school=local(-25.30,70.82,-.10)
    tower=lambda x,y,z:admin(U+x,V+y,(z+(T-30.605) if z>=29.5 else z))
    p={}
    for tag,sign in (('l',-1),('r',1)):
        p['top'+tag]=panel(sign*w,0,h)
        p['seam'+tag]=panel(sign*w,-rake*u,h-u)
        p['line'+tag]=panel(sign*w,-2*rake*u,h-2*u)
        p['side'+tag]=panel(sign*r,.09,D)
        p['post'+tag]=panel(sign*j,.74,t)
        p['flower'+tag]=panel(sign*b,-depth,.018)
    p.update(topmid=panel(0,0,h),line=panel(0,-2*rake*u,h-2*u),flower=panel(0,-depth,.018),
        rise=school(60.34,-.415,C),back=school(60.34-S,9.79,C),turn=school(60.34-S,-.415,C),
        edge=admin(L,-.37,17.50),high=admin(L,2.53,19.98),
        arch=tower(-4.01,-3.54,30.605),left=tower(-4.01,3.54,30.28),
        peak=tower(3.71,-3.54,30.495),pier=tower(3.46,-3.21,20.10),
        hood=tower(-3.46,-3.21,20.10),brick=tower(3.46,-3.21,1.02),
        sky=tower(1.29,-3.54,29.565),clock=admin(5.92,-.115,18.18),
        wall=admin(9.1,.02,6.94),west=admin(9.1,-.30,21.25),
        c1=admin(15.1,-.33,7.),c2=admin(34.57,-.33,7.),corner=admin(L,.01,1.01))
    return p
# Plan anchors, façade and stone priors. Local metres, degrees.
names='sign_x sign_y heading half_width height course side_x side_h post_x post_h bed_x bed_depth front_x front_y angle tower_u tower_v tower_h stair_h stair_w front_len rake'.split()
original=[3.45,5.95,1.,4.45,2.865,1.07,6.2,2.18,6.86,3.33,6.21,2.61,-59.3,31.6,44.7,44.1,-1.03,30.605,20.50,6.55,54.27,0.]
sigmas=[1.09,.88,1.13,.15,.22,.24,.29,.2,.29,.25,.38,.58,1.77,1.32,1.91,.83,.75,.91,.58,1.7,.69,.08]
def cam(title,dim,base,sd,obs):
    return dict(title=title,w=dim[0],h=dim[1],base=base,sigma=sd,obs=obs)
# camera [x,y,z,azimuth,pitch,roll,pixel focal length]
views=[
 cam('南门东信大道 · 2025-02-24',(1280,960),[1.1,-6.1,1.67,7.,6.,0.,998.46],[3.,3.,.32,12.,8.,2.,31.],{
 'topl':(329,510,3.5),'topr':(1026,524,2.8),'topmid':(676,518,4),
 'seamr':(1033,584,4),'liner':(1041,648,4),'line':(681,645,4),
 'sidel':(170,551,5),'sider':(1153,565,5),'postl':(88,493,10),
 'flower':(690,823,13),'rise':(928,353,9),'back':(802,365,10),'turn':(816,350,13),
 'edge':(175,369,12),'high':(193,347,11),'peak':(110,175,7),'pier':(99,307,8)}),
 cam('校园掠影 34 · 2024-03-29',(1194,796),[3.46,-7.32,1.64,0.,10.,0.,796.],[2.,2.8,.28,9.,9.,.85,16.],{
 'topl':(327,484,2.5),'topr':(866,485,2.5),'topmid':(596,484.5,3),
 'seamr':(869,533,3),'liner':(871,583,3),'line':(596,582,3),'linel':(321,582,4),
 'sidel':(222,516,4),'sider':(970,516,4),'postl':(172,475,6),'postr':(1019,475,10),
 'flowerl':(139,699,10),'flowerr':(1046,698,10),'flower':(598,699,9),
 'rise':(930,335,6),'back':(811,351,9),'turn':(829,335,10),
 'high':(305,355,8),'edge':(296,376,8),
 'peak':(235,213,6),'arch':(137,184,6),'left':(118,208,6),'pier':(234,326,7),'hood':(148,313,7)}),
 cam('南门石碑 · 2025-01-18',(1152,864),[4.8,-2.8,1.67,-8.,7.,0.,898.7],[3.,3.,.32,12.,9.,1.7,32.],{
 'topl':(208,373,5),'topr':(1087,356,4),'topmid':(637,366,4),'line':(637,525,4),
 'seamr':(1094,439,5),'liner':(1100,522,4),'sidel':(48,425,7),
 'flower':(593,765,14),'rise':(1068,191,10),'turn':(938,197,12),
 'edge':(309,264,9),'high':(318,243,9),'arch':(131,60,7),'left':(113,90,7),
 'peak':(239,87,6),'pier':(239,213,9),'hood':(142,202,9)}),
 cam('校园掠影 33 · 2024-03-29',(1000,667),[-9.,19.,1.66,-45.,18.,0.,667.],[11.,11.,.39,11.,13.,1.,19.],{
 'arch':(717,92,8),'left':(692,153,9),'peak':(843,95,7),'pier':(843,259,7),'hood':(729,257,7),
 'brick':(843,584,9),'edge':(926,316,8),'high':(940,294,9),'clock':(171,301,10),
 'wall':(224,490,7),'west':(224,251,8),'c1':(319,491,7),'c2':(621,490,7),'corner':(928,588,9)})]
def projection(camera,v,ps):
    x,y,z,az,el,roll,f,cx,cy=camera
    u,t,b=((np.array(ps)-np.array([x,y,z]))@pose(az,el,roll)).T
    return np.column_stack([v['w']/2.+cx-f*u/b,v['h']/2.+cy+f*t/b])
for idx,v in enumerate(views):
    shift=idx in (1,3)
    if shift:v['base'][4]=0.;v['sigma'][4]=.85
    v['base'].extend([0.,(140 if idx==1 else 231) if shift else 0.])
    v['sigma'].extend([32 if shift else 2,135 if shift else 3])
    v['goal']=np.array(list(v['obs'].values()),float)[:,:2]
    v['scale']=np.repeat(np.array(list(v['obs'].values()),float)[:,2:],2,axis=1)
    for i,k in enumerate(v['obs']):
        if k in ['topmid','line','flower']:v['scale'][i,0]=10000.
        elif k in ('high','back'):v['scale'][i,0]=55.
        elif k=='turn':v['scale'][i,0]=8.
        if k in ('corner','brick'):v['scale'][i,0]=14.
def obs(params,camera,v):
    pts=points(params)
    return projection(camera,v,[pts[k]for k in v['obs']])
o=np.array(original);s=np.array(sigmas)
def fit(scale,custom=None):
    bas=o if custom is None else np.array(custom,dtype=float)
    X=np.r_[np.zeros(len(o)),np.zeros(len(views)*9)]
    def decode(a):
        return bas+scale*s*a[:len(o)],np.array([v['base']for v in views])+a[len(o):].reshape(-1,9)*np.array([v['sigma']for v in views])
    def res(a):
        d,cams=decode(a)
        result=[a]
        for v,c in zip(views,cams):
            delta=obs(d,c,v)-v['goal']
            result.append((delta/v['scale']).ravel())
        return np.concatenate(result)
    sol=least_squares(res,X,max_nfev=100,loss='soft_l1',f_scale=2.4)
    return decode(sol.x)
def show(params,cameras,verbose=False):
    print(' '.join('%s=%.3f'%(k,x)for k,x in zip(names,params)))
    for c,v in zip(cameras,views):
        delta=obs(params,c,v)-v['goal'];delta[v['scale']>999]=0.
        print(v['title'][:6],np.round(c,3),'RMSE',round(math.sqrt(np.mean(np.sum(delta**2,axis=1))),2))
        if verbose:print(' '.join('%s:%d,%d'%(k,round(x),round(y)) for k,(x,y)in zip(v['obs'],delta)))
# Adopt rounded solutions. The repeated modular bays and the measured plan length
# of the façade remain regular. The photogrammetric unit is the local scene metre.
adopted=np.array([4.05,6.08,.85,4.34,2.84,.778,6.08,2.33,7.20,3.06,5.66,3.04,-62.85,31.91,46.06,43.44,-.18,30.205,21.05,9.32,54.27,.116])
def aligned():
    return fit(0.,adopted)[1]
def pixels(p,c,v):
    delta=obs(p,c,v)-v['goal']
    delta[v['scale']>999]=0
    distances=np.linalg.norm(delta,axis=1)
    return dict(rms=round(float(np.sqrt(np.mean(distances**2))),3),median=round(float(np.median(distances)),3),
                n=len(delta),max=round(float(max(distances)),3),residuals_px=np.round(delta,2).tolist())
def record():
    p,c=fit(1.);old,ca=fit(0.);u=aligned()
    drop=[]
    for i in range(len(views)):
        v=views.pop(i)
        dd,_=fit(1.)
        views.insert(i,v)
        drop.append(dd)
    rep={'model':'Camera translation, heading, pitch, roll and focal length. Canon TS-E views also allow lens shift. Obscured edges and approximate endpoints are downweighted. topmid, line, flower only constrain y; their x residuals are omitted. All errors are image-plane residuals, not surveyed distances.',
         'order':names,'units':'metres; heading and angle degrees; rake is horizontal / vertical',
         'fixed_constraints':'The initial and adopted fits estimate the same 22 parameters, using the same auxiliary façade anchors. These are not render error bounds. The camera time is assumed to be UTC+8. The azimuth and elevation of the sun are approximate.',
         'initial':original,'free_solution':p.round(5).tolist(),'adopted':adopted.tolist(),'leave_one_view_out':np.round(drop,4).tolist(),'views':[]}
    for idx,(v,b,n) in enumerate(zip(views,ca,u)):
        oldpx=pixels(old,b,v);newpx=pixels(adopted,n,v)
        matrix=pose(*n[3:6])
        print(v['title'],'RMSE',oldpx['rms'],'->',newpx['rms'],'median',newpx['median'])
        rep['views'].append(dict(title=v['title'],solar=sun_position(TIMES[idx]),size_px=[v['w'],v['h']],lenses='24 mm TS-E' if v in [views[1],views[3]] else '27 mm equivalent',
          observed=v['obs'],weights_px=v['scale'].tolist(),pose=n.tolist(),camera_to_world=matrix.tolist(),lens_mm_at_36mm=n[6]*36./v['w'],
          horizontal_shift=-n[7]/v['w'],vertical_shift=n[8]/v['w'],initial=oldpx,final=newpx))
    (root/'evidence/entry-fit.json').write_text(json.dumps(rep,ensure_ascii=False,indent=1),'utf8')
    return rep
if __name__=='__main__':record()
