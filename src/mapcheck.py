"""Compare building attributes from open extruded models. No basemap imagery is embedded."""
from osmdata import *
import sys,requests,functools,gzip
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(root/'work'/'geo_deps'))
from pmtiles.reader import Reader
import mapbox_vector_tile
from shapely.ops import transform
import shapely
w=root/'work'
def query(name):
    try:
        if name=='FreeMap':
            db=json.loads((w/'ofm.json').read_text('utf8'));link=db['tiles'][0];z=14
        else:
            db=json.loads((w/'wbindex.json').read_text('utf8'))
            link=next(r['tiles'] for r in db['regions'] if r['id']==name)
            @functools.lru_cache(32)
            def request(offset,length):
                pp=w/('part_%s_%d_%d'%(name,offset,length))
                if pp.exists():return pp.read_bytes()
                a=requests.get(link,headers={'Range':f'bytes={offset}-{offset+length-1}'},stream=True,timeout=25)
                if a.status_code!=206 or length>5000000:raise ValueError([a.status_code,length])
                buf=a.content
                if len(buf)!=length:raise ValueError(len(buf))
                pp.write_bytes(buf)
                return buf
            reader=Reader(request)
            z=reader.header()['max_zoom']
            print(name,z,flush=True)
        f=2**z;x=int((120.13354+180)/360*f);y=int((1-math.asinh(math.tan(math.radians(30.17965)))/math.pi)/2*f)
        if name=='FreeMap':
            a=w/'compare.pbf'
            if not a.exists():a.write_bytes(requests.get(link.format(z=z,x=x,y=y),timeout=30).content)
            buf=a.read_bytes()
        else:buf=reader.get(z,x,y)
        if not buf:print(name,'empty');return
        if buf[:2]==b'\x1f\x8b':buf=gzip.decompress(buf)
        tile=mapbox_vector_tile.decode(buf,default_options={'y_coord_down':True})
        layer=tile['building' if name=='FreeMap' else 'buildings']
        scale=layer['extent']
        def toXY(a,b):
            lon=((x+a/scale)/f)*360-180;lat=math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+b/scale)/f))))
            return xy(lon,lat)
        res=[]
        for feat in layer['features']:
            g=transform(toXY,shapely.geometry.shape(feat['geometry']))
            if not g.intersects(campus):continue
            z1=feat['properties'];info={k:v for k,v in z1.items() if k in ('name','height','source','render_height','num_floors','subtype','sources','floors','dataset','level','classification','class')}
            res.append({'id':feat.get('id',''),'xy':[round(d)for d in g.centroid.coords[0]],'attrs':info})
        print(name,len(res),res[:2],flush=True)
        (w/('check_'+name+'.json')).write_text(json.dumps(dict(url=link,matched=res),indent=1,ensure_ascii=False),'utf8')
    except Exception as e:print(name,type(e).__name__,str(e)[:130])
with ThreadPoolExecutor(3) as pool:list(pool.map(query,['FreeMap','r013','r014']))

