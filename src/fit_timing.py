"""Calibrate south-bend equipment from track foreground, post interval and rectangular screen."""
from pathlib import Path
import json,sys
import numpy as np
from site_angles import VIEWS,ROOT
# Pixel coordinates below were read on the 1280 x 960 public news photograph.
# Image y runs downwards. The foreground series follow the outer lane inwards.
# The fence model constrains pitch, approximate height and post spacing.
# These and the lane standard are priors, not independent site measurements.

from scipy.optimize import least_squares

lines=[(0,[762.5,788.5,827.5,891.5]),(120,[771.,799.5,842.,914.]),(240,[779.5,810.5,857.,935.5]),(360,[789.,822.5,872.,958.]),(480,[799.5,835.5,890.]),(600,[811.,850.,908.5]),(720,[823.5,865.5,927.5]),(840,[837.5,881.5,948.5]),(960,[851.5,898.5]),(1080,[865.5,916.]),(1200,[879.5,932.])]
def cam(v):
 x,y,z,az,el,r,f=v[:7]
 a,b,t=np.deg2rad([az,el,r]);s=np.sin;k=np.cos
 i=np.array([k(a),-s(a),0]);j=np.array([-s(a)*s(b),-k(a)*s(b),k(b)])
 d=np.array([s(a)*k(b),k(a)*k(b),s(b)])
 return np.array([x,y,z]),np.array([i*k(t)+j*s(t),i*s(t)-j*k(t),d]),f
def ray(v,pts,Z=0.):
 o,M,f=cam(v)
 dr=np.c_[np.array(pts)-[640,480],np.full(len(pts),f)]@M
 return o+dr*((Z-o[2])/dr[:,2])[:,None]
def uv(v,pts):
 o,M,f=cam(v);p=(np.asarray(pts)-o)@M.T
 return [640,480]+f*p[:,:2]/p[:,2,None]
def board(v):
 x,y,yaw,w,h,z=v[7:13]
 c=np.cos(np.deg2rad(yaw));s=np.sin(np.deg2rad(yaw))
 return [[x+c*u-s*y0,y+s*u+c*y0,z0]for u,y0,z0 in [
 (-w/2,0,z+h/2),(-w/2,0,z-h/2),(w/2,0,z-h/2),(w/2,0,z+h/2),(-.657,.132,.04),(.551,.132,.04)]]
ref=np.array([[580,467],[578,575],[783,575],[784,454],[623,759],[732,769]])
pts=np.array([(x,y)for x,ys in lines for y in ys])
rads=np.array([120/np.pi-.30+1.22*(8-i) for x,ys in lines for i,y in enumerate(ys)])
fence=np.array([[70,692],[243,695],[405,697],[553,697],[695,696],[833,696],[963,696],[1084,695]])
poles=np.array([[[299,725],[337,0]],[[440,757],[452,412]],[[623,759],[625,576]],[[731,768],[729,576]]])
v0=np.array([199,41,1.74,95,6.8,1.,956,208.8,40.,-103,2.336,1.187,2.887,3.83,.12])
sd=np.array([6,9,.17,12,4,2.,92,7,10,32,.11,.075,.165,.26,.16])
def residual(v,hold=None,fx=217.94):
 xy=ray(v,pts,.15)
 rad=np.linalg.norm(xy[:,:2]-[168.72+.20944,62.48055],axis=1)
 err=(uv(v,board(v))-ref)/3.
 if hold is not None:err=np.delete(err,hold,axis=0)
 outs=[(v-v0)/sd,(rad-rads)/.062,err.flatten()]
 fe=ray(v,fence,v[14])
 outs.append((fe[:,0]-fx)/.36)
 top=fe.copy();top[:,2]=v[13]
 outs.append((uv(v,top[[1,5]])[:,1]-[491,516])/13.)
 outs.append((np.diff(fe[:,1])+2.91)/.27)
 for p in poles:
  pt=ray(v,p[:1],.04);q=pt.copy();q[:,2]=4.
  up=uv(v,q)[0]
  uv0=p[0]+(up[1]-p[0,1])/(p[1,1]-p[0,1])*(p[1]-p[0])
  outs.append([(up[0]-uv0[0])/3])
 return np.hstack(outs)
def solve(hold=None,fx=217.94):
    fit=least_squares(residual,v0,x_scale=sd,loss='soft_l1',f_scale=2,max_nfev=180,args=(hold,fx))
    assert fit.success and np.all(np.isfinite(fit.x))
    return fit.x

def audit():
    # Check how well a single withheld corner or post foot can be predicted
    # from the other five. The underlying photograph is still the same.
    v=solve()
    rms=lambda r:round(float(np.sqrt(np.mean(np.square(r)))),3)
    rnd=lambda v:np.round(v,4).tolist()
    img=uv(v,board(v))
    err=np.linalg.norm(img-ref,axis=1)
    omitted=[]
    for i in range(len(ref)):
        w=solve(i)
        omitted.append(np.linalg.norm(uv(w,board(w))[i]-ref[i]))
    shifted=[solve(None,217.94+ds) for ds in (-.5,.5)]
    locs=[q[7:9]-v[7:9]for q in shifted]
    ground=ray(v,pts,.15)
    lane=np.linalg.norm(ground[:,:2]-[168.92944,62.48055],axis=1)-rads
    m=json.loads((ROOT/'evidence/sports-check.json').read_text('utf8'))['timing'][1]
    delta=np.linalg.norm(np.array(m['screen_centre_m'])-v[[7,8,12]])
    # Screen face is slightly forward of the screen assembly axis.
    assert delta<.02 and m['hoods']==3
    assert max(abs(v[:7]-np.array(VIEWS['timing'][3][:7])))<.002
    return dict(title='东南弯道计时屏和短横臂',
        source='https://tidenews.com.cn/news.html?id=2909804',published='2024-09-25',
        reference='https://meizi-chao-pub.8531.cn/1838839340426928134_1280px.jpg?width=1280&height=960',
        method='Pinhole fit constrained by the outer lane, screen dimensions, fence posts and verticals. All lengths are model metres. The reserved point tests reuse the same image and priors. These residuals are not survey accuracies.',
        era='南端三个机头来自 2024 年的影像。北端按较新近景取五个。两处未经近期同时复测。',
        frame_px=[1280,960],screen_reference_px=ref.tolist(),screen_projected_px=rnd(img),
        lane_samples=len(pts),fence_samples=len(fence),verticals=len(poles),
        lens_px=round(float(v[6]),3),camera_xyz_m=rnd(v[:3]),angles_deg=rnd(v[3:6]),
        assembly_xyz_m=rnd(v[[7,8,12]]),yaw_deg=round(float(v[9]),3),size_m=rnd(v[10:12]),
        screen_fit_rms_px=rms(err),screen_peak_px=round(float(err.max()),3),
        leave_one_out_rms_px=rms(omitted),leave_one_out_px=rnd(omitted),
        lane_radius_rms_m=rms(lane),face_offset_from_axis_m=round(float(delta),4),
        fence_x_perturbation_m=[-.5,.5],assembly_shift_xy_m=rnd(locs))
if __name__=='__main__':
    obj=audit()
    out=ROOT/'evidence/timing-fit.json'
    if '--verify'in sys.argv:
        assert json.loads(out.read_text('utf8'))==obj
    else:out.write_bytes(json.dumps(obj,ensure_ascii=False,indent=1).encode('utf8'))
    print('Timing check',obj['lane_samples'],obj['screen_fit_rms_px'],obj['leave_one_out_rms_px'],obj['assembly_shift_xy_m'])
