"""A3 map, scene plates, seasonal pairs, visual evidence, views and plan checks. Print at 100% on A3."""
from pathlib import Path
import os,sys,math,json,re,io,base64,csv,glob
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from PIL import Image
import numpy as np
import shapely as sh
from osmdata import root,ways,campus,east,north,x0,y0
W=420.;H=297.
ox=(W-563/1.5)*.5
width=W-2*ox
teal='#2C646D';ink='#142A36';gray='#506876';soft='#90A0A7';muted='#ADBDC5'
accent='#B53E27';paper='#FBFAF8';linecolor='#D9E0E1';white='#FFFFFF'
test='test' in sys.argv
work=root/'work'
temp=work/'tmp/pdfs';temp.mkdir(parents=True,exist_ok=True)
path=temp/'sample.pdf' if test else root/'output/pdf/滨江校区导览与图册.pdf'
path.parent.mkdir(parents=True,exist_ok=True)
assets=root/'assets'
def lookup(f):return json.loads((assets/(f+'.json')).read_text('utf8'))
prod=lookup('production');places=lookup('places');photos=prod['stills']
index={d['key']:i for i,d in enumerate(photos)}
cams={t['key']:t for t in json.loads((assets/'cameras.json').read_text('utf8'))['cameras']}
from font_paths import PDF_FONTS,font_files
for n,f in font_files(PDF_FONTS).items():
    pdfmetrics.registerFont(TTFont(n,str(f)))
pdf=canvas.Canvas(str(path),pagesize=(W*mm,H*mm),pageCompression=1,invariant=1)
pdf.setTitle('杭州二中 · 滨江校区 | 校园导览与室外影像')
pdf.setAuthor('HZ2  /  Binjiang Campus')
pdf.setSubject('全校室外三维复原 · 导览、渲染与校核')
pdf.setViewerPreference('DisplayDocTitle','true')
pdf._doc.Catalog.setPageLayout('SinglePage')
def X(x):return x*mm
def Y(y):return (H-y)*mm
def color(c):pdf.setFillColor(HexColor(c))
def pen(c,w=.22):
    pdf.setStrokeColor(HexColor(c))
    pdf.setLineWidth(mm*w)
def rect(x,y,w,h,c=white,r=0):
    color(c)
    pdf.roundRect(X(x),Y(y+h),X(w),X(h),X(r),fill=1,stroke=0)
def rule(x1,y1,x2,y2,c=linecolor,w=.22):
    pen(c,w)
    pdf.line(X(x1),Y(y1),X(x2),Y(y2))
def tx(x,y,s,sz=3.2,face='T',c=ink,align='left',space=0,maxw=0):
    s=str(s)
    wid=pdfmetrics.stringWidth(s,face,mm*sz)/mm+space*(len(s)-1)
    if maxw and wid>maxw+.1:raise ValueError((s,wid,maxw))
    if align=='right':x-=wid
    if align=='center':x-=wid*.5
    color(c)
    if space:
        t=pdf.beginText(X(x),Y(y));t.setFont(face,X(sz));t.setCharSpace(mm*space)
        t.textOut(s);t.setCharSpace(0);pdf.drawText(t)
    else:
        pdf.setFont(face,X(sz));pdf.drawString(X(x),Y(y),s)
    return wid
def circle(x,y,r,c,edge=None,lw=.25):
    color(c)
    if edge:pen(edge,lw)
    pdf.circle(X(x),Y(y),X(r),fill=1,stroke=int(edge is not None))
def polygon(ps,fill=None,stroke=None,lw=.24,closed=True):
    a=pdf.beginPath()
    for i,(x,y)in enumerate(ps):
        (a.moveTo if i==0 else a.lineTo)(X(x),Y(y))
    if closed:a.close()
    if fill:color(fill)
    if stroke:pen(stroke,lw)
    pdf.drawPath(a,fill=int(fill is not None),stroke=int(stroke is not None))
def logo(x,y,h=13.27):
    sc=h/65
    for p in [[(1,1),(34,12),(50,7),(50,11),(34,17),(1,6)],[(7,10),(32,18),(32,22),(7,15)],[(35,18),(45,14),(45,20),(35,24)],[(6,18),(32,25),(32,28),(6,23)],[(35,26),(46,23),(46,28),(35,31)],[(6,26),(32,31),(32,35),(6,31)],[(35,34),(46,31),(46,35),(35,38)],[(4,34),(33,38),(33,43),(4,40)],[(36,41),(48,38),(48,43),(36,46)],[(6,43),(14,44),(14,60),(6,62)],[(17,44),(32,46),(32,49),(17,48)],[(36,48),(45,46),(45,63),(36,60)],[(17,51),(32,52),(32,55),(17,54)],[(17,57),(32,58),(32,60),(17,60)]]:
        polygon([(x+u*sc,y+v*sc)for u,v in p],accent)
def to_page(i,x,y,w,h):
    pdf.linkRect('',f'p{i}',(X(x),Y(y+h),X(x+w),Y(y)),relative=0,thickness=0)
def url(u,x,y,w,h):
    pdf.linkURL(u,(X(x),Y(y+h),X(x+w),Y(y)),relative=0,thickness=0)
def page(i,title):
    pdf.bookmarkPage('p'+str(i))
    pdf.addOutlineEntry(f'{i:02d}    {title}','p'+str(i),0)
    rect(0,0,W,H,paper)
    logo(ox,10.52)
    if i!=1:to_page(1,ox,8,16,16)
    tx(ox+15,18.57,title,7.69,'H',ink,space=.22)
def footer(i,note=''):
    rule(ox,283.31,W-ox,283.31)
    s='© OpenStreetMap contributors  /  ODbL'
    wd=tx(ox,289.72,s,2.84,'E',gray)
    url('https://www.openstreetmap.org/copyright',ox,285.2,wd,6)
    tx(ox+wd+4,289.72,note or 'OpenFreeMap   /   OpenMapTiles   /   Terrain Tiles   /   Poly Haven',2.84,'E',gray)
    for j,(n,label) in enumerate([(8,'四时'),(10,'昼暮'),(11,'实拍'),(15,'漫游'),(16,'江城'),(17,'立面'),(18,'西区'),(19,'楼高'),(20,'底图'),(21,'手记'),(25,'近景')]):
        u=176.6+14.33*j
        tx(u,289.72,label,2.8,'H' if i==n else 'T',accent if i==n else gray)
        to_page(n,u-1.65,285.1,10.01,6)
    if i!=1:
        tx(W-ox-53,289.72,'返回导览',2.78,'T',accent,'right')
        to_page(1,W-ox-70,285,18,6)
    else:
        tx(W-ox-53,289.72,'资料出处',2.78,'T',accent,'right')
        to_page(20,W-ox-69.7,285,17,6)
    tx(W-ox,289.75,'BINJIANG     /     '+str(i).zfill(2)+'    -    28',3.07,'EB',ink,'right',space=.28)
    pdf.showPage()
def path_for(k):
    f=root/'renders'/photos[index[k]]['file']
    if f.is_file():return f
    if not test:raise FileNotFoundError(f)
    pf=work/'proof8'/(k+'.png')
    if pf.exists():return pf
    skip={'sphere1','sphere2','sphere-dusk','final-evening','final-pairs','still-dusk','qa-360','qa-360-draft','final-spheres','test','qa-final','thumbs','qa-check'}
    return max([q for q in work.glob('*/'+k+'.png') if q.parent.name not in skip],key=lambda t:t.stat().st_mtime)
def pic(k,u,y,w):
    src=path_for(k);h=w*9/16
    with Image.open(src) as im:
        assert abs(im.width/im.height-16/9)<.02,src
        size=min(im.width,round(w/.0254*.30))
        if test:size=min(size,1520)
        target=temp/(k+'-'+str(size)+'-'+str(src.stat().st_size)+'.jpg')
        if not target.exists():
            im=im.convert('RGB')
            if size<im.width:im=im.resize((size,round(size*9/16)),Image.Resampling.LANCZOS)
            im.save(target,quality=95,subsampling=0,optimize=True)
    pdf.drawImage(str(target),X(u),Y(y+h),X(w),X(h))
    return h
def marker(x,y,i,r=3.58):
    circle(x,y,r+.09,ink if i<=18 else accent,white,.52)
    tx(x,y+1.103,str(i),3.19,'EB',white,'center')
def front():
    page(1,'杭州二中 · 滨江校区')
    tx(ox+15,24.21,'HANGZHOU NO. 2 HIGH SCHOOL   /   BINJIANG CAMPUS',2.687,'EB',gray,space=.4)
    tx(W-ox-91.5,17.28,'校园导览',4.36,'H',ink,'right',.28)
    tx(W-ox-91.5,23.84,'正北向正射渲染',2.97,'T',gray,'right',.13)
    rule(W-ox-85.2,11.87,W-ox-85.2,24,muted,.26)
    tx(W-ox-78.84,17.3,'杭州市滨江区东信大道 76 号',3.72,'H',ink)
    tx(W-ox-78.84,23.84,'A3 实际大小打印   /   图上 1 cm 约为 15 m',3.02,'T',gray)
    ty=30.35;h=pic('ortho',ox,ty,width)
    def pt(x,y):return (W/2+(x-27.1)/1.5,ty+h/2-(y-117)/1.5)
    # Overlay the separate reference area using the real shape. No cadastral claim.
    p=ways[392184894][0]
    pdf.saveState()
    pdf.setFillColor(HexColor(ink),alpha=.19)
    patch=pdf.beginPath()
    for i,v in enumerate(p.exterior.coords):
        u1,v1=pt(*v);(patch.moveTo if i==0 else patch.lineTo)(X(u1),Y(v1))
    patch.close();pdf.drawPath(patch,stroke=0,fill=1)
    pdf.restoreState()
    pdf.saveState();pdf.setDash([X(1.96),X(1.32)])
    polygon([pt(*v)for v in p.exterior.coords],None,white,.31)
    pdf.restoreState()
    a,b=pt(p.centroid.x,20.7)
    rect(a-21,b-6.3,42,12.6,ink,1.45)
    tx(a,b-.51,'西区原有校舍',3.53,'H',white,'center',.17)
    tx(a,b+3.8,'改扩建前示意',2.56,'T','#DBE5EA','center',.22)
    for d in places:
        x,y=pt(d['x'],d['y']);n=d['number']
        marker(x,y,n)
        to_page(2+index[d['still']]//6,x-3.88,y-3.88,7.76,7.76)
    nx=W-ox-13.44;ny=ty+14.16
    circle(nx,ny,8.72,paper)
    tx(nx,ny-2.63,'N',3.45,'EB',ink,'center')
    polygon([(nx,ny-1.62),(nx-3.44,ny+5.4),(nx,ny+3.48)],accent)
    polygon([(nx,ny-1.62),(nx+3.44,ny+5.4),(nx,ny+3.48)],ink)
    x=ox+8.97;y=ty+h-6.68
    rect(x-3.54,y-7,76.2,11.6,paper,.86)
    for j in range(4):
        rect(x+25/1.5*j,y,25/1.5+.025,1.55,[ink,'#BFCAD0'][j%2])
    for j,s in [(0,'0'),(1,'25'),(2,'50'),(4,'100 m')]:tx(x+25/1.5*j,y-1.27,s,2.56,'EB',ink,'left' if j==0 else 'center')
    # The first 18 labels follow the numbering of the school diagram.
    pitch=width/6
    for i,d in enumerate(places):
        u=ox+(i//4)*pitch;v=249.16+(i%4)*7.14
        c=ink if i<18 else accent
        tx(u,v+1.36,str(i+1).zfill(2),3.05,'EB',c)
        tx(u+7.17,v+1.45,d['name'] if i!=18 else '碎心湖与淳佑桥',3.35,'T',ink)
        to_page(2+index[d['still']]//6,u,v-3.11,pitch-2,6.88)
    to_page(18,a-21,b-6.3,42,12.6)
    tx(ox,279.59,'01–18 沿用公开校园图的地点顺序，19–24 为景观与生活空间。点击编号可查看对应图版。',2.95,'T',gray)
    tx(W-ox,279.59,'公开资料复原，位置与尺寸为建模参考。',2.93,'T',gray,'right')
    footer(1)
plates=[
('THE RIVER AND THE CAMPUS','从南向北，涌泉广场、教学楼与运动场排布在钱塘江南岸。',['cover','atlas','ortho','court','garden','trackhigh']),
('THROUGH THE SOUTH GATE','沿东信大道入校，校名石后方是钟楼、涌泉池和君复体育馆。',['hero','gate','tower','mirror','gum','leaf']),
('A WALK BESIDE THE POND','从淳佑桥回看钱宁楼，竺可桢长廊沿中心花园弯向音乐厅。',['lakepath','wisteria','bench','music','bell','book']),
('BETWEEN CLASSES','二层外廊的光影、食堂后的餐车、学生公寓前的小书亭。',['corner','sculpt','dorm','lunch','market','three']),
('ACROSS THE TRACK','从球场的白色膜顶到八道起跑线，再沿校前广场回到南门。',['layup','sprint','stadium','warm','warmgate','nightstall']),
('LIGHTS AFTER RAIN','窗灯映在雨后的广场上。天空与灯光为艺术设定。',['gilt','office','reflect','azure','ruby','afterglow'])]
def cap(k,x,y,w,major=False):
    n=index[k];d=photos[n]
    tx(x,y,str(n+1).zfill(2),3.51 if major else 3.1,'EB',accent)
    tx(x+8,y,d['title'],4.15 if major else 3.35,'H' if major else 'T',ink)
    ca=cams[k]
    if major:
        msg=f"镜头  {ca['lens']:.1f} mm     /     机位标高  {ca['pos'][2]:.1f} m"
        tx(x+w,y,msg,3.04,'T',gray,'right')
    else:
        msg='ORTHO' if ca['ortho'] else f"{ca['lens']:.1f} mm"
        tx(x+w,y,msg,2.91,'E',gray,'right',.08)
def plate(no):
    typ,sent,arr=plates[no]
    n=no+2
    page(n,photos[no*6]['chapter'])
    tx(ox+15,24.45,typ,2.71,'EB',gray,space=.485)
    tx(W-ox,15.63,'杭州二中  /  滨江校区',3.05,'H',accent,'right',.18)
    tx(W-ox,24.08,sent,3.74,'T',gray,'right')
    gutter=4.21
    center=(width-2*gutter)/3
    s=(width-gutter-10.7*16/9)/3
    a=width-gutter-s
    head=34.52
    # Align the lower edges of both columns at the native 16:9 aspect ratio.
    left=ox if not no%2 else W-ox-a
    side=W-ox-s if not no%2 else ox
    hero=pic(arr[0],left,head,a)
    cap(arr[0],left,head+hero+7,a,True)
    for i,k in enumerate(arr[1:3]):
        v=head+i*(s*9/16+10.7)
        b=pic(k,side,v,s)
        cap(k,side,v+b+6.49,s)
    gap=182.74
    rule(ox,head+hero+12.56,W-ox,head+hero+12.56)
    for i,k in enumerate(arr[3:]):
        u=ox+i*(center+gutter)
        top=head+hero+18.75
        g=pic(k,u,top,center)
        cap(k,u,top+g+6.64,center)
    footer(n)
def end():
    page(20,'轮廓与校核')
    tx(ox+15,24.45,'GEOMETRY   /   SOURCES',2.71,'EB',gray,space=.485)
    tx(W-ox,16.34,'杭州二中  /  滨江校区',3.04,'H',accent,'right',.21)
    tx(W-ox,24.08,'同一平面叠加模型与地图，以图形差别说明复原的范围。',3.74,'T',gray,'right')
    src=root/'evidence'
    items=json.loads((src/'campus.geojson').read_text('utf8'))['features']
    row=list(csv.reader((src/'footprints.csv').read_text('utf-8-sig').splitlines()))[1:]
    col=269.7
    rect(ox,34.11,col-ox-8.7,139,'#F0F1ED')
    unit=(col-ox-20.7)/523
    def mapped(u,v):
        return ox+6+(u+235.9)*unit,162.63-(v+2.35)*unit
    def feature(d,fill=None,stroke=None,lw=.26):
        g=sh.geometry.shape(d['geometry'])
        for p in (g.geoms if hasattr(g,'geoms') else [g]):
            if p.geom_type!='Polygon':continue
            pts=[mapped((u-x0)*east,(v-y0)*north)for u,v in p.exterior.coords]
            polygon(pts,fill,stroke,lw)
            if fill:
                for hole in p.interiors:polygon([mapped((u-x0)*east,(v-y0)*north)for u,v in hole.coords],white)
    for d in items[:2]:feature(d,white,'#ADBDBA',.33)
    for d in items:
        if d['properties']['layer']=='模型投影':feature(d,'#BFD8D9',teal,.21)
    for d in items:
        if d['properties']['layer']=='OSM 参照':feature(d,None,accent,.245)
    for d in items:
        if d['properties']['layer']=='树位':
            u,v=d['geometry']['coordinates']
            circle(*mapped((u-x0)*east,(v-y0)*north),.427,ink)
    for j,(label,f,c) in enumerate([('模型投影','#BFD8D9',teal),('开放地图',None,accent),('地图树位',ink,ink)]):
        u=ox+6+36.88*j
        if j==2:circle(u+2.6,43.13,.89,ink)
        else:polygon([(u,41.76),(u+6.34,41.76),(u+6.34,44.6),(u,44.6)],f,c,.27)
        tx(u+8.91,44.4,label,3.18,'T',ink)
    tx(col-14.5,44.4,'北  ↑',3.19,'H',gray,'right')
    tx(col,41.21,'投影交并比',5.21,'H')
    tx(W-ox,41.21,'交集面积 ÷ 并集面积',3.12,'T',gray,'right')
    for n,i in enumerate([0,1,2,3,4,5,7,8,9,10,11,12,16]):
        y=52.61+9.368*n
        name={0:'行政楼与教学楼群',1:'钱宁楼与图书馆',4:'第二公寓与配楼',12:'田径场与直道'}.get(i,row[i][0])
        value=float(row[i][5])
        tx(col,y,name,3.31,'T',ink,maxw=39.4)
        rect(col+41,y-2.71,67.4,2.22,'#E0E6E5',1)
        rect(col+41,y-2.71,67.4*value/100,2.22,teal if value>=80 else '#AF614D',1)
        tx(W-ox,y,format(value,'.1f')+'%',3.35,'EB',ink,'right')
    y=182.13
    rule(ox,y,W-ox,y)
    p=(width-10.2)/3
    columns=[
    ('01','如何看这张图',[
        '上图将建筑与场地的水平投影叠在开放地图上。',
        '屋檐、架空连廊和入口雨棚都会改变投影范围。',
        '交并比用于比较两套轮廓，不能代表实测精度。',
        '',
        '校园内 199 个地图树位中，197 个沿用原坐标。',
        '另两株向外移了约 5.0 米和 3.1 米，避开门厅台阶。']),
    ('02','复原的时间范围',[
        '本部位于东信大道 76 号。西侧原校舍部分已投用，',
        '图中保留旧楼轮廓，可在三维预览中单独隐藏。',
        '运动场按施工航拍标线和建成后的膜顶综合复原。',
        '',
        '照片年代不同，改建后的外观可能已有变化。',
        '楼高、庭院小品、植栽和灯光均有估算成分。']),
    ('03','资料与延伸阅读',[
        '校方校园掠影、学校全景、公开考点图和南门近照',
        '用于辨认楼名、材质和立面。建筑与远景数据来自',
        'OpenStreetMap、OpenFreeMap 和 Terrain Tiles。',
        '',
        '用 CNBH 格网对照各片屋面的高度。',
        '各楼组差值与缺测范围见项目中的复原说明。'])]
    for n,(num,title,paras) in enumerate(columns):
        x=ox+n*(p+5.1)
        tx(x,195.81,num,3.21,'EB',accent)
        tx(x+8.53,195.85,title,4.92,'H')
        for j,s in enumerate(paras):tx(x,206.41+j*6.4,s,3.62,'T',gray,maxw=p)
    rule(ox,248.01,W-ox,248.01)
    links=[('校方校园掠影','http://www.hz2hs.cn/category/id122857177710506762166.htm?tagId=id124524131560349583065'),
       ('校园全景','https://www.720yun.com/t/dfvksyqms2y?scene_id=46373557'),('考点平面图','https://www.zizzs.com/gk/jingsai/175887.html'),('跑道施工航拍','https://www.hzhaige.com/index.php?c=show&id=90'),('南门照片','https://commons.wikimedia.org/wiki/File:Hangzhou_No._2_High_School_03.jpg'),('地图轮廓','https://www.openstreetmap.org/way/388703034'),('高度网格','https://zenodo.org/records/7064268'),('建筑来源','https://github.com/milleleaf/world-buildings')]
    for i,(title,link)in enumerate(links):
        u=ox+i*(width+3.91)/len(links);a=(width+3.91)/len(links)-3.91
        rect(u,253.43,a,11.09,'#E8EDEA',1.31)
        tx(u+3.47,260.56,title,3.5,'H',teal)
        tx(u+a-4.17,260.32,'↗',4.012,'T',teal,'right')
        url(link,u,253.43,a,11.09)
    tx(ox,275.07,'图中全部校景由 Blender Cycles 渲染。校门题字据 Huandy618 拍摄的 CC0 照片提取轮廓。光照、材质与部分植物来自 Poly Haven。',3.19,'T',gray)
    footer(20)
editions=lookup('editions')
season_rows=editions['seasons']
def info(name):return json.loads((root/'evidence'/(name+'.json')).read_text('utf8'))
studies=info('study-index')
def record(key,kind='matched'):
    e=next((q for q in editions.get(kind,[])if q['id']==key),{})
    path=root/'renders'/kind/e.get('file',key+'.png')
    if path.is_file()or not test:return path
    if kind=='studies'and key in ('flightfit','westfit','roofbay','panels','crowns'):return work/'edition-proof/studies'/(key+'.png')
    if kind=='studies':return work/'rebuild-test/work/trial83'/key/(e['cam']+'.png')
    return work/'edition-proof'/kind/(key+'.png')
def tile(src,x,y,w,h=None,align=.5):
    # All unframed studies keep the complete source rectangle. Only the panoramic
    # strips and route illustrations use a crop in this printed edition.
    from PIL import ImageOps
    import hashlib
    with Image.open(src)as im:
        if h is None:h=w*im.height/im.width
        size=min(im.width,round(w*11.811))
        if test:size=min(size,1440)
        z=round(size*h/w)
        stamp=str((src.relative_to(root),src.stat().st_size,src.stat().st_mtime_ns,size,z,align))
        target=temp/('p'+hashlib.sha1(stamp.encode('utf8')).hexdigest()[:17]+'.jpg')
        if not target.exists():
            scaled=ImageOps.fit(im,(size,z),method=Image.Resampling.LANCZOS,centering=(.5,align))
            scaled.convert('RGB').save(target,'JPEG',quality=95,subsampling=0,optimize=True)
    pdf.drawImage(str(target),X(x),Y(y+h),X(w),X(h))
    return h
def title(n,heading,slug,txt):
    page(n,heading)
    tx(ox+15,24.45,slug,2.71,'EB',gray,space=.446)
    tx(W-ox,15.63,'杭州二中  /  滨江校区',3.05,'H',accent,'right',.18)
    tx(W-ox,24.08,txt,3.67,'T',gray,'right',maxw=227)
def lines(x,y,txt,w,sz=3.44,step=6.33,c=gray):
    for j,s in enumerate(txt):tx(x,y+step*j,s,sz,'T',c,maxw=w)
def index_title(x,y,i,name,w,cap=''):
    tx(x,y,i,3.04,'EB',accent)
    tx(x+8.51,y,name,4.43,'H',ink)
    if cap:tx(x+w,y,cap,3.1,'T',gray,'right')
def seasons(n):
    a,b=(0,1)if n==8 else(2,3)
    title(n,['四时 · 春夏','四时 · 秋冬'][n-8],['SPRING   /   SUMMER','AUTUMN   /   WINTER'][n-8],
          ['花期与日照按画面设定。靠近碎心湖，看枝头的颜色从花瓣转到荷叶。','落叶与积雪按季节推演。灯光从廊下、门厅和教学楼的窗中透出。'][n-8])
    col=(width-7.2)/2;half=(col-3.6)/2
    for side,quarter in enumerate((a,b)):
        x=ox+side*(col+7.2)
        tag=('春日','盛夏','深秋','冬雪')[quarter]
        sub=('花树与长廊','水面与球网','树影与江风','雪后与初灯')[quarter]
        index_title(x,37.55,('01','02','03','04')[quarter],tag,col,sub)
        order=[(3,0,2,1),(4,7,6,5),(9,8,10,11),(13,12,15,14)][quarter]
        for j,k in enumerate(order):
            row=season_rows[k]
            u=x+((half+3.6)if j==2 else 0)
            if j==0:y,wd,h=42.73,col,col*9/16
            elif j<3:y,wd,h=157.44,half,half*9/16
            else:y,wd,h=218.39,col,50.6
            tile(record(row['id'],'seasons'),u,y,wd,h,(.37,.55,.42,.69)[quarter])
            tx(u,y+h+6.37,str(k+1).zfill(2),2.93,'EB',accent)
            tx(u+7.36,y+h+6.43,row['title'].split(' · ')[-1],3.54,'T',ink,maxw=wd-30)
            if j==0:tx(u+wd,y+h+6.39,'3840 × 2160',3.02,'E',gray,'right')
            if j==3:tx(u+wd,y+h+6.39,'横幅裁切',2.91,'T',gray,'right')
    footer(n)
def twice():
    title(10,'一昼一暮','DAYLIGHT   /   DUSK','六个固定视角，每组上图为日光，下图为暮色。打开校园首页可拖动比较。')
    gutter=5.25;w=(width-2*gutter)/3;h=w*9/16
    # Cropping here uses an identical window for both light settings.
    for i,d in enumerate(lookup('pairs')):
        k=d['key'];x=ox+(i%3)*(w+gutter);y=33.65+(i//3)*124.49
        day=path_for(k);night=root/'renders/dusk'/photos[index[k]]['file']
        if test and not night.exists():night=path_for(('afterglow','warmgate','gilt','reflect','office','nightstall')[i])
        for r,p in enumerate((day,night)):tile(p,x,y+r*54.32,w,52.26,(.48,.58,.51,.54,.5,.53)[i])
        tx(x,y+113.52,str(i+1).zfill(2),3.05,'EB',accent)
        tx(x+8.05,y+113.54,d['title'],3.9,'H')
        tx(x+w,y+113.54,'横幅裁切   /   '+str(cams[k]['lens'])+' mm',3.03,'T',gray,'right')
    footer(10)
def entry():
    title(11,'南门 · 实拍与复原','PHOTOGRAPH   /   RECONSTRUCTION','用同样的取景范围比较校名墙、门柱和钟楼。下图的圆点为同名位置。')
    gate='https://commons.wikimedia.org/wiki/File:Hangzhou_No._2_High_School_03.jpg'
    pts=[v for v in list(csv.reader((root/'evidence/all-landmarks.csv').read_text('utf-8-sig').splitlines()))[1:]if v[0]=='gate']
    assert len(pts)==17
    w=(width-5.7)/2;h=w*.75
    for j,p in enumerate((root/'references/gate2025.jpg',record('gate'))):
        x=ox+j*(w+5.7);y=34.6
        tile(p,x,y,w,h)
        for row in pts:
            u,v=map(float,row[4:6]);a,b=map(float,row[9:11])
            if j:u+=a;v+=b
            circle(x+u*w/1280,y+v*h/960,.98,accent if j else teal,white,.29)
        index_title(x,181.02,'0'+str(j+1),['实拍 · 2025 年 2 月 24 日','模型 · 同视角渲染'][j],w,
                    ['Huandy618   /   CC0   ↗','Blender Cycles   /   4096 × 3072'][j])
        if not j:url(gate,x,34.5,w,150)
    rule(ox,187.25,W-ox,187.25)
    tx(ox,198.81,'17 处标记在原图上的投影偏差',4.83,'H')
    tx(ox+w,198.81,'参考画幅 1280 × 960   /   单位为像素',3.11,'T',gray,'right')
    vals=np.array([[float(v[7]),float(v[8])] for v in pts])
    base=260.42
    for annot in (0,15,30,45):
        y=base-annot*1.036
        rule(ox+8.27,y,ox+w,y,linecolor,.22)
        tx(ox+5.18,y+.9,str(annot),2.89,'E',gray,'right')
    for j,(a,b)in enumerate(vals):
        x=ox+12.45+j*(w-12.65)/17
        for offset,z,c in ((-3.19,a,'#A9C4C5'),(.45,b,accent)):
            rect(x+offset,base-z*1.036,2.74,z*1.036,c)
        tx(x,265.55,str(j+1).zfill(2),2.47,'E',gray,'center')
    for i,(c,t) in enumerate([('#A9C4C5','调整前'),(accent,'调整后')]):
        rect(ox+8.28+i*25.2,272.24,3,2.11,c)
        tx(ox+13.54+i*25.2,274.51,t,3.01,'T',gray)
    tx(ox+w,274.51,'按标记表顺序排列',2.96,'T',gray,'right')
    x=ox+w+8.36
    tx(x,198.81,'哪些细节可靠',4.83,'H')
    lines(x,209.5,[
       '依据校名墙的边缘、接缝、门柱及远处立面调整视角。模型沿用照片中的题字轮廓。',
       '图中只约束单一方向的点，未约束方向按观测位置显示。晴天光向参考照片时间。',
       '',
       '17 处偏差的中位数由 18.44 降至 2.77 像素。最大偏差仍有 33.55 像素。',
       '留出该视角及其中单点重算，中位数为 4.29 像素。上述结果反映照片上的吻合程度。',
       '',
       '枝叶、花坛和天空采用重建场景的设定。校舍的绝对尺寸仍受拍摄参数及地面标高影响。',
       '完整对照见项目内的复原说明。网页可拖动分界线，或逐点放大检查。'
    ],w-4.6,3.62,8.08)
    footer(11)

def compare_shapes(name,x,y,w,h,scale_text):
    # Equal-scale site polygons are plotted from the output GeoJSON, including holes.
    from shapely.affinity import affine_transform
    ge=info('geometry')
    a,b=ge['origin_lon_lat'];dx,dy=ge['per_degree']
    shapes={}
    for f in json.loads((root/'evidence/campus.geojson').read_text('utf8'))['features']:
        v=f['properties']
        if v['name']!=name or v['layer'] not in ('模型投影','OSM 参照'):continue
        g=affine_transform(sh.geometry.shape(f['geometry']),[dx,0,0,dy,-a*dx,-b*dy])
        shapes[v['layer']]=g
    A=shapes['模型投影'];B=shapes['OSM 参照']
    l,s,r,t=A.union(B).bounds
    centre=((r+l)/2,(t+s)/2)
    z=min((w-12)/(r-l),(h-29)/(t-s))
    def pt(u,v):return x+w/2+z*(u-centre[0]),y+h/2-z*(v-centre[1])
    bg='#F0F1EE'
    rect(x,y,w,h,bg)
    for g,c,edge in [(A,'#BDDADB',teal),(B,None,accent)]:
        for poly in (g.geoms if hasattr(g,'geoms')else[g]):
            polygon([pt(*p)for p in poly.exterior.coords],c,edge,.46)
            for hole in poly.interiors:polygon([pt(*p) for p in hole.coords],bg if c else None,edge,.35)
    if name=='碎心湖水面':
        lake=info('garden-fit')
        p=pt(*lake['adopted'][:2]);q=pt(*lake['osm']['osm_center'])
    else:
        p=pt(A.centroid.x,A.centroid.y);q=pt(B.centroid.x,B.centroid.y)
    rule(*p,*q,ink,.48);circle(*p,1.48,teal,white,.38);circle(*q,1.48,accent,white,.38)
    tx(x+4.04,y+7.65,'模型投影',3.15,'H',teal)
    tx(x+22.72,y+7.65,'开放地图',3.15,'H',accent)
    tx(x+w-4.56,y+7.65,'北  ↑',3.14,'H',gray,'right')
    tx(x+4.04,y+h-4.6,scale_text,3.12,'T',gray)
    bar=5 if z>1.9 else 10
    u=x+w-5-z*bar
    rule(u,y+h-5.65,x+w-5,y+h-5.65,ink,.54)
    for a in [u,x+w-5]:rule(a,y+h-6.84,a,y+h-4.5,ink,.4)
    tx(u-2.25,y+h-4.64,str(bar)+' m',2.95,'E',gray,'right')
def water():
    title(12,'桥与石 · 看见形状','GARDEN   /   SILHOUETTES','五个视角用来定位淳佑桥，四个视角用来比较涌泉池里同一块石头的外轮廓。')
    w=145.;a=ox+w+4.4;v=97.;x=a+v+6.8;d=W-ox-x
    tile(record('sc29'),ox,34.3,w)
    compare_shapes('碎心湖水面',a,34.3,v,w*1494/2240,'桥心与步道中点')
    index_title(x,40.82,'01','淳佑桥与湖岸',d,'204 个标记')
    lines(x,51.32,[
       '以桥拱、岸石和楼体边缘对齐三张校园照片与两幅全景。',
       '下列数值为各自参考画幅中标记偏差的中位数。'
    ],d,3.45)
    for j,(k,t) in enumerate(zip(('sc32','sc29','sc04','vrgarden','vrwest'),('湖面全景','淳佑桥','桥畔花枝','中心花园上空','湖西岸'))):
        yy=68.23+j*7.36
        row=studies[k]
        tx(x,yy,t,3.24,'T',ink)
        tx(x+42.6,yy,' × '.join(map(str,row['size'])),3.18,'E',gray)
        tx(x+d,yy,format(row['final']['median'],'.2f')+' px',3.22,'EB',teal,'right')
    rule(x,102.89,x+d,102.89)
    lines(x,111.04,['桥心与地图步道中点相距约 7.65 米。模型采用影像拟合的',
       '位置。水面约 389 平方米，地图轮廓约 251 平方米。',
       '引桥范围和岸线的取法都会影响比较。'],d,3.4)
    tx(ox,138.73,'淳佑桥 · 按 2024 年 3 月 29 日的校园照片匹配视角',3.61,'T',ink)
    tx(a+v,138.73,'地图步道 544747738   ↗',3.15,'T',teal,'right')
    url('https://www.openstreetmap.org/way/544747738',a,133,v,8)
    rule(ox,145.82,W-ox,145.82)
    index_title(ox,156.77,'02','涌泉石的四个侧面',width)
    for j,(t,c) in enumerate([('影像轮廓',ink),('初始模型','#B1A69D'),('修订模型',accent)]):
        u=W-ox-98.5+34*j
        rule(u,155.45,u+7,155.45,c,.68);tx(u+9.8,156.64,t,3.1,'T',gray)
    cw=(width-13.5)/4
    for j,v in enumerate(info('stone-radial')['profiles']):
        u=ox+j*(cw+4.5)
        sets=[np.array(p)for p in(v['outline_px'],v['initial']['boundary_px'],v['detailed']['boundary_px'])]
        all_pts=np.vstack(sets);center=(all_pts.max(0)+all_pts.min(0))*.5
        k=min((cw-14)/np.ptp(all_pts[:,0]),51/np.ptp(all_pts[:,1]))
        rect(u,163.74,cw,67.88,'#F0F2F0')
        for z,clr,lw in [(1,'#B1A69D',.51),(0,ink,.55),(2,accent,.43)]:
            pts=(sets[z]-center)*k+[u+cw/2,198.88]
            polygon(pts,None,clr,lw)
        tag=v['title'].split(' · ')[0]
        tx(u+3.08,170.08,tag,3.16,'EB',gray)
        tx(u,239.26,v['title'].split(' · ')[1],3.62,'H',ink)
        m1=v['initial']['radial'][0];m2=v['detailed']['radial'][0]
        tx(u+cw,239.26,format(m1,'.2f')+'  /  '+format(m2,'.2f')+' px',3.43,'EB',accent,'right')
    rule(ox,246.3,W-ox,246.3)
    lines(ox,255.43,[
        '每个方向取一条从轮廓内部向外的射线。按参考图大小比较 160 条射线上的距离，图下数值依次为调整前、调整后的平均绝对偏差。四幅轮廓各自等比例放大。',
        '四个方向上的平均偏差都减小了。换用 32 个方向比较切线支撑距离，SC12 的均方根偏差由 2.00 增至 2.06 像素，说明局部边缘仍有出入。',
        '这些影像也参与了轮廓调整。未进入画面的石底、遮挡处和池水以下的形状由模型补足。'
    ],width,3.54,8.13)
    footer(12)
def fields():
    title(13,'北部校舍与运动场','NORTH CAMPUS   /   SPORTS GROUNDS','从六个视角检查教学综合楼、教师公寓和游泳馆，再用标线推算运动场的尺度。')
    w=144.;h=97.35;a=ox+w+4.4;v=96.75;x=a+v+6.8;d=W-ox-x
    tile(record('northa'),ox,34.3,w,h)
    compare_shapes('教学综合楼',a,34.3,v,h,'两轮廓质心')
    tx(ox,139.07,'操场上空望西北 · 对照图隐藏了较晚的部分运动场构筑物',3.4,'T',ink)
    tx(a+v,139.07,'教学综合楼轮廓   ↗',3.1,'T',teal,'right')
    url('https://www.openstreetmap.org/way/501114202',a,133,v,8)
    index_title(x,40.82,'01','六个视角',d,str(sum(studies[k]['n'] for k in ('northa','northfield','northcourt','northline','heqin','swfront')))+' 个标记')
    for i,(name,o)in enumerate([('位置',0),('点数',40.65),('原始',63.3),('调整后',88.3),('留出',d)]):
        tx(x+o,51.82,name,3.07,'T',gray,'right' if i else'left')
    for j,(k,s) in enumerate(zip(('northa','northfield','northcourt','northline','heqin','swfront'),('航拍西北','草坪','篮球场','直道','南门厅','泳馆西南'))):
        row=studies[k];y=60.96+7.41*j
        tx(x,y,s,3.25,'T',ink)
        tx(x+40.65,y,row['n'],3.17,'E',ink,'right')
        for n,(key,z)in enumerate([('initial',63.3),('final',88.3),('withheld',d)]):
            val=row[key]['median']
            color=(teal if val<=row['initial']['median']else accent) if n==1 else gray
            tx(x+z,y,format(val,'.2f'),3.38,'EB'if n==1 else'E',color,'right')
    rule(x,103.8,x+d,103.8)
    lines(x,111.4,['表中为中位偏差，单位为各参考画幅的像素。留出一处',
         '标记后固定建筑重算相机。泳馆西南角留出偏差最大。',
         '教学综合楼的投影交并比为 63.8%，与地图上的',
         '轮廓质心相距 7.22 米。'],d,3.42)
    rule(ox,146.25,W-ox,146.25)
    w=190.;x=ox+w+7.31;d=W-ox-x
    tile(path_for('trackhigh'),ox,154.67,w)
    index_title(x,162.05,'02','内弯与直道',d,'105 处白线')
    lines(x,173.01,['假设第一道全长 400 米、道宽 1.22 米、测量线距内缘 0.30 米，校正施工航拍透视。',
       '照片拟合的内缘半径为 37.87 米，单段直道长 80.10 米。模型采用 80 米直道。',
       '由两条直道与两段半圆反推内缘半径约 37.90 米。该结果依赖上述标线假设。'],d,3.61,7.14)
    rule(x,198.07,x+d,198.07)
    index_title(x,209.23,'03','东南角球场',d,'44 处场线与 62 处跑道参照')
    lines(x,220.23,['用航拍中的球网、端线与角点对齐四片排球场。44 个标记的投影偏差中位数为 3.61 像素。',
        '2021 年物业征求稿列四片，2027 年采购文件列六片。另两片尚无位置依据。',
        '东南角按可见场线画四片。主场景保留膜顶和看台，早期对照镜位沿用旧貌。'],d,3.6,7.14)
    for i,(label,link)in enumerate([('2021 年 · 征求稿','https://zfcg.czt.zj.gov.cn/site/detail?categoryCode=ZcyAnnouncement&parentId=600007&articleId=Uvxm0cSnzfGHcTDEhD70Aw=='),('2027 年 · 采购文件','https://zfcg.czt.zj.gov.cn/site/detail?categoryCode=ZcyAnnouncement&parentId=600007&articleId=v%2B/lCgYXF7OPYhdAU608Uw==')]):
        ux=x+i*(d+4)*.5
        tx(ux,245.55,label+'   ↗',3.43,'H',teal)
        url(link,ux,239.92,(d-4)*.5,8.58)
    for i,(label,link)in enumerate([('跑道施工航拍',info('track-fit')['source']),('球场上空全景',info('court-fit')['source'])]):
        ux=x+i*(d+4)*.5
        tx(ux,255.39,label+'   ↗',3.56,'H',teal)
        url(link,ux,248.96,(d-4)*.5,9.47)
    tx(ox,270.22,'田径场、风雨球场和校园东南角 · 全部建筑与植栽使用主场景',3.41,'T',ink)
    footer(13)

def stairs():
    title(14,'蕙兰之厅前','THE LOWER AND UPPER LANDINGS','从上空辨认转折，从地面确认踏步。两张图分别按航拍和体育馆前的全景投影视角渲染。')
    tc=info('terrace-fit');fl=info('flag-court')
    w=(width-6.)/2;h=w*1280/1880
    for i,(k,link,cap)in enumerate([('abovehall',tc['source'],'南门上空 · 西侧是两段石阶'),('gatecourt',fl['viewpoint'],'从体育馆望向广场 · 左侧为旗台')]):
        x=ox+i*(w+6.)
        tile(record(k,'studies'),x,34.02,w,h)
        tx(x,34.02+h+7.65,cap,3.59,'H',ink)
        tx(x+w,34.02+h+7.65,'全景出处   ↗',3.17,'T',teal,'right')
        url(link,x+w-31,34.02+h+1.31,31,9.58)
    rule(ox,173.65,W-ox,173.65)
    index_title(ox,184.03,'01','石阶平面',w,'以门厅正面为横向基准')
    u=ox+13.1;v=194.83;sc=2.72
    def plan(t):return u+t[0]*sc,v-t[1]*sc
    for j,prefix in enumerate(('lower','upper')):
        for i in reversed(range(4)):
            pts=tc['edges'][prefix+str(i+1)]
            path=pts+[[pts[-1][0],.26],[pts[0][0],.26]]
            polygon([plan(t)for t in path],('#DEEAE9'if j==0 else '#C1D9D7')if i==0 else '#E8E6E2',teal if j else gray,.24)
    rule(*plan((5.26,.24)),*plan((54.99,.24)),ink,1.46)
    tx(u+25.4*sc,v+9.6,'门厅',3.64,'H',ink,'center')
    tx(u+25.4*sc,v+45.06,'中间平台',2.83,'T',ink,'center')
    pdf.saveState();pdf.setDash([X(1.19),X(.83)])
    rule(*plan((32,-5.2)),*plan((32,-22.42)),accent,.38)
    pdf.restoreState()
    for z in (-4.21,-23.81):tx(*plan((32,z)),'A',2.93,'EB',accent,'center')
    tx(ox+5.18,264.68,'踏步的西折角部分被树冠遮挡，边缘是推定值。',3.26,'T',gray)
    tx(ox+5.18,272.83,'门厅与广场约差 0.96 米，按两段、每段四级处理。',3.26,'T',gray)
    x=ox+w+6
    index_title(x,184.03,'02','A – A 剖面',w,'纵向放大 3 倍')
    cross=[]
    for n,name in enumerate(('lower','upper')):
        for j in (4,3,2,1):
            (x1,y1),(x2,y2)=tc['edges'][name+str(j)][1:3]
            xx=y1+(32-x1)*(y2-y1)/(x2-x1)
            cross.append((xx,.063+(.964/8)*(n*4+5-j)))
    def sec(a,b):return x+5.12+(a+22.7)*14.1,238.65-(b-.063)*14.1*3
    pts=[sec(-22.7,.063)];rise=.063
    for a,b in cross:
        pts.extend([sec(a,rise),sec(a,b)]);rise=b
    pts.append(sec(-10.5,1.027))
    polygon(pts+[(pts[-1][0],241.82),(pts[0][0],241.82)],'#D4E4E3')
    polygon(pts,None,teal,.62,False)
    for a,h,name in [(-21.71,.063,'广场'),(-16.32,.545,'平台'),(-12.07,1.027,'门厅')]:
        ux,uy=sec(a,h);tx(ux,uy-3.33,name+'  '+format(h,'.3f')+' m',2.97,'T',ink,'center')
    lines(x,251.68,[
        '剖面沿门厅局部坐标的 32 米处截取，图中高程采用模型的局部零点。',
        '先用 20 处位置确定上空视角，再将 12 个转折点分别投向估算的地面高程。',
        '旗台按地面全景重建。三根旗杆的位置和高度为近似值，侧旗图案未复刻。',
        '单一全景内改变观察方向，仍无法提供另一个拍摄位置的测量信息。'
    ],w,3.45,6.79)
    footer(14)
def tourguide():
    title(15,'校园漫游','PANORAMA   /   WALK MODE','字母对应 26 个全景机位。每处都可切换日光与暮色，天空中的机位只供环视。')
    data=lookup('panorama')
    w=width-112;h=w*9/16;x=ox+56;y=34.56
    tile(path_for('ortho'),x,y,w)
    placed=[]
    for j,row in enumerate(data):
        k=row['key']
        a,b,c=cams[k]['pos'];px=x+w*(.5+(a-27.1)/563);py=y+h*.5-w*(b-117)/563
        s=chr(65+j)
        u=ox if j<13 else x+w+6
        yy=y+(j%13)*(h/13)
        rule(u,yy,u+50,yy)
        hue=accent if k in ('corner','skywalk')else ink
        tx(u+1.03,yy+7.28,s,3.73,'EB',hue)
        tx(u+8.67,yy+7.34,row['title'],3.59,'T',ink,maxw=41)
        # Keep the exact center unless a badge would cover another badge.
        for l in range(2200):
            h0=math.sqrt(l)*.37;ang=l*2.399963
            i=px+h0*math.cos(ang);z=py+h0*math.sin(ang)
            if i<x+4 or i>x+w-4 or z<y+4 or z>y+h-4:continue
            if all(math.hypot(i-a,z-b)>8.95 for a,b in placed):break
        else:raise ValueError('dense points')
        placed.append((i,z))
        if h0>3.92:rule(px,py,i,z,white,.51);circle(px,py,.67,ink,white,.18)
        circle(i,z,3.88,hue,white,.48);tx(i,z+1.21,s,3.47,'EB',white,'center')
    tx(ox,y+h+8.1,'字母独立于首页的地点编号。J 在二层教学长廊，步行从楼下开始。M 为空中视角，按 A 升空或返回。',3.22,'T',gray)
    tx(W-ox,y+h+8.1,'上北下南   /   视点示意',3.1,'T',gray,'right')
    rule(ox,198.24,W-ox,198.24)
    cw=(width-13.53)/4
    for n,(k,name,a,b)in enumerate([
        ('cover','旋转三维模型','拖动旋转，滚轮缩放，右键平移。','双击定位，按 R 返回全校视角。'),
        ('hero','地面步行','用 F 进入或离开步行，用 WASD 移动。','拖动看向四周，点小地图切换起点。'),
        ('lakepath','全景环视','点地标切换地点，按 T 对比昼暮。','保留网页旁的 detail 目录以查看 8K。'),
        ('gilt','校园日照','旋转预览时按 S 打开日照面板。','按 P 可保存当前取景的 4K 图像。')]):
        u=ox+n*(cw+4.51);tile(path_for(k),u,204.06,cw,43.22)
        index_title(u,256.17,'0'+str(n+1),name,cw)
        lines(u,265.26,[a,b],cw,3.34,6.67)
    footer(15)

def visions(n):
    # One complete triptych per sheet, with full field of view kept intact.
    start=3*(n-21)
    entries=editions['visions'][start:start+3]
    part=entries[0]['part']
    periods=['MORNING','INTERVAL','AFTERNOON','NIGHTFALL']
    light=['外廊里的纸飞机飞向 203 教室。以下四页的天气、光线和临时道具为创作设定。',
           '阳光落在跑道、木台和借阅柜上。书亭在宿舍楼下。',
           '从涌泉池走到赤子广场，斜阳照亮砖墙。',
           '淳佑桥下，雨点在荷叶间落下。走到校门口时，雨停了。']
    title(n,'光影手记 · '+part,'LIGHT STUDIES   /   '+periods[n-21],light[n-21])
    lenses=lookup('visions')
    data=[lenses[e['id']]for e in entries]
    ratios=[q['frame'][1]/q['frame'][0]for q in data]
    a=ratios[0]+ratios[1]
    gap=3.27
    h=min(222.,(width-gap+gap/a)/(1/a+1/ratios[2]))
    left=(h-gap)/a;right=h/ratios[2]
    x1=ox+(width-left-right-gap)/2
    top=30.91+(222.-h)/2
    brick=ratios[0]*left
    boxes=((x1,top,left,brick),(x1,top+brick+gap,left,left*ratios[1]),(x1+left+gap,top,right,h))
    # A click on the image opens the ordinary campus photograph of that site.
    route={'firstlight':'cover','plane':'corner','lantern':'tower','readyset':'sprint',
           'readerdeck':'dorm','panda':'dorm','fountain':'mirror','leafgold':'corner',
           'morrow':'bell','shower':'lakepath','lamp':'market','afterrain':'gate'}
    for i,(en,spec,box)in enumerate(zip(entries,data,boxes)):
        key=en['id'];x,y,w,t=box
        tile(record(key,'visions'),x,y,w,t)
        to_page(index[route[key]]//6+2,x,y,w,t)
        col=(width-12)/3
        u=ox+i*(col+6)
        rule(u,259.,u+col,259.)
        pos=('左上','左下','右幅')[i]
        index_title(u,266.79,f'{start+i+1:02d}',en['title'],col,pos+'    /    '+part)
        a,b=spec['frame'];stop=spec.get('stop')
        field=f"{spec['lens']:.1f} mm"+(f"     f/{stop:.1f}"if stop else '')
        tx(u,274.29,field,3.33,'E',gray)
        tx(u+col,274.29,f'{a} × {b} px',3.13,'E',gray,'right')
    footer(n)

if __name__=='__main__':
    front()
    for n in range(6):plate(n)
    seasons(8);seasons(9);twice();entry();water();fields();stairs();tourguide()
    from atlas_pages import extras
    extras(sys.modules[__name__])
    end()
    for n in range(21,25):visions(n)
    from site_pages import ink as site_pages
    site_pages(sys.modules[__name__])
    pdf.save()
    print(path.name,path.stat().st_size)
