"""Pose fit for Huandy618's CC0 photograph of the south entrance, 24 Feb 2025.
Targets are hand-marked on a 1280 x 960 working plane. North = zero bearing.
Only the camera is fitted. This is an image consistency check, not a survey.
"""
from pathlib import Path
import numpy as np,json,math
from scipy.optimize import least_squares
root=Path(__file__).resolve().parents[1]
def at(base,a,p):
    c=math.cos(math.radians(a));s=math.sin(math.radians(a));x,y,*z=p
    return [base[0]+c*x-s*y,base[1]+s*x+c*y,*z]
def panel(x,y,z):return at((3.45,5.95),1.,(x,y,z))
def school(x,y,z):return at((-26.4,69.53),.58,(x,y,z))
def turret(x,y,z):return at((-59.30,31.6),44.7,(44.1+x,-1.03+y,z))
# Descriptive weights account for edge occlusions and simplified ornamental details.
targets=[
 ('浅石板左上角',panel(-4.45,0,2.865),(329.,510.),5.),
 ('浅石板右上角',panel(4.45,0,2.865),(1026.,524.),5.),
 ('浅石板右侧第二道横缝',panel(4.45,0,.729),(1041.,648.),11.),
 ('西侧红石板转角',panel(-6.20,.09,2.18),(170.,551.),9.),
 ('东侧红石板转角',panel(6.20,.09,2.18),(1152.,565.),9.),
 ('门柱西',panel(-6.86,.74,3.33),(89.,493.),20.),
 ('仲云楼东端压顶',school(61.,-.4,20.47),(928.,353.),19.),
 ('仲云楼东端楼梯',school(55.25,-.4,20.47),(814.,350.),25.),
 ('仲云楼檐口转角',school(0.,-.3,17.81),(175.,369.),22.),
 ('仲云楼西端柱',school(6.20,0,16.3),(247.,393.),21.),
 ('塔楼东侧屋檐',turret(3.71,-3.54,30.50),(110.,175.),30.)]
pts=np.array([r[1] for r in targets],float)
goal=np.array([r[2] for r in targets],float)
sigma=np.array([r[3] for r in targets],float)
fexp=27*1600/math.hypot(36,24)
def orientation(yaw,pitch,roll):
    a,b,c=map(math.radians,[yaw,pitch,roll])
    u=np.array([math.cos(a),-math.sin(a),0.]);v=np.array([-math.sin(a)*math.sin(b),-math.cos(a)*math.sin(b),math.cos(b)])
    f=np.array([math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),math.sin(b)])
    return np.stack((u*math.cos(c)+v*math.sin(c),v*math.cos(c)-u*math.sin(c),-f),axis=1)
def project(par,xyz=pts):
    x,y,z,az,el,roll,f=par
    u,v,t=((np.array(xyz)-np.array([x,y,z]))@orientation(az,el,roll)).T
    return np.column_stack([640-f*u/t,480+f*v/t])
def residual(par):
    x,y,z,az,el,roll,f=par
    return np.r_[((project(par)-goal)/sigma[:,None]).ravel(),(f-fexp)/32.,(z-1.64)/.33,roll/1.7]
p0=[.61,-6.31,1.86,9.21,5.7,1.,fexp]
best=least_squares(residual,p0,loss='soft_l1',f_scale=1.4,xtol=2e-12,ftol=2e-12,gtol=1e-10)
a=best.x
pred=project(a)
if __name__=='__main__':
    rows=[]
    print(a)
    for i,r in enumerate(targets):
        delta=pred[i]-goal[i]
        rows.append(dict(name=r[0],measured=r[2],projection=pred[i].round(2).tolist(),model_m=r[1],scale_px=r[3],delta_px=delta.round(2).tolist()))
        print(r[0],pred[i].round(2),delta.round(2))
    diag=math.hypot(36,24)
    report={'source':'https://commons.wikimedia.org/wiki/File:Hangzhou_No._2_High_School_03.jpg',
        'reference':[1280,960],'EXIF_35mm':27,'fitted_equivalent_mm':round(a[-1]*diag/1600,3),
        'pose':dict(zip(['x','y','z','yaw','pitch','roll','focal_px'],a.tolist())),
        'location':a[:3].tolist(),'camera_to_world':orientation(*a[3:6]).tolist(),
        'horizontal_fit_mm':a[-1]*36/1280,'landmarks':rows}
    (root/'evidence/gate-pose.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')

