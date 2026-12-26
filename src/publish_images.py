"""Prepare the photographic index and normalise Blender's file stamps.
Only PNG text chunks are replaced. Pixel data, ICC profiles, chromaticities,
resolution, render engine timings and compressed IDAT bytes remain unchanged.
"""
from pathlib import Path
import io,csv,json,hashlib,os,struct,zlib,sys,math
from PIL import Image
from check_outputs import root,assets,rel,data,rep,base
w=root/'work'
sig=b'\x89PNG\r\n\x1a\n'
settings='cycles.ViewLayer.samples'
from site_angles import VIEWS as SITE,TITLES as SITE_TITLES
groups={'overcast':'阴天对照','site':'场地近景','still':'校园主片','paired':'同机位暮色','matched':'影像对照','seasons':'四季','large':'8K 精选',
        'visions':'光影手记','studies':'视角研究','day':'日间全景','dusk':'暮色全景'}
stills={e['key']:e['title']for e in data('production')['stills']}
editions=data('editions')
panos={e['key']:e['title']for e in data('panorama')}
plus={k:{it['id']:it for it in v}for k,v in editions.items()}
match={'gate':'gate','sc34':'gate','south':'gate','sc33':'tower','sc35':'hero','sc39':'mirror','sc12':'mirror','sc31':'bell','sc36':'bell'}
keys={'gate':'南门题字 · 2025','sc34':'校名石正面','south':'南门近景','sc33':'行政楼','sc35':'涌泉广场',
      'sc39':'泉石与体育馆','sc12':'水池全貌','sc31':'赤子之钟','sc36':'赤子广场'}
def title(t,k):
    if t=='overcast':return SITE_TITLES[k]+' · 阴天'
    if t=='site':return SITE_TITLES[k]
    if t=='matched' and k in keys:return keys[k]
    if t in ('still','paired','large'):return stills[k]
    if t in ('day','dusk'):return panos[k]
    return plus[t][k]['title']
def camera(t,k):
    if t in ('site','overcast'):return SITE[k][1]
    if t=='matched'and k in match:return match[k]
    return plus[t][k]['cam']if t in plus else k
def samples(t,k):
    if t in ('site','overcast'):return 256
    if t in ('day','dusk'):return 224
    if t=='large':return 248
    if t in ('studies','seasons','visions')or (t=='matched'and k not in match):return 340
    return 320
def chunks(blob):
    if blob[:8]!=sig:raise ValueError('PNG signature')
    p=8
    while p<len(blob):
        length=int.from_bytes(blob[p:p+4],'big')
        raw=blob[p:p+12+length]
        assert len(raw)==length+12 and zlib.crc32(raw[4:-4])==int.from_bytes(raw[-4:],'big')
        yield raw[4:8],raw[8:-4],raw
        p+=len(raw)
    assert p==len(blob)
def iText(k,v):
    body=b'iTXt'+k.encode('ascii')+b'\0'*5+v.encode('utf8')
    return struct.pack('>I',len(body)-4)+body+struct.pack('>I',zlib.crc32(body))
def publish(q,t,k,probe=False):
    original=q.read_bytes()
    meta={'File':'model/HZ2_Binjiang.blend','Scene':'杭州第二中学 · 滨江校区','Title':title(t,k),
          'Description':'杭州二中滨江校区室外三维复原 · '+groups[t]+' · '+k,
          'Source':'Blender Cycles | OpenFreeMap | © OpenMapTiles | © OpenStreetMap contributors (ODbL 1.0) | Poly Haven (CC0) | HZ2-Binjiang contributors (CC BY 4.0)'}
    if t=='visions':
        v=data('visions')[k]
        meta['Description']='杭州二中滨江校区 · 光影手记 · 艺术渲染 · '+k
        meta['Lens']=str(v['lens'])+' mm / 36 mm horizontal film gate'
        meta['Shot']=json.dumps(dict(key=k,**v),ensure_ascii=False,separators=(',',':'))
    remove={s.encode('ascii')for s in meta};old=hashlib.sha256()
    new=io.BytesIO();new.write(sig)
    for typ,body,raw in chunks(original):
        if typ in (b'tEXt',b'iTXt',b'zTXt')and body.split(b'\0')[0]in remove:continue
        if typ==b'IDAT':old.update(body)
        if typ==b'IEND':
            for name,value in meta.items():new.write(iText(name,value))
        new.write(raw)
    candidate=new.getvalue()
    assert b'C:\\Users\\'not in candidate and b'/Users/'not in candidate
    check=hashlib.sha256()
    for typ,body,raw in chunks(candidate):
        if typ==b'IDAT':check.update(body)
    assert old.digest()==check.digest()
    with Image.open(io.BytesIO(candidate))as image:
        stamps=image.text
        assert all(stamps.get(b)==v for b,v in meta.items())
        assert stamps.get('Camera')=='CAM_'+camera(t,k),(q,stamps.get('Camera'),camera(t,k))
        assert int(stamps[settings])==samples(t,k),(q,stamps[settings])
    if candidate!=original and not probe:
        tmp=q.with_suffix('.stamp')
        tmp.write_bytes(candidate)
        tmp.replace(q)
    return stamps,old.hexdigest()
def signed_seconds(clock):
    seconds=0.
    for v in clock.split(':'):seconds=seconds*60.+float(v)
    return round(seconds,3)
def build(partial=False):
    records=[]
    def add(t,k,file,dim,stamps,pixels):
        assert stamps['Camera']=='CAM_'+camera(t,k)
        spp=int(stamps[settings]);assert spp==samples(t,k)
        records.append({'section':groups[t],'subject':title(t,k),'key':k,'file':rel(file),
                        'width':dim[0],'height':dim[1],'camera':stamps['Camera'],'engine':'Cycles',
                        'samples_cap':spp,'elapsed_s':signed_seconds(stamps['RenderTime']),
                        'idat_sha256':pixels})
    for t,k,file,dim in assets():
        if not file.is_file():
            if partial:continue
            raise FileNotFoundError(file)
        if partial and file.stat().st_mtime<base.stat().st_mtime:continue
        text,pixels=publish(file,t,k,probe=partial)
        add(t,k,file,dim,text,pixels)
        if len(records)%12==0:print('Image metadata',len(records),flush=True)
    for t,folder in [('day','final-spheres'),('dusk','final-evening')]:
        for e in data('panorama'):
            k=e['key'];src=w/folder/(k+'.png')
            if not src.exists()or (partial and src.stat().st_mtime<base.stat().st_mtime):
                if partial:continue
                raise FileNotFoundError(src)
            with Image.open(src)as image:
                assert image.size==(8192,4096)
                stamps=image.text
            out=root/'panoramas'/('dusk'if t=='dusk'else '')/e['file']
            add(t,k,out,(8192,4096),stamps,'')
    ids=[q['idat_sha256']for q in records if q['idat_sha256']]
    assert len(set(ids))==len(ids)
    report={'scope':'Blender PNG text stamps, Cycles sample caps, timing per file. IDAT hashes cover the exact compressed raster, before and after removing local machine paths. Panorama JPEGs are derived from the rendered equirectangulars.',
            'images':len(records),'png_count':len(ids),'render_seconds':round(sum(q['elapsed_s']for q in records),2),'details':records}
    if partial:
        dest=w/'photo-inventory.json'
    else:
        assert len(records)==172 and len(ids)==120
        dest=root/'evidence/render-settings.json'
        with (root/'evidence/渲染索引.csv').open('w',encoding='utf-8-sig',newline='')as f:
            table=csv.writer(f)
            table.writerow(['组别','主题','镜位键','文件','宽度 px','高度 px','相机对象','引擎','采样上限','渲染时间 s','PNG 像素块 SHA-256'])
            table.writerows(q.values()for q in records)
    dest.write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
    print('Frame ledger',len(records),'images;',len(ids),'unique PNG rasters.')
if __name__=='__main__':build('--probe'in sys.argv)

