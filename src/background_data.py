"""Prepare small open vector extracts for distant city massing and real terrain silhouettes."""
from osmdata import *
import sys,gzip
from research import fetch,pool
from PIL import Image
from shapely.geometry import shape,mapping
from shapely.ops import transform,unary_union
from shapely import make_valid
sys.path.insert(0,str(root/'work/geo_deps'))
import mapbox_vector_tile
src=root/'references/terrain'
src.mkdir(exist_ok=True)
def center(z):
    f=2**z
    return (int((x0+180)/360*f),int((1-math.asinh(math.tan(math.radians(y0)))/math.pi)/2*f))
def geo(i,j,z):
    lon=i/(2**z)*360-180;lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*j/2**z))))
    return xy(lon,lat)
def prep():
    records=[];x,y=center(14)
    tpl=json.load(open(root/'work/ofm.json'))['tiles'][0]
    for i in range(x-1,x+2):
        for j in range(y-1,y+2):
            records.append((src/f'OFM_{i}_{j}.pbf',tpl.format(z=14,x=i,y=j)))
    x,y=center(12)
    for i in range(x-1,x+2):
        for j in range(y-1,y+2):
            records.append((src/f'Basin_{i}_{j}.pbf',tpl.format(z=12,x=i,y=j)))
    x,y=center(11)
    for i in range(x-1,x+2):
        for j in range(y-1,y+2):
            records.append((src/f'Terrain_{i}_{j}.png',f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/11/{i}/{j}.png'))
    pool(records,4)
    (src/'sources.json').write_text(json.dumps({k.name:v for k,v in records},indent=1),'utf8')
def convert():
    region=rect=box(-1900,-1800,1960,2060)
    bld=[];rw=[];waters=[];woods=[]
    def polywalk(g):
        if g.geom_type=='Polygon':yield g
        elif hasattr(g,'geoms'):
            for p in g.geoms:yield from polywalk(p)
    for p in sorted(src.glob('OFM*.pbf')):
        if p.name not in json.loads((src/'sources.json').read_text('utf8')):continue
        _,X,Y=p.stem.split('_');X=int(X);Y=int(Y)
        extent=box(*geo(X,Y,14),*geo(X+1,Y+1,14))
        d=mapbox_vector_tile.decode(p.read_bytes(),default_options={'y_coord_down':True})
        for typ in ['building','transportation','water','landcover']:
            if typ not in d:continue
            t=d[typ];size=t['extent']
            def toXY(a,b):return geo(X+a/size,Y+b/size,14)
            for feat in t['features']:
                tag=feat['properties'];k=tag.get('class')
                if typ=='transportation' and k not in ['motorway','primary','trunk','secondary','tertiary','minor','rail','service','residential']:continue
                if typ=='landcover' and k not in ['wood','forest','grass']:continue
                raw=shape(feat['geometry'])
                if typ in ('water','landcover','building'):
                    for shp in polywalk(raw):
                        if not shp.is_valid:shp=shp.buffer(0)
                        g=transform(toXY,shp)
                        if not g.intersects(region):continue
                        if typ=='building':
                            if not extent.contains(g.centroid) or g.area<65:continue
                            if g.intersects(campus.buffer(148)):continue
                            for h in polywalk(g.simplify(1.7)):
                                bld.append([round(tag.get('render_height',5),2),[(round(a,2),round(b,2))for a,b in h.exterior.coords]])
                        elif typ=='water':waters.append(g.intersection(extent))
                        elif typ=='landcover':woods.append(g.intersection(extent))
                elif typ=='transportation':
                    g=transform(toXY,raw).intersection(extent).intersection(region)
                    for h in getattr(g,'geoms',[g]):
                        if not h.is_empty and h.geom_type=='LineString' and h.length>14:rw.append([k,[(round(a,1),round(b,1))for a,b in h.simplify(1.35).coords]])
    water=unary_union(waters).buffer(0).simplify(.88)
    wood=unary_union(woods).buffer(0).simplify(2.15)
    print('context',len(bld),len(rw),water.area,wood.area,flush=True)
    (root/'assets/environment.json').write_text(json.dumps({'buildings':bld,'roads':rw,'water':mapping(water),'wood':mapping(wood)},separators=(',',':')),'utf8')
    x,y=center(11)
    tiles=[]
    for p in src.glob('Terrain_*.png'):
        _,X,Y=p.stem.split('_');X=int(X);Y=int(Y)
        data=np.asarray(Image.open(p),dtype=float)
        h=data[:,:,0]*256+data[:,:,1]+data[:,:,2]/256-32768
        tiles.append([X,Y,h])
    dem=np.zeros((768,768))
    for i,j,h in tiles:
        I=(i+1-x)*256;J=(j+1-y)*256;dem[J:J+256,I:I+256]=h
    k=[i for i in range(769) if abs(geo(x-1+(i+.5)/256,y,11)[0])<10800]
    l=[j for j in range(769) if abs(geo(x,y-1+(j+.5)/256,11)[1])<10800]
    xs=np.array([geo(x-1+(i+.5)/256,y,11)[0] for i in k])
    ys=np.array([geo(x,y-1+(j+.5)/256,11)[1]for j in l])
    z=dem[np.ix_(l,k)]
    print(z.shape,z.min(),z.max(),z[abs(ys).argmin(),abs(xs).argmin()])
    np.savez_compressed(root/'assets/terrain.npz',x=xs,y=ys,z=z)
def broader():
    waters=[];woods=[];roads=[]
    for p in sorted(src.glob('Basin*.pbf')):
        _,X,Y=p.stem.split('_');X=int(X);Y=int(Y)
        region=box(*geo(X,Y,12),*geo(X+1,Y+1,12)).intersection(box(-10200,-10200,10200,10200))
        d=mapbox_vector_tile.decode(p.read_bytes(),default_options={'y_coord_down':True})
        for typ in ['water','landcover','transportation']:
            if typ not in d:continue
            t=d[typ];size=t['extent']
            def toXY(a,b):return geo(X+a/size,Y+b/size,12)
            for feat in t['features']:
                tag=feat['properties'];k=tag.get('class')
                if typ=='landcover' and k not in ['wood','forest']:continue
                if typ=='transportation' and k not in ['motorway','primary','trunk','secondary','rail']:continue
                raw=shape(feat['geometry'])
                if typ=='transportation':
                    g=transform(toXY,raw).intersection(region)
                    for t1 in getattr(g,'geoms',[g]):
                        if t1.is_empty or t1.geom_type!='LineString' or t1.length<130:continue
                        roads.append([k,tag.get('brunnel',''),[(round(a,1),round(b,1))for a,b in t1.simplify(2.12).coords]])
                else:
                    g=transform(toXY,raw.buffer(0)).buffer(0).intersection(region)
                    if g.is_empty or g.area<550:continue
                    (waters if typ=='water' else woods).append(g)
    w=unary_union(waters).simplify(3.7)
    v=unary_union(woods).simplify(4.2)
    print('broader',len(roads),w.area,v.area)
    (root/'assets/region.json').write_text(json.dumps({'water':mapping(w),'wood':mapping(v),'roads':roads},separators=(',',':')),'utf8')
if __name__=='__main__':
    if 'download' in sys.argv:prep()
    if 'basin' in sys.argv:broader()
    else:convert()

