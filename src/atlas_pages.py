"""Four A3 spreads. Import from guide.py so the PDF and all destinations are shared."""
from pathlib import Path
import math,json
from PIL import Image
import shapely as sh
def extras(g):
    river(g);profiles(g);west(g);heights(g)
def river(g):
    x,w=g.ox,g.width
    p=g.pdf
    g.title(16,'钱塘江畔','HORIZON   /   DAY AND DUSK','同一台全景相机，向北看。从两侧的城市天际线，一直看到对岸的山。')
    # Keep an exact angular window. Only the PDF viewport is clipped. Re-using
    # the original JPEG means there is no additional JPEG encoding.
    sky=g.cams['skywalk']['pos']
    item=next(q for q in g.lookup('panorama')if q['key']=='skywalk')
    angle=240;upper=14;lower=-50;u=w/angle;h=(upper-lower)*u
    a,b=32.8,149.0
    for q,y in enumerate((a,b)):
        src=g.root/'panoramas'/('dusk' if q else '')/item['file']
        if not src.is_file()and g.test:src=g.work/('duskproof8'if q else 'sphereproof8')/'skywalk.png'
        with Image.open(src)as im:assert im.width==2*im.height and (g.test or im.width==8192)
        p.saveState()
        mask=p.beginPath();mask.rect(g.X(x),g.Y(y+h),g.X(w),g.X(h));p.clipPath(mask,stroke=0,fill=0)
        p.drawImage(str(src),g.X(x-60*u),g.Y(y+(90+upper)*u),g.X(360*u),g.X(180*u))
        p.restoreState()
        g.rect(x+4,y+4,23,8.2,g.ink,1.45)
        g.tx(x+15.5,y+9.41,('日光','暮色')[q],3.36,'H',g.white,'center',.48)
    mid=(a+h+b)/2
    for deg in range(-120,121,5):
        xx=x+(deg+120)*u
        n=deg%30==0
        g.rule(xx,a+h+1.3,xx,a+h+(4.43 if n else 2.92),g.ink if n else g.soft,.28 if n else .18)
        g.rule(xx,b-1.3,xx,b-(4.43 if n else 2.92),g.ink if n else g.soft,.28 if n else .18)
        if n:
            label={-90:'西  270°',0:'正北  0°',90:'东  90°'}.get(deg,str(deg%360)+'°')
            g.tx(xx,mid+1.15,label,3.35,'H' if deg%90==0 else'T',g.accent if deg==0 else g.ink,'center')
    selected=[7,6,9,10,11,13,15,16]
    for i,k in enumerate(selected):
        d=g.places[k-1];assert d['number']==k
        dx,dy,dz=[d[t]-v for t,v in zip(['x','y','z'],sky)]
        yaw=math.degrees(math.atan2(dx,dy));pitch=math.degrees(math.atan2(dz,math.hypot(dx,dy)))
        assert -120<yaw<120 and lower<pitch<upper
        xx=x+(120+yaw)*u;yy=a+(upper-pitch)*u
        # Keep markers aligned with the location coordinates on the map.
        g.circle(xx,yy,3.37,g.ink,g.white,.42);g.tx(xx,yy+1.09,f'{k:02d}',3.03,'EB',g.white,'center')
        g.to_page(2+g.index[d['still']]//6,xx-3.8,yy-3.8,7.6,7.6)
        xx2=x+i*w/8
        g.tx(xx2,259.24,f'{k:02d}',3.42,'EB',g.accent)
        g.tx(xx2+6.5,259.24,d['name'],3.55,'H',g.ink,maxw=w/8-8)
        g.to_page(2+g.index[d['still']]//6,xx2,253.5,w/8-1,8)
    g.rule(x,264.29,x+w,264.29)
    g.tx(x,273.47,'图中编号与首页一致。上、下两幅均截取正北两侧各 120° 的全景，横向按方位角展开，边缘的楼体会呈弧形。',3.47,'T',g.gray)
    g.tx(x+w,273.47,f'机位 M    /    模型高度 {sky[2]:.1f} m',3.4,'H',g.teal,'right')
    g.to_page(15,x+w-62,268,62,8)
    g.footer(16)
def profiles(g):
    g.title(17,'三组南立面','ORTHOGRAPHIC   /   1 : 600','从正南向北看。每行保留建筑之间的横向关系，三组立面使用同一比例。')
    data=g.info('elevations')['plates'][:3]
    x=g.ox;r=x+g.width;facade=r-310
    names=[['行政楼','仲云楼 · 希文楼'],['箴华音乐厅','钱宁楼 · 达夫图书馆'],['游泳馆 · 教师公寓','教学综合楼']]
    for i,(y,q) in enumerate(zip((36.4,100.2,151.8),data)):
        h=(q['top']-q['bottom'])/.6
        base=y+q['top']/.6
        assert q['right_m']-q['left']==186 and q['direction']=='S'
        g.tx(x,y+6.4,str(i+1).zfill(2),5.35,'EB',g.accent)
        g.tx(x,y+15.66,names[i][0],4.13,'H',g.ink,maxw=43)
        g.tx(x,y+22.65,names[i][1],4.13,'H',g.ink,maxw=43)
        g.tx(x,y+33.22,'最高点',3.1,'T',g.gray)
        g.tx(x+12.22,y+33.22,f"{q['highest_z']:.1f} m",3.63,'EB',g.teal)
        for j in range(0,q['top']+1,5):
            yy=base-j/.6
            if j%10==0:
                g.tx(facade-3,yy+1.01,str(j),2.96,'E',g.gray,'right')
                g.rule(facade-1.6,yy,r,yy,'#C4D1D4',.19)
            else:g.rule(facade,yy,r,yy,'#DFE5E6',.12)
        src=g.root/q['file']
        g.pdf.drawImage(str(src),g.X(facade),g.Y(y+h),g.X(310),g.X(h),mask='auto')
        g.rule(facade,base,r,base,g.ink,.33)
        if i!=2:g.rule(x,base+4.7,r,base+4.7,g.linecolor,.22)
    g.rule(x,246.25,r,246.25)
    g.tx(x,256.53,'A3 原尺打印   /   1 : 600',4.02,'H',g.ink)
    for j in range(4):
        g.rect(x+j*12.5,268.1,12.5,1.83,g.ink if j%2==0 else '#BFCAD0')
    for i,n in [(0,'0'),(2,'15'),(4,'30 m')]:g.tx(x+12.5*i,265.84,n,3.07,'EB',g.gray,'center' if i else'left')
    g.index_title(x+80,256.53,'A','读立面',119)
    g.lines(x+80,265.15,['高程从模型零面量起，细线每格 5 米。最高点包含屋面构件，','不等于楼层总高。图中已隐去树木、校外建筑和其他楼组。'],125)
    g.index_title(x+225,256.53,'B','在三维模型中核对',146)
    g.lines(x+225,265.15,['按 M，先后点击地面和屋面。两点之间可以旋转、放大。','高差按第二点减去第一点计算。尺寸为影像复原的估值。'],149)
    g.footer(17)
def west(g):
    g.title(18,'西区旧貌','WEST CAMPUS   /   ROOFLINES','透过入口塔、玻璃连廊与两片白屋面，辨认改扩建前的西区校舍。')
    x,w=g.ox,g.width;r=x+w;v=g.info('west-flight')
    top=33.8;ww=247.88;u=x+ww+8.2;cw=r-u
    h=g.tile(g.record('westfit','studies'),x,top,ww)
    assert abs(h-ww*1280/1880)<.2
    groups={d['k']:d for d in v['groups']}
    # One verified corresponding roof corner per leader, in the source frame.
    leaders={42:(1,1558,458),43:(1,1452,674),45:(0,1098,352),53:(0,950,420),
             54:(2,806,478),55:(3,1288,733),58:(0,1140,800),60:(9,912,868),66:(0,547,466)}
    for i,(k,d) in enumerate(groups.items()):
        no,px,py=leaders[k];xx,yy=d['points'][no]['projected']
        mx,my=x+ww*xx/1880,top+h*yy/1280
        nx,ny=x+ww*px/1880,top+h*py/1280
        g.rule(mx,my,nx,ny,g.ink,.94);g.rule(mx,my,nx,ny,g.white,.4)
        g.circle(mx,my,1.25,g.accent,g.white,.43)
        g.rect(nx-6.55,ny-3.4,13.1,6.8,g.ink,1.1)
        g.tx(nx,ny+1.05,'W'+str(k),3.04,'EB',g.white,'center')
    g.tx(u,40.8,'九组楼的屋面',5.12,'H')
    g.tx(r,40.61,'高度以米计',3.09,'T',g.gray,'right')
    g.rule(u,45.2,r,45.2)
    for xx,a in [(0,'编号'),(18,'建筑'),(60,'檐口或塔顶'),(96,'测读点')]:g.tx(u+xx,52.36,a,3.13,'T',g.gray)
    for j,d in enumerate(groups.values()):
        yy=63.11+11.21*j
        g.rule(u,yy-7.17,r,yy-7.17)
        g.tx(u,yy,'W'+str(d['k']),3.26,'EB',g.accent)
        g.tx(u+18,yy,d['name'],3.53,'T',g.ink,maxw=40)
        g.tx(u+60,yy,f"{max(d['eaves']):.2f}",3.46,'EB',g.teal)
        g.tx(u+100.7,yy,str(d['n']),3.45,'E',g.ink,'center')
    g.rule(u,157.55,r,157.55)
    g.lines(u,166.12,['W66 取入口塔顶，西翼几处檐口更低。白色坡屋面取檐口，','屋脊略高。图上每个引点都落在一个已对照的模型屋角。','编号来自地图轮廓的末两位，只用于这张图和三维量距。'],cw,3.33,6.28)
    g.rect(u,186.49,cw,12.3,'#E8EDEA',1.51)
    g.tx(u+4.2,194.37,'查看东信大道上空的公开全景',3.65,'H',g.teal)
    g.tx(r-4.52,194.27,'↗',4.15,'T',g.teal,'right')
    g.url(v['source'],u,186.49,cw,12.3)
    g.rule(x,209.59,r,209.59)
    each=(w-12)/3
    notes=[('旧影像的时间范围',['这幅图保留原杭州国际学校迁校前的布局。','校方 2023 年提到已启用部分宿舍和食堂。','新一轮建设以公开招标计划为线索，外观和','进度未获现场图确认，图中沿用旧貌。']),
       ('用哪些点调整模型',['固定航拍视角后，在九组屋面取 51 个点。','其中 25 点用于调整高度，另 26 点留作比较。','楼角升高后会在画面中移动，外挑的屋檐、','塔顶和楼梯间也会改变投影位置。']),
       ('如何读像素差',['在 1880 × 1280 的同一视图上，留出点的',f"偏差中位数从 {v['test']['before']['median']:.2f} 像素降到 {v['test']['after']['median']:.2f} 像素。",'这说明复原轮廓更贴近该张航拍。影像共用','同一视角，像素差不能直接换算为地面误差。'])]
    for j,(name,desc) in enumerate(notes):
        a=x+j*(each+6)
        g.index_title(a,222.02,'0'+str(j+1),name,each)
        g.lines(a,233.31,desc,each,3.84,7.16)
    g.tx(x,272.93,'打开三维模型后按 9，可转到西区。原校舍可以在图层面板里单独隐藏。',3.42,'T',g.gray)
    g.tx(r,272.93,'校方访谈  ↗',3.48,'H',g.teal,'right')
    g.url('https://zjnews.zjol.com.cn/zjnews/202304/t20230426_25676453.shtml?v=1.0',r-31,266,31,10)
    g.footer(18)
def heights(g):
    g.title(19,'屋面高度对照','BUILDING HEIGHTS   /   2020','将公开遥感预测与模型分别落到同一组 10 米网格，观察差异和缺测位置。')
    x,w=g.ox,g.width;r=x+w
    a=g.info('roof-grid')
    stats={(d['group'],d['threshold']):d for d in a['summary']}
    s=stats['main',.75];assert s['pairs']==125
    col=x+230;mapw=220
    g.rect(x,34,mapw,144,'#F0F3F2',.7)
    unit=(mapw-10)/525
    def pt(e,n):return (x+5+(e+238)*unit,152.2-(n+4)*unit)
    # Polygon sides are the original raster cell corners in the model frame.
    features=json.loads((g.root/'evidence/campus.geojson').read_text('utf8'))['features']
    def draw(d,fill,col,lw):
        geo=sh.geometry.shape(d['geometry'])
        for piece in getattr(geo,'geoms',[geo]):
            if piece.geom_type!='Polygon':continue
            def points(ring):return [pt((i-g.x0)*g.east,(j-g.y0)*g.north) for i,j in ring.coords]
            g.polygon(points(piece.exterior),fill,col,lw)
            for h in piece.interiors:g.polygon(points(h),g.white,col,lw)
    for d in features[:2]:draw(d,g.white,'#A0B1B3',.33)
    for q in features:
        if q['properties']['layer']=='模型投影':draw(q,'#E5EAEB','#BBCACC',.18)
    def category(v):return 5 if v is None else 0 if v<=-5 else 1 if v<-2 else 2 if v<=2 else 3 if v<5 else 4
    hues=['#176375','#6BA9B7','#CCD4BC','#D39068','#A63D23','#65737E']
    vals=['≤ −5','−5 至 −2','±2 以内','2 至 5','≥ 5','缺测']
    for q in a['cells']:
        if q['id'] not in list(range(10))+list(range(17,32)) or q['area']<.75:continue
        poly=[pt(*t)for t in q['polygon']]
        g.polygon(poly,hues[category(q['delta'])],g.white,.15)
        if q['delta'] is None:g.rule(*poly[0],*poly[2],g.white,.39)
    g.tx(x+6,43.03,'模型高度 − 预测高度    /    米',3.37,'H',g.ink)
    g.tx(x+mapw-5,43.03,'北  ↑',3.33,'H',g.gray,'right')
    for j,t in enumerate(vals):
        l=x+6+j*34.79
        g.rect(l,164.34,5.31,4.62,hues[j],.4)
        if j==5:g.rule(l,164.34,l+5.31,168.96,g.white,.45)
        g.tx(l+7.47,167.98,t,3.06,'T',g.ink)
    g.tx(col,41.33,'本部十组楼',5.1,'H')
    g.tx(r,41.22,'各组格内高度的中位数',3.28,'T',g.gray,'right')
    bx=col+48;end=r-19.2
    xf=lambda q:bx+(end-bx)*q/25
    for t in (0,5,10,15,20,25):
        xx=xf(t)
        g.rule(xx,55.05,xx,163.8,'#D3DDDF',.18)
        g.tx(xx,51.91,str(t),2.92,'E',g.gray,'center')
    g.tx(r,51.91,'有效格',2.92,'T',g.gray,'right')
    for i,label in enumerate(['行政教学楼群','钱宁楼与图书馆','箴华音乐厅','第一学生公寓','第二公寓与配楼','食堂','教师公寓','君复体育馆','游泳馆','教学综合楼']):
        yy=61.27+i*10.93;d=stats[i,.75]
        g.tx(col,yy+1.18,label,3.42,'T',g.ink)
        g.tx(r,yy+1.26,str(d['pairs']),3.4,'EB',g.teal if d['pairs']else g.gray,'right')
        if d['pairs']:
            xx=xf(d['predicted_m']);zz=xf(d['model_m'])
            g.rule(xx,yy,zz,yy,g.soft,.86)
            g.circle(xx,yy,1.87,g.paper,g.accent,.49);g.circle(zz,yy,1.37,g.teal)
        else:g.tx((bx+end)/2,yy+1.11,'覆盖不足' if not d['screened'] else '预测缺测',3.08,'T',g.gray,'center')
    g.circle(col+2,172.1,1.49,g.teal);g.tx(col+6,173.2,'模型',3.06,'T',g.gray)
    g.circle(col+32,172.1,1.76,g.paper,g.accent,.49);g.tx(col+36,173.2,'遥感预测',3.06,'T',g.gray)
    g.tx(r,173.2,'单位为米',3.06,'T',g.gray,'right')
    g.rule(x,186,r,186)
    cw=(w-12)/3
    content=[
      ('01','配对条件',['每个网格内向下投射 400 条测线，把覆盖最多的','楼组选作对照对象。只保留同一组建筑覆盖至少','75% 的格子。每格模型值取命中屋面的高度中位数。','','同一模型同时使用了多年的校园影像。建筑年代、','阴影、树冠和分辨率都会影响结果。']),
      ('02','本部有 125 格可以比较',[f"本部十组楼中有 {s['screened']} 格通过覆盖筛选，{s['missing']} 格缺测。",f"125 个有效格的绝对差中位数为 {s['median_abs_delta_m']:.2f} 米。",f"教学综合楼符合条件的 {stats[9,.75]['missing']} 格均无预测值。",'', '改用 50% 或 90% 的覆盖要求，绝对差中位数',f"分别为 {stats['main',.5]['median_abs_delta_m']:.2f} 米和 {stats['main',.9]['median_abs_delta_m']:.2f} 米。"]),
      ('03','西区单独计算',['西区原校舍有 37 格可比，按格计算差值后，',f"中位数为 −{abs(stats['west',.75]['model_minus_pred_m']):.2f} 米。两片白色屋面低于遥感预测，",'这里保留航拍可见的高低差。','','对照数据来自 2020 年的遥感估计。它用于','检查尺度，不能代替测绘或竣工图。'])]
    for j,(num,name,ss) in enumerate(content):
        u=x+j*(cw+6)
        g.index_title(u,198.7,num,name,cw)
        g.lines(u,210.76,ss,cw,3.68,6.8)
    g.rule(x,256.9,r,256.9)
    g.tx(x,270.39,'CNBH-10 m    /    Wanben Wu · 复旦大学    /    2020    /    CC BY 4.0    /    栅格裁切与坐标转换、比较图为本项目制作',3.28,'T',g.gray)
    g.tx(r,270.39,'数据与许可  ↗',3.54,'H',g.teal,'right')
    g.url('https://zenodo.org/records/7064268',r-37,264,37,9)
    g.url('https://creativecommons.org/licenses/by/4.0/',x,264,201,9)
    g.footer(19)
