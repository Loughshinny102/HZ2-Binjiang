"""Folded double staircase, intermediate landing and pale stone apron at 蕙兰之厅.
All dimensions are in the local administrative wing frame. The lower western
return is partly obscured by canopy in the reference. See fit_steps.py.
"""
from geom import *
import math
from shapely import affinity
rise=(1.027-.063)/8
def edge(kind,k):
    # k=0 is the flight's upper nosing. The returns meet the walls behind it.
    if kind=='upper':
        return [(5.27-k*.56,.245),(21.08-k*.189,-13.23-.477*k),
            (44.20+k*.139,-14.04-.478*k),(54.82+.16*k,-3.67-.455*k)]
    return [(-2.34-k*.255,-2.33-k*.141),(15.35-k*.184,-17.66-.415*k),
            (41.91+k*.15,-18.87-.417*k),(55.48+.19*k,-5.35-.313*k)]
def outline(kind,k):
    pts=edge(kind,k)
    return Polygon(pts+[(pts[-1][0],.286),(pts[0][0],.286)])
def terrace():
    for n,kind in enumerate(['lower','upper']):
        for k in reversed(range(4)):
            p=outline(kind,k)
            pts=edge(kind,k)
            z=(n+1)*rise*4+.063-k*rise
            # Each tread ends with a slightly proud bullnose. Its material is
            # not shared with the adjacent gridded plaza.
            base=.071 if n==0 and k==3 else 0
            P(p,'apron' if k==0 else 'steps',z-rise-.002-base,rise+base,'steps')
            path=LineString(pts)
            with zone(1,'花岗岩踏鼻与接缝',.003):
                outside=path.buffer(.032,cap_style=2,join_style=2)
                P(outside,'stoneCap',z-.025,.026,'stone')
                P(path.buffer(.005,cap_style=2,join_style=2),'joint',z-.041,.013)
                for a,b1 in pairwise(pts):
                    d=math.dist(a,b1)
                    count=max(1,round(d/1.345))
                    with segment(a,b1,z):
                        for j in range(1,count):
                            v=j*d/count
                            b(v,-.001,-.069,.0069,.007,rise-.025,'joint')
                            slab(v,.176,.00135,.006,.358,'stone')
            if k==0:
                cut=outline('upper',3).buffer(.12) if n==0 else None
                with zone(1,'石面嵌块'):
                    for x in np.arange(-1.63,55.1,2.25):
                        for y in np.arange(-18.52,.0,2.25):
                            if not p.buffer(-.26).contains(Point(x,y)):continue
                            if cut is not None and cut.contains(Point(x,y)):continue
                            slab(x,y,z+.003,.183,.183,'stone')
                            slab(x,y,z+.004,.122,.122,'redstone')
    # One continuous stone plinth under the semicircular stairwell.
    P([(-2.29,-2.33),(1.68,-4.733),(4.07,-2.893),(6.82,-.04),(6.82,.36),(-2.29,.36)],'apron',.534,.489,'steps')
