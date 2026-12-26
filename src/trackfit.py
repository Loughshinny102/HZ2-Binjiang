"""Inverse check on the athletic field. No photo or extracted image texture is needed to repeat this fit."""
from pathlib import Path
from math import pi, sin, cos, radians
import numpy as np, json
from scipy.optimize import least_squares
root=Path(__file__).resolve().parents[1]
# Contractor photo no. 3 (reference plane 1400 x 788). White line centres read across 
# the straights and ends. Work in track-local metres, X right (east), Y up (north).
# https://www.hzhaige.com/index.php?c=show&id=90
rows=[]
def section(p,coordinates,domain):
    for i,t in enumerate(coordinates):
        if t is not None:rows.append((p,t,8-i) if domain==0 else (p,t,i) if domain==1 else (t,p,8-i) if domain==2 else (t,p,i))
for j,xx in enumerate([525,683,817]):
    section(xx,[[80,88,95,103,111,118,126,133,141],[81,89,96,104,111,119,127,134,142],[81,89,97,104,112,119,127,135,142]][j],0)
    section(xx,[[609,617,624,632,639,647,654,662,669],[610,618,625,633,640,648,656,663,671],[612,619,627,635,642,650,657,665,672]][j],1)
for j,yy in enumerate([350,372,383]):
    section(yy,[[138,146,153,161,169,176,184,191,199],[138,145,153,160,168,175,183,190,197],[138,145,153,160,168,175,183,190,198]][j],2)
    section(yy,[[1159,1167,1175,1182,1190,1198,1205,1213,None],[1161,1168,1176,1184,1191,1199,1207,1214,None],[1161,1168,1176,1184,1191,1199,1207,1214,None]][j],3)
rows=np.array(rows,dtype='f8')
def local(uv,a):
    # weak perspective with separate scales, shear and vanishing line terms
    x0,y0,su,sv,k1,k2,p1,p2,r=a
    u,v=(np.array(uv)-np.array([x0,y0])).T
    w=1+p1*u+p2*v
    return np.array([(v+k1*u)/sv,(u+k2*v)/su]).T/np.expand_dims(w,-1)
def half(r):return (200-pi*(r+.30))/2
def res(a,prior=True):
    x,y=local(rows[:,:2],a).T
    r=a[-1]
    errors=np.hypot(x,np.maximum(abs(y)-half(r),0))-r-1.22*rows[:,2]
    if not prior:return errors
    return np.r_[errors,.2*np.array([(a[2]-a[3])/.05,(a[4]+a[5])/.006,a[6]/.00002,a[7]/.00002])]
a0=[680,376,6.2,6.2,-.006,.006,0,0,37.88]
fit=least_squares(res,a0,loss='soft_l1',f_scale=.10,xtol=1e-13)
a=fit.x
r=a[-1]
points={'tower_W':(1289,49),'tower_E':(1289,446),'yellow_box_W':(1231,107),'yellow_box_E':(1230,296),'end_line_1':(433,141),'end_line_2':(1115,144),'field_S':(354,371),'field_N':(1019,373),'island_W':(1036,220),'island_corner':(1111,324),'island_inner':(1035,349),'island_E':(1033,539),'pit_S':(449,690),'pit_N':(498,719),'jump_top':(797,704),'upper_straight':(1135,81),'lower_straight':(276,80)}
result={'source':'https://www.hzhaige.com/index.php?c=show&id=90','plane_px':[1400,788],'observations':len(rows),'assumptions':{'measurement_m':400,'lane_m':1.22,'offset_m':.3},'rmse_fit_m':round(float(np.mean(res(a,False)**2)**.5),3),'radius_m':round(r,3),'one_straight_m':round(half(r)*2,3),'transform':[float(v) for v in a],'local_xy_m':{k:np.round(local(v,a),2).tolist() for k,v in points.items()}}
if __name__=='__main__':
    print(json.dumps(result,indent=1))
    (root/'evidence/track-fit.json').write_text(json.dumps(result,indent=1),'utf8')

