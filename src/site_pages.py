"""An A3 field notebook of the real scene, generated from the ten Cycles renders."""
from site_angles import TITLES,dimensions
from site_compare import notes
import json
SPREADS=[('grandstand','canopy','timing'),('courts','redbrick','gym'),
         ('poolvault','forecourt'),('heqin','westcourt')]
HEADS=['看台与两端的计时杆','球场与看台的两片屋盖','游泳馆旁的空地','弯道红楼与西区石阶']
def ink(g):
    x0=g.ox;W=g.width;gap=4.6
    def ratio(k):
        a,b=dimensions(k,3840)
        return b/a
    def shot(k,x,y,w):
        f=g.root/'renders/site'/(k+'.png')
        h=g.tile(f,x,y,w)
        assert abs(ratio(k)*w-h)<.002
        return h
    def source(k,txt,x,y,right=False):
        label,link=notes[k][3]
        wd=g.tx(x,y,txt+'   ↗',3.1,'T',g.teal,'right'if right else'left',maxw=110)
        g.url(link,x-wd if right else x,y-4.3,wd,6)
    # Vertical rails preserve the full source frames. The right-hand rail
    # contains two secondary views at the same image width.
    def trio(n,subtitle,info):
        i=n-25
        a,b,c=SPREADS[i]
        g.title(n,HEADS[i],('THE GRANDSTAND     /     01','THE COVERED COURTS     /     02')[i],subtitle)
        s=ratio(b)+ratio(c)
        w1=(s*(W-gap)+gap)/(s+ratio(a))
        w2=W-gap-w1
        u=x0+w1+gap
        y=33.
        h=shot(a,x0,y,w1)
        h1=shot(b,u,y,w2)
        h2=shot(c,u,y+h1+gap,w2)
        assert abs(h1+h2+gap-h)<.01
        col=(W-16)/3
        top=y+h+8
        for j,((lbl,cap,copy,href),key) in enumerate(zip(info,(a,b,c))):
            x=x0+j*(col+8)
            g.rule(x,top,x+col,top)
            g.index_title(x,top+8.2,('01','02','03')[j],lbl,col,cap)
            g.lines(x,top+17.15,copy,col,3.59,6.93)
            source(key,href,x,275.25)
        return top
    trio(25,'左图沿跑道望向看台。右上为北端，右下为对角弯道。三幅都是模型渲染。',[
        ('主看台','左幅',[
            '银色挑檐下是运动人物图案与红砖走廊。',
            '黑色屏幕处于待机状态，台阶在中央平台两侧展开。',
            '看台立面依据近照，图案、材料分缝与色泽做了简化。'],'2026 年 10 月 · 运动会现场'),
        ('北端长臂','右上',[
            '从跑道端线看，浅色横臂上有五个小机头。',
            '檐口后面是棚架端拱。球场侧面保持开敞，',
            '可透过围网看见篮球架。'],'2026 年 3 月 · 膜棚下的比赛'),
        ('东南短臂','右下',[
            '另一组设备的位置由 34 个跑道线读点、围网和',
            '屏幕轮廓共同估计。这里保留 2024 年照片中的',
            '三个机头。近期是否更换仍待确认。'],'2024 年 9 月 · 田径场走访')])
    g.footer(25)
    top=trio(26,'从篮架下方看向南端，再回到跑道上看红砖长墙。银色悬挑檐与弧形膜棚是两套构造。',[
        ('风雨球场','左幅',[
            '拱桁架跨过球场，膜面在两侧形成连续的弧口。',
            '场内有 12 副全场篮架和 6 副练习架。',
            '连接细节与支点间距按多角度影像估计。'],'2026 年 3 月 · 场内视角'),
        ('看台正面','右上',[
            '面向操场的红砖墙把场内外两个空间分开。',
            '银色雨篷向跑道一侧伸出，遮住前排台阶。',
            '校史主题大屏用于展示，未复原某场活动。'],'2026 年 10 月 · 操场视角'),
        ('君复体育馆','右下',[
            '西门面对涌泉池，入口上方有低矮的水平窗带。',
            '正面按馆名、立柱与门头分格。两端背光处的',
            '细部没有足够清晰的实景依据。'],'2025 年 5 月 · 馆名与入口')])
    # A material key is separated from the description on this page.
    g.rule(x0,top+44,x0+W,top+44)
    for j,(label,caption)in enumerate([('拱架','白色杆件沿球场分列'),('屏幕','亮屏与待机两种状态'),('馆额','位于入口上方浅色石带')]):
        x=x0+j*(W+8)/3
        g.tx(x,top+52,label,3.35,'H',g.accent)
        g.tx(x+16,top+52,caption,3.35,'T',g.gray)
    assert top+52<268
    g.footer(26)
    g.title(27,HEADS[2],'THE SWIMMING HALL     /     03','北向在上。左上俯看八道天窗，左下从东南角回望两栋楼之间的入口。')
    a,b=SPREADS[2];x=x0+204
    side=191.2
    h=shot(a,x0,33.,side)
    shot(b,x0,33.+h+4.7,side)
    right=W-204.
    g.index_title(x,40,'01','泳馆与教师公寓',right,'模型屋面投影')
    g.rule(x,45,x+right,45)
    plan(g,x,51.,right,126.7)
    g.rule(x,183.,x+right,183.)
    g.index_title(x,192.27,'02','东南角的退让',right)
    g.lines(x,201.36,[
       '泳馆南侧的四个深窗朝向球场，东南角的玻璃向内退。',
       '这里已撤去旧照片中的临时棚，为两栋楼之间留出空地。',
       '铺装、树木和小型设施仍按照片中的可见部分估计。'],right,3.67,7.3)
    g.rule(x,225.,x+right,225.)
    g.index_title(x,234.13,'03','高度从哪里量起',right)
    g.lines(x,243.55,[
        '从模型零面到屋面最高点约 13.2 米。早期报道写为 15 米。',
        '报道没有给出起算点，暂按屋面和邻楼的影像比例建模。'],right,3.67,7.3)
    g.lines(x,258.15,['采购文件列出的 50 × 25 米为池内尺寸。'],right,3.67,7.3)
    source(a,'2015 年 8 月 · 泳馆介绍',x,271.57)
    source(b,'南门上空 · 历史全景',x+right,271.57,True)
    g.footer(27)
    g.title(28,HEADS[3],'TWO ENTRANCES     /     04','两处近景来自校园不同位置。入口的尺度可以从窗格、台阶和门廊的相互关系辨认。')
    a,b=SPREADS[3]
    h=(W-gap)/(1/ratio(a)+1/ratio(b))
    wa=h/ratio(a);wb=h/ratio(b);u=x0+wa+gap
    shot(a,x0,33.,wa);shot(b,u,33.,wb)
    y=33.+h+8.3
    for j,(x,w,title,cap,lines,ref) in enumerate([
        (x0,wa,'鹤琴书院','北弯道',[
        '从弯道看，浅色基座上有八层红砖，顶部两层也换成浅色。主立面中间的窗户两两成组，',
        '两端竖窗单独排列。前景红色跑道沿弯道收窄，入口和跑道之间保留一条种植带。',
        '以 24 个窗带端点确定军训照片的机位，再核对教师公寓屋顶。6 个点的均方根误差约为',
        '7.3 像素，原图宽 809 像素。第三组屋面设备的中心在这个角度被书院遮住。'], '2025 年 2 月 · 校外围墙方向'),
        (u,wb,'原校舍的石阶','西区',[
        '两段石阶共能辨出 21 条踏步前缘。',
        '斜向双门后面是开敞庭院和玻璃拱棚。',
        '左端有遮挡，宽度和标高按可见部分推定。',
        '此处保留旧貌，后续工程进度仍待核实。'],'西区校舍 · 历史全景')]):
        g.rule(x,y,x+w,y)
        g.index_title(x,y+8.37,('01','02')[j],title,w,cap)
        g.lines(x,y+18.23,lines,w,3.67,7.21)
        source((a,b)[j],ref,x,274.44)
        if j==0:
            width=g.tx(x+w,274.44,'2026 年 8 月 · 跑道上的军训   ↗',3.1,'T',g.teal,'right',maxw=105)
            g.url('https://ori.hangzhou.com.cn/ornews/content/2026-08/25/content_9289254.htm',x+w-width,270.14,width,6)
    g.footer(28)

def plan(g,x,y,w,h):
    from shapely.geometry import shape
    geo=json.loads((g.root/'evidence/campus.geojson').read_text('utf8'))['features']
    geo={f['properties']['name']:shape(f['geometry'])for f in geo if f['properties']['layer']=='模型投影'}
    meta=g.info('geometry')
    ox,oy=meta['origin_lon_lat'];ux,uy=meta['per_degree']
    details=g.info('sports-check')
    # The shapes are full projected envelopes, including eaves and exterior equipment.
    sc=1.65
    def p(a,b):return x+13+(a-59)*sc,y+5.5+(231.-b)*sc
    def pp(coords):return [p((a-ox)*ux,(b-oy)*uy)for a,b in coords]
    def line(xs,c=None,t=.23):g.polygon(xs,None,c or g.gray,t,False)
    g.rect(x,y,w,h,'#F0F2F1')
    for name,f in [('游泳馆','#B2C9CF'),('教师公寓','#D9B4A5')]:
        poly=geo[name]
        for q in (poly.geoms if poly.geom_type=='MultiPolygon'else [poly]):
            g.polygon(pp(q.exterior.coords),f,g.gray)
            for hole in q.interiors:g.polygon(pp(hole.coords),'#F0F2F1')
    for z in details['skylight_strips_y_m']:
        x1,y1=p(78.162-8*1.116,z+.534)
        g.rect(x1,y1,16*1.116*sc,1.068*sc,g.white)
    # The checking box is used only as a representative point for the open area.
    a,b=details['forecourt_no_faces_m']
    pt=p((a[0]+b[0])/2,(a[1]+b[1])/2)
    for j,(target,label)in enumerate([(p(87.,220.81),'游泳馆  ·  11'),(p(104.5,198.),'教师公寓  ·  12'),(pt,'空地')]):
        u,v=target
        t=x+105
        line([(u,v),(t-4,v)],g.accent if j==2 else g.ink,.24)
        g.circle(u,v,1.28,g.accent if j==2 else g.teal,g.white,.34)
        g.tx(t,v+1.45,label,3.54,'H',g.accent if j==2 else g.ink)
    ux1=x+w-13.6;yy=y+11.87
    g.tx(ux1,yy,'N',3.12,'EB',g.gray,'center')
    g.polygon([(ux1,yy+2),(ux1+1.82,yy+10.5),(ux1,yy+8.9),(ux1-1.82,yy+10.5)],g.ink)
    left=x+104;bottom=y+h-9
    for j in range(2):g.rect(left+j*5*sc,bottom-1.22,5*sc,1.22,g.gray if j else g.ink)
    g.tx(left,bottom+4.14,'0',2.83,'E',g.gray)
    g.tx(left+10*sc,bottom+4.14,'10 m',2.83,'E',g.gray,'center')
