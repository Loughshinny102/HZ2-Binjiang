"""Independent observations on the west-facing open stair gallery.
Fixed cameras from the main fit. These marks are not part of the 204 controls.
The priors keep the wall near the mapped building and floor elevations near adjacent doors."""
from pathlib import Path
import numpy as np,json
from scipy.optimize import least_squares
root=Path(__file__).resolve().parents[1]
a=json.loads((root/'evidence/garden-fit.json').read_text('utf8'))['views']
def project(i,p):
    v=a[i]
    X,Y,Z=np.array(v['camera_to_world']).T@(np.array(p)-v['pose'][:3])
    xy=np.array([.5-v['horizontal_shift']-X*v['lens_mm_at_36mm']/36/Z,.5*v['size_px'][1]/v['size_px'][0]+v['vertical_shift']+Y*v['lens_mm_at_36mm']/36/Z])*[906,816,1128,780,1880][i]
    if i==4:return (xy-np.array([788,304]))*860/480
    return xy
initial=[-35.21,104.25,4.84,4.59,8.24,8.7,12.,13.,16.,17.8]
def observations(p):
    x,y,dy,z1,z2,z3,z4,z5,z6,z7=p
    for i in range(1,5):
        s4=project(2,(x,y-i*dy,z1));s8=project(2,(x,y-i*dy,z3))
        yield ['sc04',i,'L2.x',[0,344,601,842,1054][i],s4[0]]
        yield ['sc04',i,'L2.y',[0,229,245,260,273][i],s4[1]]
        yield ['sc04',i,'L3.y',[0,2,24,44,62][i],s8[1]]
        if i<=2:
            for q,z,k in [('roof',z7,91),('top',z6,137),('low',z5,197),('under',z4,238),('L3',z3,320),('soffit',z2,340)]:
                v=project(4,(x,y-i*dy,z))
                yield ['vrwest',i,q+'.x',[0,486,612][i]+(k-212)*-.025,v[0]]
                yield ['vrwest',i,q+'.y',k+(i-1)*2,v[1]]
def loss(p):
    return [(actual-expected)*(.55 if name=='vrwest' else 1.)for name,idx,line,expected,actual in observations(p)]+list((p-initial)*np.array([4,3,10,5,3,5,3,3,3,5]))
if __name__=='__main__':
    r=least_squares(loss,initial,ftol=1.e-12,xtol=1.e-12)
    data={'source':'SC04 scaled to width 1128 and VR46131560 west view 1880×1280 crop (788,304,480,310) scaled to 860 wide. Mark readings in pixels. Secondary fit with frozen cameras.','order':'x y pitch L2 soffit3 L3 soffit4 sill4 lintel4 roof','initial':initial,'fit':r.x.tolist(),'observations':list(observations(r.x))}
    c=least_squares(lambda p:loss(np.r_[-35.019,p]),initial[1:],ftol=1.e-12,xtol=1.e-12)
    data['constrained_fit']=[-35.019]+c.x.tolist()
    data['adopted']=[-35.019,104.22,5.285,5.152,8.631,9.262,11.946,14.14,16.074,17.885]
    data['adopted_observations']=list(observations(data['adopted']))
    print(np.round(r.x,4));print(np.round(r.fun,1))
    (root/'evidence/arcade-fit.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
