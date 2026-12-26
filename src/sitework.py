"""Campus hardscape. Distances are in metres. OSM paths are adjusted at new structures and around the photo-fitted water."""
from geom import *
from osmdata import ways,pts,campus,ring
from garden import lake,walk as bridgeWalk
from jade import camera_strip
import shapely as sh
from shapely import affinity
SITE='12  校园道路与小品'
TREES='13  香樟林与庭院'
WEST='14  西区原校舍 · 改造前参照'
OUTER='15  东信大道与六和路'
CITY='16  滨江街区 · 近景'
VISTA='17  钱塘江与群山 · 远景'
def way(i):return ways[i][0]
west=way(392184894)
def soft(g,r=.43):
    return g.buffer(r,quad_segs=4).buffer(-r,quad_segs=4).simplify(.02)
streets=[];paths=[]
for i,(g,t) in ways.items():
    if not g.intersects(campus.buffer(1)) or i>544755041 or i in (501156795,501156801,544747738):continue
    if i in (544747730,544747733,544747736,544747737,544747734):continue
    if t.get('highway')=='service':
        w=2.31
        if i==501156794:
            g=LineString(ring(g)[:14]);w=2.84
        if i in [501156798,501156797,501156799,501156796,544751442]:w=2.48
        if i in [501156803,501156804,501156802,501180389,544743356,501180394,544751439]:w=1.88
        if i==544755041:w=4.31
        if i==501156798:g=sh.offset_curve(g,1.65,quad_segs=5)
        if i==501156803:g=LineString([(108.0,54.9),(111.6,48.3),(111.9,13.7)])
        if i==501156804:g=LineString(ring(g)[:-1]+[(154,12.8)])
        if i==501156800:g=LineString([(53.6,217),(53.6,230.4),(104.75,230.77),(112.71,226.4),(112.38,167.8),(110.1,160.05)])
        if i==501156796:g=LineString(ring(g)[:-1]+[(112.74,160.05),(113.26,195.72)])
        streets.append(g.buffer(w,quad_segs=4))
    elif t.get('highway')=='footway':
        paths.append(g.buffer(.85 if i not in (544743353,544743361,501180396) else 1.16,quad_segs=4))
streets.extend([LineString(c).buffer(w,quad_segs=6) for c,w in [
    ([(110,195.2),(162,195.1),(180,195.5),(187,200.41),(189,211.4),(187,215.1)],2.68),
    ([(189,198.34),(196.3,179.79),(210.61,147.11),(218,143.7),(228.4,125.1),(231.7,94.6),(232.28,59.41),(260.33,57.47)],1.79),
    ([(111.5,32),(120.36,32),(120.21,172.4),(114,172.4)],1.42),
    ([(152.8,12.92),(231.3,10.42)],1.03),
    ([(113.4,197.1),(113.57,225.2),(178.36,225.4),(186,217.1)],2.56)
]])
for c,w in [
    ([(-121.2,41.7),(-116.83,52.3),(-104.88,61.13)],1.02),
    ([(-110,48.4),(-81,48.6),(-65,49.2)],.91),
    ([(-35.6,89.1),(-36.58,101.31),(-40.4,101.3)],.98),
    ([(-20.3,64.5),(19.04,65.2)],1.16),
    ([(25.2,75),(36.35,77.5)],1.01),
    ([(-18.4,100.94),(-23.94,100.96),(-24.05,82.27),(-11.45,82.12),(-1.55,82.91)],1.05),
    ([(30.94,101.0),(34.93,103.31),(37,113.57)],1.46),
    ([(29,180.27),(42.56,179.95),(55.66,175.65)],.95),
    ([(-63.7,190.41),(-64.6,184.9),(-61.75,183.32),(-44,183.54),(-35.37,184.4)],.92),
    ([(56.2,164.81),(94.2,164.7),(111.7,165.21)],1.16),
    ([(57.54,77.5),(66.91,77.1)],1.04),([(56.1,103.1),(67.1,103.11)],1.2),
    ([(55.43,127.6),(68,127.44)],1.09),([(49.44,145.96),(68,146)],1.02),
    ([(-76.7,153.86),(-47,155.41),(-14.83,155.05)],1.32),
    ([(11.82,160.07),(17.82,160.46),(22.11,156.32),(23.8,144.9),(24.33,138.3)],1.11),
    ([(27.39,138.73),(27.19,151.86),(31.22,155.51),(38.63,155.41)],1.02),
    ([(-107.61,145.43),(-107.61,154.23),(-103.77,159.64)],1.89),
    ([(207.92,24.9),(215.5,24.94)],1.4)
]:
    paths.append(LineString(c).buffer(w,quad_segs=4))
sales=affinity.rotate(rect(-63.85,25.25,-7.55,33.41),46.06,origin=(-62.85,31.91))
plaza=soft(unary_union([way(533159460),sales,rect(-14,3.15,14.43,22.81),rect(-20.5,21.71,44.38,51.35),rect(-59.2,25.12,-21.9,31.91),rect(-9.88,46.21,15.22,55.17),rect(-111.13,30.46,-57.54,34)]),.7)
pads=unary_union([way(544747735),rect(-94.61,136.32,-70.52,153.73),rect(-128.85,137.4,-100,143.57),rect(-116.22,153.92,-86.65,161.59),rect(-115.7,95.69,-94.1,102.74),rect(42.17,16.71,51.35,51.55),rect(42.2,17.52,110.13,51.57),rect(104.73,25.49,120.86,44.71),rect(63.79,57.56,121.58,156.8),rect(61.59,162.4,98.41,229.89),rect(96.44,176.75,110.77,222.01),rect(114.7,196.7,187.6,224.7),rect(180.46,205,191.7,219.11),rect(-24.9,67.7,35.29,82.4),rect(-25.2,101.12,33.87,114.32),rect(-16.1,183.87,17.54,188.91),rect(36.84,179.97,50,194.57)])
pavements=soft(unary_union(paths),.57).difference(lake.buffer(.31)).difference(rect(-79.6,73.8,-48.7,117.78))
road=soft(unary_union(streets),1.42)
pathplan=unary_union([plaza,pads,pavements,road,way(501180400)])
buildings=unary_union([g for i,(g,t) in ways.items() if 'building' in t and campus.contains(g.centroid)]+[way(397891363),way(501114201),way(397891367),rect(116.3,195,176.22,225.25),rect(107.62,56.84,122.16,155.67),rect(215.2,12.21,258.2,54.53)])
from sports import ringpts,radius,lane,cx,cy
oval=unary_union([affinity.translate(affinity.rotate(Polygon(ringpts(radius+8*lane+.51)),.3,origin=(0,0)),cx,cy),rect(121,36.3,131.2,169.2),rect(214,63.89,224,131.6)])
free=campus.difference(unary_union([pathplan.buffer(.36),buildings.buffer(1.12),lake.buffer(.75),oval.buffer(.41),rect(-14,1,14,24),rect(-7.1,113.11,34.98,128.31),rect(-4.23,125.84,20.3,134.07)]))
def plane():
    part(SITE,'校界与草坪')
    P(campus,'grass',-.39,.39,'stone')
    P(way(501180387).difference(lake),'turf',.007)
    part(SITE,'林荫大道与支路')
    # Preserve the service drive through the east gate, but keep its off-site
    # section out of the standalone model and under the streets collection.
    cut=rect(194,194,274,240).difference(campus.buffer(.31))
    curb=road.buffer(.136,quad_segs=4)
    P(curb.difference(cut),'steps',.008,.024,'stone')
    P(road.difference(cut),'road',.037)
    part(OUTER,'东门外 · 接六和路')
    P(curb.intersection(cut),'steps',.008,.024,'stone')
    P(road.intersection(cut),'road',.037)
    part(SITE,'林荫大道与支路')
    P(pavements.buffer(.085,quad_segs=2),'stonePath',.012,.032)
    P(pavements,'path',.049)
    P(pads.buffer(.10,join_style=2),'stone',-.009,.059)
    P(pads,'walk',.052)
    part(SITE,'涌泉广场 · 铺地与分缝')
    P(plaza.buffer(.143,quad_segs=4),'steps',.00,.055,'stone')
    P(plaza,'piazza',.061)
    P(plaza.intersection(rect(-124,-7,50,5.02)),'paving',.064)
    with zone(1):
        # Two bearings of stone meet at the fountain. Pale strips on the
        # diagonally paved field run parallel to the hall steps.
        paved=plaza.intersection(rect(-62.47,6.16,43.29,58))
        centre=(6.25,35.63)
        clip=affinity.rotate(rect(-31.,4.2,43.5,67.),46.06,origin=centre)
        poolrim=affinity.rotate(rect(-1.481,27.899,13.981,43.361),.52,origin=centre)
        for k in range(2):
            region=(paved.intersection(clip)if k==0 else paved.difference(clip)).difference(poolrim)
            for axis in (0,1):
                for p in np.arange(-67.,49.,2.693 if axis==0 else 2.704):
                    x=p+centre[axis]
                    band=rect(x-.135,-63.,x+.135,125.)if axis==0 else rect(-80.,x-.137,105.,x+.137)
                    if not k:band=affinity.rotate(band,46.06,origin=centre)
                    if region.intersects(band):P(region.intersection(band),'darkPave',.064+axis*.001)
        P(poolrim.boundary.buffer(.049,join_style=2),'stone',.069)
        for u,v in [(-38.39,19.56),(-46.7,25.93),(35.22,29.73),(30.82,46.74),(-11.18,44.11),(-8.2,17.52),(41.72,40.93)]:
            slab(u,v,.071,.46,.59,'gun')
            for i in range(6):slab(u,v+(i-2.5)*.09,.073,.402,.043,'iron')
        for y in [17,35,50,62,85,107,125,145,165]:
            x=56 if y>=75 else 111.17
            if y in (62,145):continue
            cyl(x,y,.036,.048,.34,'gun',16)
            for i in np.arange(-2,3):slab(x,y+.091*i,.049,.41,.036,'charcoal')
    # Original planted islands, with a low stone curb.
    for i in [544751765,544751767,544743340,544743351,544743355,544743342]:
        p=way(i)
        if i==544743355:p=p.difference(buildings)
        P(p.buffer(.18),'limestone',.016,.142)
        P(p,'turf',.158,.016)
    for i in (533159463,533159464,544743341,533159462,544743352):
        p=way(i).intersection(free.buffer(.06))
        P(p,'turf',.012)
    part(SITE,'综合楼北侧附楼与车棚')
    for i in [544751760,544751761,544751762,544751763,544751764]:
        p=way(i);u,v,X,Y=p.bounds
        if i in [544751438,544751440,544751762]:
            length=X-u;th=degrees(atan2(.009*length,length)) if i!=544751440 else .1
            with local(p.centroid.x,p.centroid.y,th):
                d=5.48 if i==544751438 else 3.44
                b(0,0,.079,length,d,.147,'concrete')
                for xx in np.linspace(-length/2+.23,length/2-.23,ceil(length/4.47)+1):
                    b(xx,0,1.53,.16,.19,3.01,'darkmetal')
                    for s in [-1,1]:rod((xx,0,1.69),(xx,d*.43*s,2.68),.047,'gun',6)
                for j in range(8):
                    a,b1=pi*j/8,pi*(j+1)/8
                    def roof(t,x):return (x,d*.514*cos(t),2.49+.632*sin(t))
                    Q(roof(a,-length/2),roof(b1,-length/2),roof(b1,length/2),roof(a,length/2),'canopyF')
        else:
            P(p,'brickP',.021,3.52);P(p.buffer(.28,join_style=2),'limestone',3.532,.29)
            P(p,'flat',3.831)
            for x in np.arange(u+1.89,X-.8,3.52):
                strip(x,v-.14,1.71,2.31,1.68,'glassTint')


def boundary(path,material='brickD',mode=0):
    for p,q in pairwise(path):
        with segment(p,q):
            l=dist(p,q)
            b(l*.5,0,.214,l,.39,.421,'stone' if mode else material)
            b(l*.5,0,.454,l,.485,.104,'limestone')
            if mode:
                b(l/2,0,1.121,l,.206,1.368,material)
                b(l/2,0,1.836,l,.35,.143,'stoneCap')
            else:
                for z in [.62,1.63,1.924]:b(l/2,0,z,l,.07,.079,'darkmetal')
                with zone(1):
                    for u in np.arange(.093,l,.202):
                        b(u,0,1.293,.034,.042,1.611,'iron')
            for u in np.linspace(0,l,ceil(l/(5.1 if not mode else 7.54))+1):
                b(u,0,.99,.492,.505,1.978,material)
                b(u,0,2.01,.64,.662,.153,'limestone')
                b(u,0,2.136,.45,.448,.104,'stone')
def lamp(x,y,h=4.19,style=0,ang=0):
    with local(x,y,ang):
        cyl(0,0,.023,.159,.249,'stone',8)
        cyl(0,0,.147,.89,.132,'darkmetal',9,.101)
        cyl(0,0,.84,h,.093,'darkmetal' if style!=2 else 'silver',10,.056)
        if not style:
            cyl(0,0,h-.021,h+.122,.11,'darkmetal',10,.19)
            cyl(0,0,h+.12,h+.449,.136,'light',10,.245)
            cyl(0,0,h+.447,h+.532,.316,'darkmetal',12,.177)
            cyl(0,0,h+.528,h+.684,.163,'darkmetal',12,.028)
            for a in [0,pi*.5,pi,pi*1.5]:rod((.154*cos(a),.154*sin(a),h+.1),(.252*cos(a),.252*sin(a),h+.454),.012,'iron',5)
        else:
            for s in ([-1,1] if style==1 else [1]):
                rod((0,0,h-.69),(s*(1.085*style),0,h+.13),.053,'gun' if style==1 else 'silver')
                b(s*(.48+1.085*style),0,h+.085,1.11,.42,.16,'gun')
                b(s*(.48+1.085*style),0,h-.01,1.03,.38,.038,'light')
def bench(x,y,a,short=False):
    with local(x,y,a):
        for xx in [-.8,.8]:
            b(xx,0,.24,.153,.56,.45,'stone')
            if not short:rod((xx,.23,.29),(xx,.35,.96),.038,'iron')
        for i in range(5):b(0,(i-2)*.131,.478,2.13,.116,.067,'timber')
        if not short:
            for i in range(3):b(0,.25+i*.018,.673+i*.124,2.13,.049,.104,'timber')
def props():
    part(SITE,'围墙 · 红砖与铁艺')
    boundary([(-134.18,3.56),(-16.,5.85)])
    boundary([(24.53,6.41),(215.1,9.985),(261.2,10.24),(278.51,11.16),(201.73,209.43)])
    boundary([(190.87,224.65),(181.86,232.17),(180.16,236.11),(62,235.3),(-134.1,231.10)],mode=1)
    boundary([(-134.2,231.1),(-134.2,218.3)],mode=1)
    boundary([(-134.22,212.94),(-134.22,156.33)],mode=1)
    boundary([(-134.22,148),(-134.26,24.5)],mode=1)
    boundary([(-134.26,18.4),(-134.26,3.6)],mode=1)
    part(SITE,'灯杆 · 座椅与导视',1)
    for x,y in [(-71,18.88),(-109.9,19.1),(-29.62,17.71),(29.12,16.3),(43,51.52),(114,17.04),(113.92,42.36),(-73,165.1),(-36.5,169.83),(4.71,169.91),(29.46,160.95),(76.4,156.66),(99.3,156.53),(59.68,192.14),(158.76,192.16),(-5.59,96.95),(26.92,97.72)]:
        lamp(x,y,4.85,1,89)
    for y in np.arange(73.3,147.71,17.95):lamp(59.79 if y<129 else 55.71,y,4.56,1)
    for x,y in [(-103.1,65),(-80.15,70.54),(-79.77,96.17),(-68.62,118.96),(-44.72,95.27),(-15.15,88.3),(28.46,83.61),(-112.69,90.13),(-85.65,150.4),(-57.21,178.56),(40.1,118.01),(39.99,79.82),(31.77,56.31),(-99.14,30.55)]:
        lamp(x,y,3.21)
    for x,y,q in [(-78.3,92,93),(-78.23,88.98,93),(-78.46,109.22,89),(-52.32,87.84,-155),(-100.2,70,105),(-72.3,74.64,100),(23.49,87.88,24),(-16.33,92.3,-23),(-51.2,181.8,-4),(16.54,181.68,4),(38.42,130.31,2),(12.3,62.81,180)]:
        bench(x,y,q)
    for x,y,q in [(41.35,59.52,18),(-86.39,150.33,2),(40.62,137.6,70),(-104.89,93.41,21)]:
        with local(x,y,q):
            for u in [-.64,.64]:b(u,0,1.09,.068,.099,2.09,'iron')
            b(0,0,1.71,1.9,.139,1.31,'copper')
            for v in range(3):
                strip(0,-.078,1.36+.33*v,1.6,.04,'stoneCap')
                strip(-.57,-.08,1.48+.33*v,.4,.088,'stoneCap')
    # Path edging, tactile strips and a few drains at the main entrance.
    for x,y,h in [(-8.06,7.62,.96),(-9.06,4.88,.73),(15.74,7.29,.8),(16.75,4.92,.72)]:
        cyl(x,y,.051,h,.08,'silver',12)
        for u in [.07,.13]:cyl(x,y,h-u,h-u+.021,.082,'seal',12)
    for u in [-13.32,17.64]:
        b(u,1.17,.086,.38,4.9,.052,'gun')
        for j in np.arange(-1.2,3.58,.112):b(u,j,.121,.34,.061,.021,'iron')

broadleaf=['cam0','cam0','cam1','cam1','cam2','cam2','platanus']
placed=[]
def hedge(path,pitch=1.48,h=1.04,typ='privet',z=.063):
    line=LineString(path)
    for ta in np.linspace(0,line.length,ceil(line.length/pitch)+1):
        p=line.interpolate(ta)
        a=line.interpolate(max(0,ta-.07));q=line.interpolate(min(line.length,ta+.07))
        plant(typ,p.x,p.y,h*rand.uniform(.93,1.065),pitch*1.81,z,angle=atan2(q.y-a.y,q.x-a.x))
def trees():
    part(TREES,'主树阵')
    rng=rand.Random(227);U=rng.uniform;C=rng.choice
    # Tree coordinates from OSM. Newer additions take priority over older, displaced points.
    rows=[];obst=buildings.buffer(.25).union(lake.buffer(-.25)).union(oval.buffer(-.27))
    for i,(p,t) in pts.items():
        if t.get('natural')!='tree' or not Point(*p).within(campus):continue
        x,y=p;h=U(8.6,13.1);w=h*U(.9,1.21);typ=C(broadleaf)
        if x<-34 and 47<y<126:
            h=U(9.28,15.53);w=h*U(.86,1.18)
            if -75<x<-46 and 77<y<121:
                h=U(5.8,9.3);w=h*U(.78,1.04);typ=C(['tree','cherry','cam2','oak'])
        if 51<x<65.2 and 61<y<161:
            h=U(10.5,14.62);w=U(8.44,12.48);typ=C(['cam1','cam0','platanus'])
        if 9<y<24 and -24<x<24:typ='cam1';h=12.69;w=10.3
        if x<0 and y>217:h=U(6.75,8.16);w=h*.91
        if x>-25 and x<31 and 80<y<100:
            h=U(8.7,12.76);w=h*.77;typ=C(['cam1','cam2','platanus','tree'])
        reason=''
        if -107<x<-89 and 87<y<106:w=min(w,7.72)
        # The southeast theatre vestibule overlaps two old point symbols.
        # Keep these woody stems on the outside of the stair; record the adjustment in the verification file.
        px,py=x,y
        if abs(x+97.8)<.15 and abs(y-96)<.2:x,y=-101.86,93.21
        if abs(x+92.7)<.21 and abs(y-93.9)<.23:x,y=-90.29,95.78
        if -14.82<x<2.2 and 174<y<186:w=min(w,7.01)
        if -67<x<-54 and 98<y<120:h=min(h,2.96);w=min(w,3.51);typ='cherry'
        if -78.9<x<-47.1 and 97.5<y<121.66:
            if y<117.5 or x>-62:
                w=min(w,3.56);h=min(h,3.63)
                if typ!='cherry':typ='cam2'
            if abs(x+65.974)<.2 or abs(x+60.851)<.2:typ='cherry';h=4.1;w=3.97
            if abs(x+56.507)<.2 or abs(x+51.778)<.2:typ='cherry';h=4.71;w=4.39
        if abs(x+62.17)<.17 and abs(y-82.31)<.21:h=5.36;w=4.17;typ='cam2'
        # These trunk coordinates are retained. The staked trees in front of the
        # pool are about half as tall as the pool elevation in the VR.
        if i==5265636854:typ='orange';h=5.64;w=4.65
        if i==5265636852:typ='cam2';h=5.22;w=4.19
        if i==5265601923:typ='cherry';h=5.28;w=4.13
        if i==5265601924:typ='cherry';h=5.734;w=4.68
        if i==5265601925:typ='cherry';h=4.136;w=3.875
        if i==5265601940:h=6.451;w=4.19
        if i==5265601935:typ='cherry';h=4.613;w=4.64
        if i==5265601934:h=6.51;w=5.63
        if obst.contains(Point(*p)):reason='建筑或运动场、水面'
        elif road.buffer(-.4).contains(Point(*p)) or pavements.buffer(-.2).contains(Point(*p)):
            b(x,y,.077,1.19,1.18,.062,'stone')
            slab(x,y,.112,1.02,1.01,'soil')
            for s in [-.41,-.32,.32,.41]:b(x+s,y,.122,.049,1.031,.03,'gun')
        elif any(hypot(X-x,Y-y)<2.09 for X,Y in placed):reason='近邻重合'
        elif -69<x<-59 and y<86.3 and y>76:typ='cam2';h=5.186;w=3.628
        elif i==5265635820:h=7.88;w=5.74
        elif 23.65<x<32.54 and 118.5<y<127.36:reason='钟台'
        if i==5265636899:h=6.4;w=4.319
        rows.append([i,round(x,3),round(y,3),typ if not reason else None,reason or ('门斗台阶让位' if (px,py)!=(x,y) else '')])
        if reason:continue
        plant(typ,x,y,h,w)
        placed.append((x,y))
    (ROOT/'work/tree_validation.json').write_text(json.dumps(rows,ensure_ascii=False,indent=1),'utf8')
    print('Mapped trees',len(placed),'of',len(rows))
    for x,y,h,w,typ in [
        (-11.67,55.62,15.86,13.18,'cam0'),(-16.73,56.32,10.56,8.18,'tree'),
        (-7.81,56.3,9.93,7.61,'cam1'),(12.3,56.3,8.22,7.68,'cam2'),
        (22.48,55.27,14.81,14.52,'cam0'),(26.82,55.41,10.49,9.57,'cam1'),
        (31.5,57.71,11.6,10.6,'cam2'),(22.64,59.9,11.8,13.9,'tree'),
        (39.21,64.35,14.44,12.41,'cam2'),(44.81,68.21,12.57,12.14,'cam0'),
        (-21.7,14.6,11.44,10.64,'cam0'),(-19.31,15.2,7.5,8.51,'tree'),
        (21.17,15.94,7.91,7.44,'cam2'),(20.61,11.98,9.6,8.44,'cam0'),
        (-24.73,9.58,9.68,10.39,'cam0'),(32.81,7.21,10.51,9.7,'cam1'),
        (-35.24,9.52,12.5,9.81,'platanus'),(-60.7,19.73,12.63,10.66,'cam1'),
        (-57.26,20.24,10.25,9.72,'oak'),(-69.5,26.89,10.8,7.51,'conifer'),
        (-16.41,62.27,6.43,5.39,'cam2'),(-71.3,219.7,9.75,9.12,'cam0'),
        (-76.01,56.18,14.21,14.35,'cam1'),(-68.12,54.91,13.01,9.84,'cam0'),
        (-73.91,63.14,11.9,11.38,'cam2'),(-52.65,73.24,8.05,5.55,'tree'),
        (-53.97,70.57,8.43,7.2,'cam0'),
        (-86.6,83.3,13.74,13.51,'oak'),(-105.62,67.4,13.87,14,'tree'),
        (-75.61,88.78,6.15,5.01,'willow'),(-48.81,92.86,6.28,4.21,'cam2'),
        (-69.181,85.12,7.53,4.27,'willow'),(-56.6,90.41,9.71,7.31,'willow'),
        (-52.08,96.46,8.51,6.75,'willow'),(-70.692,115.627,4.79,3.61,'cherry'),
        (-58.12,114.45,3.61,3.267,'cherry'),(-71.634,109.986,6.971,4.516,'cam2'),
        (-78.95,104.88,4.73,4.59,'orange'),(-79.56,108.18,6.5,4.41,'cam1'),
        (-83.11,111.97,7.9,4.83,'cam1'),(-75.23,114.23,5.06,4.87,'cam0'),
        (-78.75,96.4,4.12,4.1,'cherry'),(-47.42,86.42,10.66,11.5,'cam0'),
        (-47.56,81.2,10.71,8.41,'cam1'),(-72.89,76.4,7.02,6.41,'cam2'),
        (-13.51,125.4,6.61,7.66,'cam0'),(19.14,132.06,5.59,5.88,'bamboo'),
        (18.1,132.23,5.4,6.98,'bamboo'),(22.01,132.41,5.96,6.35,'bamboo'),
        (21.14,133.99,5.75,6.33,'bamboo'),(8.17,118.4,5.82,6.33,'tree'),
        (-2.27,118.83,4.79,4.85,'cam0'),(-123.21,151.12,7.88,6.72,'cam1')
    ]:
        if x in (-13.51,8.17,-123.21):continue
        plant(typ,x,y,h,w)
        placed.append((x,y))
    # Additional overstorey following the green belts visible on campus photographs.
    def fill(region,n,space,H,styles,mask=free):
        region=region.intersection(mask)
        if region.is_empty:return
        x,y,X,Y=region.bounds
        sh.prepare(region)
        for _ in range(n*20):
            if n<=0:break
            u=U(x,X);v=U(y,Y)
            if -80.2<u<-45.01 and (67.<v<122.2):continue
            if -14.5<u<-3.1 and 170<v<185:continue
            if -109<u<-89 and 88<v<108:continue
            if not sh.contains_xy(region,u,v) or any(hypot(xx-u,yy-v)<space for xx,yy in placed):continue
            h=U(*H);typ=C(styles)
            width=h*U(.85,1.29)
            # Keep the seed and sampling grid fixed. This generated crown hid the
            # eastern door and brick pier, both visible across the track in 2025.
            if typ=='cam1' and abs(u-177.3825)<.002 and abs(v-191.8983)<.002:
                plant(typ,182.288,190.975,9.7,6.8)
            elif abs(u-211.4066)<.002 and abs(v-36.002)<.002:
                # Keep the timing cantilever clear, trunk close to the fence as in 2024.
                plant(typ,216.196,38.941,8.829,7.51)
            else:
                plant(typ,u,v,h,width)
            placed.append((u,v));n-=1
    fill(rect(-133,4.21,-24.81,14.21),45,4.78,(9.1,14.52),broadleaf)
    fill(rect(25.88,6.27,215,12.4),34,5.19,(9.43,13.6),broadleaf)
    fill(rect(215,11.4,277,147),55,4.81,(11,17.51),broadleaf+['conifer','platanus','orange'])
    fill(rect(177.04,144.68,225,235),26,5.14,(10.45,16.84),broadleaf)
    fill(rect(-131.61,48,-36.67,125),45,5.95,(9.92,15.65),broadleaf+['oak','tree'])
    fill(rect(-18.88,139.95,61.5,210.21),25,4.98,(7.8,12.79),broadleaf)
    fill(rect(-132.51,146.48,-24.9,228.11),20,4.92,(7.4,12.47),broadleaf)
    fill(rect(38.4,57.3,67.31,151.9),19,4.75,(7.5,12.78),broadleaf)
    fill(rect(114,16,151.6,42.71),7,4.5,(6.93,10.48),broadleaf)
    fill(rect(182.15,12.6,214.51,41.78),8,3.52,(8.48,10.45),broadleaf)
    fill(rect(-132,18,-111,52),7,4.52,(9.3,12.46),broadleaf)
    part(TREES,'林下种植与花境')
    for i in [544751765,544751767]:
        p=way(i).buffer(-.464)
        hedge(list(p.exterior.coords),1.01,.67,'privet',.143)
        for j in range(20):
            q=p.exterior.interpolate(U(0,p.length))
            plant(C(['redtip','boxwood','shrub']),q.x+U(-.71,.76),q.y+U(-.43,.53),U(.69,1.22),U(1.06,2.59),.14)
    hedge([(-14.9,116.4),(-4.8,116.4),(1.19,116.26)],1.24,.912,'privet',.148)
    hedge([(-14.9,117.2),(1.08,117.2)],1.18,.975,'privet',.14)
    hedge([(15.87,130.26),(22.37,130.04)],1.31,.77,'boxwood',.146)
    hedge([(5.95,80.35),(29.13,80.64)],1.62,.97,'privet')
    hedge([(-19.63,86.37),(-19.31,91.64)],1.29,.91)
    for side in [[(-131.92,5.36),(-23.31,7.3)],[(26.18,7.83),(136.04,9.79)],[(261.9,12.09),(273.4,12.25),(200.52,202.46)]]:
        hedge(side,2.27,1.51,'hedge')
    hedge([(-37,19.59),(-43.7,24.68),(-62.23,23.92),(-103,23.26)],1.79,1.3,'boxwood')
    hedge([(26.14,51.81),(21,52),(15,52.54),(13.24,53.15)],1.25,1.16,'privet')
    hedge([(-11.2,52.07),(-17.1,52.3),(-17.02,56.38)],1.45,1.11,'redtip')
    for i in range(36):
        x=U(-16.33,30.67);y=U(53.71,60.62)
        if -11<x<14:y=U(56,60.99)
        plant(C(['shrub','twig','boxwood','redtip','privet']),x,y,U(1.62,3.88),U(2.93,5.11),.11)
    # Low growth keeps the five documented viewpoints and the two approaches clear.
    from jade import shore_beds
    shore_beds()
    # Irregular clumps in lawn areas. One core brush, smaller ornamental edge plants.
    sh.prepare(free)
    for i in range(1050):
        x=U(-131.8,229);y=U(6.3,229.7)
        if not sh.contains_xy(free,x,y):continue
        ht=U(.66,2.03)
        for j in range(rng.randrange(2,5)):
            u=x+U(-2.79,2.79);v=y+U(-2.21,2.21)
            if not sh.contains_xy(free,u,v) or (-80.3<u<-45.4 and 64.41<v<120.9):continue
            typ=C(['shrub','hedge','boxwood','boxwood','redtip','twig','privet','boxwood'])
            ph,pw=ht*U(.65,1.16),ht*U(1.6,3.1)
            if 97.24<u<106.75 and 168.43<v<178.12:
                # Leave the approach to the south end wall open. Keep the sequence
                # of seeds while moving the eight generated shrubs to a planted edge.
                slot=sum(1 for t in PLANTS if t[-1]==TREES and abs(t[1]-97.857)<.0001)
                plant(typ,97.857,169.036+slot*1.07,min(.72,ph*.513),min(1.19,pw*.45),.224)
            else:
                plant(typ,u,v,ph,pw,.03)
    for j in range(41):
        x=16.33+j*.194
        plant('flowers',x,129.92+U(-.19,.19),U(.19,.42),U(.49,.88),.15)
    for j in range(45):
        x=-13.67+.32*j
        plant('grass',x,118.91+U(-1,1),U(.22,.49),U(.51,.95),.16)

    # Inferred from the east skyline against Heqin's window grids, not survey data.
    # Retain the original trees' positions and seeds across all season variants.
    sizes={76339003:(25.7,15.8),91573729:(29.9,15.4),12892200:(23.6,14.4),
           211801376:(21.35,12.6),84854611:(18.85,12.8)}
    for t in PLANTS:
        if t[7] in sizes and 180<t[1]<202 and 183<t[2]<210:
            assert t[0].startswith('cam')
            t[4],t[5]=sizes.pop(t[7])
    assert not sizes, sizes
