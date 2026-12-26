"""Exterior of the dormitory lending station. April and November 2026 sources.
The central touchscreen spans two tiers, the other bays have five glazed doors.
Bay count, books, weathering and exact furniture positions are interpretations.
Coordinates relative to the pavilion footprint in the older campus model.
"""
from geom import *

FLOOR=.476
def lattice(w):
    # Shoulder and toe rails, with two staggered families of diagonal battens.
    a,h=.106,.695
    for z,d,s in [(a-.04,.084,.082),(a+h+.053,.109,.105),(.986,.093,.063)]:
        b(0,0,FLOOR+z,w,d,s,'walnut')
    for side in [-1,1]:
        b(side*(w/2-.038),0,FLOOR+.506,.075,.086,1.01,'walnut')
    span=w-.139; pitch=.245; y0=FLOOR+a
    for sign in (-1,1):
        for j in range(-4,ceil(span/pitch)+1):
            x=j*pitch+(span*.5%pitch)
            lo=max(0.,x);hi=min(span,x+h)
            if hi-lo<.024:continue
            p,q=[(sign*(t-span*.5),.014*sign,y0+t-x)for t in (lo,hi)]
            rod(p,q,.027,'cedar' if sign==1 else 'walnut',4)
def case():
    part('06  生活区与食堂','林下书亭 · 借还柜',bevel=.0045)
    y=1.28
    b(0,1.748,1.578,5.402,.105,1.988,'stoneCap')
    b(0,1.533,FLOOR+.096,5.386,.49,.098,'silver')
    for i in range(-4,5):
        a=i*.627
        for v in (1.37,1.69):
            cyl(a,v,FLOOR,FLOOR+.058,.024,'gun',10)
            cyl(a,v,FLOOR+.01,FLOOR+.019,.039,'silver',10)
    for i in range(8):
        b((i-3.5)*.767,1.54,1.586,.037,.527,1.895,'shellIvory')
    for r in range(6):
        b(0,1.53,.635+.353*r,5.38,.515,.035,'shellIvory')
    b(0,1.515,2.482,5.403,.522,.172,'shellIvory')
    b(0,1.518,2.587,5.43,.551,.039,'frame')
    for x in (-1.804,0.,1.804):
        b(x,1.252,2.487,1.681,.029,.098,'ledInk')
        # Small indicator marks rather than guessing an unreadable scrolling notice.
        for j in range(7):
            b(x-.74+j*.034,1.235,2.48,.018,.006,.017,'redLamp')
        b(x+.687,1.235,2.478,.184,.006,.015,'redLamp')
    for bay in range(-3,4):
        x=.767*bay
        for r in range(3 if bay==0 else 5):
            z=.812+.353*r
            for sign in [-1,1]:
                b(x+.348*sign,y,z,.052,.066,.345,'azureCase')
                b(x,y,z+.157*sign,.656,.066,.034,'azureCase')
            for dz in [-.082,.082]:
                b(x-.344,y-.038,z+dz,.027,.023,.046,'silver')
            b(x+.345,1.241,z,.035,.015,.058,'frame')
            strip(x,1.276,z,.659,.292,'clearCase')
            # Interior jambs and a local strip along the upper reveal.
            with zone(lod=1,bev=.001):
                b(x,1.421,z+.131,.579,.087,.014,'pageLamp')
                b(x,1.312,z-.123,.623,.011,.014,'silver')
                for s in [-1,1]:
                    b(x+s*.326,1.33,z,.013,.105,.279,'silver')
    # Central terminal, a touch display, a narrow ticket slot and an instruction card.
    b(0,1.357,2.043,.735,.229,.698,'shellIvory')
    b(-.055,1.232,2.043,.349,.038,.564,'ink')
    b(-.055,1.208,2.043,.312,.016,.528,'screen')
    for j in range(3):
        for i in range(2):
            strip(-.122+.132*i,1.196,1.974+.069*j,.119,.056,('ledPeak','ledJade','ledMist')[(j+i)%3])
    b(-.059,1.228,2.353,.108,.032,.027,'ink')
    b(.223,1.218,2.223,.178,.009,.211,'yellow')
    b(.223,1.212,2.272,.139,.003,.018,'seal')
    b(.212,1.213,2.048,.096,.042,.131,'gun')
    b(.212,1.186,2.044,.079,.024,.028,'inside')
    b(.224,1.187,2.093,.037,.022,.008,'pageLamp')
    for z,w in [(1.851,.27),(1.876,.222),(2.216,.254),(2.239,.279)]:
        strip(-.055,1.196,z,w,.009,'ledScroll')
def volumes(rng):
    # Keep the stream of facade variations independent of how many spines we model.
    seeds=[(rng.uniform(.17,.35),rng.choice(['redstone','limestone','blueLite','teal','white','ink']))for i in range(324)]
    R=rand.Random(84071)
    part('06  生活区与食堂','借还柜 · 书脊',bevel=.0017)
    i=0
    for bay in range(-3,4):
        for r in range(3 if bay==0 else 5):
            x=bay*.767-.318
            base=.653+.353*r
            while x<bay*.767+.267:
                h,ink=seeds[i%324];i+=1
                h=.198+.543*(h-.17);w=R.uniform(.022,.048)
                if R.random()<.41:ink=R.choice(['ledMoon','offwhite','ledJade','banner','ledger','gun','seal','timber'])
                y=1.373+R.uniform(0,.081)
                cx=x+w*.5
                b(cx,y+.109,base+h*.5,w,.216,h,ink)
                if R.random()<.925:
                    with zone(lod=1,bev=0):
                        b(cx,y-.001,base+.049,w*.893,.005,.019,'white')
                        if i%3:b(cx,y-.0024,base+h*.66,w*.39,.004,.046,('white','gold','ink')[(i//3)%3])
                x+=w+.0028
def panda():
    # Moulded public litter bin. Facing local -Y. The chute is open at its lip.
    part('06  生活区与食堂','书亭 · 熊猫果皮箱')
    ebony='binBlack';bone='bone'
    cyl(0,0,0,.054,.245,'slate',28,.261)
    for x in [-.147,.147]:
        ell(x,-.083,.13,.113,.155,.124,ebony,20,12)
        ell(x,-.171,.109,.086,.082,.076,bone,20,10)
    ell(0,0,.458,.26,.245,.416,ebony,36,25)
    ell(0,-.101,.456,.214,.178,.368,bone,36,23)
    for s in (-1,1):
        rod((s*.191,0,.653),(s*.311,.049,.814),.093,ebony,20,.072)
        ell(.314*s,.048,.824,.074,.078,.082,ebony,23,12)
        ell(.178*s,.025,1.147,.101,.085,.114,ebony,24,16)
        ell(.181*s,-.033,1.151,.069,.041,.079,'slate',23,14)
    ell(0,.003,.934,.305,.263,.312,ebony,48,28)
    ell(0,-.121,.928,.265,.176,.252,bone,40,26)
    for s in (-1,1):
        ell(s*.129,-.261,1.026,.069,.031,.077,ebony,25,16)
        ell(s*.131,-.287,1.037,.022,.012,.026,bone,19,12)
        ell(s*.134,-.297,1.037,.009,.006,.015,'ink',17,10)
        ell(s*.131,-.303,1.043,.003,.003,.003,'white',9,6)
    # Dark recess, ivory moulding and the curved swing flap.
    for w,h,y,ink in [(.404,.227,-.279,bone),(.37,.194,-.302,'inside')]:
        # Radiused fillet around the opening and the flexible front lip.
        d=.035 if ink==bone else .022
        edge=[]
        for u,v,a in [(1,-1,-90),(1,1,0),(-1,1,90),(-1,-1,180)]:
            for t in np.linspace(a,a+90,6):
                edge.append((u*(w*.5-d)+cos(radians(t))*d,v*(h*.5-d)+sin(radians(t))*d+.883))
        verts=[(x,y+off,z)for off in [-.019,.019]for x,z in edge]
        n=len(edge)
        faces=[(t,t+n,(t+1)%n+n,(t+1)%n) for t in range(n)]
        mesh(verts,faces,ink,True)
        for i in range(1,n-1):
            tri(verts[0],verts[i],verts[i+1],ink)
            tri(verts[n],verts[n+i+1],verts[n+i],ink)
    b(0,-.327,.946,.321,.017,.018,'slate')
    rings=[]
    for x in np.linspace(-.162,.162,15):
        t=(abs(x)/.162)**3.2
        rings.extend([(x,-.325,.947),(x,-.362,.885),(x,-.431,.861+.021*t),(x,-.523+.047*t,.868+.048*t)])
    faces=[(i,i+4,i+5,i+1)for i in range(len(rings)-4) if i%4<3]
    mesh(rings,faces,'frame',True)
    pipe([rings[i]for i in range(3,len(rings),4)],.007,bone,9)
    for j in [0,len(rings)-4]:pipe(rings[j:j+4],.006,bone,9)
    with zone(lod=1):
        for z,w in [(.686,.167),(.656,.178)]:
            b(0,-.253 if z>.66 else -.264,z,w,.02,.025,'teal')
        for i in range(4):b(0,-.283,.54-i*.028,.134-i*.017,.006,.008,'slate')
        ell(.171,-.209,.606,.022,.018,.033,'seal',16,9)

def build(col,rng):
    assert col=='06  生活区与食堂'
    b(0,0,.253,6.81,4.78,.419,'stone')
    steps_ref=(0,-3.41,3.35,.052,.412,3,1.16)
    from architecture import steps
    steps(*steps_ref)
    # Independent deck boards, doubled frame, deep eaves and exposed purlins.
    part(col,'林下书亭 · 木地板与椽子',bevel=.005)
    for j in range(39):
        x=(j-19)*.174
        b(x,0,.461,.17,4.761,.03,('cedar','walnut','cedar','timber','cedar')[j%5])
    b(0,0,3.185,6.74,4.74,.085,'walnut')
    b(0,0,3.267,6.94,4.87,.084,'gun')
    for x in (-3.13,0.,3.13):
        for y in (-2.03,2.03):
            if x or y>0:b(x,y,1.747,.144,.144,2.552,'walnut')
    for x in (-3.13,3.13):b(x,0,2.955,.173,4.584,.191,'walnut')
    for y in (-2.03,2.03):b(0,y,2.931,6.628,.168,.216,'walnut')
    for x in np.arange(-3.2,3.26,.40):b(x,0,3.078,.081,4.72,.125,'cedar')
    for x in [-3.13,3.13]:
        for y in (-1.015,1.015):
            with local(x,y,90):lattice(2.03)
    for x in [-2.454,2.454]:
        with local(x,-2.03):lattice(1.34)
    for x in [-1.565,1.565]:
        with local(x,2.03):lattice(3.13)
    case();volumes(rng)
    with local(2.54,-1.366,-89.8,z=FLOOR):panda()

