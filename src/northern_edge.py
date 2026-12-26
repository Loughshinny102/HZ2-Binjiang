"""North skyline, independent of the campus layers. Roof cuts from the south
aerial and the athletics views. Building bases from OSM. No survey claim."""
from geom import *
ENDPOINTS={
    626573869:(0,1,1,0,1,1),
    626573870:(1,0,1,1,0)}
LOW,HIGH=93.69,102.19
BRIDGE=(91.41,339.44,10.24,34.57,62.53,70.92)
FAR={(-446,616):102.07,(-467,743):101.92,(-525,652):101.51,(-538,563):101.36,(-423,479):104.48}
def roof_points(j,p,lo=LOW,hi=HIGH):
    pts=list(orient(p).exterior.coords)[:-1]
    # Use source order when the OSM ring is clockwise.
    if not p.exterior.is_ccw:pts=list(p.exterior.coords)[:-1]
    out=[(*q,hi if t else lo)for q,t in zip(pts,ENDPOINTS[j],strict=True)]
    return out if p.exterior.is_ccw else out[:1]+out[:0:-1]
def glass_towers(ways):
    seed=rand.Random(48307)
    for key in ENDPOINTS:
        p=ways[key][0]
        pts=roof_points(key,p)
        minx,miny,maxx,maxy=p.bounds
        h=91.47
        P(p,'cityglass',-.36,h+.36)
        P(p.buffer(-.12,join_style=2),'zinc',h+.018)
        # South elevation has ten twin-light vertical bays, with one heavier end jamb.
        for (x0,y0,z0),(x1,y1,z1) in pairwise(pts+pts[:1]):
            d=hypot(x1-x0,y1-y0)
            with segment((x0,y0),(x1,y1)):
                def high(u):return z0+(z1-z0)*u/d
                Q((0,0,h-.006),(d,0,h-.006),(d,0,z1),(0,0,z0),'cityglass')
                Q((0,.12,z0),(d,.12,z1),(d,.12,h-.006),(0,.12,h-.006),'gun')
                rod((0,-.055,z0),(d,-.055,z1),.232,'zinc',6,caps=True)
                rod((0,.23,z0-.186),(d,.23,z1-.186),.254,'stoneCap',6,caps=True)
                n=max(2,round(d/3.021))
                w=d/n
                for i in range(n+1):
                    u=i*w
                    H=high(u)
                    end=i in (0,n)
                    b(u,-.185,H/2,.708 if end else .381,.724 if end else .568,H,'cityDark')
                    b(u,-.519 if end else -.457,H/2,.598 if end else .218,.184,H,'stone' if end else 'zinc')
                    if not end:b(u-.127,-.522,H/2,.082,.089,H,'gun')
                    if i==n:continue
                    b(u+w*.5,-.095,high(u+w*.5)/2,.089,.215,high(u+w*.5),'darkmetal')
                    if d>24 and i in (0,n-1):
                        b(u+w*(.296 if not i else .704),-.142,high(u+w*.5)/2-.109,.58,.63,high(u+w*.5)-.218,'cityDark')
                    for fl in range(1,24):
                        base=fl*h/24
                        strip(u+w/2,-.032,base+.17,w-.043,1.282,'darkmetal')
                        shade=seed.choice(('cityglass','cityglass','citywin','citywin','blueWall','citywin','blueLite','cityglass'))
                        strip(u+.27*w,-.052,base+1.941,w*.452,1.931,shade)
                        if seed.random()<.34:
                            strip(u+.719*w,-.047,base+2.16,w*.398,1.377,seed.choice(('citylite','roofblue','citywin')))
                for fl in range(1,25):
                    base=fl*h/24
                    b(d*.5,-.124,base,d,.187,.117,'gun')
                    strip(d*.5,-.095,base+.81,d,.094,'zinc')
                for u in np.linspace(.16,d-.16,max(3,n//2)):
                    top=high(u)
                    rod((u,.26,h),(u,.26,top-.2),.137,'silver',5,caps=True)
                    if top>96.:
                        rod((u,.22,top-.32),(u,min(6.62,(top-h)*.808),h+.15),.161,'stoneCap',6)
        # Open trusses, downstand screen and plant replace the flat blue cap.
        x,y=p.centroid.coords[0]
        b(x,y,h+.816,15.88,11.46,1.623,'cityDark')
        b(x,y,h+1.679,16.4,11.771,.24,'zinc')
        for i in range(5):
            tx=x-6.397+i*3.109
            b(tx,y-2.81,h+2.488,2.209,3.281,1.504,'ac')
            for dy in (-3.52,-2.08):cyl(tx,y+dy,h+3.237,h+3.34,.627,'gun',12)
        # Tie the two ridges to a recessed perimeter truss. The secondary grid
        # remains below the envelope of the sloped curtain walls.
        for a,b1 in pairwise(pts+pts[:1]):
            xa,ya,za=a;xb,yb,zb=b1
            if dist(a[:2],b1[:2])<8:continue
            u=(xa*.765+x*.235,ya*.765+y*.235,za-.87)
            v=(xb*.765+x*.235,yb*.765+y*.235,zb-.87)
            rod(u,v,.169,'stoneCap',6,caps=True)
            for k in range(6):
                m=tuple((u[i]*(5-k)+v[i]*k)*.2 for i in range(3))
                q=((xa*(5-k)+xb*k)*.2,(ya*(5-k)+yb*k)*.2,((za*(5-k)+zb*k)*.2)-.318)
                rod(m,q,.149,'stoneCap',6,caps=True)
                rod((m[0],m[1],h),m,.126,'silver',5)
                if k:rod((previous[0],previous[1],h+.12),m,.127,'silver',5)
                previous=m
    x,y,w,d,z,h=BRIDGE
    # The main visible west face is straight in plan. Two levels span between
    # the staggered towers. End bearings extend behind both curtain walls.
    with local(x,y,.18):
        b(0,0,(z+h)/2,w,d,h-z,'glassTint')
        for f in (z+.115,z+.542,(z+h)/2,h-.694,h-.10):
            b(0,0,f,w+.344,d+.089,.163 if f<h-.11 else .31,'zinc')
        for sign in (-1,1):
            for i in range(20):
                b(sign*(w/2+.055),d*((i+.5)/20-.5),(z+h)/2,.153,.118,h-z-.21,'gun')
        b(0,0,h+.043,w+.632,d+.088,.169,'concrete')
        for k in (-1,1):b(k*(w/2+.141),0,h+.259,.187,d,.401,'stoneCap')
def podium(key,g,h):
    # Adjacent offices. Keep the underlying OSM wings, vary the exposed
    # infill and metal caps seen above the four parallel office volumes.
    if key==626573871:
        P(g.buffer(.364,join_style=2),'plaster',h+.55,.315,'stoneCap')
        P(g,'stoneCap',h+.876)
        for yy,xe in ((268.52,-30.26),(307.87,-29.94),(347.943,-29.43),(387.78,-29.093)):
            w=xe+88.42;mx=xe-w/2
            b(mx,yy,h+1.121,w,13.03,.439,'plaster')
            b(mx,yy-6.471,h+1.501,w,.161,.521,'stoneCap')
            b(mx,yy+5.721,h+1.431,w,.192,.417,'zinc')
            for d in np.arange(-w*.5+.13,w*.5,2.491):b(mx+d,yy,h+1.377,.049,12.908,.119,'zinc')
        for a,q,d in edge_list(g):
            if d<7.9:continue
            with segment(a,q):
                for f in (0,1,2,3,4):
                    z=f*h/5
                    b(d/2,-.406,z+.69,d+.253,.893,.36,'cityDark')
                    b(d/2,-.453,z+.99,d+.278,1.016,.174,'stoneCap')
                if d>16:
                    for u in (.673,d-.623):
                        b(u,-.637,h/2+.21,1.302,1.198,h+.798,'limestone')
                        b(u,-1.189,h/2+.21,1.014,.189,h+.921,'plaster')
                    if d<83:b(d/2,-.629,h-.481,d+.404,1.276,1.09,'stoneCap')
    if key in (626630206,626630207):
        P(g.buffer(.434,join_style=2),'stoneCap',h+.558,.369,'zinc')
        for a,q,d in edge_list(g):
            if d<5.2:continue
            with segment(a,q):
                for u in np.linspace(.35,d-.35,ceil(d/3.97)+1):
                    b(u,-.641,h/2,.948,1.277,h+.866,'cityDark')
                    b(u,-1.251,h/2,.614,.089,h+.823,'stone')
                for f in range(1,5):
                    b(d*.5,-.539,h*f/4,d+.04,.84,.367,'gun')
                b(d/2,-.81,h+.468,d+.586,1.85,.467,'stoneCap')
    if key==626573868:
        P(g.buffer(.563,join_style=2),'city2',h+.563,.352,'cityDark')
        for a,q,d in edge_list(g):
            if d<8.33 or q[0]-a[0]<6.0:continue
            with segment(a,q):
                for i in range(1,13):
                    z=i*h/13
                    b(d*.5,-.583,z+.14,d+.13,1.397,.316,'city2')
                    b(d*.5,-1.302,z+.48,d+.14,.149,.687,'cityDark')
                    b(d*.5,-1.383,z+.899,d+.223,.087,.079,'silver')
                    for x in np.arange(1.171,d-.21,2.467):b(x,-1.384,z+.584,.083,.062,.814,'iron')
                for x in (.213,d-.223):b(x,-.65,h/2,.524,1.497,h+.36,'city2')
                for x in np.arange(3.27,d-.4,5.331):
                    b(x,-.151,h+.94,1.143,.416,1.377,'stone')
                    b(x,-.179,h+1.636,1.294,.603,.221,'zinc')
def edge_list(g):
    for a,q in pairwise(orient(g).exterior.coords):
        yield a,q,dist(a,q)
def riverfront(g,h):
    # The long curved residential bar and its four companions seen
    # between the two sets of roof lines at the top-left of the aerial.
    for a,q,d in edge_list(g):
        if d<8.:continue
        with segment(a,q):
            for xx in np.linspace(.372,d-.38,max(round(d/4.11),2)):
                b(xx,-.143,h*.502,.922,.776,h*1.009,'redstone')
                b(xx,-.493,h*.501,.318,.09,h*1.004,'city2')
            for z in np.linspace(3.,h-.41,round(h/3.3)):
                b(d/2,-.134,z,d,.338,.296,'roofedge')
            b(d*.5,-.414,h-.353,d+.31,.981,.917,'city2')
            b(d*.5,-.313,h+.297,d+.413,1.03,.358,'cityDark')

