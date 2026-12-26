"""Softly lit horizon from OpenFreeMap OpenMapTiles footprints, beyond the immediate scene."""
from background_data import *
from shapely.geometry import Polygon
import collections
extsrc=src/'skyline-sources.json'
def prepare():
    tile_set(extsrc,download=True)
def convert():
    from shapely import make_valid
    def polygons(g):
        if g.geom_type=='Polygon':yield g
        elif hasattr(g,'geoms'):
            for p in g.geoms:yield from polygons(p)
    window=box(-1900,-1800,1960,2060)
    big=box(-6870,-9210,9330,8790)
    values=[];keys=collections.Counter()
    for p in tile_set(extsrc):
        _,X,Y=p.stem.split('_');X=int(X);Y=int(Y)
        extent=box(*geo(X,Y,14),*geo(X+1,Y+1,14))
        d=mapbox_vector_tile.decode(p.read_bytes(),default_options={'y_coord_down':True})
        if 'building' not in d:continue
        t=d['building'];size=t['extent']
        def toXY(a,b):return geo(X+a/size,Y+b/size,14)
        for feat in t['features']:
            tag=feat['properties']
            for shp in polygons(shape(feat['geometry'])):
                g=transform(toXY,shp)
                if not g.is_valid:g=g.buffer(0)
                if g.is_empty or not extent.contains(g.centroid) or window.intersects(g) or not big.intersects(g):continue
                x,y=g.centroid.coords[0];distance=math.hypot(x,y)
                if distance>9730:continue
                h=float(tag.get('render_height',5))
                if g.area<max(93,(distance-1600)*.064) and h<32:continue
                for v in polygons(g.simplify(max(1.82,distance*.00085))):
                    if v.area<20:continue
                    values.append([round(h,2),[(round(a,1),round(b,1))for a,b in v.exterior.coords]])
                    keys[(int(distance/2000),int(h>32))]+=1
    print('Skyline',len(values),keys)
    (root/'assets/skyline.json').write_text(json.dumps(values,separators=(',',':')),'utf8')
if __name__=='__main__':
    if 'download' in sys.argv:prepare()
    convert()

