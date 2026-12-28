"""Outdoor western stand, local x north and y towards the basketball courts.

Dimensions combine the school photograph of 29 March 2024, current close
views of the northern end and 2025–26 cross-checks. These are architectural
estimates. The two wings share a structural rhythm; internal rooms are omitted.
"""
from architecture import *

# Datum at the centre of the stage's stone wall at track level.
ORIGIN=(118.65,106.42,89.55,.149)
FIRST=11.66
PITCH=7.87
END=FIRST+5*PITCH
FRONT=.655
COURSE=5.58
CORRIDOR=8.11
BACK=CORRIDOR+4.56
DECK=3.68
BAND=7.31
TOP=11.28
STAGE=1.752
HALF=10.485
A,BAY,C=15.23,34.95,38.82
LAST=END-.26
NOSE=1.51
TAIL=BACK+.68
EDGE=END+.13
# Longitudinal through route under the upper storey, in the stand's own
# north / west coordinates. The width is an estimate from pedestrian use.
INNER=BACK-8.188
WALL=BACK-8.505
LANE=(8.79,11.99)
PORTAL=(8.685,12.01)
GRADE=.034
SOFFIT=2.664
# Only used for the integrated LED, whose artwork lives in sports.py.
SCREEN_Y=6.625
SCREEN_Z=.57

def slope_cheek(x1,x2,y1,y2,z1,z2,m='limestone',base=.008):
    # One watertight raked wall. Avoid hundreds of intersecting blocks.
    v=[(x1,y1,base),(x2,y1,base),(x2,y2,base),(x1,y2,base),
       (x1,y1,z1),(x2,y1,z1),(x2,y2,z2),(x1,y2,z2)]
    mesh(v,BOXF,m)

def wingwall(x,y0,y1,z0,z1,sgn=1,rail_h=.59):
    """Stone-clad cheek with mortar joints, cap, black pickets and round top rail."""
    a,b1=x-.116,x+.116
    slope_cheek(a,b1,y0,y1,z0,z1,'limestone')
    def at(t):return y0+(y1-y0)*t,z0+(z1-z0)*t
    def h(y):return z0+(y-y0)/(y1-y0)*(z1-z0)
    rod((x,y0,z0+rail_h),(x,y1,z1+rail_h),.042,'iron',8,caps=True)
    rod((x,y0,z0+.04),(x,y1,z1+.04),.029,'iron',6)
    for t in np.linspace(0,1,max(3,int((y1-y0)/.164)+1)):
        u,z=at(t)
        b(x,u,z+rail_h*.5,.036,.039,rail_h,'iron')
    for side in [-1,1]:
        f=x+.119*side
        rod((f,y0,z0-.025),(f,y1,z1-.025),.021,'stoneCap',5)
        with zone(1):
            for u in np.linspace(y0,y1,1+max(1,round((y1-y0)/.81)))[1:-1]:
                b(f,u,h(u)*.5,.007,.010,h(u)-.046,'stone')
            for z in np.arange(.58,z1-.045,.58):
                u=y0+(y1-y0)*max(0,(z+.047-z0)/(z1-z0))
                if u<y1:b(f,(y1+u)*.5,z,.007,y1-u,.012,'stone')

def seats(side):
    rise=DECK/10
    tread=COURSE/10
    for j,(l,r) in enumerate([(A,BAY),(C,LAST)]):
        mid=side*(l+r)*.5
        for i in range(10):
            u=FRONT+i*tread
            h=(i+1)*rise
            b(mid,u+tread*.5,h*.5,r-l,tread,h,'bleacher')
            # The original is cast concrete, not rows of individual seats.
            b(mid,u-.007,h-.012,r-l-.016,.039,.033,'stoneCap')
            for edge in ([l+.59,r-.59] if j==0 else [l+.59]):
                b(side*edge,u-tread*.248,h-rise*.75,.985,tread*.506,rise*.5,'gun')
        B(l*side,r*side,FRONT+COURSE,CORRIDOR+.05,.008,DECK,'bleacher')
    # Recessed gap separating the two seating banks and its closing rail.
    for i,u in enumerate([A-.12,BAY+.12,C-.12]):
        wingwall(side*u,FRONT,FRONT+COURSE,1.037,DECK,side)
    xx=sorted((side*(BAY+.12),side*(C-.12)))
    B(*xx,FRONT+COURSE-.037,CORRIDOR+.067,.011,DECK-.005,'limestone')
    rail(*xx,FRONT+COURSE-.073,DECK,.565,'iron',.165)
    wingwall(side*(LAST+.115),FRONT,CORRIDOR,1.042,DECK+.87,side)

def flights(side):
    # The stair is broken at stage level; the lower and upper handrails
    # return separately. A continuous low parapet hides the risers in profile.
    left=HALF+.035
    right=left+1.72
    mid=(left+right)/2
    runs=[(.045,3.16,0.,STAGE,10),(3.64,6.94,STAGE,DECK,12)]
    B(left*side,right*side,3.16,3.64,.009,STAGE,'steps')
    B(left*side,right*side,6.94,CORRIDOR+.08,.009,DECK,'steps')
    for k,(y0,y1,z0,z1,n) in enumerate(runs):
        dh=(z1-z0)/n
        dy=(y1-y0)/n
        for i in range(n):
            yy=y0+i*dy
            h=z0+dh*(i+1)
            b(side*mid,yy+dy*.5,h*.5,right-left,dy,h,'concrete')
            b(side*mid,yy-.006,h-.014,right-left-.012,.034,.028,'steps')
        for u in (left+.059,right-.059):
            x=u*side
            ps=[(x,y0-.169,z0+.881),(x,y0,z0+.881),(x,y1,z1+.881),(x,y1+.163,z1+.881)]
            pipe(ps,.031,'iron',7)
            for yy in np.linspace(y0+.103,y1-.103,5):
                z=z0+(yy-y0)*(z1-z0)/(y1-y0)+.867
                rod((x,yy,z),(x+side*(-.109 if u<mid else .109),yy,z-.069),.017,'iron',5)
        wingwall((right+.112)*side,y0,y1,z0+.517,z1+.517,side,.582)
    wingwall(side*(HALF-.055),3.64,6.94,STAGE+.525,DECK+.525,side,.58)
    # Stone returns at the two intermediate landings.
    B((right-.003)*side,(right+.22)*side,3.16,3.64,.02,STAGE+.514,'limestone')
    for x in [right+.11,HALF-.055]:
        B((x-.11)*side,(x+.11)*side,6.94,CORRIDOR,.02,DECK+.513,'limestone')
    B((right+.23)*side,(A-.241)*side,FRONT+COURSE-.05,CORRIDOR+.04,.012,DECK,'limestone')
    cross=sorted(((right+.11)*side,(A-.12)*side))
    rail(*cross,FRONT+COURSE-.092,DECK,.582,'iron',.165)

def roundel(x,z):
    """Simplified green medallion with a raised border and three leaf forms."""
    rod((x,.012,z),(x,-.067,z),.55,'teal',44,caps=True)
    for radius,thick in [(.525,.019),(.392,.011)]:
        pipe([(u,-.071,h) for u,h in arc(x,z,radius,n=42)],thick,'gold',5)
    for angle in [0,-113,113]:
        a=radians(angle)
        center=(x-.168*sin(a),-.083,z+.168*cos(a))
        vs=[]
        for t in np.linspace(0,2*pi,17):
            u=.108*cos(t)*(1-.31*sin(t))
            v=.151*sin(t)
            vs.append((center[0]+u*cos(a)-v*sin(a),-.080,center[2]+u*sin(a)+v*cos(a)))
        for p,q in pairwise(vs):tri(center,p,q,'gold')

def stage(history_board):
    B(-HALF,HALF,.081,SCREEN_Y+.13,.004,STAGE-.04,'pier')
    B(-HALF,HALF,.083,SCREEN_Y+.12,STAGE-.051,STAGE,'stoneCap')
    wall_panels(0,.09,.004,HALF*2,STAGE-.007,'stoneCap',26,3,.012,.09)
    # SC22 shows a plain wall. Both the 2025 and later images include the name.
    roundel(-3.075,.862)
    label('浙江省杭州第二中学',.658,-.04,1.066,5.973,.613,'gold','script',.048)
    label('HANGZHOU No.2 HIGH SCHOOL OF ZHEJIANG PROVINCE',.657,-.037,.473,5.902,.159,'gold','num',.027)
    # Point-fixed glass and a narrow interior handrail instead of dark pickets.
    n=13
    for i in range(n):
        step=HALF*2/n
        u=-HALF+step*(i+.5)
        b(u,.051,STAGE+.602,step-.018,.024,1.212,'clearblue')
    for i,u in enumerate(np.linspace(-HALF,HALF,n+1)):
        b(u,.134,STAGE+.531,.045,.061,1.075,'silver')
        with zone(1):
            for h in [.255,.834]:
                for dx in [-.058,.058]:
                    if abs(u+dx)>HALF:continue
                    rod((u+dx,.011,STAGE+h),(u,.164,STAGE+h),.016,'silver',6,caps=True)
    rod((-HALF,.121,STAGE+1.056),(HALF,.121,STAGE+1.056),.032,'silver',9,caps=True)
    for side in [-1,1]:
        b(side*(HALF-.023),1.29,STAGE+.604,.022,2.453,1.207,'clearblue')
        rod((side*HALF,.122,STAGE+1.056),(side*HALF,2.506,STAGE+1.056),.032,'silver',8)
        for y in [1.27,2.50]:b(side*(HALF-.073),y,STAGE+.531,.039,.067,1.065,'silver')
        flights(side)
    B(-HALF+.013,HALF-.013,SCREEN_Y+.033,CORRIDOR+.18,STAGE,DECK+.19,'pier')
    wall_panels(0,SCREEN_Y+.037,STAGE,19.67,DECK+.19-STAGE,'limestone',17,3,.012,.062)
    # Relocate the original school-history artwork as a unit. It stands proud
    # of the perforated return, as opposed to overlapping the arcade columns.
    B(-9.591,9.591,SCREEN_Y+.217,CORRIDOR-.149,3.267+SCREEN_Z,9.23+SCREEN_Z,'darkmetal')
    B(-FIRST+.133,FIRST-.133,CORRIDOR-.063,CORRIDOR+.312,BAND+.321,TOP+.06,'punched')
    for u in np.linspace(-FIRST+.14,FIRST-.14,17)[1:-1]:
        b(u,CORRIDOR-.079,(TOP+BAND+.37)*.5,.027,.046,TOP-BAND-.287,'silver')
    for z in np.linspace(BAND+.33,TOP-.27,6):
        b(0,CORRIDOR-.081,z,FIRST*2-.286,.028,.014,'frieze')
    with local(0,SCREEN_Y+6.753,0,SCREEN_Z):
        history_board()

def loggia(side):
    # Distinct, substantial brick header over the covered gallery.
    first=side*FIRST
    end=side*END
    B(first,end,CORRIDOR-.013,CORRIDOR+1.76,BAND-.79,BAND-.01,'brick')
    B(first,end,CORRIDOR-.081,CORRIDOR+1.75,BAND-.823,BAND-.777,'darkmetal')
    B(first,end,CORRIDOR-.052,CORRIDOR+2.04,BAND-.013,BAND+.312,'stoneCap')
    B(first,end,CORRIDOR-.023,CORRIDOR+1.73,BAND+.32,BAND+.366,'limestone')
    y=CORRIDOR+1.83
    for i in range(5):
        x=side*(FIRST+i*PITCH)
        cyl(x,CORRIDOR-.006,DECK-.012,BAND+.031,.314,'limestone',18)
        cyl(x,CORRIDOR-.006,DECK,DECK+.112,.325,'archstone',18)
        if i==1:
            # Restroom bay with a high, horizontal two-light vent.
            for offset in [2.54,6.053]:
                b(x+side*offset,y-.041,DECK+1.21,.933,.116,2.425,'joint')
                b(x+side*offset,y-.106,DECK+1.18,.853,.032,2.341,'charcoal')
            win(x+side*4.359,y,DECK+1.974,1.485,.492,2,'glass3','darkmetal',False,0,.109,.049)
            b(x+side*1.812,y-.078,DECK+1.93,.279,.162,.413,'teal')
        else:
            # Door leaves flank two separate windows in the visible classroom bays.
            for offset in ([.115,6.053] if i!=4 else [.115]):
                dx=x+side*offset
                b(dx,y-.047,DECK+1.203,.941,.129,2.405,'joint')
                b(dx,y-.113,DECK+1.17,.844,.03,2.334,'redstone')
                with zone(1):
                    b(dx+side*.344,y-.158,DECK+1.045,.149,.064,.027,'silver')
            if i in [0,2,3]:
                b(x+side*6.932,y-.077,DECK+.947,.583,.16,.784,'stoneCap')
                b(x+side*6.932,y-.171,DECK+.947,.497,.038,.686,'seal')
            for u in [2.097,4.243]:
                win(x+side*u,y,DECK+.692,1.57,1.737,2,'glass','darkmetal',False,.814,.13,.062)
        with zone(1):
            u=x+side*PITCH*.5
            b(u,CORRIDOR+.81,BAND-.835,.37,.318,.055,'gun')
            b(u,CORRIDOR+.81,BAND-.868,.294,.252,.019,'light')
            for offset in [1.47,5.97]:
                b(x+side*offset,CORRIDOR+.863,BAND-.845,.068,1.711,.066,'joint')
    # Keep the end returns and lintels. The dark part of the north
    # photograph is the open end of the arcade, not an opaque door.
    edge=side*(END-.425)
    B(end,edge,CORRIDOR-.034,BACK,SOFFIT,BAND-.014,'brick')
    B(end,edge,CORRIDOR-.034,PORTAL[0],.017,SOFFIT,'brick')
    B(end,edge,PORTAL[1],BACK,.017,SOFFIT,'brick')
    for u,v in ((PORTAL[0]-.08,PORTAL[0]+.006),(PORTAL[1]-.006,PORTAL[1]+.08)):
        B(end,edge,u,v,.017,.247,'joint')
    B(end,side*(END-.446),CORRIDOR-.052,BACK,BAND-.019,BAND+.337,'stoneCap')
    with local(end,0,side*90):
        # Continue the end screen to the underside, including the curved spandrel.
        for u,v in pairwise(np.linspace(CORRIDOR-.073,BACK+.043,13)):
            pts=[(side*u,-.049,BAND+.337),(side*v,-.049,BAND+.337),
                 (side*v,-.049,height(v)+.037),(side*u,-.049,height(u)+.037)]
            if side<0:pts.reverse()
            Q(*pts,'punched')
        for z in np.arange(BAND+.47,TOP+.044,.087):
            y1=max(y for y in np.linspace(CORRIDOR-.059,BACK+.041,97) if height(y)+.056>z)
            strip((CORRIDOR+y1)*.5*side,-.064,z,max(.016,y1-CORRIDOR),.017,'gun')
    # Vertical PA cabinets visible beside the LED and at both ends.
    for x in [first-side*.17,end-side*.454]:
        b(x,CORRIDOR-.398,BAND-.678,.258,.195,.791,'silver')
        b(x,CORRIDOR-.502,BAND-.678,.184,.023,.716,'canopyF')
        b(x,CORRIDOR-.183,BAND-.489,.103,.303,.088,'gun')

def court_facing():
    """West face. SC30 and the two March 2026 court views show an open gallery
    under a brick storey, with paired T-light windows, piers and rainwater pipes.
    The separation of the openings is measured; unseen interiors are omitted.
    """
    span=2*END/13
    soffit=SOFFIT
    sill,head=4.525,6.477
    half,offset=.774,1.141
    wall=WALL
    inner=INNER
    # From inside the courts x runs south and positive y enters the building.
    with local(0,BACK,180):
        # Preserve lintel, soffit and the paired upper windows.
        B(-END+.04,END-.04,.002,inner+.041,soffit,DECK-.013,'brick')
        B(-END+.076,END-.076,.018,inner-.043,soffit-.039,soffit+.012,'joint')
        B(-END+.06,END-.06,.003,1.36,DECK-.016,sill,'brick')
        B(-END+.06,END-.06,.003,1.36,head,BAND+.005,'brick')
        # Solid red-brick inner wall with stone-lined door recesses. The white
        # returns are visible in the northern and southern views; no through
        # route from the public court to the running track is assumed.
        a=span*2.5
        gap=2.465
        for l,r in [(-END+.375,-a),(-a+gap,a-gap),(a,END-.375)]:
            B(l,r,wall,inner+.017,.032,soffit,'brick')
            b((l+r)*.5,wall-.036,.094,r-l,.074,.113,'joint')
        for side in [-1,1]:
            l,r=sorted([side*(a-gap),side*a])
            x=(l+r)*.5
            B(l,r,wall,inner,2.383,soffit,'brick')
            B(l,r,inner-.082,inner+.013,.038,2.391,'stoneCap')
            for u in [l+.022,r-.022]:
                B(u-.023,u+.023,wall+.018,inner,.036,2.382,'limestone')
            for z in np.arange(.497,2.369,.477):
                b(x,inner-.086,z,r-l,.013,.008,'stone')
            b(x,(wall+inner)*.5,2.367,r-l,inner-wall+.006,.031,'stoneCap')
            door=x+side*.046
            b(door,inner-.149,1.041,.985,.136,2.009,'darkmetal')
            b(door,inner-.225,1.022,.877,.029,1.952,'joint')
            b(door,inner-.245,1.767,.164,.034,.051,'silver')
            b(door+side*.333,inner-.259,1.059,.144,.083,.024,'silver')
        # Continuous clerestory behind the membrane. Small panel lips carry
        # the perforated metal look through to the side returns.
        B(-END+.023,END-.023,-.034,1.376,BAND+.303,height(BACK)+.063,'punched')
        B(-END+.047,END-.047,-.101,1.38,BAND+.006,BAND+.302,'limestone')
        for x in np.linspace(-END+.19,END-.19,53):
            b(x,-.047,(BAND+.303+height(BACK))/2,.024,.042,height(BACK)-BAND-.306,'silver')
        for z in np.linspace(BAND+.378,height(BACK)-.076,5):
            b(0,-.052,z,2*END-.081,.042,.016,'frieze')
        for i in range(13):
            mid=(i-6)*span
            X=[mid-offset,mid+offset]
            for l,r in [(mid-span*.5,X[0]-half),(X[0]+half,X[1]-half),(X[1]+half,mid+span*.5)]:
                B(l,r,.003,1.36,sill,head,'brick')
            for x in X:
                # A recessed frame. Only the lower opening is split in two.
                l,r=x-half,x+half
                B(l,r,.147,1.36,sill,head,'inside')
                b(x,.129,(sill+head)*.5,half*2-.028,.049,head-sill-.032,
                  'glass2' if i%4 in (0,3) else 'glass')
                for u in [l+.034,r-.034]:
                    b(u,.072,(sill+head)*.5,.068,.131,head-sill,'darkmetal')
                for z in [sill+.034,head-.034,sill+1.423]:
                    b(x,.074,z,half*2-.111,.129,.064,'darkmetal')
                b(x,.071,sill+.724,.065,.123,1.382,'darkmetal')
                b(x,.056,sill-.012,half*2+.036,.143,.028,'brickD')
            # A limited set of inner doors, with small glazed utility cases.
            if abs(i) in [1,4,6]:
                dx=mid+.624*(1 if i>0 else -1)
                b(dx,wall-.053,1.166,1.135,.149,2.267,'inside')
                b(dx,wall-.142,1.126,.988,.043,2.176,'joint')
                b(dx+.35,wall-.194,1.029,.138,.088,.027,'silver')
                b(dx+.17,wall-.094,2.371,1.516,.052,.178,'glass3')
                if abs(i)==4:
                    u=mid-2.11*(1 if mid>0 else -1)
                    b(u,wall-.067,1.139,.507,.153,.729,'stoneCap')
                    b(u,wall-.153,1.139,.419,.039,.647,'glass3')
        for i in range(1,13):
            x=(i-6.5)*span
            # Square columns keep the walking strip clear along the whole length.
            b(x,.305,(soffit+.034)*.5,.573,.656,soffit-.034,'limestone')
            b(x,.305,.11,.611,.692,.143,'stone')
            for z in [.535,1.061,1.588,2.114]:
                b(x,-.026,z,.573,.014,.009,'stone')
            if i in (4,9):
                b(x,-.092,1.532,.323,.173,.415,'stoneCap')
                b(x,-.182,1.562,.166,.022,.078,'gun')
            # Drain-stack tucked beside the pilaster, with outlet and collars.
            dx=x+.219
            cyl(dx,-.127,.049,BAND+.071,.081,'stoneCap',9)
            for z in [.458,soffit-.125,soffit+.27,BAND-.516]:
                cyl(dx,-.127,z,z+.038,.095,'silver',8)
            if i%2:
                u=dx+.163
                cyl(u,-.083,soffit-.119,BAND-.502,.041,'limestone',7)
                rod((u,-.083,BAND-.502),(u+.177,.011,BAND-.323),.041,'limestone',7)
                rod((u,-.083,soffit-.119),(u,.04,soffit-.256),.041,'limestone',7)
            if i in (3,6,9):
                b(x-.588,-.078,soffit+.521,.247,.154,.517,'silver')
                b(x-.588,-.166,soffit+.521,.204,.046,.468,'canopyF')

def courtside_walk(col):
    """Continuous level walk, edged in stone, meeting two different road grades."""
    part(col,'司令台 · 球场侧南北通道',bevel=0)
    a,b0=LANE
    # Surfaces meet on their boundary, with no overlay on the ball court.
    # Stone plinth and door thresholds both sit on the extended side bays.
    B(-END,END,a,b0,-.154,GRADE,'road')
    for l,r in ((BACK-INNER,a-.095),(b0+.095,BACK+.015)):
        B(-END,END,l,r,-.154,GRADE,'run')
    for l,r in ((a-.095,a),(b0,b0+.095)):
        B(-END,END,l,r,-.154,GRADE,'stone')
    # End approaches above the existing short pavement upstands. Positive
    # x points north. The southern access has more change in level.
    for side,length,street in ((1,1.84,-.066),(-1,2.36,-.112)):
        edge=side*END
        knee=side*(END+.09)
        toe=side*(END+length)
        for u,v,m in ((a-.095,a,'stone'),(a,b0,'road'),(b0,b0+.095,'stone')):
            B(edge,knee,u,v,-.154,GRADE,m)
            l,r,z0,z1=(knee,toe,GRADE,street) if side>0 else (toe,knee,street,GRADE)
            mesh([(l,u,-.154),(r,u,-.154),(r,v,-.154),(l,v,-.154),
                  (l,u,z0),(r,u,z1),(r,v,z1),(l,v,z0)],BOXF,m)

def height(y,top=False):
    t=(y-NOSE)/(BACK+2.29-NOSE)
    # Shorten the hidden return clear of the independent membrane structure.
    if y>CORRIDOR:
        t+=(y-CORRIDOR)/(TAIL-CORRIDOR)*(1.-(TAIL-NOSE)/(BACK+2.29-NOSE))
    if top:return 14.07+1.56*t-1.54*t*t-1.41*t**4
    return 12.94-3.05*t-.64*t*t

def rolled_roof():
    """Deep, continuously enclosed canopy, with rolled leading edge and panel joints."""
    n=23
    Y=np.linspace(NOSE,TAIL,n+1)
    up=[(y,height(y,True)) for y in Y]
    low=[(y,height(y)) for y in Y]
    def half(u,k):
        m=(height(u)+height(u,True))/2
        r=height(u,True)-m
        return [(u+k*r*sin(t),m+r*cos(t)) for t in np.linspace(.0,pi,13)]
    nose=half(NOSE,-1)
    tail=half(TAIL,1)
    profile=up+tail[1:]+low[-2::-1]+nose[-2::-1]
    vs=[(x,y,z)for y,z in profile for x in (-EDGE,EDGE)]
    fs=[(k,k+1,k+3,k+2)for k in range(0,len(vs)-2,2)]
    mesh(vs,fs,['zinc']*n+['silver']*12+['standLining']*n+['silver']*12,True)
    for side in [-1,1]:
        end=side*EDGE
        for i in range(n):
            vs=[(end,*p)for p in [low[i],low[i+1],up[i+1],up[i]]]
            if side<0:vs.reverse()
            Q(*vs,'silver')
        for p in [nose,tail]:
            center=(end,p[0][0],(p[0][1]+p[-1][1])*.5)
            for a1,b1 in pairwise(p):
                a1=(end,*a1);b1=(end,*b1)
                if (p is nose)==(side>0):tri(center,a1,b1,'silver')
                else:tri(center,b1,a1,'silver')
        for y in np.linspace(NOSE,TAIL,14):
            rod((end+side*.004,y,height(y)),(end+side*.004,y,height(y,True)),.014,'gun',5)
    with zone(1):
        # Very fine seams, substantially lighter than the previous exposed ribs.
        for y in np.linspace(NOSE,CORRIDOR,6)[1:-1]:
            rod((-EDGE,y,height(y)-.006),(EDGE,y,height(y)-.006),.006,'gun',5)
        for x in np.linspace(-EDGE,EDGE,55)[1:-1]:
            pipe([(x,y,height(y)-.007)for y in np.linspace(NOSE,CORRIDOR+.09,6)],.006,'gun',4)
            strippts=[(x,y-.002,z)for y,z in nose]
            pipe(strippts,.005,'gun',4)
    # Twelve recessed linear fixtures, including two shorter end intervals.
    for s in [-1,1]:
        for offset in [4.11,13.91,23.70,33.53,43.34,49.29]:
            y=3.823
            z=height(y)
            b(s*offset,y,z-.047,1.105,.177,.094,'gun')
            for v in [-.032,.032]:
                b(s*offset,y+v,z-.108,1.04,.044,.031,'stoneCap')
    # Four positions per pendant row, concentrated above the presentation stage.
    for x in [-9.927,-3.307,3.307,9.927]:
        for y,h in [(1.856,11.446),(5.551,10.937)]:
            a=height(y)
            cyl(x,y,h+.161,a,.014,'darkmetal',6)
            cyl(x,y,a-.038,a+.006,.052,'silver',8)
            cyl(x,y,h+.116,h+.218,.086,'iron',12)
            cyl(x,y,h+.011,h+.127,.202,'darkmetal',16,.09)
            cyl(x,y,h-.01,h+.014,.207,'silver',16)
            cyl(x,y,h-.024,h-.009,.156,'stoneCap',14)

def garden(col):
    """Only the narrow northern island immediately against the outer cheek."""
    group=col+' · 司令台'
    x=END+1.21
    a=END-.078
    r=END+2.534
    y0=-.293
    y1=CORRIDOR-.225
    # Existing canopy lights, lane equipment and the second island are independent.
    footprint=rect(a+.362,y0+.362,r-.362,y1-.362).buffer(.362,quad_segs=5)
    turf=footprint.buffer(-.138)
    P(footprint,'stoneCap',-.07,.117)
    P(turf,'turf',.044,.048)
    # All vegetation tied to the stand can be excluded in earlier sports views.
    for i,y in enumerate(np.linspace(y0+.65,y1-.6,14)):
        plant('hedge',r-.481,y,.514+.029*sin(i*2.39),.874,.085,
              group=group,seed=83031+i,angle=1.9*i)
    for i,y in enumerate([y0+.46,y1-.472]):
        for j in range(3):
            plant('hedge',a+.463+j*.467,y,.489,.817,.086,group=group,seed=83051+j+4*i,angle=i+j)
    plant('boxwood',x+.027,3.193,1.497,1.86,.09,group=group,seed=83061,angle=.76)
    for i,(dx,y) in enumerate([(-.109,1.059),(.072,6.876)]):
        u=x+dx
        rod((u,y,.077),(u-.065,y-.01,1.111),.081,'bark',8,.058)
        for j in range(4):
            t=j*1.571+.473+1.7*i
            p=(u-.065,y-.01,.779+.076*j)
            q=(u+.36*cos(t),y+.36*sin(t),1.883)
            r1=(u+.54*cos(t),y+.54*sin(t),2.494+.131*cos(2.41*t))
            pipe([p,q,r1],.036,'bark',6)
            plant('boxwood',r1[0],r1[1],.821,1.22,r1[2]-.264,
                  group=group,seed=83068+4*i+j,angle=t)
        plant('boxwood',u-.058,y,.968,1.406,2.162,group=group,seed=83084+i,angle=i*.891)

def build_stand(col,history_board):
    from relief import relief
    with local(*ORIGIN):
        part(col,'司令台 · 砖廊',bevel=.012)
        # Interior mass recessed behind the arcade and shadowed back wall.
        B(-END+.017,END-.017,CORRIDOR+1.83,BACK-1.356,DECK-.013,TOP-1.994,'brick')
        B(-END+.004,END-.004,CORRIDOR,BACK-INNER,.002,DECK-.013,'concrete')
        B(-END+.007,END-.007,CORRIDOR-.022,CORRIDOR+1.92,DECK-.044,DECK,'steps')
        B(-END+.045,END-.045,CORRIDOR+.129,CORRIDOR+1.96,BAND+.27,TOP-.831,'gun')
        for side in [-1,1]:
            loggia(side)
        court_facing()
        courtside_walk(col)
        part(col,'司令台 · 阶梯看台与石栏',bevel=.006)
        B(-END+.016,END-.016,.078,BACK-.018,-.158,.012,'run')
        for side in [-1,1]:seats(side)
        part(col,'司令台 · 前墙与玻璃栏板',bevel=.005)
        stage(history_board)
        part(col,'司令台 · 卷边雨篷及照明')
        rolled_roof()
        relief(FIRST-.15,END,CORRIDOR-.075,BAND+.337,TOP+.098)
        part(col,'司令台 · 北端花坛')
        garden(col)

