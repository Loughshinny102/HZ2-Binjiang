"""The small stone bridge, curved campus promenade, willow bank, pavilion and planted beds."""
from campus import *
from shapely import affinity
rng=rand.Random(4116)
from jade import lake, paths, center, walk, flats, ripples, approaches, plan, d, atBridge
CX,CY,BA=d[:3]
# The lake is registered to three long and wide lens images and two garden panoramas.
from lilies import water_garden as lotus
def catkins():
    """Bankside willow leaders that lean out over the water."""
    part(GARDEN,'碎心湖 · 垂柳长枝')
    from scipy.interpolate import CubicSpline
    from botany import blade
    g=rand.Random(28866)
    def grow(points,total,nb,spread,height,slim=1.):
        t=CubicSpline(np.linspace(0,1,len(points)),np.array(points),bc_type='natural')
        def twig(curve,r0,r1,n=5):
            for j,(u,v) in enumerate(pairwise(curve)):
                s=j/(len(curve)-1);s1=(j+1)/(len(curve)-1)
                rod(u,v,r0+(r1-r0)*s,'bark',n,r0+(r1-r0)*s1)
        twig([tuple(t(x)) for x in np.linspace(0,1,29)],.074*slim,.0052,9)
        for j in range(total):
            s=g.uniform(.369,1.)
            p=t(s);a=g.uniform(0.,tau)
            x,y,z=p
            u=g.uniform(.45,1.)*spread
            q=p+[u*cos(a),u*sin(a),g.uniform(-.34,.372)]
            branches=CubicSpline([0.,.55,1.],np.array([p,np.array([x,y,z+.14])+.57*(q-p)+[.071,-.048,.0],q]))
            with zone(1):
                twig([tuple(branches(i))for i in np.linspace(0,1,8)],.0082,.0021,5)
            for k in range(nb):
                tx,ty,tz=branches(g.uniform(.35,1.))
                beta=g.uniform(-.6,.6)+a+k*2.399
                dx=cos(beta);dy=sin(beta);w=g.uniform(.13,.51)
                z0=g.uniform(0.,.109)
                h=height*g.uniform(.45,1.11)
                def hang(d):
                    position=1.-(1.-d)**6
                    swing=w*position+.026*sin(7*d+beta)+.073*d
                    return tx+dx*swing+d*d*.26,ty+dy*swing+d*.043,tz+z0*position-h*d**1.33
                with zone(1):
                    twig([tuple(hang(i))for i in np.linspace(0,1,16)],.00247,.000432,4)
                    for n in range(34):
                        d=g.uniform(.046,1.)
                        xx,yy,zz=hang(d)
                        L=g.uniform(.064,.146)
                        angle=beta+2.399*n
                        blade((xx,yy,zz),L,g.uniform(.011,.022),angle,g.uniform(-1.13,.24)-.23*d,g.choice(['leaf2','leaf3','willow','willow','willow','bamboo']),g.random())
    grow([(-69.181,85.12,1.811),(-69.31,85.975,3.017),(-69.131,87.245,3.576),(-68.672,88.112,3.839),(-68.177,88.811,3.878),(-67.436,89.312,3.694),(-66.356,89.741,3.452)],11,4,.568,1.19)
    grow([(-56.60,90.41,2.083),(-56.631,90.876,3.184),(-56.917,91.44,4.161),(-57.289,92.104,4.816),(-58.205,92.54,5.381),(-58.951,93.17,5.466)],16,6,1.127,2.523,1.215)
    grow([(-52.08,96.46,2.212),(-52.869,97.43,3.411),(-53.46,98.626,4.341),(-55.032,99.496,4.541),(-56.284,99.911,3.866)],13,5,1.03,2.74,1.311)
def gallery():
    part(GARDEN,'竺可桢长廊 · 曲线柱列',bevel=.013)
    # Front edge of the walk follows the mapped curve. Arc length is used for letter spacing.
    line=LineString(plan['gallery_points'])
    mid=d[21]; half=d[33]*.5
    bot,high=mid-half,mid+half
    soff=bot-.061
    area=line.buffer(5.87,single_sided=True,cap_style=2)
    # Two straight covered links to the theatre, laboratory and classroom block.
    west=Polygon([(-97.96,128.24),(-90.13,122.9),(-85.11,126.48),(-77.82,126.91),(-77.82,135.36),(-97.96,135.36)])
    east=Polygon([(-41.23,102.57),(-34.86,102.57),(-34.86,112.1),(-39.08,112.08),(-42.03,116.18),(-43.14,111.94)])
    area=area.union(west).union(east).buffer(0)
    P(area,'paving',-.012,.250,'stone')
    P(area,'pier',soff-.112,.36,'limestone')
    P(area,'flat',soff+.255,high-soff-.245,'plaster')
    P(area.buffer(-.062),'slate',high+.012,.079)
    # Four adjacent bays measured on SC29/SC32. The oblique SC01/SC11
    # views agree with the same pitch. Continue it towards the hidden ends.
    back_posts=[]
    for i in 2.99+np.arange(11)*5.44:
        f=line.interpolate(i);n=line.interpolate(i+.075)
        with segment([f.x,f.y],[n.x,n.y]):
            for yy in (.61,5.31):
                cyl(0,yy,.238,soff+.011,.210,'pier',28)
                cyl(0,yy,.237,.386,.224,'stone',24)
                for z in (soff-.56,soff-.42,soff-.28):
                    cyl(0,yy,z,z+.012,.212,'gun',28)
            back_posts.append(xf(0,5.31,0)[:2])
            # The beam stops at the post. Its three dark grooves remain
            # visible from the lake, as on both close-up photographs.
            b(0,3.16,soff-.204,.345,5.10,.23,'plaster')
            cyl(2.19,2.97,soff-.207,soff-.101,.215,'darkmetal',18)
            ell(2.19,2.97,soff-.204,.209,.209,.134,'light',16,7)
            if i>12.7:b(0,4.88,.45,.104,.132,.51,'teal')
    # Plant spacing is independent of the structural bays. Preserve the
    # existing placement, order and pseudo-random sequence for all vegetation.
    for i in np.arange(.4,line.length-.2,4.51):
        f=line.interpolate(i)
        n=line.interpolate(i+.075)
        with segment([f.x,f.y],[n.x,n.y]):
            if 16.71<i<line.length-10.88:
                plant('bamboo',0,6.94,rng.uniform(3.78,5.25),rng.uniform(2.75,3.58))
                plant('privet',0,6.58,1.49,1.94)
        if 5<i<line.length-4:
            plant('hedge',f.x,f.y-.81,1.21,2.3,.07)
    part(GARDEN,'长廊 · 长椅与铁艺',bevel=.006)
    for n in np.arange(0,line.length-.05,.954):
        f=line.interpolate(n);g=line.interpolate(n+.954);L=f.distance(g)
        with segment([f.x,f.y],[g.x,g.y]):
            if n>12.3:
                # Resolve the curved bench against the rear post centres in
                # the local frame of this chord. Keep the uninterrupted front
                # slats and return the inner slats around the actual cylinders.
                dx=(g.x-f.x)/L;dy=(g.y-f.y)/L
                posts=[]
                for px,py in back_posts:
                    u=(px-f.x)*dx+(py-f.y)*dy
                    v=(py-f.y)*dx-(px-f.x)*dy
                    if -.4<u<L+.4:posts.append((u,v))
                def board(y,z,extra,depth,height,mat):
                    a=-extra*.5;end=L+extra*.5
                    for u,v in posts:
                        d=max(0.,abs(v-y)-depth*.5)
                        if d>=.222:continue
                        span=sqrt(.222**2-d**2)
                        if u-span>a+.024:B(a,min(end,u-span),y-depth/2,y+depth/2,z-height/2,z+height/2,mat)
                        a=max(a,u+span)
                        if a>=end:return
                    if end>a+.024:B(a,end,y-depth/2,y+depth/2,z-height/2,z+height/2,mat)
                for j in range(5):board(4.77+j*.135,.754,.073,.124,.092,'timber')
                if int(n)%4==1 and n+4.54<line.length:
                    def brace(t):
                        u=n+4.37*t;p=line.interpolate(u);q=line.interpolate(u+.075)
                        s=4.87/p.distance(q)
                        a=p.x-f.x-(q.y-p.y)*s;b1=p.y-f.y+(q.x-p.x)*s
                        return a*dx+b1*dy,b1*dx-a*dy,.268+.416*sin(pi*t)
                    pipe([brace(t)for t in np.linspace(0,1,21)],.058,'teal',6)
            if 12.3<n<line.length-2.21:
                for j in range(4):board(5.32+j*.021,1.04+j*.143,.023,.072,.113,'chestnut')
                board(5.36,1.61,.066,.105,.086,'teal')
                if int(n)%2==0 and all(abs(u)>.269 for u,_ in posts):
                    b(0,5.39,1.028,.065,.11,1.25,'teal')
            if n<2.4 or n>line.length-1.66:continue
            rail(0,L+.015,.14,.253,.92,space=.168)
            if int(n)%3==0:
                pipe([(a,.103,b1)for a,b1 in arc(L*.5,.674,.174,.235,n=15)],.023,'gun',5)
            if int(n)%2==0 and (n<=12.3 or all(abs(u-L*.5)>.294 for u,_ in posts)):
                b(L*.5,5.03,.49,.096,.68,.49,'gun')
    part(GARDEN,'长廊题语 · 弧形石檐与横幅')
    begin=d[19]-6.042;finish=d[19]+d[20]*26+1.92
    from shapely.ops import substring
    for p,q in pairwise(substring(line,begin,finish).coords):
        with segment(p,q):
            length=dist(p,q)
            B(-.014,length+.014,-.09,.32,bot+.113,high-.103,'banner')
            b(length*.5,.04,high-.005,length+.039,.59,.208,'limestone')
            b(length*.5,.04,bot+.022,length+.039,.55,.184,'limestone')
            with zone(1):
                b(length*.5,-.099,bot+.138,length+.016,.042,.017,'joint')
                b(length*.5,-.099,bot+.154,length+.016,.035,.011,'seal')
    txt='培养有家国情怀与人文精神，追求卓越、引领未来的时代青年'
    for i,ch in enumerate(txt):
        v1=d[19]+d[20]*i
        p,q=line.interpolate(v1),line.interpolate(v1+.046)
        with segment((p.x,p.y),(q.x,q.y)):
            label(ch,0,-.108,mid if ch not in '、，' else mid-.195,.804 if ch not in '、，' else .249,.824 if ch not in '、，' else .292,'offwhite','hei',.015)
    p,q=line.interpolate(d[19]-1.366),line.interpolate(d[19]-1.321)
    with segment((p.x,p.y),(q.x,q.y)):
        # Raised twin rings and the three-leaf emblem visible at the start of the panel.
        for r0 in (.463,.431,.346):
            pipe([(r0*cos(a),-.11,mid+r0*sin(a))for a in np.linspace(0,tau,60)],.013,'offwhite',6)
        for th in [pi*.5,pi*7/6,pi*11/6]:
            def petal(r,v):
                return (r*cos(th)-v*sin(th),-.118,mid+r*sin(th)+v*cos(th))
            for u,v in pairwise(np.linspace(.001,1.,21)):
                r0=.021+.298*u;r1=.021+.298*v
                w0=.123*sin(pi*u)**.75;w1=.123*sin(pi*v)**.75
                Q(petal(r0,-w0),petal(r1,-w1),petal(r1,w1),petal(r0,w0),'offwhite')
        for a in np.linspace(.183,pi-.183,17):rod((.387*cos(a),-.106,mid+.387*sin(a)),(.387*cos(a),-.122,mid+.387*sin(a)),.014,'offwhite',6,caps=True)
    # Planting on the curved walk and stems trained over the front edge.
    # The large masses match the summer aerial, fine twigs read in the March images.
    part(GARDEN,'竺可桢长廊 · 藤蔓')
    gen=rand.Random(5848)
    for j in range(74):
        t=gen.uniform(.6,line.length-.56)
        f,n=line.interpolate(t),line.interpolate(t+.062)
        with segment([f.x,f.y],[n.x,n.y]):
            w=gen.uniform(1.77,3.86)
            y=gen.uniform(.69,4.59)
            s=.416+.535*abs(sin(t*.214))**3
            h=gen.uniform(1.11,2.394)*s
            plant(gen.choice(['twig','boxwood','shrub','twig']),0,y,h,w,high+.031,gen.randrange(109390),gen.uniform(0,tau))
    for t in np.arange(.71,line.length-.81,1.573):
        f,n=line.interpolate(t),line.interpolate(t+.062)
        with segment([f.x,f.y],[n.x,n.y]):
            for k in range(3):
                h=gen.uniform(.214,.958)
                x=gen.uniform(-.642,.679)
                curve=[(x+.186*sin(j*5.+h),.93-1.3*j,high+.237+sin(j*pi)*h-.218*j**4)for j in np.linspace(0,1,13)]
                pipe(curve,.0071,'bark',4)
                for u,v,r in curve:
                    for m in range(3):
                        a=gen.uniform(.0,6.2831);l=gen.uniform(.052,.141)
                        pt=(u+l*cos(a),v+l*sin(a),r+gen.uniform(-.047,.166))
                        rod((u,v,r),pt,.0024,'bark',4,.000861)
                        with zone(1):
                            for i in range(4):
                                aa=a+2.399*i;q=gen.uniform(.086,.175)
                                dx,dy=cos(aa)*q,sin(aa)*q
                                X,Y,Z=pt
                                Q(pt,(X+.43*dx-.193*dy,Y+.43*dy+.193*dx,Z+.037),(X+dx,Y+dy,Z+gen.uniform(-.076,.113)),(X+.43*dx+.193*dy,Y+.43*dy-.193*dx,Z+.017),gen.choice(['leaf2','leaf','leaf3','bamboo']))
    from memorabilia import gold_wall
    gold_wall()
    part(GARDEN,'竺可桢长廊 · 端点接廊')
    with local(-90.11,124.07,145):
        b(4.01,0,mid,8.46,5.73,high-bot,'limestone')
        for x in [1.18,4.47,7.43]:
            for y in [-1.9,1.9]:cyl(x,y,.04,bot+.039,.32,'pier')
    b(-37.21,107.38,mid,10.53,5.92,high-bot,'limestone')
def pavilion():
    part(GARDEN,'林下六角亭',bevel=.012)
    x,y=-114.27,76.13
    with local(x,y,15):
        cyl(0,0,.07,.348,3.14,'stone',6)
        cyl(0,0,.35,.647,2.86,'archstone',6)
        for x,y in arc(0,0,2.14,n=6)[:-1]:
            cyl(x,y,.64,.98,.24,'stone',8)
            cyl(x,y,.98,3.57,.163,'timber',12)
        for j in range(6):
            with local(0,0,j*60):
                b(1.82,0,3.61,.29,2.62,.34,'frameCu')
                if j%3:b(1.89,0,1.10,.45,2.18,.129,'timber')
                def v(t,ang):return (cos(ang)*(3.3-t*3.2),sin(ang)*(3.3-t*3.2),3.667+2.44*t*t+.361*(1-t)**2*cos(ang*6))
                for u in range(8):
                    for w in range(10):
                        s=w*pi/30;e=(w+1)*pi/30
                        Q(v(u/8,s),v(u/8,e),v((u+1)/8,e),v((u+1)/8,s),'roof')
                pipe([v(t,0)for t in np.linspace(0,1,14)],.11,'roofedge')
        ell(0,0,6.11,.201,.201,.3,'bronze')
def pond():
    part(GARDEN,'碎心湖 · 水体与山石')
    P(lake.buffer(.45),'boulder',-.05,.159)
    P(lake,'lake',.116)
    border=lake.exterior
    from jade import camera_strip
    for i in np.arange(0,border.length,.511):
        q=border.interpolate(i)
        if center.distance(q)<1.42 or walk.distance(q)<.821:continue
        S=rng.uniform(.657,1.163)
        hi=.393 if q.y<92.5 else .572
        for j in range(2):
            u,v=q.x+rng.uniform(-.181,.17),q.y+rng.uniform(-.195,.159)
            rock(u,v,.113,S*.462,S*.386,rng.uniform(.188,hi)*(.637 if j else 1),
                 rng.choice(['shoreRock','bridgeGranite','shoreRock','bridgeRock']),i*11.2+j+65,.296,13 if j else 17,9 if j else 12,True)
        if rng.random()<.394:plant('grass' if rng.random()<.71 else 'fern',q.x,q.y,rng.uniform(.29,.643),rng.uniform(.48,.89),.245)
    # A dark pocket behind each of these half-submerged stones deepens the silhouette.
    for j,(x,y,h)in enumerate([(-73.95,96.4,.96),(-70.71,103.14,.55),(-63.48,90.15,.295),(-54.77,101.04,.82),(-68.4,112.56,.68)]):
        rock(x,y,.211,.467,.372,h,'shoreRock',88+j,.384,26,19,True)
    with zone(1):
        for i in range(734):
            q=border.interpolate(rng.uniform(0,border.length))
            x,y=q.x+rng.gauss(0,2.36),q.y+rng.gauss(0,2.37)
            if not lake.contains(Point(x,y)):continue
            with local(x,y,rng.uniform(0,360)):slab(0,0,.126,rng.uniform(.025,.094),.024,rng.choice(['leaf','leaf3','petal4','leaf5']))
    # Jagged, half-submerged standing stone on the southeastern point of the bank.
    for j,(x,y,z,rx,ry,rz)in enumerate([(-59.967,93.283,.482,.596,.749,.629),(-59.919,93.501,.964,.362,.299,.591),(-60.081,93.548,1.429,.163,.216,.316),(-60.507,93.338,.618,.415,.349,.317),(-59.613,93.076,.453,.455,.371,.604)]):
        rock(x,y,z,rx,ry,rz,'shoreRock',419+j,.324,19,13,True)
    # Shore planting: unbroken strands of low grasses, taller clumps and red tips.
    g=rand.Random(48791)
    for u,v,h in [(-71.13,86.434,1.781),(-71.032,87.054,1.623),(-73.171,87.512,1.421),(-71.01,105.04,1.046),(-70.73,106.85,.78),(-71.23,108.21,1.08),(-71.78,104.48,.621),(-71.86,103.35,.51),(-70.87,109.12,1.06),(-72.06,99.31,.709),(-61.28,91.77,.876),(-60.88,91.93,1.124),(-69.62,86.47,.616),(-69.08,86.12,.89),(-67.43,86.88,.621),(-63.51,87.31,.685),(-63.592,89.26,1.06),(-64.34,88.63,.633),(-50.62,99.81,1.174),(-52.16,98.82,1.127),(-45.86,96.72,1.23),(-48.21,98.12,.671)]:
        for j in range(16):
            x=u+g.gauss(0.,.665);y=v+g.gauss(0.,.617)
            ht=h*g.uniform(.369,1.021) if j else h
            if x<-71 and y>100:ht=min(ht,.89)
            typ=g.choice(['redtip','redtip','boxwood','privet']) if x>-70 else g.choice(['grass','fern','twig','grass','boxwood'])
            if j<=2:typ='twig' if x<-70 else 'redtip'
            if 84.<y<88.1 and x<-69.:typ=g.choice(['redtip','boxwood','redtip','privet'])
            plant(typ,x,y,ht,g.uniform(1.26,2.69)*ht,.045,g.randrange(101412),g.uniform(0,tau))
    for x,y,h,w in [(-44.256,95.674,5.381,5.618),(-43.233,92.234,3.473,3.159),(-53.916,97.133,3.866,3.961),(-58.201,95.612,5.213,5.566)]:
        plant('cherry',x,y,h,w,.018,g.randrange(110777),g.uniform(0,tau))
    lotus();approaches();gallery();pavilion();catkins()
