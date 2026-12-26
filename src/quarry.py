"""Four-view profile study of the two-part fountain stone.
The upper and lower components meet on a single, slightly eccentric ring.
Reference outlines are sparse measurements, not image textures. XY distances are
in the pool frame. Run after fit_pool and reverse.py. Refit with stone_optics.py.
"""
from pathlib import Path
import json, math, sys
import numpy as np

root=Path(__file__).resolve().parents[1]
def first_surface(p, dense=108, levels=31, detail=True):
    """Continuous rings from the foot at t=-1 to the polished summit at t=+1."""
    dx,dy,rx,ry,pa,pb,px,py,lowx,lowy,lowu,lowv,cut,roll,q1,q2,q3,q4,q5,q6,hcap,displace=p
    a=(np.arange(dense)*(math.tau/dense))[None,:]
    t=np.linspace(-1.,.999992,2*levels+1)[:,None]
    t[:levels+1]=np.linspace(-1,0,levels+1)[:,None]
    pos=t.clip(0,1);neg=(-t).clip(0,1);u=pos+neg
    sina,cosa=np.sin(a),np.cos(a)
    co=np.sign(cosa)*abs(cosa)**.936
    si=np.sign(sina)*abs(sina)**.966
    # Non-circular lower stone, broad top shoulder narrowing slowly north to south.
    ax=(1-pos**pa)**px*(1-lowu*neg**1.67)
    ay=(1-pos**pb)**py*(1-lowv*neg**1.76)
    scale=1+q1*np.sin(a*2-.44)+q2*np.cos(a*3+.61)+q3*np.sin(a*4-.12)
    scale=scale+pos**1.4*(q4*np.sin(3*a+.23)+q5*np.cos(2*a-.35))+neg*q6*np.cos(4*a-.81)
    if detail:
        scale+=.011*np.cos(11*a+.63)+.006*np.sin(17*a-.44)
        fine=(.021*np.sin(11*a+6.61*t)+.012*np.sin(17*a-10*t)*np.cos(5*a+t*7.13)+.006*np.sin(32*a+15*t)+.008*np.cos(15*t+3*a+.69))
        scale+=fine*(.69+.61*neg)*np.minimum(1,u*4.18)
    x=1.08+dx*pos+lowx*neg+rx*co*ax*scale
    y=-.122+dy*pos+lowy*neg+ry*si*ay*scale
    r=ay*si
    # Two low ridges, with a shallow diagonal depression through the metal.
    crown=(.085*np.cos(3*a+.2)+.069*np.sin(4*a-1.1*t)+.044*np.cos(7*a+4.81*t)+.035*np.sin(5*a-2*t))*ay
    crest=.076-.129*np.exp(-19.*(r+.17*co*ax-.155)**2)+.024*np.cos(7*r+1.56)
    z=1.565+hcap*pos-(1.565-cut)*neg
    z=z+neg*(roll*si-.024*np.cos(a*2-.46)) + pos*(crown+crest*pos)-.101*pos**8
    if detail:z+=.003*np.cos(15*a)+.006*np.sin(21*a+4*t)+displace*np.sin(8.8*x+6.2*y+14*t)*np.cos(6.6*y+3*t)*u
    return np.stack((x,y,z),axis=-1)

initial=np.array([-.26,-.133,1.613,2.214,1.64,1.915,.679,.414,-.158,.124,.215,.379,.567,-.103,.0,.046,.036,.033,.024,.042,1.40,.016])
std=np.array([.284,.371,.078,.086,.316,.34,.134,.163,.226,.313,.124,.141,.059,.087,.063,.033,.035,.073,.069,.051,.061,.005])
# Three uncropped coordinate frames from fit_pool. The SC35 points were
# measured on a 512 x 391 window, SC39 on an 819 x 348 window. SC12 at 1080.
profiles=[
    (np.array([[82,216],[96,180],[121,143],[181,90],[217,74],[243,70],[277,69],[303,102],[342,137],[376,167],[394,216],[402,227],[393,276],[374,291],[305,301],[160,312],[111,311],[89,303],[76,255],[79,229]])+[2224,1508])/4,
    (np.array([[201,157],[202,134],[211,110],[255,67],[283,60],[322,66],[361,60],[408,59],[465,51],[505,51],[523,55],[558,84],[582,113],[622,159],[614,190],[590,215],[548,232],[459,243],[407,247],[356,245],[319,241],[272,223],[232,207],[217,191]])+[0,211])*(940/1192),
    np.array([[439,464],[461,418],[474,399],[498,392],[516,393],[544,386],[578,386],[595,389],[616,404],[670,465],[669,486],[647,517],[614,526],[558,530],[500,524],[464,515],[438,502],[437,488]])*(860/1080)]
def projected(points,view):
    a=np.radians(.52)
    ps=points@np.array([[np.cos(a),np.sin(a),0.],[-np.sin(a),np.cos(a),0.],[0.,0.,1.]])+[6.25,35.63,0.]
    p=np.array(view['pose'])
    v=(ps-p[:3])@np.asarray(view['camera_to_world'])
    return np.asarray(view['size_px'])/2.+p[7:]+p[6]*np.array([-1.,1.])*v[:,:2]/v[:,2:]
snow_profile=np.array([[85,312],[95,274],[107,252],[137,217],[172,195],[191,181],[219,183],[261,197],[312,205],[368,201],[407,208],[427,228],[457,259],[464,283],[468,312],[464,344],[452,370],[425,403],[396,406],[160,404],[117,398],[95,373],[86,344]])
def silhouette(p,dense=108,levels=31,detail=True):
    A=first_surface(p[:22],dense,levels,detail)
    if len(p)==22:return A
    x,y=A[...,0]-1.08,A[...,1]+.122
    dx,dy,s,a,b,c=p[22:]
    ang=np.arctan2(y,x)
    rho=1.+a*np.sin(ang*3)+b*np.cos(ang*4)+c*np.sin(ang*5)
    A[...,0]=1.08+dx+(x+s*y)*rho
    A[...,1]=-.122+dy+y*rho
    return A
def polish(x):
    """Apply the fitted 3-D displacement. Dependency free in Blender and CPython."""
    p=x.reshape(-1,3)
    warp=json.loads((root/'assets/polish-fit.json').read_text('utf8'))
    c=np.asarray(warp['centres']);beta=np.asarray(warp['coefficients'])
    y=np.empty_like(p)
    for start in range(0,len(p),1024):
        r=p[start:start+1024]
        m=np.abs(r[:,2]-1.565)
        xy=.77+.23*np.minimum(m/.41,1)
        g=np.column_stack((xy,xy,np.minimum(m/.55,1)))*.092
        d=r[:,None,:]-c
        a=np.exp(np.einsum('ijk,ijk->ij',d,d)*(-.5/warp['radius']**2))
        a/=np.maximum(1.e-10,np.linalg.norm(a,axis=1))[:,None]
        y[start:start+len(r)]=r+a@beta*g
    return y.reshape(x.shape)
def detailed(p,dense=108,levels=31,detail=True):
    return polish(silhouette(p,dense,levels,detail))
def measure(start):
    views=json.loads((root/'evidence/pool-fit.json').read_text('utf8'))['views']
    views=views+[json.loads((root/'evidence/reverse-fit.json').read_text('utf8'))]
    four=profiles+[snow_profile]
    ang=np.linspace(0,math.tau,32,endpoint=False)
    dirs=np.stack((np.cos(ang),np.sin(ang)))
    def cost(a,dense=False):
        pts=(detailed(a,140,45) if dense else detailed(a,56,17)).reshape(-1,3)
        diff=[]
        for v,m in zip(views,four):
            obs=(m@dirs).max(0)
            pred=(projected(pts,v)@dirs).max(0)
            diff.append(pred-obs)
        return np.array(diff)
    p=start
    err=cost(p,True)
    def error(row):
        return dict(rms=round(np.sqrt(np.mean(row*row)),3),mean_abs=round(np.abs(row).mean(),3),max=round(np.abs(row).max(),3))
    info={'description':'Support functions of rendered stone mesh and photo silhouette in 32 equally spaced exterior directions. Same photographs as the camera fit. The fourth study uses a 2013 winter view. The pre-snow ridge is estimated beneath the snow. Compares outlines, not concavities or metric surface accuracy.',
          'profiles':[dict(title=v['title'],size_px=v['size_px'],outline_px=q.round(2).tolist(),error_px=error(row)) for v,q,row in zip(views,four,err)]}
    print([j['error_px'] for j in info['profiles']])
    return info
three_view=np.array([0.04103, 0.22664, 1.52419, 2.19548, 1.5028, 1.60061, 0.716, 0.40171, 0.08941, -0.02068, 0.26991, 0.27088, 0.60404, -0.0066, -0.00438, 0.00685, 0.00553, 0.06715, 0.02098, 0.03394, 1.42529, 0.0162])
chosen=np.array([-.062152,.13607,1.816262,2.098056,1.643512,1.41944,.481767,.443154,-.019235,-.009644,.263967,.283723,.647868,-.00843,-.216877,-.001921,-.017413,.080439,.012202,.126436,1.443032,.016668,.073416,-.014045,.175509,-.021298,.0475,.003809])
if __name__=='__main__':
    info=measure(chosen)
    info['radial_displacement']='assets/polish-fit.json'
    info['three_view_coefficients']=three_view.tolist()
    info['four_view_coefficients']=chosen.tolist()
    (root/'evidence/stone-profile.json').write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
