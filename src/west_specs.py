"""Metres in the campus ENU frame. Models and forward projections share these heights."""
from math import radians,cos,sin
EAVES={42:9.95,43:15.77,45:15.77,53:7.76,54:11.59,55:16.05,58:8.56,60:17.92,62:10.87,64:4.77,66:12.8,68:7.41,70:13.66}
HALLS={53:(21.72,32.43,-201.42,130.25,1.2),54:(31.78,31.35,-207.71,95.48,1.19)}
REAR=(-217.62,59.08,8.54,17.11,16.88)
TOWER=(-192.14,52.88,3.82,21.35)
ARC=(-207.31,50.58,1.24,10.99,5.28,13.93)
def rotate(x,y,a,u,v,z):
    a=radians(a)
    return [x+cos(a)*u-sin(a)*v,y+sin(a)*u+cos(a)*v,z]
def roof_point(key,i,xy):
    if key in HALLS:
        w,d,x,y,_=HALLS[key]
        pu,pv=((-1,1),(-1,-1),(1,-1),(1,1))[i]
        return rotate(x,y,.27,pu*(w*.5+.61),pv*(d*.5+.55),EAVES[key])
    if key==66:
        if i in (0,1,2,12):
            x,y,w,d,z=REAR
            if i==2:return [xy[0],xy[1],z]
            return [x+(.5 if i==1 else -.5)*w,y+(-.5 if i==12 else .5)*d,z]
        if i in (8,9):
            x,y,r,z=TOWER
            return [x+r,y+(r if i==8 else -r),z]
        if i==10:
            x,y,a,w,d,z=ARC
            return rotate(x,y,a,-w,-d,z)
    return [*xy,EAVES[key]]

