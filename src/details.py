"""Eye-level details shared by all cameras. Illustrative planting and street furniture."""
from sitework import *
from entry import A,angle,ADM,SCH,FRONT
from campus import GARDEN,DORM,LAB,MUSIC
from architecture import *
from figures import cast
rd=rand.Random(2895);U=rd.uniform;C=rd.choice
def sculpture():
    import drops
    drops.build()
    drops.paths()

def ivy(x,y,z,h,w,seed):
    r=rand.Random(seed)
    with zone(1,'常春藤'),local(x,y,0,z):
        for i in range(15):
            base=r.uniform(-w*.46,w*.46);H=r.uniform(.36,1)*h;A=r.uniform(.05,.193)
            def point(t):
                return (base+A*sin(t*14+i)+.22*t*sin(t*7+i*.58),-.064-.04*sin(t*6+i),H*t)
            path=[point(t)for t in np.linspace(0,1,21)]
            pipe(path,.009,'bark',4)
            n=max(8,int(H/.067))
            for k in range(n):
                a=k*2.39;u,v,t=point(k/n)
                u,v=u+.087*sin(a),v-.078*abs(cos(a));size=r.uniform(.046,.135)
                m=r.choice(['leaf','leaf','leaf4','leaf2','leaf2','leaf3'])
                with local(u,v,r.uniform(-35,35),t):
                    ell(0,-.01,.006,size*.58,.016,size*.66,m,5,3)
                    tri((-size*.49,-.012,0),(0,-.038,-size),(size*.42,-.06,0),m)
def classroom():
    part(SCH,'攀援植物')
    for j,(x,y,w) in enumerate([(-25.3,70.82,59.3),(-26.66,103.12,58.86)]):
        with local(x,y,.58 if j else -.1):
            for i in [0,1,3,5] if j else [0,5]:
                xx=6.2+(w-11.51)/5*i
                ivy(xx,-.025,.68,U(1.8,4.92),1.31,j*100+i)
            for i in range(5):
                xx=6.2+(w-11.51)/5*(i+.5)
                for k in range(4):
                    z=.67+k*3.965
                    with zone(1,'廊灯与班牌'):
                        # steel frames, soffit vents and low tiled walls
                        for a in [-1,1]:b(xx+a*1.21,1.43,z+3.69,.052,.34,.057,'zinc')
                        for k1 in range(2):
                            b(xx+1.79+.91*k1,2.588,z+.71,.014,.019,.91,'joint')
                        with local(xx-3.93,2.133,-90 if j else 90):
                            for a,k2 in [(0,0),(.025,180)]:
                                with local(0,a,k2):
                                    b(0,-.043,z+2.628,.64,.057,.289,'copper')
                                    for f in [-.11,.11]:b(0,-.078,z+2.628+f,.55,.018,.009,'silver')
                                    label(str(k+1)+'0'+str(i+1),0,-.081,z+2.617,.294,.126,'white','num',.006)
            near=-2.88
            for x1 in [16.71,23.47,28.11,37.36,43.15]:
                if j:
                    plant('flowers',x1,-.47,.46,1.36,.074)
                    plant('privet',x1,-1.11,.88,2.51,.039)
    part(SCH,'校园 · 盆景与栏杆')
    for u,v in [(30.93,67.55),(25,102.78),(31.84,101.74),(-85,31.26),(-8.68,65.61),(-3.8,67.73)]:
        cyl(u,v,.06,.69,.358,'charcoal',17,.651)
        cyl(u,v,.68,.744,.662,'iron',17)
        plant('privet',u,v,.873,1.31,.73)
    # Ivy on two end piers
    with local(*A,angle):ivy(8.76,-.02,1.13,3.92,.66,14)
def bike(x,y,ang,base=.06):
    m=C(['ink','silver','blueWall','charcoal','teal'])
    with local(x,y,ang,base):
        for dx in [-.518,.518]:
            pipe([(u,0,v) for u,v in arc(dx,.329,.32,n=21)],.019,'charcoal',5)
            pipe([(u,0,v) for u,v in arc(dx,.329,.295,n=21)],.01,'silver',4)
            for u,v in arc(dx,.329,.293,n=12)[:-1]:rod((dx,0,.329),(u,0,v),.0037,'silver',4)
        pipe([(-.518,0,.329),(-.19,0,.788),(-.025,0,.319),(.339,0,.76),(-.19,0,.788)],.021,m,5)
        rod((-.518,0,.329),(-.025,0,.319),.018,'gun')
        rod((.518,0,.329),(.341,0,.95),.023,m)
        rod((.341,-.253,.951),(.341,.253,.951),.014,'silver')
        rod((-.16,0,.69),(-.195,0,.943),.025,'gun')
        ell(-.198,0,.942,.134,.078,.036,'charcoal',8,4)
        rod((-.02,-.074,.316),(-.02,.07,.316),.105,'gun',9,caps=True)
        rod((-.21,-.023,.354),(-.28,-.25,.023),.009,'iron')
def bikes():
    part(SITE,'自行车棚 · 停放示意',1)
    for x0,x1,y0,ang in [(-65,21,227.91,86),(61,78,232.42,89)]:
        for u in np.arange(x0,x1,1.36):
            if U(0,1)<.31:continue
            bike(u,y0+U(-.32,.31),ang+U(-24,18))
    for x,y,a in [(26.24,115.49,-7),(50.8,57.21,-38),(43.17,53.51,122),(-101.56,31.08,-10),(-108.73,148.78,6),(53.71,66.27,45),(-82.61,153.55,12)]:
        bike(x,y,a)
def smalls():
    part(SITE,'校园标识与墙基')
    for x,y,a,nums in [(-102.42,93.12,38,['7','8','11','17']),(-87.19,145.62,-7,['6','7','8','11']),(48.16,161.94,19,['8','9','10','11']),(44.73,63.77,47,['1','3','4','15'])]:
        with local(x,y,a):
            b(0,0,1.17,.512,.519,2.28,'charcoal')
            for i,n in enumerate(nums):
                with local(0,0,[0,72,22,-16][i]):
                    b(0,0,1.95-.216*i,.597,.59,.195,['citylite','plaster','petal2','blueLite'][i])
                    label(n,-.132,-.296,1.951-.216*i,.094 if len(n)==1 else .166,.122,'ink','num',.009)
                    strip(.094,-.303,1.971-.216*i,.176,.023,'gun')
            b(0,0,2.44,.591,.592,.381,'gun')
    part(SITE,'林下散叶与嵌缝',1)
    for i in range(3073):
        u,v=U(-112.44,87.43),U(5.41,154.42);z=0
        if plaza.contains(Point(u,v)):z=.072
        elif pavements.contains(Point(u,v)):z=.059
        elif road.contains(Point(u,v)):z=.042
        if not z:continue
        if -10<u<14 and v<59 and U(0,1)<.824:continue
        with local(u,v,U(-180,180),z):
            k=U(.025,.069);m=C(['leaf5','leaf5','leaf','leaf6','soil'])
            Q((-k,0,.001),(.01,-.4*k,.003),(k,0,U(.003,.024)),(.0,k*.391,.004),m)
    for x,y in [(107.1,19.64),(66.9,57.55),(46.64,52.8),(-39.8,29.9),(-21.6,14.9),(34.23,58.84),(-77.06,111.44)]:
        cyl(x,y,.02,.075,.357,'gun',24)
        cyl(x,y,.074,.079,.294,'iron',24)
        ribbon(arc(x,y,.212,n=22),.014,.083,'zinc')
        for xx in [-.152,.152]:
            for v in [-.08,0,.08]:b(x+xx,y+v,.081,.171,.026,.006,'gun')
    part(SITE,'楼前花槽')
    for x,y,angle0,n in [(-5.93,48.95,14,6),(21.61,49.61,-19,6),(-72.43,29.03,3,5),(-106.19,145.98,-10,3),(-17.86,16.83,38,4)]:
        with local(x,y,angle0):
            for i in range(n):
                cyl(.95*i,0,.052,.43,.21,'redstone',12,.428)
                plant('flowers',.95*i,0,.474,.918,.42)
def details():
    global PLANTS
    rand.seed(2174)
    # Remove only procedural understory plants that fall in the actual seat footprints
    obstacles=unary_union([rect(-72.195,100.09,-70.62,102.73),rect(19.43,129.01,21.1,130.31),rect(-11.27,177.53,-5.02,182.31),Point(-62.13,77.05).buffer(3.04),rect(-99.16,91.69,-92.41,97.19)])
    PLANTS[:]=[p for p in PLANTS if not (obstacles.contains(Point(*p[1:3])) and (p[4]<3.3 or abs(p[1]+10.1)<.2 and abs(p[2]-177)<1.1))]
    # Prune supplementary broadleaf fill obscuring the arcade and steps.
    # Mapped trees, including the young row visible on both reference views, stay in place.
    PLANTS[:]=[p for p in PLANTS if not (-44.<p[1]<-35.1 and 85.9<p[2]<104.3 and p[4]>7.5)]
    sculpture();cast();classroom();bikes();smalls()
    from jade import lake,walk
    lake_inside=lake.buffer(-.014)
    pavement=walk.buffer(.79)
    def unwanted(p):
        typ,x,y,z,h,w,*_=p
        if 217.492<x<261.932 and 11.938<y<54.487:return True
        if 217.38<x<262.31 and 54.41<y<58.5 and typ=='hedge':return True
        if abs(x-51.5413)<.005 and abs(y-154.7595)<.005:return True
        if abs(x-51.7073)<.005 and abs(y-168.3521)<.005:
            p[1:6]=[51.696,165.143,.141,10.69,11.25]
        if not (-79.64<x<-45.41 and 72.02<y<117.71):return False
        pos=Point(x,y)
        if h<2.51 and (lake_inside.contains(pos) or pavement.contains(pos)):return True
        if h<2.9 and (hypot(x+71.28,y-101.56)<1.16 or hypot(x+62.13,y-77.05)<2.65):return True
        if max(h,w)<2.73 and min(hypot(x+66.16,y-86.96),hypot(x+68.77,y-87.06),hypot(x+55.44,y-76.57))<.89:return True
        return False
    PLANTS[:]=[p for p in PLANTS if not unwanted(p) and not (p[3]<.08 and 119.58<p[1]<177.21 and 184.1<p[2]<196.74 and p[4]<4.1)]
