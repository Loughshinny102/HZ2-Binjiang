"""Heqin Academy / educational building. South elevation matches the 12 storeys
of the plan and the 2 + 8 + 2 floor groups visible on the field views."""
from architecture import *
from sports import NORTH
from fit_north import built
def south_portal(pitch,back,g):
    """Local metres, looking north. Three glazed bays in the four-pier porch.
    The entrance panorama is 720yun scene 92896428. Glazing, belt, stair and
    planter depths are fitted estimates, not survey measurements.
    """
    # Plane of the back jambs established from four pier returns in the view.
    y=-.776
    top=g-1.18
    foot=.583
    def upright(x,z0,z1,w=.088,face=-.852):
        b(x,face,(z0+z1)*.5,w,.111,z1-z0,'darkmetal')
    def transom(x,w,z,h=.113,face=-.855):
        b(x,face,z,w,.114,h,'darkmetal')
    def lite(x0,x1,z0,z1,mat='glassTint',plane=y):
        assert x1>x0 and z1>z0
        b((x0+x1)*.5,plane+.017,(z0+z1)*.5,x1-x0,.034,z1-z0,mat)
    def leaf(x0,x1,mat,handle=False):
        x=(x0+x1)*.5
        lite(x0+.026,x1-.026,.684,3.53,mat)
        for u in (x0+.037,x1-.037):upright(u,.628,3.535,.064)
        transom(x,x1-x0-.024,.682,.118)
        transom(x,x1-x0-.024,3.508,.066)
        if handle:
            with zone(1):
                xh=x0+.17 if handle>0 else x1-.17
                for z in (1.511,1.987):
                    b(xh,-.951,z,.028,.126,.031,'gun')
                b(xh,-1.006,1.75,.033,.042,.567,'gun')
    for bay in (-1,0,1):
        # These are the clear masonry limits, before metal liners and reveals.
        if not bay:a,bx=-pitch*.5+.804,pitch*.5-.804
        else:
            a,bx=sorted((bay*(pitch*.5+.804),bay*(1.5*pitch-1.114)))
        c=(a+bx)*.5
        w=bx-a
        B(a,bx,y+.085,.652,.582,g-1.08,'limestone')
        B(a+.035,bx-.035,y+.051,y+.09,.612,top,'inside')
        for edge in (a+.079,bx-.079):
            b(edge,y-.015,(foot+top)*.5,.147,.201,top-foot,'limestone')
        left,right=a+.155,bx-.155
        width=right-left
        # Lower doors and sidelights. The middle consists of three pairs.
        if not bay:
            for i in range(6):
                leaf(left+i*width/6,left+(i+1)*width/6,'glass3',-1 if i%2==0 else 1)
            dividers=[left+width/3,left+2*width/3]
        elif bay<0:
            # Reconstruct only the permanent jamb. Show the side leaf closed.
            jamb=left+.332
            lite(left,jamb,.67,3.59,'glass')
            lite(jamb+.925,right,.67,3.59)
            leaf(jamb,jamb+.925,'glass',-1)
            dividers=[-8.51,-7.026,-5.61]
            for x in dividers:upright(x,.683,3.602)
        else:
            b(c,-.747,1.016,width,.123,.829,'archstone')
            lite(left,right,1.434,3.605)
            transom(c,width,1.452,.083)
            dividers=[5.61,7.026,8.51,10.176]
            for x in dividers:upright(x,1.452,3.598)
            for x in [5.028,6.311,9.286]:upright(x,1.452,3.598,.056)
        # Transom under the stone band and the glazed upper floor are
        # separate strips. No overlapping door/window surfaces.
        lite(left,right,3.593,5.035)
        for x in dividers[:3]:upright(x,3.585,5.028,.132)
        transom(c,width,3.592,.122)
        transom(c,width,4.274,.147)
        transom(c,width,4.989,.084)
        lite(left,right,6.052,top-.02,'glass')
        for x in (left,right):
            upright(x,.636,5.032,.112)
            upright(x,6.051,top,.108)
        transom(c,width,top-.038,.101)
        transom(c,width,6.787,.101)
        divisions=[-.895,0,.895,-1.79,1.79,-2.685,2.685] if not bay else [
          bay*x for x in (5.606,6.358,7.037,8.514,9.469)]
        for x in divisions:upright(x,6.78,top-.03,.095)
        for x in ([-2.675,-.895,.895,2.675] if not bay else [bay*k for k in (5.606,7.037,8.514,10.168)]):
            upright(x,6.08,6.778,.079)
        # Fine guard rails are visible just above the stone courses.
        b(c,-.896,6.802,width,.07,.076,'gun')
        with zone(1):
            for x in np.linspace(left+.066,right-.066,round(width/.122)):
                b(x,-.853,6.398,.017,.021,.72,'acdark')
        # Ten joints across the centre band, continued around the returns.
        B(a,bx,-.962,-.667,5.012,6.027,'archstone')
        with zone(1):
            for x in np.linspace(a,bx,11)[1:-1]:
                b(x,-.963,5.519,.011,.013,.996,'joint')
            for z in (5.021,6.021):
                b(c,-.963,z,w,.014,.017,'joint')
    # Four separate bronze characters are visible above the central bay in 2025.
    # The script type is an approximation of the photographed cast letters.
    for i,ch in enumerate('鹤琴书院'):
        label(ch,(i-1.5)*3.132,-back-.076,g-.107,1.068,.922,'bronze','script',.061)
    # The dark cylinder lights sit close to the soffit. Seven are visible.
    # Its front edge retreats below the lowest course of the stone fascia.
    span=3*pitch+2.306
    B(-span*.5,span*.5,-back-.037,.525,g-1.08,g-.68,'stoneCap')
    for z0,z1,extension,add,mat in [
            (-.972,-.593,.171,.008,'stoneCap'),(-.593,.398,.017,-.138,'limestone'),
            (.398,.536,.13,-.035,'stoneCap'),(.536,.721,.245,.025,'limestone'),
            (.721,1.046,.467,.044,'stoneCap')]:
        B(-(span+add)*.5,(span+add)*.5,-back-extension,.768,g+z0,g+z1,mat)
        with zone(1):
            for x in np.linspace(-(span+add)*.5,(span+add)*.5,33)[1:-1]:
                b(x,-back-extension-.003,g+(z0+z1)*.5,.012,.011,z1-z0,'stone')
    with zone(1):
        for x in np.linspace(-10.6,10.6,22):
            b(x,-1.966,g-1.083,.014,2.335,.009,'stone')
    for x in (-8.92,-6.11,-1.63,0.,1.63,6.11,8.92):
        cyl(x,-2.236,g-1.313,g-1.078,.094,'darkmetal',14)
        cyl(x,-2.236,g-1.319,g-1.311,.057,'stoneCap',14)
    # Three stone nosings. The landing stays at z=.583 and meets the slab.
    front=-back-1.842
    for i in range(3):
        edge=front+.266*i
        z=.072+(foot-.072)*(i+1)/3
        B(-13.22,13.22,edge,-back-.16,.071,z,'steps')
        b(0,edge-.009,z-.03,26.447,.065,.064,'stoneCap')
        with zone(1):
            for x in np.arange(-12.,12.05,1.51):
                b(x,edge+.123,z+.001,.012,.287,.004,'stone')
                b(x,edge-.001,z-.103,.011,.008,.117,'stone')
    # Leave a full-width centre path between the two small planter boxes.
    for sign in (-1,1):
        x=sign*4.742
        center=-back-.837
        b(x,center,.506,1.895,1.984,.871,'granite')
        b(x,center,.943,1.967,2.038,.078,'stoneCap')
        b(x,center,.982,1.766,1.859,.041,'soil')

def south_classrooms(w,g,k,rd):
    """Five paired bays. Broad stone bands and the narrow sills alternate.
    Their levels come from the field, athletics aerial and entrance views.
    No corresponding close front view was available for the north face.
    """
    pitch=w*.1384
    opening=5.818
    pitch_z=7.47
    B(-21.70,21.70,-1.027,.03,g+.028,k-.153,'brickCool')
    # Cap the slightly projecting brick field below the upper light storeys.
    B(-21.773,21.773,-1.486,-.161,k-.303,k+1.091,'limestone')
    B(-21.861,21.861,-1.564,-.151,k+1.091,k+1.239,'stoneCap')
    B(-21.918,21.918,-1.592,-.16,k+1.304,k+1.414,'limestone')
    B(-21.772,21.772,-1.493,-.16,k+1.213,k+1.351,'stone')
    for s in (-1.,1.):
        B(s*21.699,s*(w/2+.71),-.741,-.066,k-.29,k+1.096,'limestone')
        B(s*21.699,s*(w/2+.76),-.806,-.066,k+1.096,k+1.235,'stoneCap')
        B(s*21.699,s*(w/2+.78),-.831,-.066,k+1.284,k+1.39,'stoneCap')
        B(s*21.694,s*(w/2+.69),-.746,-.066,k+1.216,k+1.299,'stone')
    with zone(1):
        for x in np.linspace(-21.77,21.77,40):
            b(x,-1.49,k+.394,.014,.013,1.387,'stone')
    for j in range(-2,3):
        x=j*pitch
        for q in range(4):
            z=13.787+q*pitch_z
            bottom=z-3.636
            for lo,hi in ((bottom+.106,z-1.376),(z+.331,z+2.486)):
                for side in (-1.,1.):
                    win(x+1.615*side,-1.052,lo,2.52,hi-lo,4,
                        rd.choice(['glass','glassSky','glass2']),'darkmetal',False,.689,.144,.071,curtains=True)
                b(x,-1.146,(lo+hi)*.5,.683,.242,hi-lo+.089,'brickD')
            b(x,-1.239,bottom,opening,.469,.168,'stoneCap')
            b(x,-1.128,z-.847,opening-.043,.237,1.02,'brick')
            b(x,-1.264,z,opening,.542,.581,'limestone')
            b(x,-1.232,z-.329,opening-.092,.477,.073,'stone')
            with zone(1):
                for offset in (-1.487,0.,1.487):
                    b(x+offset,-1.536,z,.011,.012,.562,'stone')
        for side in (-1.,1.):
            b(x+side*(opening*.5-.017),-1.167,(g+k)*.5,.079,.304,k-g-.22,'stone')
    # Four fluted piers between five paired openings. The reveals stop at
    # each pair of storeys. The two outer brick shoulders have no such slots.
    for m in (-1.5,-.5,.5,1.5):
        x=m*pitch
        for q in range(4):
            middle=13.817+pitch_z*q
            for s in (-1.,1.):
                b(x+s*.523,-1.113,middle,.839,.203,6.006,'brickCool')
                b(x+s*.115,-1.092,middle,.049,.145,5.964,'brickD')
            b(x,-1.042,middle,.212,.046,5.97,'brickD')
    for q in (0,1,2):
        for dz in (-.204,.204):
            z=17.144+pitch_z*q+dz
            b(0.,-1.077,z,43.418,.163,.098,'brick')
            for s in (-1.,1.):
                b(22.36*s,-.073,z,1.329,.173,.098,'brick')
                b(27.105*s,-.072,z,2.01,.17,.098,'brick')

def south_vertical_windows(w,g,k):
    # At the ends of the red elevation the windows are taller. Seven broad
    # aprons are visible, followed by a narrow bottom guard in each opening.
    bands=[12.714+i*3.785 for i in range(7)]
    for s in (-1.,1.):
        x=s*24.621
        for z in bands:
            b(x,-.115,z,3.087,.269,.726,'limestone')
            b(x,-.16,z+.351,3.095,.338,.065,'stoneCap')
        for i in range(8):
            lo=g+.302 if not i else bands[i-1]+.391
            hi=bands[i]-.382 if i<7 else k-.659
            win(x,-.041,lo,2.917,hi-lo,3,'glass','gun',False,.777,.131,.071)
            b(x,-.211,lo+.912,2.94,.091,.067,'darkmetal')
            with zone(1):
                for xx in np.linspace(x-1.39,x+1.39,26):
                    b(xx,-.197,lo+.448,.017,.022,.849,'gun')
        for dx in [-1.486,1.486]:
            b(x+dx,-.114,(g+k)*.5,.076,.291,k-g,'stone')
        b(s*(w*.5-.755),-.157,(k+g)*.5,1.481,.318,k-g,'brickD')

def bend_stone():
    """Split reddish stone between the timing plate and the young tree.
    Estimate its silhouette from two directions. No legible inscription is assumed.
    """
    # z, offset along and across the curve, semi-axes, angle, irregularity
    levels=[(.131,.02,-.012,.791,.261,.09,.013),
            (.411,.02,.001,.921,.282,.06,.042),
            (.705,.054,.011,.973,.337,.13,.059),
            (.878,.073,.004,.886,.319,.11,.049),
            (1.159,.018,-.014,.794,.303,.038,.042),
            (1.297,-.068,-.023,.691,.288,-.038,.035),
            (1.583,-.092,.016,.451,.241,-.066,.034),
            (1.744,-.153,.022,.376,.178,-.08,.026),
            (1.846,-.147,.032,.211,.103,-.11,.019)]
    n=17
    vertices=[];faces=[]
    for j,(z,du,dv,a,b,rot,rough) in enumerate(levels):
        for i in range(n):
            t=tau*i/n+rot
            r=1+.06*sin(3*t+.41*j)+.087*cos(6*t-.32*j)+.026*cos(9*t+.76*j)
            vertices.append((du+a*r*cos(t),dv+b*r*sin(t),z+rough*(sin(5*t+.7*j)-.41*cos(3*t))))
            k=j*n+i;l=j*n+(i+1)%n
            if j:faces.extend([(k-n,l-n,l),(k-n,l,k)])
    for z,u,v,j in [(.119,0.,0.,0),(1.892,-.135,.019,len(levels)-1)]:
        k=len(vertices);vertices.append((u,v,z))
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n
            faces.append((a,b,k)if j else(b,a,k))
    with local(136.371,179.161,41.75):
        mesh(vertices,faces,'redstone',True)

def heqin():
    mx,y0,w,d,top,g,k,*_,pitch,back=built
    with local(mx,y0,.25):
        part(NORTH,'综合楼 · 鹤琴书院石材柱廊',bevel=.021)
        # Side stone bays flank a projecting portico with a setback glazed elevation.
        B(-w*.5,w*.5,.622,d,.03,g,'limestone')
        B(-w*.5-.15,w*.5+.15,.184,d+.072,.042,.556,'stone')
        B(-13.22,13.22,-back-.16,1.14,.033,.583,'stoneCap')
        for z,ht,proj in [(g-.916,.932,.611),(g-.273,.15,1.021),(g-.129,.177,1.267),(g,.174,1.571)]:
            b(0,d*.5-.083,z,w+proj,d+proj+.252,ht,'granite' if ht<.33 else 'limestone')
        # Side entrance wings. The old flowerbeds covered the two end doors.
        # 93050370 shows the eastern break. Mirror its clearance at the west.
        for s in (-1,1):
            B(s*12.9,s*w*.5,-.456,.633,.039,g,'limestone')
            for z0,z1,y,over,mat in [(-1.036,-.847,-1.575,.119,'stoneCap'),
                                   (-.847,-.116,-1.482,.118,'limestone'),
                                   (-.116,.015,-1.677,.244,'stoneCap'),
                                   (.015,.168,-1.79,.303,'limestone'),
                                   (.168,.34,-2.025,.42,'stoneCap')]:
                B(s*12.92,s*(w*.5+over),y,.329,g+z0,g+z1,mat)
            with local(0,-.542,0.):
                for j in (2,3):
                    x=s*pitch*j
                    clear=pitch-1.928 if j==2 else 4.393
                    if j==3:
                        doubleDoor(x,-.037,.585,4.347,2.732,4,'darkmetal','glass3')
                        win(x,.0,3.392,clear,1.094,4,'glassTint','gun',False,-1,.133,.073,curtains=True)
                        if s>0:
                            # Short fixed lintel and the rail beside the eastern side door.
                            b(22.867,-.661,4.53,2.486,.519,.131,'darkmetal')
                            rail(26.18,28.739,-3.303,.081,1.093,'zinc',space=.142)
                        for i in range(3):
                            z=.072+.17*(i+1)
                            B(x-2.28,x+2.28,-2.513+i*.327,.109,.071,z,'steps')
                            b(x,-2.516+i*.327,z-.034,4.585,.065,.068,'stoneCap')
                    else:
                        win(x,.0,.63,clear,3.826,5,'glassTint','gun',False,.627,.156,.081,curtains=True)
                    win(x,.0,6.046,clear,2.322,5,'glass','darkmetal',False,.42,.162,.081)
                    b(x,-.134,5.251,clear+.059,.362,1.529,'limestone')
                    for z in [4.518,5.983]:
                        b(x,-.214,z,clear+.125,.321,.137,'stoneCap')
                    with zone(1):
                        for dx in np.linspace(-clear*.5,clear*.5,9)[1:-1]:
                            b(x+dx,-.319,5.251,.012,.012,1.371,'stone')
                        b(x,-.323,5.251,clear,.012,.013,'stone')
                    rail(x-clear*.494,x+clear*.494,-.214,6.027,.921,'zinc',space=.134)
        def post(x,y0,depth,width,height):
            B(x-width/2,x+width/2,y0,y0+depth,.22,height,'limestone')
            with zone(1):
                for z in np.arange(.773,height,.701):
                    b(x,y0-.005,z,width+.023,.017,.021,'stone')
                    for s in [-1,1]:b(x+s*width*.5,y0+depth*.5,z,.019,depth,.019,'stone')
                b(x,y0-.011,height*.5,.015,.018,height-.046,'stone')
        for s in (-1,1):
            post(pitch*.5*s,-back+.491,back+.369,1.608,g-1.08)
            post(pitch*1.5*s,-back,back+.814,2.228,g-.966)
            post(pitch*2.5*s,-1.241,1.901,1.977,g-1.029)
            post((w/2-1.065)*s,-1.257,1.917,2.111,g-1.029)
        south_portal(pitch,back,g)
        for s in [-1,1]:
            plant('boxwood',s*4.742,-back-.626,1.195,1.669,.988)
            for low,hi,n in [(13.31,20.82,7),(26.291,28.156,2)]:
                x=s*(low+hi)/2
                wid=hi-low
                b(x,-2.192,.477,wid,2.984,.813,'limestone')
                b(x,-2.192,.93,wid+.074,3.066,.134,'granite')
                b(x,-2.192,.997,wid-.118,2.869,.047,'soil')
                for u in np.linspace(low+.51,hi-.51,n):
                    plant('boxwood',s*u,-1.705,.624,1.26,.995)
                    for dx in (-.257,.257):
                        plant('flowers',s*(u+dx),-3.083,.415,.843,.982)
            for j in range(3):plant('flowers',s*4.742-.548+j*.548,-back-1.485,.356,.698,.986)
        part(NORTH,'综合楼 · 红砖窗间墙',bevel=.016)
        B(-w/2,w/2,0,d,g,k+.054,'brickCool')
        h=(k-g)/8
        rd=rand.Random(642)
        for j in (0,1):
            with local(0,d if j else 0,180*j):
                if j:
                    for u in range(7):
                        x=(u-3)*pitch
                        win(x,.0,.695,pitch-1.31,7.04,5,'glassTint','gun',True,.59,.224,.119)
                        b(x,-.236,4.053,pitch-.731,.639,.521,'limestone')
                        if u==3:doubleDoor(x,-.314,.584,5.11,3.17,5,'gun','glass2')
                        if u<6:b(x+pitch*.5,-.271,4.16,1.37,.903,7.822,'limestone')
                if not j:
                    south_vertical_windows(w,g,k)
                    south_classrooms(w,g,k,rd)
                    continue
                for s in (-1,1):
                    x=s*w*.435
                    for i in range(8):
                        z=g+i*h+.244
                        win(x,0,z,2.931,h-.472,3,'glass','gun',False,.761,.144,.071)
                        b(x,-.118,z-.221,3.026,.271,.413,'limestone')
                    b(s*(w*.5-.755),-.157,(k+g)*.5,1.481,.318,k-g,'brickD')
                for m in range(-2,3):
                    x=m*w*.141
                    for i in range(8):
                        z=g+i*h
                        sill=z+(.657 if i%2==0 else .241)
                        height=3.02 if i%2==0 else 2.517
                        for s in (-1,1):
                            win(x+s*1.681,0.,sill,2.714,height,3,rd.choice(['glass','glassSky','glass2']),'darkmetal',True,.71,.19,.078,curtains=True)
                        b(x,-.172,z+2.022,.683,.338,3.128,'brickD')
                        if i%2==0:
                            b(x,-.204,z+.346,6.237,.421,.352,'brick')
                            b(x,-.208,z+.656,6.329,.481,.111,'stoneCap')
                            b(x,-.337,z+3.52,6.34,.66,.593,'limestone')
                            b(x,-.343,z+3.196,6.362,.677,.091,'stone')
                        else:
                            b(x,-.147,z+3.297,6.217,.324,.929,'brick')
                            b(x,-.163,z+2.817,6.213,.302,.065,'stoneCap')
                for x in np.linspace(-w*.3525,w*.3525,6):
                    b(x,-.167,(g+k)*.5,1.386,.369,k-g,'brickD')
                    for t in (-.57,.57):b(x+t,-.357,(g+k)*.5,.149,.076,k-g,'brick')
                for i in [2,4,6]:
                    for z1 in (0.,.522):
                        b(0.,-.159,g+i*h+z1,.744*w,.357,.091,'redstone')

        for sign in (-1,1):
            with local(sign*w/2,d*.5,90*sign):
                for x in [-8.61,-4.3,0,4.3,8.61]:
                    win(x,0,.71,3.11,6.823,3,'glassTint','gun',True,.5)
                    b(x,-.187,4.043,3.236,.445,.591,'granite')
                    b(x,-.227,4.371,3.341,.526,.073,'stoneCap')
                for x in [-7.712,0,7.712]:
                    for s in (-1.,1.):
                        for i in range(8):
                            z=g+i*h
                            win(x+s*1.611,0,z+.534,2.642,h-.974,3,rd.choice(['glass','glassSky','glass2']),'gun',True,.71,.167,.084,curtains=True)
                            if i%2==0:b(x+s*1.611,-.148,z+3.419,3.793,.41,.607,'limestone')
                    for s in [-1,1]:
                        b(x+s*3.561,-.091,(g+k)*.5,.732,.252,k-g,'brickD')
                        b(x+s*3.292,-.236,(g+k)*.5,.164,.067,k-g,'brick')
                b(0,-.122,g-.653,d+.93,.633,.77,'limestone')
                for i in [2,4,6]:
                    b(0.,-.091,g+i*h+.062,d-.89,.398,.20,'redstone')
        with local(0,d*.5,0):
            part(NORTH,'综合楼 · 浅色顶层和屋面',bevel=.018)
            b(0,0,42.77,w+.44,d+.59,7.891,'limestone')
            for z,h,d1 in [(38.99,.55,1.42),(39.39,.13,.99),(46.41,.44,1.27),(46.93,.26,1.69)]:
                b(0,0,z,w+d1,d+d1,h,'stoneCap')
            for side in [0,90,180,270]:
                with local(0,0,side):
                    wid,dep,n=(w,d,14) if side%180==0 else (d,w,6)
                    for j in range(2):
                        for k in range(n):
                            if side==0:
                                x=(k-(n-1)*.5)*3.84
                                base,ht,division=(40.264,2.376,.734) if not j else (43.176,2.451,.519)
                                win(x,-dep*.5-.317,base,2.099,ht,3,'glassSky','gun',False,division,.153,.069)
                                if j:b(x,-dep*.5-.402,45.727,2.218,.218,.144,'stone')
                            else:
                                x=(k-(n-1)*.5)*(wid-3.17)/n
                                win(x,-dep*.5-.31,39.774+3.34*j,2.46,2.69,2,'glassSky','gun',False,.65,.14)
            flat(0,0,w+.59,d+.56,47.04,'limestone',.71,False)
            for ang in [0,90,180,270]:
                with local(0,0,ang):
                    wid,dep=(w,d) if ang%180==0 else (d,w)
                    wid=wid*.5+.41;dep=dep*.5+.41
                    Q((-wid,-dep,47.47),(wid,-dep,47.47),(wid-1.91,-dep+1.91,48.51),(-wid+1.91,-dep+1.91,48.51),'roof')
                    b(0,-dep+1.92,48.411,2*wid-3.82,.32,.21,'roofedge')
            from roof_plant import plant_room
            plant_room()
    from sitework import oval
    part(NORTH,'综合楼 · 门前落客区')
    P(rect(115.78,184.02,182.,199.48).difference(oval),'bayPave',-.009,.081)
    # The no-parking box tapers slightly by the bend in the track.
    nw,ne,sw,se=(125.04,194.09),(154.436,193.83),(125.047,185.62),(154.381,185.54)
    ribbon([nw,ne,se,sw],.133,.085,'yellow',True)
    for a,b1 in [(nw,se),(ne,sw)]:ln(*a,*b1,.113,.087,'yellow')
    # Drainage covers, flush cast iron collars and a slotted top.
    for x,y in [(146.194,190.503),(159.412,190.455),(165.18,190.4),(180.97,191.72),(132.07,190.057)]:
        cyl(x,y,.064,.081,.364,'darkmetal',36)
        cyl(x,y,.081,.086,.338,'stone',36)
        cyl(x,y,.086,.088,.285,'acdark',36)
        with zone(1):
            for i in range(-4,5):
                ln(x-.123,y+.044*i,x+.131,y+.044*i,.009,.089,'iron')
            for a in (-1,1):
                ln(x+.214*a,y-.049,x+.214*a,y+.048,.029,.09,'darkmetal')
    # The ring mask alone omits the straight sprint run-out. Keep this
    # grass island clear of the rectangular extension as well as the bend.
    from sports import radius,lane,cx,cy
    from shapely import affinity
    apron=rect(-radius-8*lane-1.01,-65.51,-radius+.26,73.57).union(
        Polygon([(-radius-.19,62.1),(-radius-.19,73.57),(-34.041,73.57),(-31.66,64.04)]))
    apron=affinity.translate(affinity.rotate(apron,.3,origin=(0,0)),cx,cy)
    edge=Polygon([(115.91,177.22),(123.71,176.71),(130.77,172.2),(133.32,174.96),(137.8,179.17),(139.96,182.03),(140.23,185.156),(115.91,185.33)]).buffer(.523).difference(oval.buffer(.102)).difference(apron.buffer(.059))
    P(edge,'stoneCap',.013,.203,'granite')
    P(edge.buffer(-.112),'turf',.221)
    bend_stone()
    # The north-west arc has an irregular evergreen border at the run-out.
    for i in range(12):
        x=116.88+.75*i
        y=177.718-.079*i+.056*sin(2.54*i)
        plant('hedge',x,y,.535+.076*cos(i*2.17),1.128+.061*sin(i),.218,seed=794940+i,angle=.52+i)
    for i,(x,y,h,wid) in enumerate([(117.2,178.48,1.367,1.908),(119.41,178.09,1.239,1.819),
         (121.164,178.03,1.523,1.876),(124.39,177.988,1.269,2.16),(125.664,177.591,1.319,1.871)]):
        plant('boxwood',x,y,h,wid,.218,seed=795122+i,angle=i*.53)
    for i,(x,y,h,wid) in enumerate([(122.877,180.45,7.023,5.026),(127.089,182.114,8.211,5.686)]):
        plant('cam0' if i else 'cam2',x,y,h,wid,.218,seed=795221+i,angle=i*.71)
    for x,y,h,wid in [(117.55,179.828,8.264,6.724),(130.75,178.0,11.03,4.792)]:
        plant('cam2',x,y,h,wid,.211)
    # A younger deciduous tree stands on the bend past the timing equipment.
    # Explicit seed and azimuth leave the sampling stream for the rest of the grounds unchanged.
    plant('platanus',138.561,181.722,7.162,3.965,.211,seed=742115,angle=.751)
    for i in range(19):
        x=116.62+i*1.106
        plant('boxwood',x,184.584,.67,1.359,.211)
        for j in range(2):
            plant('flowers',x+j*.569,185.243,.37,.82,.214)
    for x,y in [(121.85,186.46),(136.65,185.31),(161.67,194.93),(176.86,197.71)]:
        cyl(x,y,.081,1.716,.097,'darkmetal',10)
        for z,r,ht,mat in [(1.714,.13,.031,'gun'),(.089,.132,.16,'iron'),(.584,.1,.87,'stoneCap')]:
            cyl(x,y,z,z+ht,r,mat,10)
    for x in [116.68,118.49,120.28,122.08,123.88]:
        cyl(x,185.961,.068,.724,.086,'darkmetal',12)
        cyl(x,185.961,.614,.674,.092,'silver',12)
        cyl(x,185.961,.521,.558,.093,'yellow',12)
