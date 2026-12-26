"""North service street. Position derived from two shelter footprints, detail from school image sc61."""
from architecture import *
DIN='06  生活区与食堂'
def canopy():
    from osmdata import ways
    site=ways[544751438][0];c=site.centroid
    with local(c.x,c.y,.588):
        w=132.71
        b(0,-.43,.079,w,6.33,.146,'concrete')
        y0,y1=-3.42,2.52
        def curve(y):return 4.48-.0238*(y+1.07)**2
        for j in range(16):
            y=y0+(y1-y0)*j/16;ye=y+(y1-y0)/16
            Q((-w/2,y,curve(y)),(w/2,y,curve(y)),(w/2,ye,curve(ye)),(-w/2,ye,curve(ye)),'silver' if j<15 else 'clearblue')
            if j%2==0:b(0,y,curve(y)-.074,w,.074,.138,'gun')
        for j,x in enumerate(np.linspace(-w/2+.14,w/2-.14,32)):
            b(x,1.91,1.88,.22,.34,3.48,'zinc')
            b(x,1.91,.26,.44,.46,.35,'stone')
            ys=np.linspace(y0,y1,16)
            for k,(y,Y) in enumerate(pairwise(ys)):
                def top(t):return curve(t)-.019
                def bottom(t):return curve(t)-.192-.062*(t-y0)-.93*max(0,t-.54)**2
                v0,v1=y,min(1.91,Y)
                if v0>=1.91:continue
                for sign in [-1,1]:
                    u=x+sign*.106
                    Q((u,v0,top(v0)),(u,v1,top(v1)),(u,v1,bottom(v1)),(u,v0,bottom(v0)),'zinc')
                Q((x-.108,v0,bottom(v0)),(x+.108,v0,bottom(v0)),(x+.108,v1,bottom(v1)),(x-.108,v1,bottom(v1)),'gun')
                Q((x-.108,v0,top(v0)),(x+.108,v0,top(v0)),(x+.108,v1,top(v1)),(x-.108,v1,top(v1)),'gun')
            if j%2==0:
                b(x,-2.,3.976,.54,.28,.047,'light')
                cyl(x,-2.,3.99,4.35,.028,'darkmetal',6)
        for y in [y0,y1]:b(0,y,curve(y)-.11,w,.096,.24,'canopyF')
        b(0,2.09,2.41,w,.069,.152,'gun')
        for z in [.6,1.7,2.4]:b(0,2.21,z,w,.07,.066,'iron')
        with zone(1):
            for x in np.arange(-w*.5,w*.5,.27):b(x,2.21,1.31,.017,.026,2.32,'zinc')
            for z in np.arange(.21,2.32,.19):b(0,2.21,z,w,.042,.014,'zinc')
def chair(x,y,ang):
    with local(x,y,ang):
        cyl(0,0,.45,.5,.238,'timber',9)
        with zone(1):
            for i in [-1,1]:
                for j in [-1,1]:
                    rod((i*.208,.197*j,.0),(i*.116,.127*j,.46),.019,'iron',5)
                rod((i*.182,.145,.43),(i*.208,.164,.816),.018,'iron',6)
            for z in [.65,.745,.831]:
                pipe([(u,v,z) for u,v in arc(.0,-.075,.247,.34,14,167,9)],.032,'timber',5)
def alfresco(x,y,folded=False):
    with local(x,y):
        cyl(0,0,.047,.116,.31,'gun',10)
        cyl(0,0,.11,.808,.071,'iron',7)
        cyl(0,0,.791,.828,.52,'timber',16)
        for k in range(4):
            t=radians(k*90+46)
            chair(.89*cos(t),.89*sin(t),degrees(t)-90)
        if not folded:return
        cyl(0,0,.8,2.924,.038,'iron',8)
        cyl(0,0,2.86,2.947,.095,'bronze',10)
        cyl(0,0,2.726,2.805,.19,'umbrella',10,.114)
        # Grooves and slightly varied hems of folded cloth
        v=[];f=[];n=30
        for j in range(10):
            t=j/9
            for i in range(n):
                a=i*tau/n
                r=(.128+.12*t+.132*t*t)*(1+.17*sin(10*a+t*1.53))
                z=2.81-1.714*t+.113*cos(10*a+t)*t**5
                v.append((r*cos(a+.132*t),r*sin(a+.132*t),z))
                if j:
                    k=(j-1)*n+i;kk=(j-1)*n+(i+1)%n
                    f.append((k,k+n,kk+n,kk))
        mesh(v,f,'umbrella',True)
        cyl(0,0,2.22,2.26,.213,'banner',15)
def counter(i):
    """Illustrative service counter. Unobserved menus, brands and prices omitted."""
    b(0,.877,1.718,4.27,.115,.886,'teal')
    b(0,-.04,1.264,4.332,1.933,.097,'zinc')
    b(0,.57,1.595,4.25,.41,.054,'silver')
    b(0,-.225,2.071,4.31,1.39,.059,'chestnut')
    b(0,-.633,2.023,3.86,.097,.021,'light')
    for k in range(5):
        u=-2.15+k*1.075
        b(u,-.892,1.709,.053,.093,.898,'iron')
        if k<4:
            b(u+.5375,-.917,1.38,1.071,.028,.142,'clearblue')
            if k in (0,3):
                strip(u+.5375,-.938,1.738,1.025,.635,'clearblue')
    for side in [-1,1]:
        b(side*2.16,0,1.714,.087,1.86,.839,'chestnut')
        b(side*2.213,.0,1.627,.028,1.225,.745,'iron')
        b(side*2.233,.0,1.627,.012,1.136,.655,'awning' if i%2 else 'teal')
        with local(side*2.25,0,90*side):
            rod((0,-.007,1.631),(0,-.019,1.631),.253,'bronze',28,caps=True)
            rod((0,-.019,1.631),(0,-.028,1.631),.239,'offwhite',28,caps=True)
            label('味面鲜茶'[i],0,-.037,1.638,.321,.333,'chestnut','kai',.007)
            for u in [-.412,.412]:
                for d in [-.015,.015]:b(u+d,-.023,1.625,.009,.012,.45 if d<0 else .34,'gold')
    with zone(1,'货架 · 餐盘与茶点',.001):
        for j in range(23):
            xx=-1.98+.18*j
            z=1.617 if j%2 else 1.307
            for lev in [z,2.926-z]:
                h=.135+(.071*(j%3==0) if lev<1.5 else .026*(j%3))
                m=['offwhite','banner','leaf5','redstone','slate','leaf3','white','orange'][(j*7+i+round(lev*10))%8]
                if j%4:
                    cyl(xx,.49,lev,lev+h,.054,m,10,.069)
                    cyl(xx,.49,lev+h,lev+h+.022,.070,'offwhite',10)
                    cyl(xx,.49,lev+.045,lev+.049,.064,'bronze',10)
                else:
                    b(xx,.51,lev+.107,.125,.116,.214,m)
                    b(xx,.446,lev+.154,.096,.021,.062,'offwhite')
        for j in range(4):
            x=-1.61+j*1.078
            b(x,-.55,1.35,.945,.392,.079,'silver')
            for xx in [x-.32,x,x+.32]:
                cyl(xx,-.55,1.39,1.481,.089,'offwhite',12,.141)
                cyl(xx,-.55,1.48,1.497,.133,'leaf5' if i<3 else 'bronze',12)
                for p in range(6):
                    a=p*pi/3
                    ell(xx+.073*cos(a),-.55+.072*sin(a),1.519,.046,.042,.041,['offwhite','leaf3','orange','brickL'][(i+j+p//3)%4],8,4)
        for x in [-1.83,-1.49,-1.15,1.5,1.84]:
            b(x,-.748,1.948,.258,.012,.205,'offwhite')
            b(x,-.757,2.034,.254,.005,.036,'banner')
            for j in range(3):
                b(x-.025,-.757,1.897+j*.042,.143 if j<2 else .084,.004,.012,'timber')
                b(x+.082,-.757,1.897+j*.042,.031,.004,.013,'leaf5')
        for x in [-.221,.205]:
            for j in range(3):
                z=1.319+j*.078
                cyl(x,-.213,z,z+.077,.187,'timber',20)
                cyl(x,-.213,z+.049,z+.063,.19,'leaf5',20)
            cyl(x,-.213,1.552,1.57,.191,'chestnut',20)
        for u in [-1.53,1.53]:
            pipe([(x,-1.025,z)for x,z in arc(u,.345,.294,.312,5,175,21)],.042,'silver',6)
            for j in range(6):
                v=u+.092*cos(j*pi/3);z=.358+.092*sin(j*pi/3)
                rod((v,-.954,z),(v,-.967,z),.019,'ink',7,caps=True)
        for u in [-2.13,2.13]:
            b(u,-.986,.817,.088,.081,.911,'iron')
            for z in [.41,.63,.95,1.16]:
                rod((u,-1.028,z),(u,-1.046,z),.017,'silver',6)
        for x in [-1.81,-1.71,1.72,1.82]:
            b(x,-1.147,2.345,.022,.024,.235 if abs(x)>1.8 else .153,'gold')
        for x in [-1.75,-.951,.924,1.69]:
            b(x,-1.008,.371,.183,.034,.045,'seal')
            b(x,-1.026,.378,.055,.013,.032,'gold')
def trolley(x,y,i):
    with local(x,y,.541):
        for u in [-1.53,1.53]:
            for t in [-1,1]:
                p=t*.807
                rod((u,p,.358),(u,p+t*.145,.358),.216,'darkmetal',14,caps=True)
                rod((u,p,.358),(u,p+t*.15,.358),.14,'zinc',11,caps=True)
                rod((u,p,.358),(u,p+t*.163,.358),.044,'iron',9,caps=True)
        b(0,0,.808,4.37,1.897,.982,'chestnut')
        for z in [.372,1.28,2.16,2.33]:b(0,0,z,4.53,2.01,.105,'iron')
        counter(i)
        b(0,-1.107,1.269,4.49,.327,.071,'zinc')
        b(0,0,2.427,4.76,2.145,.139,'iron')
        b(0,-1.086,2.338,3.91,.083,.331,['awning','seal','teal','redstone'][i])
        label(['美 食 广 场','面 点','轻 食','茶 饮'][i%4],0,-1.141,2.351,1.533 if i%4==0 else .866,.194,'offwhite','hei',.012)
        for u in [-2.18,2.18]:
            b(u,0,1.381,.087,1.92,1.974,'chestnut')
            b(u,0,.808,.109,1.873,.927,'timber')
        for j in range(6):
            b(0,-.954,.448+.137*j,4.43,.028,.017,'timber')
        for j in range(7):
            u=(j-3)*.112+1.392
            cyl(u,-1.104,1.306,1.422,.034,'offwhite',9,.043)
            cyl(u,-1.104,1.424,1.436,.049,'brickD',9)
def canteen():
    part(DIN,'美食广场 · 弧顶钢棚')
    canopy()
    part(DIN,'美食广场 · 木廊与长椅',bevel=.009)
    b(-87.7,223.49,.074,40.9,9.2,.146,'paving')
    with local(-84.89,219.22,-.47):
        b(0,0,.113,28.34,3.68,.13,'granite')
        for k,x in enumerate(np.linspace(-13.93,13.93,10)):
            for s in [-1,1]:
                b(x,s*1.55,1.83,.162,.16,3.47,'timber')
                b(x,s*1.55,.307,.201,.201,.263,'iron')
                b(x,s*1.55,3.62,.167,.165,.22,'chestnut')
            b(x,0,3.31,.161,3.716,.212,'timber')
        for s in [-1,1]:b(0,1.53*s,3.003,28.46,.18,.207,'timber')
        for x in np.arange(-14.1,14.25,.28):b(x,0,3.426,.088,3.88,.094,'chestnut')
        b(0,0,3.512,28.5,3.65,.045,'clearblue')
        for j in range(9):
            x=-12.36+j*3.09
            for y,h,w in [(0, .907, .81),(-.89,.56,.41),(.89,.56,.41)]:
                b(x,y,h,2.55,w,.116,'timber')
                for u in [-.89,.89]:b(x+u,y,h/2,.13,w*.83,h,'chestnut')
            b(x,-1.71,.6,2.673,.386,.811,'timber')
            for u in [-.96,-.31,.31,.96]:
                plant('privet',x+u,-1.71,.637,.698,.81)
    part(DIN,'美食广场 · 餐车与折伞',bevel=.009)
    for i,x in enumerate([-101,-94.24,-86.38,-78.76]):trolley(x,228.33+(x+101)*.011,i)
    for x,y in [(-98.91,225.98),(-95.83,225.95),(-91.22,225.97),(-87.15,226.04),(-82.69,226.069),(-78.54,226.31),(-75.31,226.33)]:
        with local(x,y,0,.127):alfresco(0,0)
    for x in np.arange(-98.04,-71.88,3.63):
        with local(x,222.02,0,.143):alfresco(0,0,True)
    with local(-99.83,221.56,180,.135):
        for q in [-.36,.36]:
            b(q,0,.43,.7,.671,.813,'timber')
            b(q,0,.87,.721,.685,.11,'charcoal')
            b(q,-.35,.624,.331,.034,.183,'ink')
            b(q,-.371,.628,.279,.013,.128,'charcoal')
            b(q,-.372,.387,.219,.026,.216,'teal' if q<0 else 'slate')
            for j in range(3):
                a=j*tau/3+.19
                rod((q+.066*cos(a),-.394,.387+.066*sin(a)),(q+.066*cos(a+1.83),-.394,.387+.066*sin(a+1.83)),.012,'offwhite',5)
            for u in np.arange(-.259,.29,.082):b(q+u,-.342,.284,.012,.034,.477,'iron')
    with zone(1,'桌面 · 茶杯与餐盘',.002):
        for i,(u,v) in enumerate([(-98.91,225.98),(-91.22,225.97),(-82.69,226.069),(-75.31,226.33),(-94.41,222.02),(-87.15,222.02)]):
            z=.955 if v>224 else .971
            with local(u,v,i*49.85,z):
                cyl(.22,.127,.001,.013,.147,'offwhite',18)
                cyl(.22,.127,.013,.015,.108,'stoneCap',18)
                for x,y in [(.243,.142),(-.118,-.267)]:
                    cyl(x,y,.016,.161,.044,'offwhite',17,.056)
                    cyl(x,y,.059,.128,.054,'banner' if i%2 else 'chestnut',17,.056)
                    cyl(x,y,.16,.177,.058,'charcoal',16)
                    b(x,y-.055,.093,.02,.01,.023,'offwhite')
                b(-.194,.171,.012,.194,.147,.022,'stoneCap')
                b(-.194,.172,.027,.142,.162,.012,'offwhite')

