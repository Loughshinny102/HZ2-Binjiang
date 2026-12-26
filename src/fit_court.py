"""Ground-plane fit for the mixed courts in the southeast. The original panorama is
not part of the release. Coordinates are readings on the cropped perspective
specified in the report. Nominal line lengths are priors, not a survey.
"""
from pathlib import Path
from scipy.optimize import least_squares
import numpy as np,cv2,math,json,csv
root=Path(__file__).resolve().parents[1]
# x0,y0: southwest corner of the rectangle. y increases to the north.
names='width height VB_E VB_W VB_S VB_N VBwidth VBlength basketX basketY freeY freeWidth'.split()
initial=np.array([42.85,42.02,37.,25.,10.8,31.75,9.,18.,9.06,15.87,33.,15.])
sigma=np.array([.83,.83,1.56,1.86,.9,.9,.126,.148,1.68,2.03,.951,.35])
corners=('SE','SW','NE','NW')
def model(par):
    w,h,e,a,s,n,d,b,xx,yy,fy,fw=par
    q={'corner_ne':(w,h),'corner_nw':(0,h),'corner_se':(w,0)}
    def rectangle(prefix,x,y,X,Y):
        for k,u in zip(corners,[(X,y),(x,y),(X,Y),(x,Y)]):q[prefix+k]=u
    for prefix,xc,yc in [('VB_SE_',e,s),('VB_SW_',a,s),('VB_NE_',e,n),('VB_NW_',a,n)]:
        rectangle(prefix,xc-d/2,yc-b/2,xc+d/2,yc+b/2)
        for label,a1 in [('E',xc+d/2),('W',xc-d/2)]:
            for r in range(-1,2):q[prefix+label+str(r)]=(a1,yc+r*b/6)
    rectangle('BA_',xx-7.5,yy-14,xx+7.5,yy+14)
    q['BA_ctr']=(xx,yy)
    q['BA_E']=(xx+7.5,yy)
    q['BA_N']=(xx,yy+14)
    q['BA_north_left']=(xx+2.45,yy+14)
    q['BA_north_right']=(xx-2.45,yy+14)
    q['BA_key_left']=(xx+2.45,yy+14-5.8)
    q['BA_key_right']=(xx-2.45,yy+14-5.8)
    q['half_SE']=(xx+fw/2,fy)
    q['half_SW']=(xx-fw/2,fy)
    return q
marks={
'corner_nw':(716,551,4),'corner_se':(673,118,8),
'VB_SE_NE':(461,199),'VB_SE_NW':(565,228),'VB_SE_SE':(676,125),'VB_SE_SW':(773,146),
'VB_SW_NE':(595,234),'VB_SW_NW':(706,265),'VB_SW_SE':(801,152),'VB_SW_SW':(909,178),
'VB_NE_SE':(418,215),'VB_NE_SW':(524,243),'VB_NW_SE':(554,251),'VB_NW_SW':(666,282),
'VB_SW_E1':(668,205),'VB_SW_E0':(705,191),'VB_SW_E-1':(741,177),'VB_SW_W1':(772,235),'VB_SW_W0':(809,219),'VB_SW_W-1':(845,204),
'VB_SE_E1':(535,173),'VB_SE_E0':(570,160),'VB_SE_E-1':(609,147),'VB_SE_W1':(636,200),'VB_SE_W0':(674,185),'VB_SE_W-1':(709,173),
'VB_NW_E-1':(475,280),'VB_NW_E0':(427,300),'VB_NW_E1':(379,319),
'VB_NW_W-1':(589,315),'VB_NW_W0':(544,334),'VB_NW_W1':(496,356),
'BA_ctr':(919,282,4),'BA_E':(818,257,5),'BA_SE':(965,187,4),'BA_NE':(634,340),'BA_NW':(854,408,3.6),'BA_N':(738,373,6),
'BA_north_left':(704,362,4),'BA_north_right':(775,385,4),'BA_key_left':(783,324,4),'BA_key_right':(856,346,4),
'half_SE':(585,360,4),'half_SW':(813,434,4)}
goal=np.array([a[:2]for a in marks.values()])
sig=np.array([a[2] if len(a)>2 else 2.4 for a in marks.values()])
def world(par):
    q=model(par)
    return np.asarray([q[k] for k in marks])
def projected(pts,H):
    P=np.column_stack((pts,np.ones(len(pts))))@H.T
    return P[:,:2]/P[:,2,None]
def fit():
    H=cv2.findHomography(world(initial),goal,0)[0]
    def split(x):return x[8:],np.r_[x[:8],1.].reshape(3,3)
    def res(x):
        p,m=split(x)
        return np.r_[((projected(world(p),m)-goal)/sig[:,None]).ravel(),(p-initial)/sigma]
    return split(least_squares(res,np.r_[H.ravel()[:8],initial],x_scale='jac',loss='soft_l1',ftol=1.e-12,xtol=1.e-12).x)

sections=[(310,[174,190,206,223,240,259,278,298,319]),(375,[139,152,166,181,197,215,233,252,272]),(425,[116,128,140,154,168,183,199,217,236]),(505,[87,97,107,119,131,143,156,170,185]),(611,[58,66,75,None,95,105,116,127,139]),(782,[33,40,48,56,64,73,81,90,100]),(941,[29,36,43,51,58,66,74,82,90])]
line=np.array([(x,y,j) for x,yy in sections for j,y in enumerate(yy) if y is not None])
uv=(line[:,:2]+[172,222])*1.5
cc=np.array([168.72+40*math.sin(math.radians(.3)),102.48-40*math.cos(math.radians(.3))])
radii=120/math.pi-.30+1.22*(8-line[:,2])
def lane_delta(placement,H):
    x,y,a=placement
    t=math.radians(a);ct=math.cos(t);st=math.sin(t)
    xy=projected(uv,np.linalg.inv(H))@np.array([[ct,st],[-st,ct]])+np.array([x,y])
    return np.linalg.norm(xy-cc,axis=1)-radii
anchor=np.array([215.1,11.92,.057])
anchor_err=np.array([2.17,1.61,.74])
def refine():
    p,H=fit()
    def split(x):return x[8:-3],np.r_[x[:8],1.].reshape(3,3),x[-3:]
    def res(x):
        p,m,t=split(x)
        return np.r_[((projected(world(p),m)-goal)/sig[:,None]).ravel(),(p-initial)/sigma,lane_delta(t,m)/.235,(t-anchor)/anchor_err]
    return split(least_squares(res,np.r_[H.ravel()[:8],p,anchor],x_scale='jac',loss='soft_l1',ftol=1.e-12,xtol=1.e-12).x)
placement=np.array([217.943,12.233,.068])
adopted=np.array([43.66,41.789,38.124,26.763,10.354,31.283,9.,18.,10.672,15.256,32.321,15.])
def export():
    par,mat,t=refine()
    raw=fit()[0]
    def cost(coef):
        h=np.r_[coef,1.].reshape(3,3)
        return np.r_[((projected(world(adopted),h)-goal)/sig[:,None]).ravel(),lane_delta(placement,h)/.38]
    h=np.r_[least_squares(cost,mat.ravel()[:8],loss='soft_l1',x_scale='jac').x,1.].reshape(3,3)
    out=projected(world(adopted),h)
    err=out-goal
    def stats(values):
        return {k:round(float(v),4) for k,v in zip(['rms','median','max'],[np.mean(values**2)**.5,np.median(abs(values)),max(abs(values))])}
    report=dict(source='https://www.720yun.com/t/dfvksyqms2y?scene_id=93050370',
        compare='https://www.hzhaige.com/index.php?c=show&id=90',view='1880x1280 rectilinear rendering. Court marks read in 800x410 crop at 152,436 displayed at 1200x615. Running lanes sampled on a separate overlapping crop at 324,658, translated into these coordinates.',
        marks_px=len(marks),lanes_px=len(line),order=names,nominal=initial.tolist(),fit_court_only=raw.tolist(),
        fit_with_track=par.tolist(),placement_with_track=t.tolist(),placement=placement.tolist(),adopted=adopted.tolist(),
        homography=h.tolist(),court_px=stats(np.linalg.norm(err,axis=1)),track_m=stats(lane_delta(placement,h)),
        note='A single planar projective fit. The standard line spacings are priors and the track already assumes a measured lap of 400 m. The rendered perimeter stays inside the mapped school and off the track. Its position is a compromise with the independent court markings. Pixel residuals and plane-fit distances are not survey errors. Fence, entrance, practice half court and hoop dimensions are approximate.',
        controls=[[k,*a,*b.round(3)] for k,a,b in zip(marks,goal.tolist(),out)],
        lane_controls=[[int(x),int(y),int(k),round(float(d),4)]for (x,y,k),d in zip(line,lane_delta(placement,h))])
    (root/'evidence/court-fit.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    with (root/'evidence/court-landmarks.csv').open('w',encoding='utf-8-sig',newline='')as stream:
        w=csv.writer(stream)
        w.writerow(['标记','坐标 X','坐标 Y','投影 X','投影 Y','距离 px'])
        for item in report['controls']:
            key,x,y,u,v=item;w.writerow([*item,round(math.hypot(x-u,y-v),3)])
    print('Court',report['court_px'],'Track',report['track_m'])
if __name__=='__main__':export()

