"""Separate western campus, surrounding streets, OSM buildings, river and terrain."""
from architecture import *
from sitework import way,ways,ring,west,campus,soft,hedge,boundary,broadleaf,lamp,affinity,WEST,OUTER,CITY,VISTA
from shapely.geometry import shape
R=rand.Random(5997); U=R.uniform; C=R.choice
def edges(p):
    q=orient(p)
    for a,t in pairwise(q.exterior.coords):
        length=dist(a,t)
        if length>.07:yield a,t,length
def western():
    part(WEST,'西区 · 道路和植被')
    P(west,'grass',-.35,.333,'stone')
    roads=[];blks=[]
    for i,(g,t) in ways.items():
        if 544755042<=i<=544755099:
            if 'building' in t:blks.append(g)
            if 'highway' in t:
                curve=LineString(ring(g))
                roads.append(curve.buffer(2.39,quad_segs=5))
    hard=soft(unary_union(roads+[rect(-213.31,3.03,-195.05,20.25),rect(-231,37.65,-178.8,74.9),rect(-182,132.3,-144,151.2),rect(-187.52,44.41,-167.4,87),rect(-148.8,32.54,-140.79,75.02)]),.72).intersection(west)
    P(hard.buffer(.15),'stone',-.08,.105)
    P(hard,'paving',.03)
    P(way(544755046),'field2',-.030,.044)
    P(way(544755047),'run',-.032,.049)
    with local(-198.24,206.43,.48):
        for k in range(10):slab((k-4.5)*6.3,0,.022,6.3,39.46,'field' if k%2 else 'field2')
        ribbon([(-31.5,-19.65),(31.5,-19.65),(31.5,19.65),(-31.5,19.65)],.107,.036,'white',True)
        ln(0,-19.66,0,19.66,.12,.035,'white')
        ribbon(arc(0,0,6.21),.107,.036,'white')
        for s in [-1,1]:
            ribbon([(31.5*s,-10),(21.5*s,-10),(21.5*s,10),(31.5*s,10)],.107,.036,'white')
            ribbon([(31.5*s,-4.53),(27.5*s,-4.53),(27.5*s,4.53),(31.5*s,4.53)],.107,.036,'white')
            pipe([(s*31.52,-2.62,.03),(s*31.52,-2.62,2.03),(s*31.52,2.62,2.03),(s*31.52,2.62,.03)],.062,'white')
            for x in np.linspace(-33,33,19):
                cyl(x,22.3*s,0,4.7,.043,'iron',6)
    cyl(-205.66,27.16,0,.27,7.22,'limestone',40)
    cyl(-205.66,27.16,.2,.3,6.96,'turf',40)
    hedge(arc(-205.66,27.16,6.36),1.45,.56,'privet',.28)
    for x,y in [(-196.58,8.81),(-211.12,8.82)]:
        b(x,y,1.27,.9,1.03,2.66,'pier');b(x,y,2.57,1.19,1.42,.29,'limestone')
    for x in np.arange(-210.8,-201.22,.17):b(x,8.8,1.03,.041,.104,2.05,'iron')
    b(-206.1,8.8,1.95,9.45,.143,.071,'iron')
    boundary([(-195,3.84),(-134.25,3.58)])
    boundary([(-212.89,3.81),(-230.09,3.91),(-232.06,229.79),(-134.23,231.14)],'pier',1)
    counts={42:3,43:4,45:4,53:2,54:2,55:3,58:4,60:4,62:2,64:1,66:3,68:1,70:2,90:1,92:1}
    for j,n in counts.items():
        g=way(544755000+j)
        part(WEST,'西区 · %02d'%j)
        floor=5.67 if j in [54,53] else 3.67
        h=n*floor+.22
        P(g,'limestone',-.022,h)
        P(g.buffer(.34,join_style=2),'plaster',h-.36,.37)
        P(g,'flat',h+.016)
        P(g.buffer(.039,join_style=2).difference(g.buffer(-.31,join_style=2)),'limestone',h+.011,.48)
        for a,t,d in edges(g):
            if d<3:continue
            with segment(a,t):
                count=ceil(d/5.91);dw=(d-.62)/count
                for k in range(n):
                    if j in (53,54) and k==0:continue
                    f=floor*k
                    if j not in [43,45,90,92]:
                        b(d/2,-.052,f+.78,d+.16,.14,.19,'plaster')
                        b(d/2,-.112,f+floor-.66,d+.19,.23,.21,'stoneCap')
                    for m in range(count):
                        if k==0 and m==count//2 and d>12:
                            doubleDoor(.31+(m+.5)*dw,-.02,.04,dw*.81,2.93,4)
                        else:
                            w=dw*(.74 if j in (43,45,90,92) else .947)
                            win(.31+(m+.5)*dw,-.01,f+floor*.25,w,floor*.54,3 if w>2.5 else 2,C(['glassTint','glass','teal']),frame='gun',sill=False,th=.073)
        x,y=g.centroid.coords[0]
        if j in (53,54):
            a,c,t,v=g.bounds
            with local(x,y,90):
                hip(0,0,v-c+1.21,t-a+1.21,h+.71,1.62,'canopyF',caps=False)
                for r in np.arange((c-v)*.5+1,(v-c)*.5,.8):
                    pipe([(r,(a-t)*.5-.6,h+.74),(r,0,h+2.36),(r,(t-a)*.5+.6,h+.74)],.04,'zinc')
        elif j in (43,45):
            flat(x,y,8.42,6.55,h+1.54,'plaster',.39,True)
            b(x,y,h+.71,8.32,6.53,1.51,'limestone')
        elif g.area>144:
            for k in range(9):
                a,c,t,v=g.bounds;u=U(a,t);v=U(c,v)
                if g.buffer(-1.93).contains(Point(u,v)):
                    b(u,v,h+.55,2,2.4,1.06,'ac')
                    cyl(u,v,h+1.08,h+1.14,.66,'gun',10)
    part(WEST,'西区 · 风雨场地及小球场')
    with local(-174.41,108.09,.3):
        slab(0,0,.06,17.74,32.31,'courtR')
        ribbon([(-6.44,-12.25),(6.44,-12.25),(6.44,12.25),(-6.44,12.25)],.097,.067,'white',True)
        ln(-6.44,0,6.44,0,.097,.067,'white')
        ribbon(arc(0,0,2.04),.095,.077,'white')
        for s in [-1,1]:
            for x in [-7.38,7.38]:cyl(x,13*s,0,5.56,.091,'white',7)
        for i in range(16):
            def p(k,y):return (-8+k,y,5.28+sin(k*pi/16)*1.71)
            Q(p(i,-3.4),p(i+1,-3.4),p(i+1,13.62),p(i,13.62),'blueWall')
        for x in [-7.38,7.38]:cyl(x,-2.88,0,5.56,.091,'white',7)
    exclude=unary_union(blks+[way(544755046),way(544755047),hard,rect(-184,90,-150,128)]).buffer(1.16)
    for x in np.arange(-229,-134,4.9):
        for y in np.arange(6,221,5.54):
            a,c=x+U(-1.84,1.72),y+U(-1.82,1.86)
            if U(0,1)<.54 and west.contains(Point(a,c)) and not exclude.contains(Point(a,c)):
                ht=U(7.43,13.64);plant(C(broadleaf),a,c,ht,ht*U(.77,1.24),z=-.012)
    for x in [-211.5,-190.1,-174.3,-155.4,-137.2]:
        plant(C(broadleaf),x,6,10.33,U(8.5,11.3))

def hatch(x,y,L,W,a=0,pitch=2.43,z=.057):
    with local(x,y,a):
        for d in [1,-1]:
            for u in np.arange(-L/2-W*.5+.12,L/2+W*.5,pitch):
                xx=max(u-W/2,-L/2);xx1=min(u+W/2,L/2)
                if xx1>xx:ln(xx,d*(xx-u),xx1,d*(xx1-u),.122,z,'yellow')
        ribbon([(-L/2,-W/2),(L/2,-W/2),(L/2,W/2),(-L/2,W/2)],.2,z,'yellow',True)
def car(x,y,a,z=0):
    mi=C(['plaster','white','stone','silver','citylite','glass3','darkmetal','cityDark','silver','banner'])
    suv=U(0,1)<.36; h=1.63 if suv else 1.45
    with local(x,y,a,z):
        # tapered body, windscreen and roof
        def shell(rings,m):
            v=[];f=[]
            for k,(x0,x1,w,Z) in enumerate(rings):
                r=.27;w=w*.5
                v.extend([(x0+r,-w,Z),(x1-r,-w,Z),(x1,-w*.67,Z),(x1,w*.67,Z),(x1-r,w,Z),(x0+r,w,Z),(x0,w*.67,Z),(x0,-w*.67,Z)])
                if not k:continue
                for j in range(8):
                    t=(k-1)*8;g=t+(j+1)%8
                    f.append((t+j,g,g+8,t+j+8))
            for i in range(1,7):f.append((k*8,k*8+i,k*8+i+1))
            mesh(v,f,m)
        shell([(-2.18,2.26,1.63,.23),(-2.29,2.36,1.87,.65),(-2.26,2.19,1.83,.862)],mi)
        back=-2.13 if suv else -1.75
        shell([(back,1.29,1.81,.855),(back+.41,.51,1.48,h-.09)],'glass3')
        shell([(back+.41,.51,1.49,h-.091),(back+.57,.36,1.23,h)],mi)
        for s in [-1,1]:
            for u in [-1.47,1.43]:
                rod((u,.73*s,.312),(u,.96*s,.312),.314,'inside',12,caps=True)
                rod((u,.96*s,.312),(u,.967*s,.312),.189,'zinc',10,caps=True)
            rod((-.46,.907*s,.86),(-.46,.746*s,h-.07),.05,mi,5)
            b(2.29,.62*s,.69,.129,.361,.138,'light')
            b(-2.27,.6*s,.74,.122,.42,.118,'seal')
            b(.76,1.02*s,.95,.19,.24,.1,mi)
        b(2.36,0,.535,.068,.98,.217,'inside')
        b(-2.288,0,.613,.04,.53,.136,'blueWall')

def street():
    part(OUTER,'东信大道 · 车道与绿化带')
    with local(0,-15.87,.838):
        b(0,0,-.13,1010,39.11,.176,'concrete')
        slab(0,0,-.032,1010,16.47,'cityroad')
        for s in [-1,1]:
            slab(0,.107*s,-.023,960,.115,'yellow')
            slab(0,7.848*s,-.017,970,.139,'white')
            for i in np.arange(-480,482,10.5):
                if abs(i-3)<23 or abs(i+38)<7:continue
                slab(i,3.93*s,-.019,4.89,.116,'white')
            slab(0,11.42*s,-.012,994,4.11,'road')
            for u in np.arange(-430,470,31.7):
                if -44<u<32 or abs(u+195)<25 or abs(u-333)<27:continue
                lamp(u,9.16*s,9.64,2,-s*90)
            for u,v in [(-441,-312),(-291,-221),(-183,-51),(28,301),(378,494)]:
                p=rect(u,8.22*s,v,10.08*s)
                P(p,'concrete',-.19,.253)
                q=p.buffer(-.17)
                P(q,'turf',.063,.037)
                for x in np.arange(u+2,v,8.21):
                    plant(C(broadleaf),x,9.1*s,U(8.83,13.34),U(7.12,11.73),.09)
                if v>-222 and u<302:hedge([(u+.5,9.11*s),(v-.5,9.08*s)],2.84,1.41,'hedge',.1)
            if s>0:
                for x in np.arange(-223,276,9.63):
                    if abs(x-4)<23 or abs(x+204)<14:continue
                    plant(C(['platanus','cam1','cam2']),x,U(14.52,16.31),U(9.24,15.81),U(7.58,12.46))
        u=rect(-292,13.44,318,20.22)
        v=rect(-20,8.19,26.08,23.21)
        P(u.union(v),'paving',-.13,.162)
        for y in np.arange(12.28,22.46,1.24):slab(3.11,y,.036,42.92,.016,'stonePath')
        for x in np.arange(-18.06,25.71,1.22):slab(x,16.5,.037,.016,14.15,'stonePath')
        for x in [-34.52,317]:
            for y in np.arange(-7.61,8,.89):slab(x,y,-.016,4.04,.49,'white')
        hatch(2.77,1,35.2,13.73,pitch=3.28,z=-.012)
        # Vehicles kept outside the main sightline.
        with zone(1,'街景'):
            for row in [-5.91,-1.88,1.92,5.94]:
                for x in np.arange(-354,406,70):
                    x=x+U(-26,26)
                    if abs(x-3)<35 or abs(x+33)<7:continue
                    car(x,row,0 if row<0 else 180,-.023)
    part(OUTER,'六和路 · 林荫道')
    with local(345.9,-6.81,113.37):
        b(276,0,-.21,534,45,.22,'paving')
        b(274,0,-.09,517,10,.24,'curtain')
        slab(274,0,.044,517,9.82,'grass')
        for s in [-1,1]:
            slab(272,s*9.71,-.091,524,9.72,'cityroad')
            for yy in [5.44,13.99]:slab(272,yy*s,-.088,523,.17,'white')
            for x in np.arange(18,535,9.02):
                slab(x,9.72*s,-.082,4.49,.15,'white')
                if abs(x-232)<21:continue
                plant(C(broadleaf),x,4.02*s,U(7.4,11.72),U(5.31,9.84),.044)
                plant(C(broadleaf),x,16.93*s,U(8.5,14.24),U(8,11.82),-.06)
            with zone(1):
                for x in np.arange(31,535,30.13):lamp(x,15.82*s,9.38,2,-s*90)
                for x in np.arange(31,535,49.65):car(x+U(-16,18),s*C([7.65,11.83]),0 if s<0 else 180,-.09)
        b(231,0,.035,16.1,35.33,.115,'cityroad')
        for x in [218,244]:
            for y in np.arange(-14.12,14.57,.88):slab(x,y,.102,4.25,.48,'white')
    part(OUTER,'东侧绿地')
    g=Polygon([(279,11),(316.32,-.59),(316,10.25),(208.03,266.42),(182.23,237.13),(201.73,209.43)])
    P(g,'turf',-.36,.343)
    path=LineString([(283.2,16.5),(285.8,26.9),(277.5,43.1),(276.2,60.11),(263,76.15),(255,80),(249.78,102),(237.15,129),(237.7,144.32),(223.27,165),(218.11,187.3),(201.82,216.7)])
    P(path.buffer(1.19),'path',.017)
    P(Polygon([(190.55,224.98),(201.75,208.3),(241.72,193.1),(236.37,208.89)]),'paving',.032)
    for i in range(218):
        x=U(188,318);y=U(8,232)
        if g.contains(Point(x,y)) and path.distance(Point(x,y))>1.64 and abs(.37*(x-201)+(y-214))>5.6:
            plant(C(['conifer','orange','platanus']+broadleaf),x,y,U(6.64,18.82),U(6.31,12.17),-.013)
    for x in np.arange(263,204,-2.37):
        y=55.11+(263-x)*2.54
        plant(C(['privet','redtip','boxwood']),x,y,U(.8,2.09),U(3.1,6.18),.032)
    part(OUTER,'北侧界外街巷')
    for h,w in [(509220133,12),(509220134,12),(356767462,8),(356767463,8),(544761187,6),(544755074,5)]:
        P(way(h).buffer(w/2),'road',-.084)
    ribbon([(-302,236.8),(-130,236.52),(-103,238.42),(195.65,243.43)],7.9,-.079,'road')
    for x in np.arange(-286.6,186,7.11):
        if -128<x<-25:continue
        for y in (234.7,248.24):
            if x<-150 and y>240:continue
            plant(C(broadleaf),x,y+.014*x,U(8,14),U(7.2,11.71),-.12)

def twins():
    from northern_edge import glass_towers
    part(CITY,'北岸 · 双塔与连廊')
    glass_towers(ways)
def cityblock(p,h,theme,near,levels=None):
    if p.is_empty or not p.is_valid:return
    clr,glass,glaze2=theme
    P(p,clr,-.45,h+.45)
    if not near:
        P(p,'city2',h+.035)
        if p.area<175:return
        x,y=p.representative_point().coords[0]
        if p.area>240:
            w=U(3.1,6.88)
            b(x,y,h+.96,w,w*.73,1.96,'city')
            b(x,y,h+2.01,w+.55,w*.73+.62,.22,'city2')
            if p.area>730:
                for u in range(3):
                    b(x+u*2.36,y+6,h+.77,1.71,2.01,1.5,'city3')
    else:
        P(p.buffer(.21,join_style=2),'city3',h-.42,.47)
        P(p,'city2',h+.071)
        P(p.buffer(.078,join_style=2).difference(p.buffer(-.26,join_style=2)),'city',h+.08,.55)
        for k in range(int(min(p.area/110,18))):
            a,c,t,v=p.bounds;u=U(a,t);v=U(c,v)
            if p.buffer(-2.38).contains(Point(u,v)):
                b(u,v,h+.86,3.4,3.97,1.64,'city')
                b(u,v,h+1.68,3.8,4.31,.16,'urban')
    n=levels or max(1,round(h/3.51));f=h/n
    pitch=3.56 if near else 7.41
    for a,q,d in edges(p):
        if d<2.17:continue
        with segment(a,q):
            if not near:
                if h<8:continue
                for i in range(n):
                    strip(d/2,-.02,f*(i+.5),d*.87,f*.54,glass if i%2 else glaze2)
                if d>9 and h>15:
                    for xx in np.arange(4.6,d,pitch*.6):strip(xx,-.041,h/2,1.14,h,clr)
                continue
            count=ceil(d/pitch)
            w=d/count
            for i in range(n):
                if d>6.3:
                    strip(d/2,-.018,f*(i+.536),d-.54,f*.627,glass)
                if d>=8.7 and i and i%3==0:
                    b(d/2,-.083,i*f,d,.316,.204,'city3')
                for j in range(count):
                    x=(j+.5)*w
                    strip(x,-.086,f*(i+.536),w*.756,f*.616,C([glass,glaze2,glass,glaze2,'cityglass']))
                    if j and d>7.5 and i==0:
                        b(x-w*.5,-.114,h*.5,w*(.156 if j%3 else .279),.342,h,'city2' if j%3 else clr)
                    if near>1:
                        strip(x,-.118,f*(i+.531),.139,f*.634,'ac')
                        if i%4 and j%2==1:
                            b(x,-.216,i*f+.56,w*.84,.582,.28,'city3')

def city():
    j=json.loads((ROOT/'assets/environment.json').read_text('utf8'))
    k=json.loads((ROOT/'assets/region.json').read_text('utf8'))
    part(CITY,'街坊 · 基底')
    blocks=campus.union(west)
    from northern_edge import podium,riverfront,FAR
    twins()
    nearby=[];seen=[]
    for i,(g,t) in ways.items():
        if 'building' not in t or (campus.contains(g.centroid) or west.contains(g.centroid)):continue
        if blocks.distance(g)>172 or g.area<75:continue
        nearby.append(g);seen.append(g.centroid)
        if i in (626573869,626573870):continue
        apart=t['building']=='apartments';x,y=g.centroid.coords[0]
        levels={544761193:18,544761192:4,626573871:5,626630206:4,545008820:29,545008821:29,545008826:28,544761188:25,626573868:13,626630207:4,544761232:2,544761233:1}.get(i)
        height=float(t.get('height',16 if apart else 9))
        if levels:h=levels*(3.06 if apart else 3.96)
        elif height>=70:h=height*.95
        else:h=height
        if i in [544761193,626630206,626630207,544761188]:theme=('blueLite','blueWall','cityglass')
        elif apart:theme=('city','citywin','cityglass')
        else:theme=('city3','citylite','citywin')
        part(CITY,('居住建筑' if apart else '公共建筑')+' · '+str(i))
        if i==626573871:theme=('cityDark','cityglass','citywin')
        if i in (626630206,626630207):theme=('cityDark','cityglass','citywin')
        cityblock(g,h,theme,2 if blocks.distance(g)<105 else 1,levels)
        podium(i,g,h)
        if i in [545008820,545008821,544761193]:
            for a,q,d in edges(g):
                if d>4.13:
                    with segment(a,q):
                        for xx in np.linspace(.2,d-.2,ceil(d/5.6)):
                            b(xx,-.39,h/2+.94,.53,.69,h+1.8,'city3')
                        for z in np.arange(4.,h,6.09):
                            b(d*.5,-.28,z,d,.66,.38,'blueLite' if i==544761193 else 'city')
        if i==544761193:
            b(112,-82,h+2,39.8,8.5,4,'blueWall')
            b(112,-82,h+4.12,40.25,9.07,.33,'silver')
    near=unary_union(nearby).buffer(1.2)
    part(CITY,'街区 · 硬地与行道树')
    ext=blocks.buffer(170)
    P(ext.difference(blocks),'urban',-.188)
    for p in nearby:P(p.buffer(7.73).intersection(ext).difference(blocks),'concrete',-.152)
    for x,y,X,Y in [(-299,-53,290,-37),(-294,12,-243,226),(-161,277,86,426),(257,175,305,283),(-278,271,-112,433)]:
        for i in range(int((X-x)*(Y-y)/110)):
            u,v=U(x,X),U(y,Y)
            if not near.contains(Point(u,v)) and (y>0 or abs(u+40)>7.4):
                plant(C(broadleaf),u,v,U(8.4,15.85),U(7.8,15.32),-.163)
    boulevard_detail(near)
    part(VISTA,'滨江 · 建筑体量')
    away=[]
    for h,p in j['buildings']:
        g=Polygon(p)
        if not g.is_valid:g=g.buffer(0)
        if g.is_empty or g.area<74 or g.geom_type!='Polygon' or near.contains(g.centroid) or g.intersects(blocks):continue
        if any(dist(a.coords[0],g.centroid.coords[0])<7.1 for a in seen):continue
        if g.distance(blocks)<178 and near.intersection(g).area>g.area*.09:continue
        if h<6:h=C([9.3,12.4,15.3,18.5,21.34,24.52]) if g.area>360 else C([5,7,9.3,15.3])
        elif h>80:h=h*.86
        anchor=round(g.centroid.x),round(g.centroid.y)
        palette=C(['city','city2','city3'])
        if anchor in FAR:
            h=FAR[anchor]
            cityblock(g,h,('stone','cityglass','citywin'),False)
            riverfront(g,h)
        else:cityblock(g,h,(palette,'citywin','cityDark'),False)
        away.append(g)
    from landscape import panorama,qiantang_bridge
    panorama()
    part(VISTA,'钱塘江 · 岸线与林地')
    mask=rect(-1850,-1730,1920,1980)
    water=shape(j['water']).buffer(0).intersection(mask).union(shape(k['water']).buffer(0).difference(mask)).buffer(.9).buffer(-.8).simplify(.79)
    woods=shape(j['wood']).buffer(0).intersection(mask).union(shape(k['wood']).buffer(0).difference(mask)).difference(water).difference(ext)
    P(water,'river',-.259)
    P(woods.simplify(2.32),'hill',-.524)
    part(VISTA,'城市 · 干道车行带')
    for cl,c in j['roads']:
        w={'rail':3.3,'motorway':15,'primary':10.1,'secondary':7.61,'trunk':11.4,'minor':5.24,'service':3.6}.get(cl,6.5)
        if LineString(c).within(blocks.buffer(65)):continue
        ribbon(c,w,-.41,'gun' if cl!='service' else 'city2')
    for cl,br,c in k['roads']:
        if br=='tunnel' or min(hypot(*t) for t in c)<1930:continue
        ribbon(c,10.71,-.36,'city2')
    qiantang_bridge()
    part(VISTA,'远郊树冠')
    t0=unary_union(away).buffer(2.11)
    t1=water.buffer(3.77);sh.prepare(t0);sh.prepare(t1)
    for i in range(2207):
        x=U(-550,573);y=U(-170,684)
        if ext.contains(Point(x,y)) or sh.contains_xy(t0,x,y) or sh.contains_xy(t1,x,y):continue
        plant('grove',x,y,U(8.8,17.51),U(12.25,25.69),-.87)
    for _ in range(2911):
        u,v=U(-1080,1150),U(-945,1346)
        if ext.contains(Point(u,v)) or sh.contains_xy(t0,u,v) or sh.contains_xy(t1,u,v):continue
        plant('grove',u,v,U(9.9,21.26),U(21.94,50),-.73)
def neighbourhood():
    rand.seed(377)
    western();street();city()

def boulevard_detail(near):
    part(CITY,'街沿 · 支路与宅间庭院')
    r=rand.Random(2341);un=r.uniform
    blocks=campus.union(west)
    lanes=[
      [(-307,-52),(-49,-52),(61,-49.4),(149,-48.4),(421,-44.21)],
      [(-198,-162),(-166,-125),(-79,-99),(-37,-83),(-21,-86),(58,-108),(113,-129),(153,-157)],
      [(166,-57),(166,-102),(295,-103),(337,-91),(329,-54)],
      [(150,-27),(146,-57),(145,-149)],[(258,-48),(258,-128)],
      [(-110,255),(-114,316),(-115,448)],
      [(0,239),(-5,303),(-5,468)],
      [(14,252),(156,254),(166,275),(162,344),(143,373),(138,408)],
      [(-307,301),(-130,301),(31,302)],
      [(-323,265),(-274,254),(-273,239),(-273,175),(-284,126),(-281,-23)],
      [(-286,139),(-237,139),(-236,86),(-262,73),(-285,82)],
      [(331,17),(375,38),(433,57)],[(273,220),(299,169),(325,113),(362,48)],
      [(293,164),(357,181),(399,191)],[(328,116),(423,98)]
    ]
    drive=soft(unary_union([LineString(ls).buffer(3.05)for ls in lanes]),1.84).difference(near)
    P(drive.buffer(.24),'limestone',-.142)
    P(drive,'road',-.129)
    for x,y,N,a in [(-173,-56.6,35,1.05),(-18,-55.79,21,1.05),(179,-55.64,25,.96),(271,-53.39,22,.96),(-26,259,35,90),(156,261,18,90),(-284,69,16,90),(339,113,18,114),(-267,136,12,1.2)]:
        with local(x,y,a):
            for i in range(N):
                u=2.72*i
                xx,yy,_=xf(u,0,0)
                if near.distance(Point(xx,yy))<2.48:continue
                slab(u,0,-.131,2.72,5.58,'cityroad')
                for s in [-1,1]:slab(u+s*1.324,0,-.123,.075,5.55,'white')
                slab(u,2.733,-.119,2.72,.08,'white')
                if un(0,1)<.65:car(u,un(-.31,.28),90+un(-4,4),-.112)
    # Low beds at the foot of towers (illustrative only).
    rects=[(-299,-179,414,-37),(-315,18,-234,230),(-321,246,167,411),(177,245,184,320),(300,96,416,274),(327,38,429,119)]
    canplant=unary_union([rect(*v)for v in rects]).difference(unary_union([near.buffer(2.16),drive.buffer(.71),blocks.buffer(5.73),LineString([(346,-7),(129,491)]).buffer(23.49),LineString([(-302,-17),(-307,397)]).buffer(7.49)]))
    sh.prepare(canplant)
    for g in multi(canplant):
        if g.area<60:continue
        for p in multi(g.buffer(-.78).buffer(.63).simplify(.29)):
            if p.area>10:
                P(p,'concrete',-.121);P(p.buffer(-.29),'turf',-.113)
    for xx,yy,XX,YY in rects:
        for x in np.arange(xx,XX,6.32):
            for y in np.arange(yy,YY,6.21):
                u=x+un(-2,2);v=y+un(-2,2)
                if not sh.contains_xy(canplant,u,v) or un(0,1)>.52:continue
                if un(0,1)<.76:
                    plant(C(broadleaf+['orange','conifer']),u,v,un(8.47,15.23),un(7.33,13.21),-.1)
                else:plant('grove',u,v,un(6.37,11.18),un(9.11,18.98),-.139)
    part(CITY,'街沿 · 南侧林带')
    for x0,x1,y in [(-260,-48,-37.2),(-31,146,-36.44),(151,335,-33.84),(-288,-130,281)]:
        a=.014;Y=y+x0*a;L=x1-x0
        with local(x0,Y,.81):
            b(L*.5,0,-.135,L,4.42,.25,'pier')
            slab(L*.5,0,-.001,L-.34,4.11,'turf')
            for u in np.arange(2,L,4.8):
                plant(C(['redtip','privet','boxwood']),u,un(-1.7,-.41),un(1.5,2.91),un(5.1,7.26))
                plant(C(broadleaf),u,un(-.45,1.42),un(9.23,16.8),un(7.21,11.53))
    for x0,y0,x1,y1 in [(-188,-42,-61,-46.74),(12,-46,32,-47),(193,-38.41,296,-39.52)]:
        hedge([(x0,y0),(x1,y1)],3.91,2.05,'privet',-.073)




