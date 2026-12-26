"""North and west wings, theatre, Dafu Library and residential blocks."""
from architecture import *
from osmdata import ways,ring
LAB='04  钱宁楼与达夫图书馆'
MUSIC='05  箴华音乐厅'
DORM='06  生活区与食堂'
GARDEN='07  碎心湖与竺可桢长廊'
def labs():
    from qianning import study
    study()
    part(LAB,'钱宁楼 · 东翼入口',bevel=.013)
    with local(-17.91,111.8,90):
        # The block behind these doors is part of the return above.
        B(.0,21.21,-.018,.61,.022,17.587,'brick')
        fac(19.72,4.11,4,4,.56,0,.47,typ='plain',door=[2])
        corn(10.5,0,17.16,21.55,.293,h=.862)
        b(18.83,-.72,9.9,3.6,2.63,19.5,'brick')
        b(18.83,-.72,19.61,3.82,2.79,.53,'stoneCap')
        for i,t in enumerate('钱宁楼'):label(t,18.83,-2.07,17.86-i*1.37,.93,1.08,'ink','script')
        for u in [17.38,17.88]:
            win(u,-2.06,1.27,.36,16.89,1,'glassTint','frame',False,.47,.074)
    from library import rooms,bell_court
    rooms()
    part(LAB,'赤子广场 · 铺地')
    P(ways[501180400][0],'paving',-.008,.087,'steps')
    P(rect(-7.09,113.11,34.98,128.31),'piazza',-.011,.095)
    P(rect(-4.23,125.84,20.3,134.07),'piazza',-.013,.095)
    part(LAB,'赤子广场 · 书院花坛与竹篱')
    from sitework import hedge
    f=rect(-6.58,115.86,14.41,119.04)
    P(f.buffer(.189),'steps',.07,.128)
    P(f,'grass',.17,.03)
    hedge([(-6,118.71),(14.22,118.76)],1.2,.87,'privet',.20)
    hedge([(13.88,118.63),(13.88,116.38)],1.1,.82,'privet',.2)
    for xx in np.arange(-5.92,14.20,.435):
        plant('flowers',xx,118.11,.29,.674,.211)
    for x in np.arange(-6,14.38,.238):
        b(x,117.78,.426,.129,.044,.356,'offwhite')
        tri((x-.069,117.756,.6),(x+.069,117.756,.6),(x,117.756,.71),'offwhite')
    for x in [-1,3,8,13]:
        b(x,117.69,.67,.135,.135,.94,'gun')
        b(x,117.69,1.16,.227,.227,.197,'light')
        b(x,117.69,1.29,.236,.236,.08,'iron')
    for x in [14.6,15.52,16.32,17.07,17.67,18.42,19.44]:
        plant('bamboo',x,132.14+.317*cos(2.17*x),4.21+.564*sin(7*x),4.113,.189,seed=int(x*150),angle=x*4.27)
    # The walk widens towards the low granite plinth.
    for outline in [[(7.91,114.88),(26.22,114.86),(24.52,116.27),(19.37,117.36),(8.07,117.27)],
                    [(10.08,128.11),(18.67,127.93),(25.11,129.36),(25.1,134.67),(20.06,134.94),(18.6,136.63),(14.34,136.63),(14.12,134.141),(10.08,133.91)]]:
        pl=Polygon(outline).buffer(.342,quad_segs=5)
        P(pl,'stone',-.01,.214)
        P(pl.buffer(-.114),'grass',.202,.008)
    for j in range(9):
        plant('privet',14.8+j*1.02,116.434-.174*max(0,j-4),.831,1.761,.207,seed=8524+j,angle=j*2.384)
        plant('boxwood',11.74+j*1.016,128.97,.806+.15*sin(j*8),1.925,.206,seed=7348+j,angle=j*2.387)
    for j in range(12):
        plant('flowers',20.274+j*.292,128.935+j*.048,.308,.687,.202,seed=345+j,angle=j*.686)
    for x,y in [(24.72,130.84),(21.41,134.16),(22.11,134.45),(23.07,133.41)]:
        plant('boxwood',x,y,.883,2.321,.203,seed=int(x*10),angle=x*.8)
    bell_court()
def bell():
    part(LAB,'赤子之钟 · 花岗岩环台',bevel=.008)
    with local(22.61,122.09,90):
        cyl(0,0,.084,.26,4.93,'stone',72)
        cyl(0,0,.26,.295,4.86,'steps',72)
        for k in range(16):
            a0=k*22.5;a1=(k+1)*22.5
            P(arc(0,0,3.87,3.87,a0,a1,5)+arc(0,0,.99,.99,a1,a0,5),'limestone' if k%2 else 'granite',.301)
        cyl(0,0,.295,.31,.89,'poolstone',40)
        for r in [1,3.75,4.135]:ribbon(arc(0,0,r,n=80),.047,.31,'bronze')
        for k in range(4):
            for a in np.linspace(pi*k/2+.234,pi*k/2+1.076,13):
                plant('flowers',4.39*cos(a),4.39*sin(a),.212,.643,.31)
                plant('flowers',4.62*cos(a),4.62*sin(a),.151,.434,.31)
        for k in range(16):
            a=k*tau/16
            rod((.86*cos(a),.86*sin(a),.301),(3.82*cos(a),3.82*sin(a),.301),.007,'joint',4)
        part(LAB,'赤子之钟 · 立柱',bevel=.012)
        for s in [-1,1]:
            for z,h,r in [(.306,.13,.51),(.435,.19,.424),(.627,.18,.334)]:
                cyl(1.63*s,0,z,z+h,r,'stone',20)
            b(1.63*s,0,2.74,.30,.31,4.19,'patina')
            b(1.63*s,0,4.75,.448,.54,.51,'bronze')
        b(0,0,4.78,3.98,.30,.316,'patina')
        from chime import body
        body(LAB)

def theatre():
    part(MUSIC,'音乐厅 · 后台与侧翼',bevel=.025)
    P(ways[533159467][0],'brickD',.01,11.87)
    P(ways[533159467][0].buffer(.22,join_style=2),'limestone',11.88,.61)
    P(ways[533159467][0],'flat',12.49,.06)
    with local(-129.64,139.11,-90):
        fac(28.47,3.88,3,6,z=.5,typ='plain')
    with local(-101,140.44,180):
        fac(27.21,3.85,3,5,z=.5,typ='plain')
    part(MUSIC,'箴华音乐厅 · 扇形观众厅',bevel=.024)
    with local(-102.95,117.27,43):
        # fans out toward the garden
        poly=Polygon([(-10.65,15.1),(-15.65,-11.87),(-11,-13.04),(0,-14.1),(11,-13.04),(15.65,-11.87),(10.64,15.1)])
        P(poly,'brick',.22,11.38)
        P(poly.buffer(.22,join_style=2),'limestone',11.60,.84)
        P(poly.buffer(.42,join_style=2),'zinc',12.44,.16)
        v=[];f=[]
        for i in range(17):
            t=(i-8)/8;x=16.46*t;y=-14.8+2.49*t*t;h=15.3-2.55*t*t
            v.extend([(x,y,h),(11.48*t,15.3,h+2.64)])
            if i:f.append((i*2-2,i*2,i*2+1,i*2-1))
            rod((x,y,h+.048),(11.48*t,15.3,h+2.691),.043,'canopyF',5)
        mesh(v,f,'silver',True)
        for k in range(16):
            for j in (0,1):
                p=v[2*k+j];q=v[2*k+2+j]
                Q((p[0],p[1],12.49),(q[0],q[1],12.49),q,p,'zinc')
        for j in [0,32]:
            p,q=v[j],v[j+1]
            Q((p[0],p[1],12.46),(q[0],q[1],12.46),q,p,'zinc')
        P(poly,'stone',.01,.52)
        part(MUSIC,'箴华音乐厅 · 竖窗与疏散梯',bevel=.013)
        pts=ring(poly)
        for e,(p,q) in enumerate(list(pairwise(poly.exterior.coords))[1:5]):
            with segment(p,q):
                w=dist(p,q);n=max(1,round(w/2.063))
                for k in range(n):
                    x=w*(k+.5)/n
                    z=3.83+.39*(k%3)+.76*e
                    win(x,0,z,.72,3.62-.51*(k%3),1,'glass3','gun',True,0,.13,.044)
                    if e in (1,2):win(x,0,1.47,.68,1.336,1,'glass3','gun',False,0,.13,.044)
                b(w/2,-.089,10.88,w+.086,.193,.135,'brickL')
        with segment(pts[3],pts[4]):
            doubleDoor(8.86,0,4.21,1.9,2.86,2,'darkmetal','timber')
            b(8.9,-.92,4.122,2.93,1.85,.195,'gun')
            rail(7.4,10.35,-1.79,4.21,1.16)
            for i in range(23):
                x=1.14+.276*i;z=.235+.173*i
                b(x,-.97,z,.293,1.53,.096,'gun')
                if i%2==0:
                    b(x,-1.74,z+.51,.057,.042,1.14,'iron')
                    b(x,-.23,z+.51,.057,.042,1.14,'iron')
            for y in [-.208,-1.74]:
                rod((1.04,y,.193),(7.57,y,4.24),.092,'iron')
                rod((1.04,y,1.252),(7.57,y,5.32),.042,'gun')
                for x in [7.47,10.26]:b(x,y,2.113,.13,.13,4.17,'iron')
        for s in [-1,1]:
            for u in np.linspace(-10.65,13.88,7):
                xx=s*(13.46-.185*u)
                b(xx,u,6.35,.55,.82,11.09,'brickL')
        part(MUSIC,'箴华音乐厅 · 南门厅',bevel=.016)
        with local(-8.17,-13.4,-7.43):
            P(rect(-6.11,-5.04,6.12,3.41),'brick',.06,4.91)
            b(0,-1.44,5.01,12.67,8.48,.41,'limestone')
            b(0,-1.44,5.34,12.96,8.59,.273,'stoneCap')
            b(0,-1.44,5.56,12.12,7.88,.28,'flat')
            steps(0,-7.56,9.84,.035,.825,5,2.58)
            doubleDoor(0,-5.08,.83,7.53,3.19,6)
            b(0,-5.79,4.067,8.65,1.79,.156,'gun')
            for x in [-4.01,4.01]:b(x,-5.59,2.46,.343,1.38,3.81,'pier')
            for k,ch in enumerate('箴华音乐厅'):
                xx=(k-2)*.911
                b(xx,-5.64,4.637,.751,.24,.747,'charcoal')
                label(ch,xx,-5.772,4.635,.555,.588,'gold','script',.021)
            for s in [-1,1]:
                for i in [0,1]:
                    cx=s*(4.91+.87*i)
                    plant('boxwood',cx,-6.34,1.64,1.86,.214)
                    cyl(cx,-6.34,.05,.32,.681,'stone',17)
            b(-5.15,-5.109,3.68,.99,.191,.97,'teal')
            label('7',-5.15,-5.22,3.68,.562,.69,'white','num')
            slab(1.84,-9.08,.064,15.68,4.1,'brickwalk')
def residences():
    for x,y,sign,name in [(-39.89,198.92,1,'第一学生公寓'),(23.01,199.4,-1,'第二学生公寓')]:
        part(DORM,name+' · 阳台与寝室',bevel=.013)
        with local(x,y,.45):
            block(0,0,56.42,19.49,6,3.30,'brickD','dorm','plain',True,True,.25,'flat',14)
            b(0,-10.56,20.03,57.93,1.92,.51,'stoneCap')
            for xx in [-26.71,26.71]:
                b(xx,-10.4,10.45,3.44,2.98,20.42,'brick')
                win(xx,-11.94,1.46,2.13,17.92,2,'glass','frame',False,.6)
                for i in range(6):
                    b(xx,-12.08,3.57+i*3.30,2.54,.33,.24,'limestone')
            part(DORM,name+' · 楼梯间与太阳能',bevel=.014)
            b(6.18*sign,-1.01,11.194,6.93,24.37,22.03,'brick')
            b(6.18*sign,-1.01,22.23,7.42,24.79,.31,'stoneCap')
            b(6.18*sign,-1.01,22.51,7.12,24.61,.29,'flat')
            for i in range(6):
                win(6.18*sign,-13.214,1.6+3.29*i,3.48,2.23,3,'glassTint','gun')
            doubleDoor(6.18*sign,-13.52,.14,3.83,2.75)
            b(6.18*sign,-14.37,3.09,5.32,2.23,.21,'zinc')
            for j in [-1,1]:
                for k in range(14):
                    xx=-25.2+3.84*k
                    if abs(xx-6.18*sign)<5.1:continue
                    yy=j*4.63
                    Q((xx-1.79,yy-1.45,21.22),(xx+1.79,yy-1.45,21.22),(xx+1.79,yy+1.45,22.09),(xx-1.79,yy+1.45,22.09),'solar')
                    rod((xx-1.83,yy+1.45,22.13),(xx+1.83,yy+1.45,22.13),.135,'silver',8,caps=True)
                    with zone(1):
                        for u in np.linspace(-1.76,1.76,6):rod((xx+u,yy-1.45,21.25),(xx+u,yy+1.45,22.13),.027,'silver',4)
    part(DORM,'东侧公寓配楼',bevel=.014)
    with local(50.92,173.25,90):
        block(9.85,5.77,19.68,11.56,4,3.51,'brick','office','long',True,True,roof='flat',bays=5)
    part(DORM,'西北食堂与美食广场',bevel=.016)
    block(-103.26,199.58,47.76,26.64,3,4.48,'brick','long','plain',True,False,.36,roof='flat',bays=10)
    block(-115.6,176.93,22.98,19.36,2,4.68,'brickD','long',None,'long',True,.36,roof='flat')
    block(-99.72,173.26,22.22,27.14,2,4.71,'brick','long',None,'long',False,.37,roof='flat')
    b(-99.72,158.8,4.82,23.81,3.71,.64,'limestone')
    steps(-99.72,156.7,19.17,.05,.65,4,2.95)
    for x in [-102.63,-96.15]:doubleDoor(x,159.41,.64,6.05,3.83,5)
    for x in [-109.4,-106.3,-93.1,-89.8]:
        b(x,157.59,2.48,.59,.59,4.28,'limestone')
    hip(-99.72,173.26,22.98,27.48,10.36,1.44,'roof',9.77)
    hip(-115.6,176.93,23.3,19.98,10.35,1.28,'roof',6.39)
    b(-99.72,156.94,5.19,23.83,.35,.18,'stoneCap')
    b(-99.72,157.03,5.63,23.69,.146,.81,'glassSky')
    rail(-111.38,-88.13,156.91,5.23,.92,'zinc',.245)
    b(-109.44,159.53,7.41,1.424,.23,1.42,'petal')
    label('8',-109.44,159.391,7.41,.77,.948,'white','num')
    for x in [-108.81,-105.53,-94.13,-90.32]:
        cyl(x,157.67,3.86,4.58,.024,'bronze',6)
        ell(x,157.67,3.73,.34,.34,.42,'banner',18,10)
        cyl(x,157.67,3.29,3.37,.16,'gold',14)
        cyl(x,157.67,3.01,3.31,.048,'awning',8)
        for a in np.arange(0,tau,pi/5):
            pipe([(x+.344*cos(a)*cos(t),157.67+.344*sin(a)*cos(t),3.73+.418*sin(t))for t in np.linspace(-1.33,1.33,9)],.006,'seal',4)
    for x in [-110.22,-89.19]:
        plant('palm',x,155.8,3.96,3.14,.08)
        plant('flowers',x,155.8,.41,1.97,.09)
    for i in range(7):
        b(-122.71+3.92*i,196.41,14.2,2.8,8.82,.63,'silver')
        b(-122.71+3.92*i,196.41,14.56,2.68,8.51,.14,'glassSky')
    part(DORM,'两楼之间 · 林下书亭',bevel=.012)
    with local(-8.17,180.23,-.61):
        from reading import build as lending_station
        lending_station(DORM,R)
        for x in [-5.51,5.51]:
            plant('palm',x,-.536,5.34,3.56,.11)
            for v in [-.79,0,.85]:plant('privet',x,v,1.06,2.51,.074)
    for j in range(6):
        x=-58+17*j
        if abs(x+7)<7:continue
        plant('palm',x,184.28,4.7,3.75,.121)
        plant('redtip',x,184.28,1.22,2.83,.063)
    for pts0 in [[(-61.18,186.28),(-40.15,186.39)],[(-24.74,186.12),(-15.01,186.13)],[(2.16,186.03),(10.61,186.14)],[(24.31,186.6),(31.08,186.65)]]:
        from sitework import hedge
        hedge(pts0,1.59,.86)
