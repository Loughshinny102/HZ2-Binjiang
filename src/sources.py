"""Build the offline photo and cartographic comparison tool. No network reads."""
from pathlib import Path
import sys, json, csv, re
from PIL import Image
from webicons import down,syms
R=Path(__file__).resolve().parents[1]
S=R/'src'
E=R/'evidence'
trial='test' in sys.argv
def load(f):return json.loads((R/f).read_text(encoding='utf-8-sig'))
def rel(p):return '../'+p.relative_to(R).as_posix()
def geometry():
    ge=load('evidence/geometry.json')
    cam=next(d for d in load('assets/cameras.json')['cameras'] if d['key']=='ortho')
    x0,y0=ge['origin_lon_lat'];dx,dy=ge['per_degree']
    x,y,_=cam['pos'];width=cam['ortho']
    assert cam['look']==[x,y,0] and width==563 and not cam['shift']
    def pos(pt):return [round(563+2*((pt[0]-x0)*dx-x),3),round(563*9/16-2*((pt[1]-y0)*dy-y),3)]
    rows=list(csv.reader((E/'footprints.csv').read_text('utf-8-sig').splitlines()))[1:]
    parts=[dict(name=q[0],ids=q[1].split(','),stats=list(map(float,q[2:]))) for q in rows]
    panos=[];trees=[];boundaries=[]
    for f in load('evidence/campus.geojson')['features']:
        p=f['properties'];g=f['geometry']
        co=g['coordinates'];l=p['layer']
        if g['type']=='Point':
            if l=='全景点':panos.append([*pos(co),p['name'],p['key']])
            else:trees.append([*pos(co),p['name'],p['move_m'] if p['note'] else 0])
            continue
        polys=co if g['type']=='MultiPolygon' else [co]
        rings=[[pos(pt) for pt in ring] for poly in polys for ring in poly]
        path=''.join('M'+'L'.join('%s,%s'%tuple(pt) for pt in ring)+'Z'for ring in rings)
        if l=='OSM 场地':boundaries.append(path)
        else:
            d=next(k for k in parts if k['name']==p['name'])
            d['shape' if l=='模型投影' else 'osm']=path
    assert all('shape'in d and 'osm'in d for d in parts)
    assert len(panos)==len(load('assets/panorama.json')) and len(parts)==34 and len(trees)==199
    return dict(parts=parts,locations=panos,trees=trees,bounds=boundaries)
def pictures():
    v=[]
    for k in ('entry','pool','bell'):v+=load('evidence/'+k+'-fit.json')['views']
    s=load('evidence/sensitivity.json')
    gal=load('references/gallery.json')['photos']
    common='https://commons.wikimedia.org/wiki/File:Hangzhou_No._2_High_School_03.jpg'
    amap=load('references/sources.json')['gateA.jpg']
    rows=list(csv.reader((E/'landmarks.csv').read_text('utf-8-sig').splitlines()))[1:]
    assert len(rows)==185 and len(v)==len(s['views'])==9
    photos=[]
    names=['南门正面','春日校门','南门近看','校前广场','涌泉广场','君复体育馆','涌泉池','赤子之钟','赤子广场']
    for i,(a,b,name) in enumerate(zip(v,s['views'],names)):
        k=b['key'];size=a['size_px']
        assert b['title']==a['title']
        remote=common if k=='gate' else amap if k=='south' else gal[k+'.jpg']['url']
        credit='Huandy618 · CC0 1.0' if k=='gate' else '高德地图 · 用户照片' if k=='south' else '杭州二中 · 校园掠影 '+k[-2:]
        img=R/'renders/matched'/(k+'.png')
        if trial and not img.exists():
            img=R/'work/aligned/work/crop6/sculpt.png' if k=='sc31' else R/'work/aligned/work/ref6/bell.png'
        with Image.open(img) as im:
            if not trial:assert im.size==(4096,round(4096*size[1]/size[0]))
            thumb=down(im,(396,210))
        points=[[t[1],float(t[4]),float(t[5]),t[6],*map(float,t[7:])] for t in rows if t[0]==k]
        assert len(points)==a['final']['n']
        photos.append(dict(key=k,src=rel(img),source=remote,credit=credit,title=a['title'],name=name,size=size,
            solar=a.get('solar'),thumb=thumb,points=points,initial=a['initial']['rms'],
            rms=a['final']['rms'],med=a['final']['median'],worst=a['final']['max'],omitted=b['withheld']))
    # Additional views use fixed model geometry and solve only for the individual camera.
    ed=load('assets/editions.json')['matched']
    allrows=list(csv.reader((E/'all-landmarks.csv').read_text('utf-8-sig').splitlines()))[1:]
    overview=load('evidence/study-index.json')
    for q in photos:
        q['family']=0
        q['note']='先留出整幅照片，再逐点检验相机。'
    short=['湖岸全景','淳佑桥','桥畔花枝','花园上空','湖西岸','操场航拍','北楼与草坪','篮球场','跑道直道','鹤琴书院','游泳馆','南望校训']
    vrbase='https://www.720yun.com/t/dfvksyqms2y?scene_id='
    extra={'vrgarden':vrbase+'46186780','vrwest':vrbase+'46131560'}
    for i,q in enumerate(ed):
        k=q['id'];c=overview[k];w,h=c['size']
        p=load('evidence/'+q['key']+'.json')
        if q['index'] is not None:p=p['views'][q['index']]
        name=short[i];view=R/'renders/matched'/(k+'.png')
        if trial and not view.exists():
            view=R/'work/edition-proof/matched'/(k+'.png')
            if not view.exists():
                choices=[R/'work/aligned/work'/fold/k/(q['cam']+'.png') for fold in ('ED','GI','GH','GF','GC','GA')]
                view=next(t for t in choices if t.is_file())
        with Image.open(view)as im:
            if not trial:assert im.size==(4096,round(4096*h/w)),view
            thumb=down(im,(396,210))
        points=[[t[1],float(t[4]),float(t[5]),t[6],*map(float,t[7:])] for t in allrows if t[0]==k]
        assert len(points)==c['n']
        if k in ('sc32','sc29','sc04','snowview'):
            sid='sc42'if k=='snowview'else k
            link=gal[sid+'.jpg']['url']
            credit='杭州二中 · 校园掠影 '+sid[-2:]
        else:
            link=p['source'] if i>=5 else extra[k]
            credit='施工方 · 跑道图文' if k=='northline' else '720 云 · 透视取景'
        isvr='720yun' in link
        if k=='snowview':note='2013 年 1 月 4 日雪景。按阴天漫射光表现。画面使用当前模型的建筑，未倒推当年街区。'
        elif k=='northline':note='海格页面标注 2023 年。按早期影像隐藏后建看台。用 36 个标记校准，再用直道中段 8 处和近端 4 处复核。'
        elif k=='northcourt':note='按早期全景复原三排球场。用 40 个标记校准机位，另选 10 处场线和球架细节复核。'
        elif isvr and k in ('northa','northfield','swfront'):note='按早期全景校核楼体，采用改建前的室外球场、围网和矮台。'
        elif isvr:note='全景取样转为直线透视。对照时请使用相同朝向和视场角。'
        elif k=='sc04':note='浅景深花枝遮住部分边缘，采用可见的桥拱与石栏标记。'
        else:note='按桥拱、桥头、石栏和楼体的可见转角校核。'
        photos.append(dict(key=k,src=rel(view),source=link,credit=credit,title=p['title'],name=name,size=[w,h],note=note,isvr=isvr,
            family=1 if i<5 or k=='snowview'else 2,solar=p.get('solar'),thumb=thumb,points=points,initial=c['initial']['rms'],
            rms=c['final']['rms'],med=c['final']['median'],worst=c['final']['max'],omitted=c['withheld']))
    assert len(photos)==21 and sum(len(x['points'])for x in photos)==594
    lane=load('evidence/straight-check.json')
    assert lane['controls_in_fit']==36 and lane['size_px']==[900,506]
    baskets=load('evidence/early-baskets.json')
    assert baskets['view']=='northcourt' and baskets['controls_in_fit']==40 and baskets['size_px']==[1880,1280]
    assert baskets['checks']['n']==10
    return dict(lane=lane,baskets=baskets,photos=photos,track=s['track'],fit=load('evidence/track-fit.json'),courts=load('evidence/court-fit.json'))
def make():
    data={**geometry(),**pictures(), 'profiles':load('evidence/stone-radial.json')['profiles'], 'landing':load('evidence/terrace-fit.json')}
    data['flight']=load('evidence/campus-flight.json')
    data['roofs']=load('evidence/roof-grid.json')
    data['roofCenter']=next(t['pos'][:2]for t in load('assets/cameras.json')['cameras']if t['key']=='ortho')
    flight=R/('work/edition-proof/studies' if trial else 'renders/studies')/'flightfit.png'
    assert flight.is_file()
    data['flight']['image']=rel(flight)
    from north_story import article
    data['north']=article(data['photos'],rel(flight),trial)
    data['west']=load('evidence/west-flight.json')
    west=flight.with_name('westfit.png')
    assert west.is_file()
    data['west']['image']=rel(west)
    mark=re.search(r'<symbol id="mark".+?</symbol>',(S/'preview.html').read_text('utf8')).group()
    page=(S/'sources.html').read_text('utf8')
    page=page.replace('__DEFS__',mark+syms).replace('__APP__',(S/'sources.js').read_text('utf8')).replace('__CSS__',(S/'sources.css').read_text('utf8'))
    page=page.replace('__ROOFS__',(S/'roof.html').read_text('utf8')).replace('__ROOF_CSS__',(S/'roof.css').read_text('utf8')).replace('__ROOF_JS__',(S/'roof.js').read_text('utf8'))
    page=page.replace('__NORTH_PANEL__',(S/'north_story.html').read_text('utf8')).replace('__NORTH_CSS__',(S/'north_story.css').read_text('utf8')).replace('__NORTH_JS__',(S/'north_story.js').read_text('utf8'))
    page=page.replace('__WEST_PANEL__',(S/'west.html').read_text('utf8')).replace('__WEST_CSS__',(S/'west.css').read_text('utf8')).replace('__WEST_JS__',(S/'west.js').read_text('utf8'))
    from site_sources import block
    page=page.replace('__RECENT__',block())
    page=page.replace('__POOL_CSS__',(S/'pool_curve.css').read_text('utf8')).replace('__POOL_JS__',(S/'pool_curve.js').read_text('utf8'))
    page=page.replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    if trial:
        page=page.replace('../打开校园.html','../试阅.html')
        for title in ('Panorama','Binjiang','Architecture'):
            file='HZ2_'+title+'.html'
            if not(R/'preview'/file).exists():page=page.replace('../preview/'+file,'../work/'+file)
    out=E/('对照试阅.html' if trial else '复原说明.html')
    tmp=out.with_suffix('.html.tmp')
    tmp.write_text(page,'utf8');tmp.replace(out)
    print(out.name,out.stat().st_size,'bytes')
if __name__=='__main__':make()
