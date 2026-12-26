"""Read the actual campus from OSM. WGS84 E,N metric tangent plane."""
from pathlib import Path
import math, json, xml.etree.ElementTree as ET
from shapely.geometry import Polygon, Point, LineString, box
import numpy as np
root=Path(__file__).resolve().parents[1]
source=ET.parse(root/'assets/context.osm').getroot()
x0,y0=120.1332,30.1786
east,north=1,1
def scale():
    global east,north
    lat=math.radians(y0)
    w=1-0.00669437999014*math.sin(lat)**2
    east=math.pi/180*6378137*math.cos(lat)/w**0.5
    north=math.pi/180*6378137*(1-.00669437999014)/w**1.5
scale()
ang=0
def xy(lon,lat):
    x,y=(lon-x0)*east,(lat-y0)*north
    a=math.radians(ang)
    return x*math.cos(a)+y*math.sin(a),-x*math.sin(a)+y*math.cos(a)
def ll(x,y):
    a=math.radians(ang)
    return x0+(x*math.cos(a)-y*math.sin(a))/east,y0+(y*math.cos(a)+x*math.sin(a))/north
nodes={}; ways={}; pts={}
def tags(o):return {t.get('k'):t.get('v') for t in o.findall('tag')}
def read():
    global campus, bounds, campusid
    for n in source.findall('node'):
        id=int(n.get('id'));nodes[id]=xy(float(n.get('lon')),float(n.get('lat')))
        if len(n): pts[id]=(nodes[id],tags(n))
    for w in source.findall('way'):
        nd=[nodes[int(n.get('ref'))] for n in w.findall('nd')]
        if len(nd)<2: continue
        feature=Polygon(nd) if nd[0]==nd[-1] and len(nd)>3 else LineString(nd)
        t=tags(w)
        ways[int(w.get('id'))]=feature,t
        if t.get('name')=='浙江省杭州第二中学':
            campusid=int(w.get('id'));campus=feature;bounds=feature.bounds
read()
def ring(p):
    return list(p.exterior.coords if p.geom_type=='Polygon' else p.coords)
def pp(p):return ' '.join('%.1f/%.1f'%(x,y) for x,y in ring(p))
def report():
    print('campus',campusid,campus.area,campus.bounds,pp(campus))
    for i,(p,t) in ways.items():
        if p.intersects(campus.buffer(4)) and i!=campusid:
            print(i,'%5.1f %5.1f'%(p.centroid.x,p.centroid.y),'/'.join('%4.1f'%a for a in p.bounds),round(p.area),t)
    for i,(p,t) in pts.items():
        if Point(*p).intersects(campus.buffer(4)):
            print(i, '%.2f %.2f'%p,t)
if __name__=='__main__':
    report()
