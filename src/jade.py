"""Chunyou Bridge and the banks of Suixin Lake.
Measurements are tied to the bridge, school and aerial camera fits.
A surveyed relation between the older map and the stills is unavailable.
"""
from campus import *
from shapely import affinity
from shapely.ops import nearest_points
plan=json.loads((ROOT/'assets/garden-layout.json').read_text('utf8'))
d=plan['adopted']
CX,CY,BA,inner,end,wy,deck,gradient,H,post,rise,slab_top,slab_low,lintel,height,R,ring,bed,outer=d[:19]
camera_strip=[(-66.052,86.682),(-74.347,84.927),(-70.97,110.573),(-74.523,107.538)]
def atBridge(x,y=0):
    a=radians(BA)
    return (CX+x*cos(a)-y*sin(a),CY+y*cos(a)+x*sin(a))
paths=[
 LineString([(-76.315,112.57),(-74.27,112.894),(-72.61,112.57),(-69.03,112.33),(-66.48,112.4),(-64.10,112.26),(-62.07,110.43),atBridge(-3.65),atBridge(-1.976)]),
 LineString([(-56.53,92.69),(-56.1,96.47),(-56.79,99.61),atBridge(3.83),atBridge(1.976)])]
center=LineString([atBridge(-2.82),atBridge(2.82)])
walk=unary_union(paths+[center])
flats=unary_union([line.buffer(1.12,cap_style=2,quad_segs=7)for line in paths])
# The aerial photograph gives the approximate two lobes of the water.
# Preserve the through opening in the masonry and small pockets at tree roots.
shore=Polygon(plan['bank']).buffer(0)
waterway=LineString([atBridge(0,-2.44),atBridge(0,2.36)]).buffer(1.34)
lake=shore.union(waterway).difference(flats)
for x,y in [(-50.401,104.758),(-56.507,113.871),(-60.851,117.108),(-65.974,120.345),(-74.238,111.443)]:
    lake=lake.difference(Point(x,y).buffer(.65,quad_segs=6))
def rounded(poly):
    return poly.buffer(.43,quad_segs=6).buffer(-.715,quad_segs=7).buffer(.284,quad_segs=6).simplify(.022)
lake=rounded(lake)
if hasattr(lake,'geoms'):lake=max(lake.geoms,key=lambda p:p.area)
assert lake.is_valid and lake.area>295
ripples=Polygon(plan['lilies']).buffer(.24).intersection(lake.buffer(-.28))
def pier(t):return deck-gradient*max(0.,abs(t)-inner)
def under(t):return .116+height*sqrt(max(0.,1.-(t/R)**2))
def block_ramp(x,X,y,Y,z1,z2,Z1,Z2,m):
    if X<x:x,X,z1,z2,Z1,Z2=X,x,z2,z1,Z2,Z1
    if Y<y:y,Y=Y,y
    mesh([(x,y,z1),(X,y,z2),(X,Y,z2),(x,Y,z1),(x,y,Z1),(X,y,Z2),(X,Y,Z2),(x,Y,Z1)],BOXF,m)
def ramp(u,v,y,w,z,t,m):
    a=pier(u)+z;b1=pier(v)+z
    block_ramp(u,v,y-w/2,y+w/2,a,b1,a+t,b1+t,m)
def casing():
    # Side panels have an open slot at both top and bottom, a carved frame
    # around the three characters and restrained squared spiral corners.
    stone='bridgeGranite';face='bridgePale';base='bridgeRock'
    for side in (-1,1):
        y=side*wy
        for x in (-end,-inner,inner,end):
            st=pier(x)-.014;top=pier(x)+H+(rise if abs(x)>inner else 0)
            B(x-post/2,x+post/2,y-post/2,y+post/2,st,top,stone)
            with zone(1):
                b(x,y,top-.007,post-.003,post-.003,.018,face)
                b(x,y,st+.034,post+.007,post+.01,.057,base)
        for x,X in [(-end,-inner),(-inner,inner),(inner,end)]:
            ramp(x,X,y,.088,slab_low,slab_top-slab_low,face if x==-inner else stone)
            ramp(x,X,y,.095,lintel-.039,.077,stone)
        # Both the outer and inner faces of the central panel are inscribed.
        for toward in [-1,1]:
            with local(0,y,180 if toward>0 else 0):
                t=deck+slab_low;h=slab_top-slab_low;hw=inner-post/2
                label('淳佑桥',0,-.046,t+h*.508,.684,.228,'bridgeMark','script',.011)
                with zone(1,'题额回纹'):
                    for dx in [-1,1]:
                        for dz in [-1,1]:
                            def go(u,v):
                                return (dx*(hw-u),-.0464,t+h*.5+dz*(h*.5-v))
                            pipe([go(u,v)for u,v in [(0,.029),(.063,.029),(.063,.076),(.027,.076),(.027,.051),(.049,.051),(.049,.064)]],.0029,'bridgeInk',5)
                            pipe([go(.036,.076),go(.036,h*.5)],.0023,'bridgeInk',5)
                            pipe([go(.063,.029),go(hw,.029)],.0023,'bridgeInk',5)
        for sign in (-1,1):drum_panel(sign,y)

def drum_panel(sign,y):
    """One contiguous carved end panel. The view from either bank shows
    a large round drum, two runs of steps and a single lower cloud curl.
    Dimensions read from SC04 and SC29 on the near face of the stone.
    """
    def arc_xz(x,z,r,a,b,n):
        return [(x+r*cos(t),z+r*sin(t)) for t in np.linspace(radians(a),radians(b),n)]
    start=end+post*.5-.006
    outline=orient(Polygon([
        (start,pier(start)-.003),(start,1.548),(1.558,1.548),(1.570,1.502),
        (1.605,1.497),(1.613,1.469),(1.643,1.465),(1.655,1.431),
        (1.681,1.428),(1.688,1.394),
        *arc_xz(1.711,1.236,.157,93,12,18),
        (1.902,1.270),(1.920,1.220),(1.947,1.213),(1.965,1.196),
        (1.978,1.158),(2.018,1.154),(2.030,1.114),
        *arc_xz(2.065,.969,.143,99,-17,22),
        (2.139,pier(2.139)-.003)]))
    cuts=[LineString(arc_xz(1.711,1.238,r,193,357,38)) for r in (.154,.178)]
    curl=[]
    for t in np.linspace(0,1,102):
        a=pi*(.78+3.33*t);r=.146-.133*t
        curl.append((2.067+r*cos(a),.985+r*sin(a)))
    cuts.append(LineString(curl))
    # Cut the grooves into each face. This retains the silhouette at grazing
    # angles and avoids wires or decals floating above the stone.
    grooves=[g.buffer(.0033,quad_segs=3,join_style=2) for g in cuts]
    face=outline.difference(unary_union(grooves))
    vertices=[];indices={};faces=[];materials=[]
    def point(xz,dy):
        x,z=xz;key=(x,z,dy)
        if key not in indices:
            indices[key]=len(vertices);vertices.append((sign*x,y+dy,z))
        return indices[key]
    def surface(points,reverse,mat):
        faces.append(tuple(reversed(points))if reverse else tuple(points))
        materials.append(mat)
    def skin(poly,at,side,mat):
        for tri in sh.constrained_delaunay_triangles(poly).geoms:
            v=[point(xz,at)for xz in list(tri.exterior.coords)[:-1]]
            surface(v,tri.exterior.is_ccw==(sign*side>0),mat)
    def edge(poly,a,b,reverse):
        for p,q in pairwise(orient(poly).exterior.coords):
            surface([point(p,a),point(q,a),point(q,b),point(p,b)],reverse,'bridgeGranite')
    edge(outline,.077,-.077,sign<0)
    for side in (-1,1):
        skin(face,side*.077,side,'bridgeGranite')
        for cut in grooves:
            skin(cut,side*.072,side,'bridgeInk')
            edge(cut,side*.077,side*.072,sign*side>0)
    mesh(vertices,faces,materials)

def masonry():
    a=np.linspace(-pi/2,pi/2,42)
    xs=np.unique(np.round(np.r_[-2.16,-1.91,-end,-1.21,-inner,inner,1.21,end,1.91,2.16,R*np.sin(a)],8))
    rng=rand.Random(356)
    for u,v in pairwise(xs):
        l1,l2=under(u),under(v)
        def soff(x):return max(under(x)+.048,pier(x)-.235-.097*max(0.,abs(x)-inner))
        block_ramp(u,v,-outer+.028,outer-.028,l1,l2,soff(u),soff(v),'bridgeRock')
        for s in [-1,1]:
            block_ramp(u,v,s*(outer-.028),s*(wy-.101),soff(u)-.041,soff(v)-.041,pier(u)-bed,pier(v)-bed,'bridgeGranite')
    for s in (-1,1):
        for i in [-1,1]:
            t=i*wy
            for x,X in ((s*inner,2.14*s),(0,s*inner)):
                ramp(x,X,t,.245,-bed,bed,'bridgeGranite')
            with zone(1):
                pipe([(x,i*(outer+.016),pier(x)-bed+.015)for x in [0,s*inner,s*2.14]],.0073,'bridgeInk',5)
        xx=s*(2.14+R)/2
        b(xx,0,.168,2.15-R,outer*1.994,.29,'bridgeRock')
        for i in [-1,1]:
            for jj in range(2):
                b(xx,i*(outer+.002),.131+jj*.037,2.14-R,.044,.034,'bridgeGranite')
    for side in [-1,1]:
        # Staggered stone courses with narrow, recessed joints.
        y=outer*side
        for l in range(4):
            z=.184+l*.267
            xx=-2.141
            while xx<2.13:
                X=min(2.14,xx+rng.uniform(.551,.974))
                ts=np.linspace(xx+.004,X-.004,max(4,int((X-xx)/.046)))
                delta=rng.uniform(-.013,-.003)
                m=rng.choice(['bridgeRock','bridgeGranite','bridgeRock','bridgeRock'])
                for x,x1 in pairwise(ts):
                    lo=max(z,under(x)+.004);lo1=max(z,under(x1)+.004)
                    hi=min(z+.259,pier(x)-bed-.004);hi1=min(z+.259,pier(x1)-bed-.004)
                    if hi>lo+.008 and hi1>lo1+.008:
                        block_ramp(x,x1,y-side*.038,y+side*delta,lo,lo1,hi,hi1,m)
                xx=X
        ts=np.linspace(-pi*.5,pi*.5,20)
        for j,(aa,bb)in enumerate(pairwise(ts)):
            def p(a,z,y0):
                return (sin(a)*(R+z*ring*.812),side*(outer+y0),.116+cos(a)*(height+z*ring))
            m=['bridgeGranite','bridgePale','bridgeGranite','bridgeRock','bridgeGranite'][j%5]
            # voussoirs run in depth. Wide end faces have the bevel of the carved stone.
            r1,r2=aa+.003,bb-.003
            v=[p(a,t,q)for q in (-.097,.013+.004*sin(j*1.7))for a,t in [(r1,0),(r2,0),(r2,1),(r1,1)]]
            mesh(v,[tuple(reversed(q))for q in BOXF] if side==1 else BOXF,m)
            with zone(1):rod(p(aa,0,.001),p(aa,1,.001),.005,'bridgeInk',5)
    # At each end the photograph shows five risers, including the top nosing.
    b(0,0,deck-.059,inner*2,2*wy-.137,.118,'bridgeGranite')
    for sign in (-1,1):
        for i in range(5):
            t=inner+i*.307;z=deck-.128*(i+1)
            b(sign*(t+.154),0,z-.119,.312,2*wy-.213,.238,'bridgeRock' if i%2 else 'bridgeGranite')
            b(sign*(t+.154),0,z-.023,.318,2*wy-.203,.046,'bridgeGranite')
            with zone(1):
                for j in range(3):
                    b(sign*(t+.24+.015*j),0,z+.0007,.005,2*wy-.245,.0023,'bridgeInk')
        for j in range(16):
            a=-pi*.5+j*pi/16;c=a+pi/16
            def arch(t,y0):return (R*sin(t),y0,.116+height*cos(t))
            with zone(1):
                rod(arch(a,-outer),arch(a,outer),.0051,'bridgeInk',5)
def approaches():
    part(GARDEN,'淳佑桥 · 曲径与岸台',bevel=.009)
    U=rand.Random(62661)
    for path in paths:
        count=round(path.length/.555)
        half=.714
        def floor(i):
            v=(i/count)**1.77
            return .102+.535*v
        for i in range(count):
            p=path.interpolate(i/count,normalized=True).coords[0]
            q=path.interpolate((i+1)/count,normalized=True).coords[0]
            L=dist(p,q)
            with segment(p,q):
                z0=floor(i);z1=floor(i+1)
                block_ramp(-.08,L+.08,-1.03,1.03,.001,.001,z0-.056,z1-.056,'bridgeRock')
                block_ramp(.008,L-.008,-half,half,z0-.066,z1-.066,z0,z1,'bridgeGranite')
                for s in (-1,1):
                    if count-i<2:continue
                    rock(L*.5,s*.928,z0-.113,U.uniform(.342,.52),U.uniform(.226,.369),U.uniform(.247,.383),U.choice(['shoreRock','bridgeRock']),U.random()*170,.21,13,7,True)
                    if U.random()<.71:plant(U.choice(['fern','grass','privet']),L*.42,s*1.05,U.uniform(.18,.557),U.uniform(.442,.926),z0-.032)
    part(GARDEN,'淳佑桥 · 拱券与五级石阶',bevel=.006)
    with local(CX,CY,BA):
        masonry()
        part(GARDEN,'淳佑桥 · 栏板与云纹抱鼓',bevel=.0046)
        casing()
        # A slender limestone outcrop can be distinguished immediately in front of the arch.
        rock(.51,-2.92,.313,.214,.171,.461,'shoreRock',61,.29,16,9,True)
        rock(.48,-2.89,.486,.172,.186,.389,'bridgeRock',12,.31,15,9,True)
        rock(2.12,-1.431,.624,.322,.234,.555,'shoreRock',18,.32,13,9,True)
        rock(-2.65,-1.6,.588,.364,.255,.39,'shoreRock',32,.32,14,8,True)
def shore_beds():
    def ground(x,y,z):
        return z if lake.distance(Point(x,y))<=.45 else .004
    rd=rand.Random(114071)
    u=rd.uniform;c=rd.choice
    border=lake.exterior
    paths0=walk.buffer(.87)
    from shapely.prepared import prep
    keep_out=prep(unary_union([lake.buffer(.138),paths0,rect(-78.47,99.5,-71.01,110.6),Point(-71.28,101.56).buffer(1.44)]+
         [Point(*t).buffer(1.236)for t in camera_strip]+[Point(-66.16,86.96).buffer(1.727),Point(-68.77,87.06).buffer(1.42)]))
    for idx in range(616):
        p=border.interpolate(u(0,border.length))
        x=p.x+u(-2.27,2.27);y=p.y+u(-2.11,2.11)
        if keep_out.contains(Point(x,y)):continue
        ht=u(.42,1.288) if y>95.73 or x<-71.34 or x>-59.33 else u(.18,.44)
        plant(c(['shrub','twig','fern','privet','boxwood','redtip','fern','boxwood']),x,y,ht,ht*u(1.33,2.15),ground(x,y,.067))
        for j in range(2):
            gx,gy=x+u(-.221,.218),y+u(-.24,.242)
            plant('grass',gx,gy,u(.21,.476),u(.41,.772),ground(gx,gy,.101))
    for xx,yy in [(-73.21,86.51),(-58.15,88.34),(-70.68,86.62),(-62.6,86.74),(-75.32,98.11),(-51.31,97.71),(-58.61,117.6),(-64.68,115.12),(-53.3,113.58),(-71.21,99.71),(-70.47,102.91)]:
        for j in range(22):
            x=xx+u(-1.73,1.76);y=yy+u(-.82,.86)
            if not keep_out.contains(Point(x,y)):
                plant(c(['flowers','fern','grass','grass','redtip']),x,y,u(.22,.78),u(.62,1.36),ground(x,y,.043))
    for j,(x,y,h,w)in enumerate([(-60.21,97.14,2.02,3.27),(-62.1,94.2,1.44,2.37),(-63.06,87.06,.69,2.07),(-72.61,87.08,1.11,1.77),(-70.68,105.46,1.43,2.71),(-68.38,117.45,1.59,2.97)]):
        if lake.contains(Point(x,y)):continue
        plant('redtip' if j%2 else 'boxwood',x,y,h,w)
    for j,(x,y,z,r,h)in enumerate([(-69.97,106.44,.19,.43,.47),(-75.11,92.61,.23,.87,1.295),(-59.3,69.43,.239,.331,.741)]):
        rock(x,y,z,r,r*.683,h,'shoreRock',69+j,.268,19,13,True)
