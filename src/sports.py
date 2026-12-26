"""Sport precinct. 80 m straights and 0.30 m measurement offset, see trackfit.py."""
from architecture import *
TRACK='08  田径场与室外球场'
COURTS='09  风雨球场与看台'
GYM='10  君复体育馆与游泳馆'
NORTH='11  教学综合楼与东门'
cx,cy=168.72,102.48
radius=120/pi-.30
lane=1.22
straight=200-pi*(radius+.30)
S=straight/2
def ringpts(r):
    return arc(0,S,r,r,0,180,104)+arc(0,-S,r,r,180,360,104)
def goal(x,y,w=5,h=2.18,ang=0):
    with local(x,y,ang,.155):
        for sign in [-1,1]:
            a=sign*w/2
            rod((a,0,0),(a,0,h),.066,'white',9)
            rod((a,1.36,.06),(a,.52,h),.031,'white')
            rod((a,0,h),(a,.52,h),.036,'white')
            rod((a,0,.06),(a,1.36,.06),.052,'white')
        for yy,zz,r in [(0,h,.063),(1.36,.06,.041),(.52,h,.034)]:
            rod((-w/2,yy,zz),(w/2,yy,zz),r,'white')
        with zone(1):
            for xx in np.linspace(-w/2,w/2,int(w/.18)+1):
                rod((xx,1.36,.06),(xx,.52,h),.008,'white',4)
            for t in np.linspace(0,1,13):
                z=.06+(h-.06)*t;yy=1.36*(1-t)+t*.52
                rod((-w/2,yy,z),(w/2,yy,z),.008,'white',4)
                for a in [-w/2,w/2]:rod((a,0,z),(a,yy,z),.006,'white',4)
def field():
    part(TRACK,'400 m · 八道塑胶跑道')
    with local(cx,cy,.3):
        out=radius+8*lane
        # Single contiguous surface with no underlying red faces below the grass.
        # The short triangle at the end of the sprint straight is part of the red run-out.
        oval=Polygon(ringpts(out+.56))
        extension=rect(-out-1.01,-65.51,-radius+.26,73.57)
        verge=Polygon([(-out-.7,-49.75),(-out-3.992,-49.75),(-out-1.981,58.91),(-out-.84,59.96)])
        apron=Polygon([(-radius-.19,62.1),(-radius-.19,73.57),(-34.041,73.57),(-31.66,64.04)])
        spur=rect(out+.49,-38.7,out+8.31,22.3)
        turf=Polygon(ringpts(radius-.50)).intersection(rect(-40,-52.31,40,54.986))
        shoulder=Polygon([(5.48,58.41),(25.26,58.41),(8.79,69.32),(6.47,65.31),(5.63,61.77)]).buffer(.64,quad_segs=4)
        ground=unary_union([oval,extension,verge,apron,spur])
        P(ground.difference(turf).difference(shoulder),'run',-.009,.157,'concrete')
        # A slotted drain at the inner curve follows the lawn margin.
        with zone(1):
            arc0=radius-.341
            for y,a0 in [(S,0.),(-S,pi)]:
                ribbon([(arc0*cos(a+a0),y+arc0*sin(a+a0))for a in np.linspace(.02,pi-.02,186)],.048,.1491,'drainSlot')
                for a in np.arange(a0+.03,a0+pi-.026,.0143):
                    x,r=cos(a),sin(a)
                    ln((arc0-.049)*x,y+(arc0-.049)*r,(arc0+.049)*x,y+(arc0+.049)*r,.036,.1497,'drainSlot')
        for k in range(9):
            pts=ringpts(radius+lane*k)
            ribbon(pts,.056 if k else .071,.1499,'trackPaint',True)
        for k in range(9):
            xx=-radius-k*lane
            ln(xx,-65.47,xx,73.24 if k in (0,8) else 70.,.052,.15,'trackPaint')
        for y in [-S,60.,70.,73.24]:
            ln(-out,y,-radius,y,.058,.1505,'trackPaint')
        for k in range(8):
            xx=-radius-(k+.5)*lane
            # See lane lettering on the contractor's broadside and long views.
            # South finish faces the stands, north start faces the sprint queue.
            for y,theta in [(-39.34,-90.),(72.58,180.)]:
                with local(xx,y,theta):
                    label(str(k+1),0.,0.,.149,.508,.876,'trackPaint','num',.003,True)
            rr=radius+k*lane
            if k:
                angle=(tau*(k*lane-.10))/(rr+.2)
                for h1 in [0,.69,.74]:
                    a=angle+h1/rr;dx,dy=-cos(a),-sin(a)
                    ln(dx*rr,dy*rr-S,dx*(rr+lane),dy*(rr+lane)-S,.052,.1509,'trackPaint')
            for k2 in range(-5,6):
                ln(xx-.49,k2*7.35,xx-.29,k2*7.35,.051,.1511,'yellow' if k2%2==0 else 'trackPaint')
        for t in [0,1]:
            pts=[(-(radius+r),-S-sqrt(max(0,r*2*straight-r*r))*.184+t*.57) for r in np.linspace(0,8*lane,20)]
            ribbon(pts,.058,.1513,'trackPaint')
        for x in [-2.13,2.13]:ln(x,55.1,x,S+radius,.054,.1505,'trackPaint')
        # 200 m stagger and takeover marks on the bend beside the start of the sprint straight.
        for k in range(8):
            rr=radius+k*lane
            a=pi*(k*lane-(.10 if k else 0))/(rr+.20)
            for d1 in [0,.774]:
                t=a+d1/rr;dx,dy=-cos(t),sin(t)
                ln(dx*rr,S+dy*rr,dx*(rr+lane),S+dy*(rr+lane),.048,.1517,'trackPaint')
            for ofs in [-4.17,-2.31]:
                t=a+ofs/rr
                if t<0:continue
                u,v=-cos(t),sin(t)
                ln((rr+.5)*u,S+(rr+.5)*v,(rr+.85)*u,S+(rr+.85)*v,.054,.1519,'yellow' if ofs==1.24 else 'trackPaint')
        # Short white witness marks where the sprint straight crosses the bend.
        for k in range(8):
            rr=radius+k*lane
            for t in np.arange(.196,.733,.051):
                x,y=-(rr+.639)*cos(t),S+(rr+.639)*sin(t)
                if x < -radius+3.7:
                    ln(x-.169*cos(t),y+.169*sin(t),x+.169*cos(t),y-.169*sin(t),.047,.1518,'trackPaint')
        ribbon([(r,55.9+.036*r*r) for r in np.arange(-2.59,2.599,.18)],.063,.15,'trackPaint')
        part(TRACK,'中央天然草坪与跳远区')
        # Current west shoulder is red in the track-level view. Retain only the
        # eastern island from the overhead survey. The old pair is shown by early_court.
        P(shoulder,'field',.042,.111,'turf')
        stripes=[]
        for idx in range(1,12,2):
            y0=-52.31+idx*8.946
            stripes.append(turf.intersection(rect(-40,y0,40,y0+8.946)))
        dark=unary_union(stripes)
        P(turf.difference(dark),'field',.052,.106,'turf')
        P(dark,'field2',.052,.106,'turf')
        for side in [-1,1]:
            goal(-.45,54.62 if side>0 else -51.78,5.1,2.04,0 if side>0 else 180)
            for yy in [-22.51,21.12]:
                goal(side*36.4,yy,3.1,1.38,-90 if side>0 else 90)
        B(out+3.11,out+7.83,-36.8,-28.93,.147,.159,'sand')
        for i in range(3):ln(out+4+i*1.16,-28.93,out+4+i*1.16,19.78,.053,.1507,'trackPaint')
        for i in [-28.9,-26.71,19.78]:ln(out+4,i,out+6.3,i,.065,.19,'white')
        for y in [27.78]:
            b(out+6.9,y,.78,2.73,5.31,1.49,'limestone')
            b(out+6.9,y,1.57,2.89,5.48,.16,'flat')
            b(out+6.9,y,1.73,2.04,4.19,.2,'solar')
    from courts import courts_se
    courts_se()
def fence(path,h,spacing=2.82,meshgrid=True):
    for p,q in pairwise(path):
        with segment(p,q):
            w=dist(p,q)
            for x in np.linspace(0,w,ceil(w/spacing)+1):
                cyl(x,0,.05,h,.056,'sportgreen',6)
            for z in [.25,h*.56,h-.04]:b(w/2,0,z,w,.087,.078,'sportgreen')
            if meshgrid:
                with zone(1):
                    for u in np.arange(.24,w,.169):b(u,0,h*.52,.011,.012,h*.94,'gun')
                    for z in np.arange(.22,h,.165):b(w/2,0,z,w,.014,.013,'gun')
def hoop(x,y,a):
    with local(x,y,a):
        b(0,-1.23,.4,1.52,1.51,.54,'sportgreen')
        b(0,-1.21,1.92,.29,.31,3.50,'sportgreen')
        rod((0,-1.22,3.60),(0,.91,3.60),.121,'sportgreen')
        rod((0,-1.28,2.76),(0,.5,3.56),.081,'sportgreen')
        strip(0,.92,3.69,1.87,1.21,'clearblue')
        for xx in [-.94,.94]:b(xx,.943,3.69,.063,.081,1.22,'sportgreen')
        for z in [3.08,4.30]:b(0,.943,z,1.94,.072,.078,'sportgreen')
        for xx in [-.31,.31]:b(xx,.969,3.34,.036,.044,.48,'white')
        b(0,.99,3.576,.63,.044,.04,'white')
        pipe([(u,v,3.164) for u,v in arc(0,1.26,.256,n=15)],.027,'orange',6)
        with zone(1):
            for i in range(12):
                a=i*tau/12
                for d in [-.61,.61]:
                    rod((cos(a)*.253,1.26+sin(a)*.253,3.15),(cos(a+d)*.157,1.26+sin(a+d)*.157,2.71),.009,'white',4)
def court(x,y):
    B(x-7.74,x+7.74,y-14.14,y+14.14,.132,.158,'court')
    ribbon([(x-7.5,y-14),(x+7.5,y-14),(x+7.5,y+14),(x-7.5,y+14)],.086,.165,'white',True)
    ln(x-7.5,y,x+7.5,y,.055,.166,'white')
    ribbon(arc(x,y,1.8),.068,.167,'white')
    for sign in [1,-1]:
        with local(x,y+14*sign,0 if sign<0 else 180):
            hoop(0,0,0)
            slab(0,2.93,.16,4.9,5.86,'courtR')
            for u in [-1,1]:
                ln(u*2.45,0,u*2.45,5.83,.071,.166,'white')
                ln(u*6.6,0,u*6.6,2.95,.062,.166,'white')
            ln(-2.45,5.8,2.45,5.8,.065,.166,'white')
            ribbon(arc(0,5.8,1.8),.056,.166,'white')
            ribbon(arc(0,1.53,6.75,6.75,12,168),.065,.166,'white')
def sportsroof():
    from covered import build_covered
    from sportstiming import timing_gate
    build_covered()
    timing_gate()
    from fieldfixtures import north_lighting
    north_lighting()
    stands()
def history_board():
    """Reconstructed school-history slide with an original layered mountain drawing."""
    # Scale the existing drawing and its detached text to the 6.09 m screen.
    import architecture as draw
    scale=6.09/6.63
    def z(v):return 3.215+scale*(v-3.215)
    def at(p):return (p[0],p[1],z(p[2]))
    def b(x,y,v,w,d,h,mat):draw.b(x,y,z(v),w,d,h*scale,mat)
    def strip(x,y,v,w,h,mat):draw.strip(x,y,z(v),w,h*scale,mat)
    def Q(a,b1,c,d,m):draw.Q(at(a),at(b1),at(c),at(d),m)
    def tri(a,b1,c,m):draw.tri(at(a),at(b1),at(c),m)
    def label(text,x,y,v,w,h,*more):draw.label(text,x,y,z(v),w,h*scale,*more)
    b(0,-6.31,6.53,19.28,.45,6.63,'gun')
    b(0,-6.58,6.53,19.05,.16,6.42,'ledMist')
    # Low mountains and reflections across the river, drawn in the plane of the screen.
    def ridge(az,Y,base,ht,k,m):
        xs=np.linspace(-9.48,9.48,126)
        heights=[base+ht*(.51+.29*sin(u*1.27+az)+.16*sin(u*2.63-.61+az)+.059*sin(u*6+1.2)+.043*cos(13.73*u+az)) for u in xs]
        for a,v,b1,w in zip(xs,heights,xs[1:],heights[1:]):
            Q((a,Y,k),(b1,Y,k),(b1,Y,w),(a,Y,v),m)
    a=arc(-5.57,8.12,.94,n=52)
    for i in range(52):tri((-5.57,-6.668,8.12),(a[i][0],-6.668,a[i][1]),(a[i+1][0],-6.668,a[i+1][1]),'ledMoon')
    ridge(.92,-6.677,6.95,1.44,3.38,'ledJade')
    ridge(2.9,-6.685,6.36,1.43,3.38,'ledPeak')
    ridge(1.3,-6.693,5.78,1.32,3.38,'ledHill')
    strip(.0,-6.705,4.85,18.94,1.24,'ledPeak')
    ridge(3.61,-6.712,3.69,1.32,3.38,'ledInk')
    for j in range(9):strip(-6.49+.64*cos(j*1.75),-6.717,5.37-.08*j,.23+.73*(1-j/9),.019,'ledMoon')
    for align in [-1,1]:strip(3.16+align*1.04,-6.724,6.55,.044,6.34,'ledMoon')
    strip(3.16,-6.727,6.55,1.84,6.32,'ledScroll')
    for i,c in enumerate('杭州第二中学'):
        label(c,3.16,-6.749,8.967-i*.963,.763,.754,'ledInk','script',.011)
    label('1951',-2.41,-6.751,7.26,3.52,1.134,'ledScroll','num',.014)
    label('年',-.018,-6.751,7.13,.66,.678,'ledMoon','kai',.012)
    label('两 校 合 并',-2.15,-6.753,5.94,3.47,.536,'ledMoon','kai',.013)
    label('浙江省杭州第二中学',-2.15,-6.753,5.07,6.42,.486,'ledScroll','kai',.01)
    with zone(1):
        for i in range(5):
            pos=6.37
            strip(pos,-6.74,5.65+.43*i,1.45-.159*i,.117,'ledHill')
            strip(pos,-6.74,5.86+.43*i,1.05-.16*i,.347,'ledHill')
        strip(6.37,-6.741,7.97,.053,.53,'ledHill')
def stands():
    from grandstand import build_stand
    build_stand(COURTS,history_board)

def gym():
    """SC30, SC39 and 2025/26 close views, checked against two high-angle field photographs."""
    # Faces are modelled in their own frame, with +y directed into the hall.
    # Match the west wall, cornice, hood, canopy and stair anchors in fit_pool.
    def brow(half,top,seams):
        # Elliptical rolled nose and continuous soffit, with thin joint covers.
        p=[(-.015,top),(-1.54,top)]
        p.extend((-.80-.74*cos(t),top-.112-.745*sin(t))for t in np.linspace(0,pi/2,10))
        p.append((-.015,top-.857))
        n=len(p)
        verts=[(u,v,z)for u in (-half,half)for v,z in p]
        faces=[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)]
        # Source exporter accepts triangles and quads only.
        for j in range(1,n-1):
            faces.extend([(0,j+1,j),(n,n+j,n+j+1)])
        mesh(verts,faces,'limestone',[False]+[True]*(n-3)+[False]*(len(faces)-n+2))
        with zone(1):
            for u in seams:
                for a0,a1 in zip(p[1:-1],p[2:]):
                    rod((u,a0[0]-.002,a0[1]-.002),(u,a1[0]-.002,a1[1]-.002),.012,'grout',4)
    def upper(span,n,pitch,reach,top,seams):
        # Twin lights in a recessed strip. Diamond centres follow the projecting fins.
        left=-span*.5
        posts=[(i-(n-1)*.5)*pitch for i in range(n)]
        b(0,-.155,12.835,span,.31,1.704,'soffit')
        b(0,-.204,12.025,span+.04,.363,.092,'limestone')
        for u0,u1 in zip([left]+posts,posts+[-left]):
            end=(u0==left or u1==-left)
            win((u0+u1)/2,-.31,12.364,u1-u0-(.335 if end else .445),.727,
                1 if end else 2,'glass2' if end else 'glass','frame',False,0,.083,.051)
        for u in posts:
            b(u,-.583,12.789,.303,.744,1.801,'offwhite')
            with zone(1):
                b(u,-.619,11.917,.341,.748,.074,'frame')
                # A fine incised joint below each pale diamond.
                b(u,-.009,10.455,.024,.04,2.919,'brickL')
            Q((u-.202,-.046,11.071),(u,-.046,10.87),(u+.202,-.046,11.071),(u,-.046,11.272),'stoneCap')
        brow(reach,top,seams)
    def wing(span,inner):
        # The end cheeks project over the lower concrete side bays.
        width=.5*span-inner
        for s in [-1,1]:
            u=s*(span*.5-width*.5)
            for lo,hi,depth,m in [(1.532,4.186,.208,'pier'),(4.186,4.324,.376,'soffit'),
                                  (4.324,4.948,.317,'brick'),(4.948,4.985,.25,'joint'),
                                  (4.985,9.823,.303,'brick'),(9.823,9.946,.241,'brick')]:
                B(s*inner,s*span*.5,-depth,0.,lo,hi,m)
            win(s*(span*.5-3.03),-.214,2.645,1.69,1.474,2,'glass2','frame',False,.435,.107,.074)
            with zone(1):
                for z in [2.055,3.377]:
                    b(u,-.208,z,width-.07,.018,.018,'grout')
                for j in range(1,4):
                    b(s*(inner+j*width/4),-.302,7.426,.025,.026,4.871,'brickL')
    def pilaster(u,lo,hi,w=.329):
        b(u,-.338,(lo+hi)*.5,w,.455,hi-lo,'offwhite')
        b(u,-.374,hi-.465,w+.072,.597,.927,'white')
        b(u,-.385,hi-.985,w+.115,.668,.084,'pier')
        b(u,-.381,hi-1.085,w+.064,.622,.101,'stoneCap')
        with zone(1):
            b(u,-.358,hi-1.18,w+.103,.622,.068,'pier')
    def ribbon(half,pitch,n,z):
        b(0,-.191,z-.189,2*half,.253,.364,'pier')
        b(0,-.189,z+.393,2*half,.191,.803,'joint')
        arr=[(i-(n-1)*.5)*pitch for i in range(n)]
        for a0,a1 in zip([-half]+arr,arr+[half]):
            gap=a1-a0
            if gap<.665:continue
            edge=gap<2.
            win((a0+a1)*.5,-.295,z,gap-(.356 if edge else .543),.719,1 if edge else 2,'glass2','frame',False,0,.088,.058)
    def long_side(north):
        # SC30 looks south at the north wall. The south wall is observed from above in
        # the track contractor's first photograph. The four larger piers bound three
        # window groups. The 21 upper fins include the obscured ends, inferred from
        # equal pitch and the observed roof/wing dimensions in the two photographs.
        pitch=(w-3.204)/20
        half=pitch*7.51
        upper(w,21,pitch,half+.548,9.884,[i*pitch for i in [-6,-2,2,6]])
        wing(w,half)
        b(0,-.073,5.245,2*half,.246,7.64,'redstone')
        b(0,-.106,1.741,2*half+.055,.417,.325,'pier')
        grid=[j*pitch for j in (-6,-2,2,6)]
        sill=1.991 if north else 2.36
        top=4.549 if north else 5.158
        for lx,rx in zip([-half]+grid,grid+[half]):
            edge=lx==-half or rx==half
            reveal=.478 if north else .538
            left=lx+pitch*(reveal if lx>-half else .489)
            right=rx-pitch*(reveal if rx<half else .489)
            length=right-left
            u=(left+right)*.5
            win(u,-.203,sill,length,top-sill,2 if edge else 6,'glass2','frame',True,.68,.143,.067)
            with zone(1):
                b(u,-.351,sill+.316*(top-sill),length,.062,.044,'frame')
                b(u,-.282,top+.072,length+.16,.219,.089,'frame')
            # Paired ventilation lights visible above the ground in the court view.
            if north:
                for t in np.arange(lx+pitch*.665,rx-.292,pitch):
                    if t+.628>rx-.065:continue
                    b(t,-.146,.753,1.323,.11,.468,'pier')
                    strip(t,-.207,.753,1.188,.342,'inside')
                    with zone(1):
                        b(t,-.214,.753,.047,.052,.358,'frame')
                        for j in [-1,0,1]:b(t,-.223,.753+j*.086,1.168,.029,.022,'gun')
        ribbon(half-.212,pitch,15,8.054)
        for j in range(-7,8):
            u=j*pitch
            wide=j in (-6,-2,2,6)
            pilaster(u,1.846 if wide else top+.137,9.035,.49 if wide else .315)
            if not wide:b(u,-.352,top+.176,.395,.565,.11,'limestone')
        for s in [-1,1]:
            b(s*(half-.172),-.274,6.785,.357,.576,4.61,'limestone')
            if north:
                # Keep the end bed behind the fence and clear of the new membrane truss.
                u=s*(w*.25+half*.5)
                b(u,-2.012,.576,6.136,2.667,.874,'stone')
                b(u,-2.012,1.041,6.21,2.743,.128,'stoneCap')
                b(u,-2.012,1.118,5.99,2.531,.047,'soil')
    def east_apron(height):
        # Track photo no. 2. From the field the smaller staircase is flanked by
        # two dark recessed bays with pale dividers and a rounded planter at each end.
        # Only the exterior of the recesses is represented.
        for s in [-1,1]:
            B(s*4.387,s*4.99,-5.159,-.107,.041,height+.156,'pier')
            B(s*4.347,s*5.031,-5.202,-.089,height+.121,height+.232,'stoneCap')
            B(s*4.86,s*11.372,-2.786,-.197,.036,height-.154,'inside')
            B(s*4.92,s*11.442,-2.884,-.19,height-.187,height+.036,'steps')
            B(s*4.968,s*11.386,-4.538,-2.754,.052,.126,'darkPave')
            B(s*4.978,s*11.389,-4.699,-4.523,.042,.161,'stoneCap')
            for i in range(4):
                u=s*(5.05+2.074*i)
                b(u,-2.934,.866,.148,.467,1.614,'concrete')
                with zone(1):
                    b(u,-2.887,1.528,.232,.62,.129,'pier')
            for i in range(3):
                u=s*(6.087+2.074*i)
                strip(u,-2.818,.813,1.847,1.304,'glass3')
                with zone(1):
                    b(u,-2.83,.853,.041,.032,1.395,'darkmetal')
                    b(u,-2.834,1.124,1.893,.041,.038,'darkmetal')
            # Rounded masonry rather than a row of flower pots here.
            a=s*13.518
            for margin,z,h,m in [(-.04,.042,1.149,'archstone'),(.011,1.191,.13,'granite'),(-.149,1.321,.041,'soil')]:
                r=2.189+margin
                footprint=arc(a,-2.494,r,2.012+margin,180,360,18)
                footprint.extend([(a+r,-.334),(a-r,-.334)])
                P(footprint,m,z,h)
            # Preserve the existing two random draws per plant in the shared scene.
            for j in range(3):
                plant('boxwood',a+.992*(j-1),-3.093+.312*abs(j-1),1.421+.153*cos(j),1.872,1.298)
            for j in range(4):
                plant('privet',a+1.012*(j-1.5),-1.443,1.173+.121*sin(j),1.581,1.286)
            for j in range(7):
                t=(j+1)*pi/8
                plant('fern',a+1.916*cos(t),-2.411-1.591*sin(t),.496+.061*cos(j),.756,1.298)
    def entrance(west):
        pitch=2.306
        height=1.663
        half=8.41
        upper(d,13,2.376,8.55,9.72,[-6.745,0,6.745])
        wing(d,half)
        b(0,-.074,5.319,2*half,.244,7.08,'redstone')
        # Stair nosings resolve as eleven rises in the full SC39 frame.
        toe=4.83 if west else 5.455
        step_width=7.42 if west else 4.428
        tread=.318 if west else .346
        for j in range(11):
            rise=.035+(j+1)*(height-.035)/11
            y0=-toe+j*tread
            half_step=step_width-.0075*j
            B(-half_step,half_step,y0,y0+tread,.035,rise-.046,'steps')
            B(-half_step-.013,half_step+.013,y0-.043,y0+tread,rise-.046,rise,'stoneCap')
        B(-7.43,7.43,-toe+11*tread,.04,.035,height,'steps')
        b(0,-.227,5.338,16.337,.548,.161,'limestone')
        for s in [-1,1]:
            b(s*8.166,-.302,6.563,.394,.524,4.646,'offwhite')
            win(s*7.514,-.207,1.757,.925,2.133,1,'glass2','frame',False,.643,.123,.059)
            win(s*7.514,-.207,4.457,.925,.722,1,'glass2','frame',False,0,.123,.059)
            with zone(1):
                b(s*7.514,-.334,2.412,.917,.06,.065,'frame')
        ribbon(8.085,pitch,7,7.955)
        for i in range(-3,4):
            u=i*pitch
            pilaster(u,height,8.861,.344)
            b(u,-.346,3.46,.421,.527,3.56,'plaster')
            with zone(1):
                b(u,-.359,height+.05,.469,.539,.097,'darkmetal')
        for i in range(6):
            u=(i-2.5)*pitch
            # Four transom panes above each pair of reddish entrance doors.
            win(u,-.302,height+.024,1.763,3.501,2,'glass3','bronze',False,.601,.118,.076)
            b(u,-.427,3.795,1.793,.068,.099,'redstone')
            b(u,-.419,4.485,1.782,.067,.069,'redstone')
            with zone(1):
                for side in [-1,1]:
                    v=u+side*.437
                    b(v,-.408,1.805,.845,.085,.237,'redstone')
                    b(v,-.415,2.746,.795,.038,.111,'teal')
                    b(v,-.439,2.792,.789,.018,.021,'zinc')
                    b(u+side*.85,-.432,2.754,.068,.081,2.063,'redstone')
                    b(u+side*.116,-.527,2.607,.033,.049,.537,'silver')
                    for z in [2.37,2.846]:
                        b(u+side*.116,-.472,z,.033,.137,.031,'silver')
        # Raised pale front panel and dark free-standing letters, May 2025.
        b(0,-1.563,5.36,11.862,2.731,.178,'soffit')
        b(0,-1.565,5.481,11.974,2.768,.095,'joint')
        b(0,-1.573,5.811,12.009,2.795,.598,'limestone')
        b(0,-2.919,5.931,12.14,.122,.881,'stoneCap')
        for s in [-1,1]:
            b(s*6.012,-1.51,5.94,.116,2.696,.865,'stoneCap')
        for i,c in enumerate('君复体育馆'):
            label(c,(i-2)*1.645,-3.014,5.923,.787,.783,'ink','script',.037)
        with zone(1):
            for u in np.linspace(-4.813,4.813,6):
                b(u,-2.371,5.269,.304,.29,.03,'stone')
                b(u,-2.371,5.251,.243,.232,.023,'light')
        if not west:
            b(0,-1.542,6.117,11.843,2.515,.054,'flat')
            with zone(1):
                for u in np.linspace(-5.35,5.35,9):
                    b(u,-1.53,6.165,.061,2.537,.062,'darkmetal')
            east_apron(height)
            return
        for s in [-1,1]:
            with local(s*4.54,-1.734,s*90):ac(0,0,6.404,.733)
        b(-13.13,-.091,10.493,1.159,.222,1.092,'leaf2')
        label('1',-13.246,-.225,10.412,.389,.717,'white','num')
        for s in [-1,1]:
            # Low stone cheeks at the ends of the stair, returning into the shrub bed.
            u=s*11.525
            b(u,-2.009,.621,8.21,3.755,1.174,'archstone')
            b(u,-2.006,1.225,8.287,3.819,.103,'granite')
            b(u,-2.006,1.274,8.085,3.613,.043,'soil')
            b(s*7.859,-4.352,.613,.878,.931,1.156,'archstone')
            b(s*7.859,-4.376,1.224,.927,.921,.103,'granite')
            with zone(1):
                for j in range(1,9):
                    b(s*(7.42+j*.91),-3.892,.624,.018,.019,1.104,'grout')
                b(u,-3.886,.649,8.123,.019,.018,'grout')
            for i,ht in enumerate([1.978,1.843,2.046,2.138]):
                plant('boxwood',s*(8.698+1.956*i),-2.823,ht,2.327,1.202)
            for i in range(6):
                plant('privet',s*(8.122+1.33*i),-1.231,1.356+.172*cos(i),1.85,1.216)
            for i in range(3):
                plant('fern',s*(9.38+2.116*i),-3.577,.498,.903,1.236)
            for i in [0,1]:
                plant('boxwood',s*(10.013+3.148*i),-1.75,1.543,1.963,1.209,
                      seed=1001+273*i+int(s)*10,angle=1.4*s)
            # One potted cycad per side, visible in both the 2021 and 2025 views.
            pu=s*8.664
            cyl(pu,-5.121,.04,.434,.212,'charcoal',20,.317)
            cyl(pu,-5.121,.413,.471,.337,'bronze',20)
            cyl(pu,-5.121,.461,.481,.309,'soil',20)
            plant('palm',pu,-5.121,1.941,2.095,.446)
            with zone(1):
                bu=s*9.599
                b(bu,-4.423,.418,.578,.567,.795,'timber')
                b(bu,-4.423,.843,.633,.619,.066,'charcoal')
                b(bu,-4.714,.641,.443,.032,.183,'inside')
    # Keep the fitted west anchor fixed even when testing an alternative length.
    # Two aerial fits favour a slightly shorter shell. Leave the shared campus
    # footprint unaltered because the old and new ground controls disagree.
    part(GYM,'君复体育馆 · 红砖基座',bevel=.021)
    w=54.6
    d=31.68
    x=75.91+.5*(w-54.6)*cos(radians(.41))
    y=34.966+.5*(w-54.6)*sin(radians(.41))
    with local(x,y,.41):
        b(0,0,7.74,w,d,14.82,'brick')
        b(0,0,.83,w+.23,d+.25,1.60,'stone')
        b(0,0,13.42,w+.53,d+.53,.19,'limestone')
        part(GYM,'君复体育馆 · 西门与浅色馆额',bevel=.011)
        with local(-w*.5,0,-90):entrance(True)
        part(GYM,'君复体育馆 · 球场侧北墙',bevel=.011)
        with local(0,d*.5,180):long_side(True)
        part(GYM,'君复体育馆 · 南墙与低窗',bevel=.011)
        with local(0,-d*.5,0):long_side(False)
        part(GYM,'君复体育馆 · 东门与弧形花池',bevel=.011)
        with local(w*.5,0,90):entrance(False)
        part(GYM,'体育馆 · 蓝灰金属屋顶')
        b(0,0,14.703,w+1.84,d+1.95,2.026,'limestone')
        # Recessed catchment around the blue roof seen from the air.
        b(0,0,15.73,w+2.22,d+2.32,.126,'gun')
        for s in [-1,1]:
            b(s*(w*.5+1.078),0,15.764,.204,d+2.46,.192,'stoneCap')
            b(0,s*(d*.5+1.125),15.764,w+1.952,.21,.192,'stoneCap')
        for end in [-1,1]:
            with local(end*w/2,0,90*end):
                b(0,-.98,13.987,d+1.94,.12,.094,'stone')
                with zone(1):
                    for u in np.arange(-16.2,16.83,1.85):b(u,-.985,14.92,.016,.038,1.471,'stone')
        hip(0,0,w-1.4,d-1,16.08,2.12,'roofblue',13.132)
        hip(0,0,w-6.30,d-5.89,18.22,1.73,'roofblue')
        with zone(1,'立边咬合'):
            for u,v,zo,dh,rim in [(w*.5-.7,15.34,16.116,2.12,2.208),(w*.5-3.15,12.895,18.25,1.73,12.895)]:
                for t in np.arange(-u+.16,u-.15,.402):
                    for sign in [1,-1]:
                        d0=min(rim,u-abs(t))
                        rod((t,sign*v,zo),(t,sign*(v-d0),zo+dh*d0/rim),.032,'blueLite',4)
                for t in np.arange(-v+.16,v-.15,.402):
                    for sign in [1,-1]:
                        d0=min(rim,v-abs(t))
                        rod((sign*u,t,zo),(sign*(u-d0),t,zo+dh*d0/rim),.032,'blueLite',4)
        # Preserve the order and count of seeded plant draws outside the gym group.
        # Centre-line tree positions along the west end of the north wall are inferred.
        trees=[(-18.31,6.945,3.31),(-15.283,7.14,3.36),(-11.361,6.602,3.342),
               (-7.711,7.23,3.593),(-4.491,6.68,3.415),(-1.724,7.182,3.32),
               (2.113,7.711,3.622),(5.219,6.573,3.384),(8.475,6.721,3.413),
               (11.478,6.93,3.435),(14.537,7.331,3.531),(18.077,6.813,3.521)]
        for s in [-1,1]:
            for i in range(6):
                plant('boxwood',s*(w*.5-3.94-2.35*i),-18.3+.022*i,2.33 if i%2 else 2.17,3.56,.012)
            for i in range(6):
                j=i+(6 if s>0 else 0)
                u,h,dia=trees[j]
                u*=(w-3.204)/(54.6-3.204)
                plant('cam2' if j%3 else 'cam0',-u,d*.5+2.112+.075*cos(j),h,dia,.024)
        for s in [-1,1]:
            for i in range(3):
                plant('hedge',s*(w*.25+.5*7.51*(w-3.204)/20.+1.944*(i-1)),d*.5+2.038,1.763+.13*cos(i),2.396,1.072)

def swim():
    from natatorium import northpair
    northpair()
def newtower():
    from heqin import heqin
    heqin()
    part(NORTH,'东门与林下步道',bevel=.025)
    with local(195.82,214.64,-69):
        b(-9.48,0,1.77,5.91,6.68,3.51,'brickD')
        b(-9.48,0,3.64,6.63,7.37,.37,'limestone')
        doubleDoor(-9.49,-3.35,.11,3.15,2.89,3)
        for k in [180,90,270]:
            with local(-9.48,0,k):
                win(0,-3.4 if k==180 else -2.97,1.03,4.54,1.77,5,'glassTint','frame',True)
        b(-9.48,3.73,3.04,5.57,1.27,.22,'stoneCap')
        b(-5.85,.23,1.17,.62,.38,2.07,'silver')
        b(-5.85,.44,1.45,.47,.06,.56,'glass3')
        for x in [-6.1,5.79]:
            b(x,0,1.83,.82,.82,3.68,'brick')
            b(x,0,3.73,.98,.98,.25,'limestone')
        b(-1.7,0,.78,7.81,.2,.95,'gun')
