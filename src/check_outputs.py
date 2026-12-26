"""End-to-end checks for a local, complete image and model publication.
Run 'python -B src/check_outputs.py' from the project. --images validates only
the regular PNG set. --progress writes a temporary partial report for production.
"""
from pathlib import Path
from collections import Counter
from urllib.parse import unquote,urlsplit
from html.parser import HTMLParser
from xml.etree import ElementTree as ET
from io import BytesIO
import base64,csv,gzip,hashlib,json,math,re,sys
from PIL import Image,ImageStat
import numpy as np
root=Path(__file__).resolve().parents[1];cache=root/'work';E=root/'evidence'
partial='--progress'in sys.argv
images_only=partial or '--images'in sys.argv
def read(path):
    return json.loads((root/path).read_text('utf-8-sig'))
def data(key):return read('assets/'+key+'.json')
def rep(key):return read('evidence/'+key+'.json')
def rel(p):return p.relative_to(root).as_posix()
def hash_file(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(q,v):
    q.parent.mkdir(exist_ok=True,parents=True)
    q.write_text(json.dumps(v,indent=1,ensure_ascii=False),'utf8')
def sha(v):return hashlib.sha256(v).hexdigest()
def script(doc,id):
    i=doc.index(b'id="'+id.encode()+b'"')
    a=doc.index(b'>',i)+1;b=doc.index(b'</script>',a)
    return doc[a:b]
base=root/'model/HZ2_Binjiang.blend';glb=base.with_suffix('.glb')
current=base.stat().st_mtime
pr=data('production');shots=pr['stills'];names={d['key']:d['file']for d in shots}
pa=data('panorama');ed=data('editions');pairs=data('pairs')
def assets():
    for item in shots:
        yield 'still',item['key'],root/'renders'/item['file'],(3840,2160)
    for q in pairs:yield 'paired',q['key'],root/'renders/dusk'/names[q['key']],(3840,2160)
    for category,dim in (('seasons',(3840,2160)),('large',(7680,4320)),('studies',(4096,round(4096*1280/1880)))):
        for q in ed[category]:
            yield category,q['id'],root/'renders'/category/q.get('file',q['id']+'.png'),dim
    import site_angles
    from cloud_light import frames as clouds
    for key in clouds:yield 'overcast',key,root/'renders/overcast'/(key+'.png'),site_angles.dimensions(key,3840)
    for key in site_angles.VIEWS:yield 'site',key,root/'renders/site'/(key+'.png'),site_angles.dimensions(key,3840)
    visions=data('visions')
    for q in ed['visions']:
        spec=visions[q['id']]
        assert (q['cam'],q['title'])==(spec['cam'],spec['title'])
        yield 'visions',q['id'],root/'renders/visions'/(q['id']+'.png'),tuple(spec['frame'])
    for k,d in rep('study-index').items():
        w,h=d['size']
        yield 'matched',k,root/'renders/matched'/(k+'.png'),(4096,round(4096*h/w))
def stats(im):
    tiny=im.resize((150,84),Image.Resampling.BILINEAR)
    rgb=np.array(tiny.convert('RGB'),'f4')
    y=rgb@np.float32([.213,.715,.072])
    return dict(mean=round(float(y.mean()),3),stddev=round(float(y.std()),3),rgb=[round(float(k),2)for k in rgb.mean((0,1))])
def inspect_images():
    rows=[];pending=[];hashes=set()
    for typ,id,p,dim in assets():
        if not p.is_file()or p.stat().st_mtime+1.999<current:
            if partial:pending.append(rel(p));continue
            raise RuntimeError('Missing image or earlier than the packed master '+rel(p))
        with Image.open(p)as im:
            assert im.size==dim and im.format=='PNG',(p,im.size,dim,im.format)
            im.verify()
        with Image.open(p)as im:
            metrics=stats(im)
            assert 7<metrics['mean']<250 and metrics['stddev']>8,(p,metrics)
        h=hash_file(p);assert h not in hashes,p
        hashes.add(h)
        rows.append(dict(category=typ,key=id,path=rel(p),dimensions=dim,**metrics,sha256=h))
    counts=dict(Counter(q['category']for q in rows))
    if not partial:
        assert counts==dict(still=36,paired=6,matched=21,seasons=16,studies=7,large=8,visions=12,site=10,overcast=4)
        assert set(q['path']for q in rows)=={rel(p)for p in (root/'renders').rglob('*.png')}
    print(counts,'pending',len(pending),flush=True)
    return dict(checks='PNG signature, CRC, dimensions, decoding, exposure and variance, timestamps and unique file hashes.',counts=counts,images=rows,missing=pending)
def check360():
    times={'day':'','dusk':'dusk'}
    viewer=(root/'preview/HZ2_Panorama.html').read_bytes()
    data0=json.loads(script(viewer,'locations'))
    assert len(data0)==len(pa)==26
    keys={p['key'] for p in pa}
    records=[]
    for d,b in zip(pa,data0):
        k=d['key'];assert k==b['key'] and b['links']==d['links']
        assert not set(b['links'])-keys
        for p0,subdir in times.items():
            name=p0+'-'+k
            path=root/'panoramas'/subdir/d['file']
            assert path.stat().st_mtime+1.999>=current
            cfg=next(q for q in b['light']if q['id']==name)
            assert cfg['width']==8192 and cfg['small']==4096 and cfg['file']=='../'+rel(path)
            with Image.open(path)as im:
                assert im.size==(8192,4096) and im.format=='JPEG'
                fields=ET.fromstring(im.info['xmp'])
                a=next(v for v in fields.iter() if v.tag.endswith('}Description'))
                prop={q.rsplit('}',1)[-1]:v for q,v in a.attrib.items()}
                assert prop['ProjectionType']=='equirectangular'and prop['UsePanoramaViewer']=='True'
                for field,expected in (('InitialViewHeadingDegrees',d['yaw']%360),('InitialViewPitchDegrees',d['pitch']),
                     ('PoseHeadingDegrees',0),('FullPanoWidthPixels',8192),('FullPanoHeightPixels',4096),
                     ('CroppedAreaImageWidthPixels',8192),('CroppedAreaImageHeightPixels',4096),
                     ('CroppedAreaLeftPixels',0),('CroppedAreaTopPixels',0)):
                    assert math.isclose(float(prop[field]),expected),(name,field)
                # End column separations should be comparable to those within the
                # immediately adjacent columns, allowing for JPEG quantisation.
                s=stats(im)
                assert s['stddev']>7
                cols=np.hstack([np.asarray(im.crop(box),'f4')for box in [(8180,0,8192,4096),(0,0,12,4096)]])
                jump=abs(np.diff(cols,axis=1)).mean((0,2));seam=float(jump[11])
                neighbours=float(np.median(np.delete(jump,11)))
                assert seam<max(10.0,neighbours*4.7+1.62),(name,seam,neighbours)
            thumb=base64.b64decode(script(viewer,'eq-'+name))
            js=root/'preview/detail'/(name+'.js')
            buf=js.read_bytes();prefix=("window.hz2Texture('"+name+"','").encode('ascii')
            assert buf.startswith(prefix) and buf.rstrip().endswith(b"');")
            hi=base64.b64decode(buf.rstrip()[len(prefix):-3],validate=True)
            for content,n in ((thumb,4096),(hi,8192)):
                with Image.open(BytesIO(content))as im:
                    assert im.format=='WEBP' and im.size==(n,n//2)
                    z=stats(im)
                    assert abs(z['mean']-s['mean'])<4.8 and max(abs(i-j)for i,j in zip(s['rgb'],z['rgb']))<5.2,(name,z,s)
            records.append(dict(name=name,path=rel(path),bytes=path.stat().st_size,jpeg_sha256=hash_file(path),embedded_sha256=sha(thumb),
                                detail_sha256=sha(hi),seam_mad=round(seam,3),neighbour_mad=round(neighbours,3),**s))
        print('Panorama',k,flush=True)
    assert len({q['jpeg_sha256']for q in records})==52
    assert len(list((root/'preview/detail').glob('*.js')))==52
    assert len(list((root/'panoramas').rglob('*.jpg')))==52
    # Test connectivity in both directions from every viewpoint.
    neighbours={d['key']:d['links'] for d in pa}
    for key in keys:
        reached={key}
        for _ in range(len(pa)):
            reached|=set(p for v in reached for p in neighbours[v])
        assert reached==keys,(key,keys-reached)
    return records
def model_check():
    native=rep('blender-report');unpacked=rep('portable-import');mobile=rep('browser-pack')
    checks={'gltf-report':hash_file(glb),'gltf-browser':mobile['welded_sha256'],'gltf-viewer':mobile['input_sha256']}
    for name,digest in checks.items():
        item=rep(name)
        assert item['sha256']==digest and not item['issues']['numErrors'] and not item['issues']['numWarnings'],name
    resources=rep('packed-assets')
    assert resources['scene']==base.name and resources['sha256']==hash_file(base)
    assert resources['packed']==len(resources['files'])==77
    for q in resources['files']:
        item=(root/q['path']).resolve()
        assert item.is_relative_to(root/'assets') and item.stat().st_size==q['bytes'] and hash_file(item)==q['sha256']
    assert native['verified_switches']==native['cameras']==len(pr['keep'])==61
    assert not any(native[k] for k in ('bad_images','unpacked','libraries','detached_fonts'))
    assert native['no_auto_run'] and native['engine']=='CYCLES'
    assert native['render_plants']==native['viewport_plants']==rep('geometry')['vegetation']
    assert unpacked['zones']==14 and not unpacked['bad_images'] and unpacked['plants']==rep('instancing')['placements']
    page=(root/'preview/HZ2_Binjiang.html').read_bytes()
    for key,expected in [('apertureBinary',rep('window-field')['sha256']),('walkBinary',rep('walk-grid')['sha256']),('cityBinary',rep('backdrop')['sha256']),('plantBinary',rep('foliage')['sha256']),('binary',mobile['packed_sha256'])]:
        raw=base64.b64decode(script(page,key),validate=True)
        assert sha(raw)==expected,key
        if key=='walkBinary':
            g=gzip.decompress(raw);d=rep('walk-grid')
            assert len(g)==d['w']*d['h'] and d['active']==len(g)-g.count(0)
    frames=rep('camera-projection')['cameras']
    skies=json.loads(script(page,'originalSky'))
    lights=rep('sky-lights')
    assert set(skies)==set(lights)=={'sky','wet','blue','embers','gold','azure'}
    for k,item in skies.items():
        img=base64.b64decode(item['url'].split(',')[-1])
        assert hashlib.sha256(img).hexdigest()==lights[k]['sha256']==hash_file(root/'assets/sky'/(k+'.jpg'))
        with Image.open(BytesIO(img)) as hemi:
            assert hemi.size==(4096,1024) and 'comment' not in hemi.info
    nav=json.loads(script(page,'photography'))
    assert len(nav)==len(shots)
    for p,q in zip(nav,shots):
        assert p['key']==q['key'] and p['name']==q['title'] and p['file']=='../renders/'+q['file']
        assert p['shot']['sun'] in skies and p['shot']['view']==frames[q['key']]['view']
        assert p['shot']['clip_from_world']==frames[q['key']]['clip_from_world']
        with Image.open(BytesIO(base64.b64decode(p['data'].split(',')[-1])))as im:assert im.size==(1600,900)
    return dict(engine=native['format'],objects=native['objects'],cameras=native['cameras'],textures=native['images'],render_plants=native['render_plants'],
            glb_instances=unpacked['plants'],gltf_validation='zero errors or warnings',browser_triangles=mobile['triangles'],
            hashes=dict(blend=hash_file(base),glb=checks['gltf-report'],viewer=sha(page),packed_assets=hash_file(E/'packed-assets.json')))
class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        for k,u in attrs:
            if k not in ('href','src')or not u or u.startswith(('data:','blob:','#')):continue
            self.links.append((tag,u))
def check_pages():
    results=[]
    paths=['打开校园.html','evidence/复原说明.html','preview/HZ2_Binjiang.html','preview/HZ2_Panorama.html','preview/HZ2_Architecture.html','preview/HZ2_Site.html']
    for fname in paths:
        p=root/fname
        loc=p.read_bytes()
        if fname==paths[0]:
            home=json.loads(script(loc,'inventory'))
            assert {k:len(v)for k,v in home['books'].items()}==dict(gallery=36,seasons=16,large=8,studies=7,visions=12,site=10)
            for d in home['shots'].values():
                assert (root/d['file']).is_file() and d['file'].startswith('renders/')
        if fname==paths[5]:
            from site_compare import ORDER,TITLES,dimensions as site_dimensions
            desk=json.loads(script(loc,'angles'))
            assert [d['id']for d in desk]==ORDER and 'connect-src \'none\''in loc.decode()
            edge=rep('site-edges')
            assert edge['source_sha256']==hash_file(cache/'campus.npz') and len(edge['plates'])==10
            from cloud_light import frames as diffuse_frames
            for d in desk:
                k=d['id']
                assert d['cloud']==('../renders/overcast/'+k+'.png' if k in diffuse_frames else None)
                rec=edge['plates'][k]
                assert rec['file']=='drawings/site/'+k+'.png' and d['lines']=='../'+rec['file']
                assert hash_file(root/rec['file'])==rec['sha256'] and rec['max_projection_error_px']<.003
                with Image.open(root/rec['file'])as im:
                    assert im.size==site_dimensions(k,3840) and 'transparency'in im.info and im.mode=='P'
                assert d['title']==TITLES[k] and d['file']=='../renders/site/'+k+'.png'
                assert (d['width'],d['height'])==site_dimensions(k,3840)
                assert (p.parent/d['file']).is_file()
            sitecam=rep('site-cameras')
            assert [r['key'] for r in sitecam['data']]==['site-'+k for k in __import__('site_angles').VIEWS]
            assert rep('site-orbit')['views']==ORDER and rep('site-orbit')['turned']
            assert min(q['nearest']for q in sitecam['cameras'])>.1
            assert rep('timing-fit')['lane_samples']==34 and rep('timing-fit')['screen_fit_rms_px']<4
            report=rep('site-report')
            assert list(report['views'])==ORDER and report['edges']and report['wipe']and report['local_drop']and report['reset_on_reload']
        if fname==paths[4]:
            db=json.loads(script(loc,'plates'))
            assert len(db['items'])==36 and len(db['plan'])==36
            depth={d['key']:d for d in rep('plate-depth')['plates']}
            glyph=rep('drawings')
            for row,s in zip(db['items'],shots):
                key=s['key'];item=glyph['plates'][key]
                assert key==row['key'] and row['name']=='../renders/'+s['file']
                assert row['drawing']=='../'+item['path']
                assert hash_file(root/item['path'])==item['sha256']
                assert sha(base64.b64decode(row['index'].split(',')[1],validate=True))==depth[key]['sha256']
                assert row['link'].removesuffix('-dusk')in{d['key']for d in pa}
            assert db['home']=='../打开校园.html'
        # Remove raw embedded buffers/scripts before scanning the small markup.
        for token in (b'../work/',b'__DB__',b'__CODE__',b'__DATA__',b'__JSON__',b'__DEFS__'):
            assert token not in loc,(fname,token)
        title=re.search(rb'<title>([^<]+)</title>',loc)[1].decode()
        doc=re.sub(rb'<script[^>]*>.*?</script>',b'',loc,flags=re.S)
        del loc
        scan=Links()
        scan.feed(re.sub(rb'data:image/[^;]{1,9};base64,[a-zA-Z0-9/+=]+',b'data:img',doc).decode())
        local=[];outside=0
        for tag,url in scan.links:
            parts=urlsplit(url)
            if parts.scheme:
                assert tag=='a' and parts.scheme in ['https','http'],(tag,url)
                outside+=1;continue
            raw=(p.parent/unquote(parts.path)).resolve()
            assert raw.is_relative_to(root)and raw.is_file(),(fname,url)
            local.append(rel(raw))
        results.append(dict(title=title,path=fname,bytes=p.stat().st_size,local=local,external_links=outside))
    for f in ['pdf-check','panorama-report','walk-check','home-report','comparison-qa','viewer-report','sun-check',
              'routes-desktop-day','routes-desktop-dusk','routes-phone-day','routes-phone-dusk','architecture-report','site-report','site-orbit','camera-handoff','roof-qa','window-qa','ruler-check']:
        out=rep(f)
        assert all(not out.get(key) for key in ['errors','requests','external','network','externalRequests','external_requests']),f
    assert len(rep('panorama-report')['visited'])==52 and rep('panorama-report')['bearingShift']<.001
    assert rep('walk-check')['starts']==25 and rep('walk-check')['garden_water']['pixels_changed']>1000
    assert rep('comparison-qa')['controls']==594
    assert rep('walk-check')['leaf_pixels_changed']>20000 and rep('walk-check')['mobile_foliage']['instances']>15
    assert rep('foliage')['matrices']==4219
    field=rep('window-field')
    assert field['openings']==rep('window-qa')['openings']==7103 and field['planes']==573
    assert field['browser_sha256']==rep('browser-pack')['welded_sha256'] and field['triangles']==42602
    assert len(rep('window-qa')['shots'])>=20 and max(rep('window-qa')['pixels'].values())>3000
    west=rep('west-flight')
    assert west['test']['n']==26 and west['fit']['n']==25 and len(west['groups'])==9
    assert west['test']['after']['median']<5.2 and west['total']['after']['max']<12
    assert rep('comparison-qa')['west_checked']==26
    assert rep('campus-flight')['test']['n']==42 and rep('campus-flight')['fit']['n']==22
    assert rep('viewer-report')['pictures']==36
    parts,ruler=rep('part-index'),rep('ruler-check')
    assert parts['components']==ruler['parts']==293 and parts['zones']==14
    from font_paths import OPEN
    expected=2571039 if OPEN else 2551401
    assert parts['faces']==ruler['faces']==expected and parts['corners']==parts['faces']*3
    survey=rep('august-sightline')
    assert survey['fit']['count']==24 and survey['residence']['count']==6 and survey['third_roof_unit']['centre_occluded']
    ground=rep('ground-check')
    assert ground['campus_npz_sha256']==hash_file(root/'work/campus.npz')
    assert ground['blend_sha256']==hash_file(root/'model/HZ2_Binjiang.blend')
    assert len(ground['profiles'])==21 and all(t['open_ends']==0 and t['lower_mm']<t['datum_mm']<t['top_mm'] for t in ground['profiles'])
    assert ground['root_check']['vertices']==49 and ground['root_check']['highest_mm']<0
    profile=rep('north-silhouette')
    assert profile['model_sha256']==hash_file(root/'work/campus.npz')
    assert len(profile['arrays'])==3 and profile['skyline']['mark_count']==9
    assert profile['skyline']['median_px']['profile']<9 and profile['skyline']['median_px']['osm_160']>100
    pavilion=rep('reading')
    assert pavilion['geom_sha256']==hash_file(root/'work/campus.npz') and pavilion['doors']==33
    assert pavilion['door_tiers_by_column']==[5,5,5,3,5,5,5] and pavilion['books']==526
    assert pavilion['walk']['stops_at_cabinet'] and pavilion['walk']['count']==41
    assert rep('walk-check')['reading_stop'][1]['y']>rep('walk-check')['reading_stop'][0]['y']
    assert parts['mesh_sha256']==rep('browser-pack')['welded_sha256']
    assert ruler['max_px']<.1 and len(ruler['windows'])>=12 and all(not s[-1] for s in ruler['windows'])
    assert rep('architecture-report')['n']==rep('plate-check')['plates']['n']==rep('plate-depth')['count']==36
    assert rep('plate-check')['worst_px']<.04 and rep('architecture-report')['max_projection_error']<.16
    assert rep('plate-depth')['mismatches']<100
    handoff=rep('camera-handoff')
    assert len(handoff['png'])==2 and len(handoff['recalled'])>=2 and len(handoff['blender'])>=8
    assert max(r['error_px']for r in handoff['blender'])<.08 and max(r['max_delta']for r in handoff['recalled'])<.0001
    assert len(rep('sun-check')['exports'])==2
    assert rep('pdf-check')['sha256']==hash_file(root/'output/pdf/滨江校区导览与图册.pdf')
    return results
def check_elevations():
    e=rep('elevations');plates=e['plates']
    assert len(plates)==7 and ''.join(p['direction']for p in plates)=='SSSSENW'
    assert all(k['right_m']-k['left']==186 for k in plates[:3])
    for k in plates:
        p=root/k['file'];assert hash_file(p)==k['sha256']
        assert k['offset_px']<.002 and k['top']>k['highest_z']
        with Image.open(p)as im:
            assert im.mode=='RGBA' and list(im.size)==k['size']
            assert im.width==(k['right_m']-k['left'])*k['pixels_per_m']
            assert im.height==(k['top']-k['bottom'])*k['pixels_per_m']
            assert im.getchannel('A').getextrema()==(0,255)
    assert len(rep('pdf-check')['pages'])==28
    return dict(plates=7,whole=4,details=3,maximum_projection_error_px=max(q['offset_px']for q in plates))
def check_rasters():
    roof=rep('roof-grid')
    assert roof['date']==2020 and roof['source_sha256']==hash_file(root/'assets/cnbh.json')
    assert len(roof['cells'])==1517 and roof['rays']==606800
    stats={(a['group'],a['threshold']):a for a in roof['summary']}
    assert len(stats)==93
    main=stats['main',.75]
    assert main['pairs']==125 and main['missing']==14 and main['median_abs_delta_m']==2.402
    assert stats[9,.75]['pairs']==0 and stats[11,.75]['pairs']==1 and stats[11,.75]['missing']==28 and stats['west',.75]['pairs']==37
    assert rep('roof-qa')['views']==93 and rep('roof-qa')['atlas_views']==0
    story=rep('north-story-check')
    assert story['html_sha256']==hash_file(root/'evidence/复原说明.html')
    assert story['views']==6 and story['marks']==12 and len(story['sizes'])==24
    assert story['projection_points']==9 and not(story['errors'] or story['network'])
    return dict(grid=len(roof['cells']),checks=len(stats),samples=roof['rays'],main=main)
def check_render_metadata():
    from publish_images import chunks,title
    log=rep('render-settings')
    assert log['images']==172 and log['png_count']==120 and log['render_seconds']>0
    from shotbook import check_records
    assert check_records(log['details'])==172
    comp=rep('compare-qa')
    assert comp['shots']==36 and comp['ray_count']==900 and comp['max_px']<.05
    assert len(comp['orbit'])>=7 and len(comp['layouts'])>=7 and not comp['errors'] and not comp['external']
    audit=rep('scene-copy-qa')
    assert audit['supported']==172 and audit['checked']>=45 and len(audit['sections'])==11
    npx=[r['site_px']for p,r in audit['details'].items() if p.startswith(('renders/site/','renders/overcast/'))]
    assert len(npx)==14 and max(npx)<.1
    assert audit['master_sha256']==hash_file(base)
    assert {r['file']for r in log['details'] if r['section']=='光影手记'}<=audit['details'].keys()
    idx={row['file']:row for row in log['details']}
    assert len(idx)==172
    with (E/'渲染索引.csv').open('r',encoding='utf-8-sig',newline='')as f:
        reader=csv.reader(f);next(reader)
        assert list(reader)==[list(map(str,r.values()))for r in log['details']]
    unique=set()
    for t,k,file,dim in assets():
        r=idx[rel(file)]
        assert r['key']==k and r['subject']==title(t,k)
        assert (r['width'],r['height'])==dim
        with Image.open(file)as im:
            assert im.text['File']=='model/HZ2_Binjiang.blend'and im.text['Title']==r['subject']
            assert im.text['Camera']==r['camera'] and int(im.text['cycles.ViewLayer.samples'])==r['samples_cap']
            if t=='visions':
                spec=data('visions')[k]
                assert json.loads(im.text['Shot'])==dict(key=k,**spec)
                assert im.text['Lens']==str(spec['lens'])+' mm / 36 mm horizontal film gate'
        checksum=hashlib.sha256()
        for typ,body,raw in chunks(file.read_bytes()):
            if typ==b'IDAT':checksum.update(body)
        assert checksum.hexdigest()==r['idat_sha256']and r['idat_sha256']not in unique
        unique.add(r['idat_sha256'])
    for item in pa:
        for t in ['day','dusk']:
            f=root/'panoramas'/('dusk'if t=='dusk'else '')/item['file']
            q=idx[rel(f)]
            assert q['key']==item['key'] and q['camera']=='CAM_'+item['key'] and q['samples_cap']==224
    return dict(images=len(idx),png=len(unique),render_seconds=log['render_seconds'],metadata_hash=hash_file(E/'渲染索引.csv'))
def main():
    files=inspect_images()
    if images_only:
        write(cache/'render-progress.json',files);return
    geo=rep('geometry');routes=[]
    assert len(rep('study-index'))==21 and sum(q['n']for q in rep('study-index').values())==594
    assert rep('study-index')['northline']['n']==36
    assert rep('study-index')['northcourt']['n']==40
    assert rep('comparison-qa')['extra_checks']==dict(northline=12,northcourt=10,pool_rim=dict(read=66,compared=62,views=5))
    hoops=rep('early-baskets')['checks']
    assert hoops['n']==len(hoops['points'])==10 and hoops['rms_xy_px']<5
    lane=rep('straight-check')
    assert lane['mid']['n']==8 and lane['start']['n']==4
    assert max(lane['mid']['rms_x_px'],lane['start']['rms_xy_px'])<2.
    assert not geo['tree_probes']
    result=dict(model=model_check(),flat=files,equirectangular=check360(),pages=check_pages(),elevations=check_elevations(),heights=check_rasters(),settings=check_render_metadata())
    write(E/'publication.json',result)
    print('Checked 120 flat images, 52 GPano JPEGs and 104 WebP textures. Model, guide and browser reports agree.')
if __name__=='__main__':main()
