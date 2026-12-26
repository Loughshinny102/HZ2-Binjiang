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
def tile_set(manifest, kind='', *,download=False):
    """Use the precise dated tile URLs. Never overwrite the packaged map
    with an empty scene when original tiles are absent from a fresh clone."""
    import re
    records=[]
    for name,url in json.loads(manifest.read_bytes()).items():
        if not name.startswith(kind):continue
        if not re.fullmatch(r'(?:OFM|Basin)_\d+_\d+\.pbf|Terrain_\d+_\d+\.png',name):
            raise ValueError(name)
        records.append((src/name,url))
    if not records:raise ValueError('Empty tile set '+kind)
    if download:pool(records,3)
    missing=[path.name for path,url in records if not path.is_file() or not path.stat().st_size]
    if missing:
        raise FileNotFoundError(f'{len(missing)} optional tiles absent. Use the download argument in a separate copy if re-sampling. The included processed assets need no network connection.')
    return [path for path,url in records]
def prep():
    tile_set(src/'sources.json',download=True)
def convert():
    dem_files=tile_set(src/'sources.json','Terrain_')
    region=rect=box(-1900,-1800,1960,2060)
    bld=[];rw=[];waters=[];woods=[]
    def polywalk(g):
        if g.geom_type=='Polygon':yield g
        elif hasattr(g,'geoms'):
            for p in g.geoms:yield from polywalk(p)
    for p in sorted(tile_set(src/'sources.json','OFM_')):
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
    for p in dem_files:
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
    for p in sorted(tile_set(src/'sources.json','Basin_')):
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

