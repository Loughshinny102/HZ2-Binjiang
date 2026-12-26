"""Flag court inside the southern gate.
Interpret the three poles seen in the public perspective by 君复体育馆.
The national flag has exact 30 by 20 construction, on a cloth grid. The
two flanking pennants reproduce the colour only. No school crest is inferred.
"""
from geom import *
import math
def star(x,y,r,theta):
    inner=r*math.sin(pi/10)/math.sin(3*pi/10)
    out=[]
    for t in range(10):
        ang=theta+t*pi/5;d=inner if t%2 else r
        out.append((x+cos(ang)*d,y+sin(ang)*d))
    return Polygon(out)
def five():
    rings=[star(5,5,3,-pi/2)]
    for x,y in [(10,2),(12,4),(12,7),(10,9)]:
        rings.append(star(x,y,1,atan2(5-y,5-x)))
    return unary_union(rings)
def cloth(z,material,length,seed):
    shapes=five() if material=='flagRed'else None
    u,v=(52,34)if shapes is not None else (28,18)
    pos=[];faces=[];mats=[];points={}
    def index(x,y):
        key=(round(x,8),round(y,8))
        if key in points:return points[key]
        u=x/30.;v=y/20.
        high=z-.15-length*y/30.
        # The hoist is taut. The fly has two main folds and a curling hem.
        high-=length*(.062*u**1.42+.054*u*sin(3.76*u+seed-.67*v)+.029*v*u*sin(9*u+seed))
        s=.085+u*length*(.933-.053*sin(2.92*v+seed+.93*u)*u)
        lateral=length*u*(.175*sin(5.3*u+.93*v+seed)+.066*sin(12.87*u-2.11*v+seed)+.047*v*cos(9.2*u+1.24*v))
        i=len(pos);pos.append((s,lateral,high));points[key]=i
        return i
    for i in range(u):
        for j in range(v):
            x,X=30*i/u,30*(i+1)/u;y,Y=20*j/v,20*(j+1)/v
            if not shapes or i>u*.45 or j>v*.51 or not rect(x,y,X,Y).intersects(shapes):
                faces.append((index(x,y),index(X,y),index(X,Y),index(x,Y)))
                mats.append(material)
                continue
            cell=rect(x,y,X,Y)
            for g,m in [(cell.intersection(shapes),'flagGold'),(cell.difference(shapes),material)]:
                for triangle in sh.constrained_delaunay_triangles(g).geoms:
                    f=tuple(index(*p)for p in orient(triangle).exterior.coords[:-1])
                    if len(set(f))==3:
                        faces.append(f);mats.append(m)
    mesh(pos,faces,mats,True)
    rod((.082,0,z-.166),(.084,0,z-.127-length*2/3),.012,'offwhite',8)
def court(group):
    part(group,'国旗台 · 草岛与立杆',bevel=.008)
    with local(26.28,15.61,3.1):
        ring=Polygon(arc(-1.27,.29,6.76,4.58,n=72)[:-1])
        P(ring,'stone',.027,.117)
        P(ring.buffer(-.084),'grass',.047,.109)
        b(0,0,.194,6.32,1.55,.13,'redstone')
        b(0,0,.257,6.14,1.42,.071,'stoneCap')
        for idx,x in enumerate((2.17,0.,-2.17)):
            h=[10.88,12.2,10.88][idx]
            with local(x,0,-56.2):
                cyl(0,0,.267,.469,.18,'darkmetal',20)
                cyl(0,0,.434,h,.086,'silver',18,.047)
                cyl(0,0,h,h+.065,.084,'gold',18)
                ell(0,0,h+.098,.072,.072,.081,'gold',12,8)
                with zone(1,'绳索'):
                    rod((-.109,.0,1.),(-.049,.0,h),.009,'offwhite',5)
                    for zz in (1.25,.788,.641):cyl(0,0,zz,zz+.047,.093,'zinc',12)
                with zone(0,'五星红旗'if idx==1 else'侧旗',0):
                    cloth(h,['flagPine','flagRed','flagIvory'][idx],2.40 if idx==1 else 1.94,.932*idx-.75)
