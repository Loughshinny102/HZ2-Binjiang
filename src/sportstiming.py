"""Timing equipment on both bends. Dimensions are photo estimates in metres.
The clock and abstract ring charts are original geometry, with no names or records.
"""
from math import cos, sin, pi
from geom import B, b, cyl, rod, strip, mesh, Q, BOXF, part, local, zone


def _mast(south=False):
    # Tapered white square post. Axis at the foot and the bracket are measured
    # separately. The arm projects towards the centre of the turn.
    x,y,z=132.313,177.512,4.388
    feet=(132.275,177.644)
    if south:
        x,y,z=211.302,34.866,3.904
        feet=(211.291,34.845)
        b(*feet,.097,.378,.378,.207,'concrete')
    b(*feet,.218,.347,.347,.108,'concrete')
    b(*feet,.282,.272,.272,.023,'zinc')
    for u in (-.103,.103):
        for v in (-.103,.103):
            cyl(feet[0]+u,feet[1]+v,.29,.322,.014,'gun',6)
    corners=((-1,-1),(1,-1),(1,1),(-1,1))
    vertices=[]
    for px,py,h,r in [(*feet,.29,.084),(x,y,z+.149,.068)]:
        vertices.extend((px+r*u,py+r*v,h)for u,v in corners)
    mesh(vertices,BOXF,'white')
    b(x,y,z+.151,.144,.144,.018,'offwhite')
    with local(x,y,146.68 if south else -54.739,z):
        # Cantilever, gussets and bolted plate. A slight fall toward the tip
        # matches the elevation observed from the two sides of the track.
        length=1.762 if south else 5.976
        def level(d):return (.004 if south else -.0895)*d/length
        def member(x0,x1,dy,dz,w,h,m):
            pts=[(a,dy+c*w*.5,level(a)+dz+s*h*.5)for s in (-1,1)
                 for a,c in [(x0,-1),(x1,-1),(x1,1),(x0,1)]]
            mesh(pts,BOXF,m)
        b(.082,0.,0.,.048,.214,.374,'offwhite')
        member(.095,length,0.,0.,.102,.093,'white')
        member(.125,length-.008,0.,-.048,.097,.009,'offwhite')
        b(length-.003,0.,level(length),.018,.108,.101,'silver')
        for s in (-1.,1.):
            for v in (-1.,1.):
                rod((.101,v*.078,s*.137),(.126,v*.078,s*.137),.016,'gun',6,caps=True)
            # Triangular gusset tapering out onto the top/bottom of the beam.
            pts=[]
            for v in (-.011,.011):
                pts.extend([(.103,v,s*.041),(.339,v,s*.041),(.103,v,s*.147)])
            faces=[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)]
            if s<0:faces=[tuple(reversed(f))for f in faces]
            mesh(pts,faces,'white')
        # Five separate dark optical hoods face the straight. Their rear
        # housings stay pale. The final three heads form a much tighter cluster.
        # The opposite bend in the September 2024 news photograph uses a
        # shorter tubular member and three dark hoods, unlike the NW five.
        if south:
            rod((.088,0.,0.),(length+.013,0.,.004),.057,'white',12,caps=True)
        for d in ((1.061,1.293,1.557) if south else (3.411,4.416,5.393,5.566,5.803)):
            h=level(d)
            b(d,0.,h+.059,.106,.079,.025,'zinc')
            for s in (-1.,1.):
                b(d+s*.049,0.,h+.099,.011,.048,.065,'silver')
            b(d,-.023,h+.145,.116,.092,.087,'offwhite')
            b(d,.035,h+.145,.121,.074,.094,'darkmetal')
            b(d,.064,h+.193,.134,.091,.013,'iron')
            rod((d,.069,h+.144),(d,.086,h+.144),.034,'gun',12,caps=True)
            rod((d,.084,h+.144),(d,.091,h+.144),.027,'glass3',12,caps=True)
            with zone(1):
                for s in (-1.,1.):
                    b(d+s*.058,.074,h+.148,.012,.056,.084,'iron')
                b(d,-.074,h+.149,.089,.011,.058,'white')
                rod((d-.007,.091,h+.152),(d-.007,.094,h+.152),.006,'clearblue',8,caps=True)


def _screen_art():
    # Looking at the face, +x is right and +z is up. All marks are original
    # strokes on one fixed screen. No texture, font or external data needed.
    strip(0.,-.008,0.,2.226,1.086,'ledInk')
    def dash(x,z,w,h,m='ledScroll'):
        strip(x,-.012,z,w,h,m)
    def ring(x,z,r,m,amount,phase):
        n=22
        for i in range(n):
            a=phase+2*pi*i/n
            b0=phase+2*pi*(i+1)/n
            def corner(t,rad):return x+rad*cos(t),-.012,z+rad*sin(t)
            Q(corner(a,r),corner(b0,r),corner(b0,.723*r),corner(a,.723*r),
              m if i<amount else 'ledHill')
    # Separate the summary and the three-lane graphic.
    dash(.116,0.,.009,1.018,'ledMist')
    dash(.604,.48,.971,.009,'ledMist')
    dash(.604,-.487,.971,.009,'ledHill')
    dash(1.088,-.004,.009,.976,'ledMist')
    dash(-.835,.47,.448,.031,'ledJade')
    dash(-.501,.47,.151,.027,'ledMist')
    for j,x in enumerate([-.948,-.686,-.424,-.162,.293,.608,.921]):
        col=('ledJade','ledMist','ledMoon','screen','ledJade','ledMoon','screen')[j]
        ring(x,.304,.085,col,[16,13,18,15,16,19,12][j],-.6+j*.61)
        dash(x,.304,.052,.016,'ledScroll')
        dash(x,.172,.129,.019,'ledScroll')
        dash(x,.127,.095,.012,'ledMist')
    # Simple seven-segment time with an independent lower activity trace.
    for x,segments in [(-.894,'bc'),(-.695,'bcfg'),(-.389,'bc'),(-.19,'acdfg')]:
        for k,dx,dz in [('a',0.,.139),('g',0.,0.),('d',0.,-.139),
                        ('b',.066,.07),('c',.066,-.07),('e',-.066,-.07),('f',-.066,.07)]:
            if k in segments:
                horiz=k in 'adg'
                dash(x+dx,-.105+dz,.113 if horiz else .026,
                     .026 if horiz else .111,'pageLamp')
    for h in (-.046,-.159):dash(-.542,h,.032,.036,'ledMoon')
    for i,z in enumerate((.031,.049,.077,.06,.047,.093,.128,.08,.034,.054,
                            .084,.065,.107,.124,.068,.042,.08,.102,.069,.045)):
        dash(-.981+i*.047,-.453+z*.5,.029,z,'ledJade' if i%5 else 'ledMoon')
    for j,x in enumerate((.293,.608,.921)):
        dash(x,.045,.175,.021,'ledMoon')
        for i in range(7):
            z=-.031-i*.064
            dash(x-.085,z,.022,.018,'ledMist')
            w=(.123,.154,.107,.14,.164,.099,.135)[(i+3*j)%7]
            dash(x-.05+w*.5,z,w,.016,'ledMist' if i%2 else 'ledScroll')


def _display(south=False):
    loc=(210.102,32.323,-120.957) if south else (133.878,177.692,35.165)
    with local(*loc):
        z,w,h=(2.812,2.414,1.287) if south else (2.887,2.336,1.187)
        for u in (-.657,.551):
            if south:
                cyl(u,.132,-.008,.022,.284,'soil',16)
            else:
                cyl(u,.132,.171,.268,.169,'concrete',20)
                cyl(u,.132,.268,.301,.139,'gun',18)
            cyl(u,.132,.017 if south else .295,z-h*.5+.024,.096,'iron',20)
            cyl(u,.132,z-h*.5-.055,z-h*.5+.024,.113,'darkmetal',18)
            b(u,.124,z-h*.5-.01,.276,.235,.05,'iron')
            with zone(1):
                for s in (() if south else (-1.,1.)):
                    cyl(u+s*.116,.132,.3,.319,.012,'silver',6)
        b(0.,.136,z-h*.5-.021,1.48,.158,.055,'darkmetal')
        b(0.,.111,z,w,.212,h,'iron')
        for s in (-1.,1.):
            b(0.,-.004,z+s*(h*.5-.025),w,.053,.05,'darkmetal')
            b(s*(w*.5-.025),-.004,z,.05,.054,h-.103,'darkmetal')
            b(s*.784,.223,z,.047,.043,h-.149,'gun')
            with zone(1):
                for j in range(13):
                    b(s*(w*.5+.002),.113,z+.042*j-.246,.011,.154,.013,'gun')
                for j in range(8):
                    b(s*.55,.221,z+.038*j-.125,.26,.015,.013,'darkmetal')
        with local(0.,0.,0.,z):
            _screen_art()


def timing_gate():
    """Call after leaving the running track's local coordinate frame."""
    from sports import COURTS
    part(COURTS,'司令台 · 田径计时屏与门架')
    _mast()
    _display()
    from fieldfixtures import mast
    from geom import plant
    from fit_court import placement,adopted
    part(COURTS,'东南弯道 · 计时与球场东侧挡网')
    _mast(True)
    _display(True)
    mast(213.795,36.677,-126.81,-.175)
    # These footings sit on the turf beyond the track edging.
    with local(213.795,36.677,-126.81):
        for i in range(4):b(.022,1.05+.42*i,.009,.638,.399,.027,'stone')
        for j in range(12):
            a=j*pi/6
            with local(.224*cos(a),.224*sin(a),j*30):
                pts=[(.0,y,.149) for y in (-.018,.018)]+[(.143,y,.149)for y in (-.018,.018)]+[(0.,y,.435)for y in (-.018,.018)]
                mesh(pts,[(0,2,3,1),(0,1,5,4),(2,4,5,3),(0,4,2),(1,3,5)],'zinc')
    for j,(typ,x,y,h,w) in enumerate([('palm',211.809,33.475,1.743,2.589),('palm',212.56,33.612,1.247,1.664),
         ('fern',212.633,34.586,.683,1.197),('fern',212.078,34.443,.71,1.162),
         ('cam2',210.397,28.921,4.73,2.818),('cherry',211.84,30.02,4.387,2.798)]):
        plant(typ,x,y,h,w,.001,seed=845662+j,angle=.428+j,group=COURTS+' · 司令台')
    # A turquoise screen is visible behind the eastern mesh in the 2024 shot.
    # Keep the earlier perimeter mesh intact. Its old open appearance remains
    # in the historical comparisons. The height and panel joints are inferred.
    with local(*placement):
        w,d=adopted[:2]
        b(w+.112,d/2,1.996,.089,d-.014,3.743,'seaWall')
        b(w+.112,d/2,3.842,.146,d,.081,'ruleWall')
        for i in range(14):
            b(w+.053,(i+.5)*d/14,2.007,.061,.054,3.748,'sportgreen')
        for z in (1.887,2.162):
            b(w+.059,d/2,z,.024,d-.044,.061,'ruleWall')
