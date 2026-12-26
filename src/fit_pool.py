"""Multi-view estimates for the fountain and the gym. All observations are measured
on uncropped whole images at the pixel widths below, with x right and y down.
No photographs are needed at runtime. The metal-stone join and the rim are
identifiable in photos in the official campus gallery. This is not a survey.
"""
import math,json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from fit_entry import pose,projection,points,adopted,cam
root=Path(__file__).resolve().parents[1]
# camera: x,y,z, compass bearing, pitch, roll, focal length in px, principal point dx,dy
frames=[
 cam('SC35 · 涌泉广场 · 2021-12-01',(1300,537),[17.,14.,1.68,-31.,.2,0.,505.,0.,157.],[5.,6.,.42,8.,3.,1.,17.,28.,129.],{
 'arch':(458,194,5),'peak':(522,202,5),'pier':(521,277,5),'hood':(463,275,5),'brick':(521,432,7),
 'west':(172,245,6),'clock':(136,272,6),'wall':(173,378,5),'c1':(234,382,4),'c2':(414,385,4),
 'rise':(1195,165,7),'turn':(1039,196,7),
 'sw':(324,459,3),'se':(644,477,3),'ne':(810,453,3),
 'join0':(577,432,3),'join1':(656,432,3),'top':(614,395,4),'base':(615,457,4),
 'damL':(722,417,6),'damR':(809,418,6)}),
 cam('SC39 · 君复体育馆 · 2021-12-01',(940,470),[-4.8,29.4,1.77,90.,0.,0.,627.,218.,62.],[2.5,3.,.39,4.,.9,.47,16.,165.,88.],{
 'eaveL':(485,114,4),'eaveR':(915,113,4),'lipL':(486,142,4),'lipR':(915,142,4),
 'gymL':(506,249,6),'gymR':(898,250,6),'hoodL':(588,192,4),'hoodR':(814,192,4),
 'wallL':(591,319,7),'wallR':(791,318,7),'canL':(620,231,6),'canR':(776,231,6),
 'se':(791,338,5),'join0':(158,290,4),'join1':(492,292,4),'top':(340,206,6),'base':(324,363,5)}),
 cam('SC12 · 涌泉池',(860,573),[-6.,34.,1.49,90.,7.6,0.,504.,0.,0.],[3.5,2.,.34,5.,6.,.7,97.,10.,21.],{
 'eaveL':(271,233,3),'eaveR':(592,233,3),'lipL':(272,254,3),'lipR':(591,254,3),
 'gymL':(284,333,5),'gymR':(581,333,5),'hoodL':(345,290,5),'hoodR':(517,290,5),
 'ne':(207,400,6),'se':(651,401,6),'join0':(352,369,3),'join1':(532,369,3),'top':(436,306,4),'base':(438,423,5)})]
for frame in frames:
    frame['goal']=np.array(list(frame['obs'].values()),float)[:,:2]
    frame['sig']=np.repeat(np.array(list(frame['obs'].values()),float)[:,2:],2,axis=1)
    for i,k in enumerate(frame['obs']):
        if k in ('top','base','gymL','gymR'):frame['sig'][i,0 if k in ('top','base') else 1]=10000.
        if k in ('ne','se') and frame is frames[2]:frame['sig'][i,0]=20.
        if k in ('wallL','wallR'):frame['sig'][i,0]=17.
params='pool_e pool_n half_side bearing_deg water_z stone_e stone_n radius_e radius_n join_z crest_z gym_west gym_center gym_width cornice_top cornice_bottom hood_z dam_e canopy_width'.split()
first=np.array([3.48,34.2,7.86,.8,.364,.19,.23,2.26,1.99,1.95,3.47,49.34,34.78,32.15,15.90,14.25,10.19,3.54,15.82])
sigma=np.array([2.,3.1,1.15,.75,.092,.39,.39,.56,.56,.52,.77,1.32,.62,.75,1.04,.92,.72,3.24,2.62])
adminp=points(adopted)
az=np.linspace(0,math.tau,97)
def scene(d):
    x,y,hw,a,z,dx,dy,r,s,join,crest,G,Y,W,high,low,top,dam,can=d
    v=math.radians(a);co=math.cos(v);si=math.sin(v)
    p={**adminp}
    def pool(i,j,h):return [x+co*i-si*j,y+co*j+si*i,h]
    for id,i,j in [('sw',-hw,-hw),('se',hw,-hw),('ne',hw,hw),('nw',-hw,hw)]:
        p[id]=pool(i,j,z)
    for lab,j in [('L',1),('R',-1)]:
        p['dam'+lab]=[dam-j*3.744,52.55,2.83]
        def gym(u,v,f):return [G-u-v*.00716,Y+v-u*.00716,f]
        p['eave'+lab]=gym(1.18,j*(W/2+1.23),high)
        p['lip'+lab]=gym(.92,j*(W/2+.975),low)
        p['gym'+lab]=gym(0,j*W/2,5.21)
        p['hood'+lab]=gym(1.54,j*8.55,top)
        p['wall'+lab]=gym(4.83,j*7.42,.035)
        p['can'+lab]=gym(2.98,j*can*.5,6.09)
    p['top']=pool(dx,dy,crest)
    p['base']=pool(dx,dy,z+.031)
    circle=np.asarray(pool(dx+r*np.cos(az),dy+s*np.sin(az),join+az*0)).T
    return p,circle
def project(d,cameras):
    p,circle=scene(d);out=[]
    for f,c in zip(frames,cameras):
        v=projection(c,f,circle)
        ends=[v[np.argmin(v[:,0])],v[np.argmax(v[:,0])]]
        keys=[k for k in f['obs'] if not k.startswith('join')]
        q=dict(zip(keys,projection(c,f,[p[k] for k in keys])))
        q.update(join0=ends[0],join1=ends[1])
        out.append(np.array([q[k]for k in f['obs']]))
    return out
def rim_limit(frame,shape,c):
    # In SC12 water reaches the lower edge on BOTH sides: the near pool
    # coping must project below the photograph. Two one-sided restraints.
    x,y,r,a,z=shape[:5];a=math.radians(a)
    pts=[[x-(r-.183)*math.cos(a)-k*math.sin(a),
          y-(r-.183)*math.sin(a)+k*math.cos(a),z+.045] for k in (-3.4,4.)]
    return projection(c,frame,pts)[:,1]
def frame_cost(frame,shape,c):
    if not frame['title'].startswith('SC12'):return np.empty(0)
    # Include 4 px to account for the rounded inner edge of the upper course.
    return np.minimum(rim_limit(frame,shape,c)-frame['h']-4.,0.)/5.
def fit(start=first,fixed=False):
    basis=np.array([f['base'] for f in frames]);sig=np.array([f['sigma']for f in frames])
    def parse(v):
        w=np.zeros(len(first)) if fixed else v[:len(first)]
        return start+sigma*w,basis+v[-basis.size:].reshape(basis.shape)*sig
    def cost(v):
        geo,cams=parse(v);q=project(geo,cams)
        return np.concatenate([v]+[((p-f['goal'])/f['sig']).ravel()for p,f in zip(q,frames)]+[
            frame_cost(f,geo,cp) for f,cp in zip(frames,cams)])
    sol=least_squares(cost,np.zeros(basis.size+(0 if fixed else len(first))),loss='soft_l1',f_scale=2.3,max_nfev=120)
    return parse(sol.x)
def describe(d,c):
    print(' '.join('%s:%.3f'%k for k in zip(params,d)))
    for f,pose0,t in zip(frames,c,project(d,c)):
        r=t-f['goal'];r[f['sig']>500]=0
        print(f['title'],np.round(pose0,3),'RMS',round(np.sqrt(np.mean(np.sum(r*r,1))),2))
        print(' '.join('%s:%d,%d'%(k,*np.round(a)) for k,a in zip(f['obs'],r)))
# Rounded design dimensions. The fitted ellipse describes the rim between stone
# and polished metal. Irregular deviations of the sculpted surface are deliberate.
chosen=np.array([6.25,35.63,7.55,.52,.398,1.08,-.122,1.613,2.214,1.565,2.957,48.61,34.77,31.68,15.86,13.69,9.72,7.6,12.14])
def record():
    from solar import TIMES,sun_position
    initial,old=fit(first,True)
    free,f=fit()
    d,c=fit(chosen,True)
    report={'order':params,'unit':'metres, except heading in degrees','initial':initial.tolist(),'free_estimate':free.round(5).tolist(),'adopted':chosen.tolist(),
       'description':'Image-plane residuals for fitted landmarks, with a smooth join ellipse instead of the irregular boulder. Equal priors on old and new camera parameters. Occluded endpoints are given lower weights. The x of top/base and the z-projected y of gymL/R are ignored. Estimated camera clocks use UTC+8. SC12 lacks an EXIF time. In SC12 only, water reaches the lower edge of the image. Two one-sided visibility constraints keep the near coping out of frame. These are not counted as observed control points.','views':[]}
    for i,(q,b,view,u) in enumerate(zip(frames,c,project(d,c),project(initial,old))):
        def residual(p):
            r=p-q['goal']
            r[q['sig']>500]=0.
            t=np.linalg.norm(r,axis=1)
            return dict(n=len(r),rms=round(float(np.sqrt(np.mean(t*t))),3),median=round(float(np.median(t)),3),max=round(float(t.max()),3),residuals_px=r.round(2).tolist())
        rep=dict(title=q['title'],size_px=[q['w'],q['h']],observed=q['obs'],weights_px=q['sig'].tolist(),pose=b.tolist(),solar=sun_position(TIMES[i+4]) if i<2 else None,
            camera_to_world=pose(*b[3:6]).tolist(),lens_mm_at_36mm=b[6]*36/q['w'],horizontal_shift=-b[7]/q['w'],vertical_shift=b[8]/q['w'],initial=residual(u),final=residual(view))
        if i==2:rep['near_coping_y_px']=rim_limit(q,d,b).round(3).tolist()
        print(q['title'],rep['initial']['rms'],'->',rep['final']['rms'])
        report['views'].append(rep)
    (root/'evidence/pool-fit.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':record()
