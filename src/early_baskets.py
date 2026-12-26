"""The shared outdoor layout visible before the sports canopy was built.

Use dress(scene, id) after the other comparison-only athletics structures.
All seven old plates share the same 18 baskets and the same floor. Dimensions
are estimates from the panoramas and contractor's aerial, in scene metres.
No imports of Blender or site assembly code in the calibration path.
"""
from math import pi, cos, sin, sqrt, hypot, ceil, acos

PREFIX='旧时球场 · '
CURRENT='六片篮球场与球架'
SOUTH,NORTH,WEST,EAST=57.86,155.63,67.52,104.81
LEFT,WIDTH=69.27,15.
SEAM=LEFT+WIDTH
W,M,E=LEFT+WIDTH/2,SEAM+1.96,SEAM+11.40
MID_Y,PITCH,LENGTH=107.20,32.60,28.60
ROWS=(MID_Y-PITCH,MID_Y,MID_Y+PITCH)
KEY,DRILL=4.90,3.50
FREE,SHORT=5.80,5.95
APRON=97.90
LEVEL,PAINT=.160,.164
POLE,RIM,RIM_Z=1.15,1.69,LEVEL+3.05
SHOT_R,SHOT_X=6.75,6.60
SHOT_Y=RIM+sqrt(SHOT_R**2-SHOT_X**2)

def controls():
    """Model points used by the north-facing historical camera and checks."""
    p={}
    y=MID_Y+LENGTH*.5
    other=y+PITCH-LENGTH
    for letter,x in zip('WME',(W,M,E)):
        p['base'+letter]=[x,y+POLE,PAINT]
        p['pair'+letter]=[x,other-POLE,PAINT]
        p['ring'+letter]=[x,y-RIM,RIM_Z]
    p.update(basket=[E,y+PITCH-RIM,RIM_Z],basketW=[W,y+PITCH-RIM,RIM_Z],
             midTop=[M,y+PITCH-RIM,RIM_Z],hoop=[E,other+RIM,RIM_Z],
             edgeN=[SEAM,y,PAINT],edgeS=[SEAM,other,PAINT],
             keyA=[M-DRILL/2,y-SHORT,PAINT],keyB=[M+DRILL/2,y-SHORT,PAINT],
             keyC=[M-DRILL/2,y,PAINT],keyD=[M+DRILL/2,y,PAINT],
             keyW0=[W-KEY/2,y-FREE,PAINT],keyW1=[W+KEY/2,y-FREE,PAINT],
             keyW2=[W+KEY/2,y,PAINT],arcW=[W+SHOT_X,y-SHOT_Y,PAINT])
    return p

def part(title):
    from early_court import Part
    p=Part(title)
    p.name=PREFIX+title
    return p

def ground():
    p=part('一列全场与两列练习区')
    p.box(WEST,EAST,SOUTH,NORTH,.025,LEVEL,'concrete','courtR')
    def patch(x0,x1,y0,y1,z,kind):
        j=len(p.v)
        p.v.extend(((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)))
        p.face((j,j+1,j+2,j+3),kind)
    def h(x0,x1,y):
        patch(x0,x1,y-.025,y+.025,PAINT,'white')
    def v(x,y0,y1,width=.05):
        patch(x-width/2,x+width/2,min(y0,y1),max(y0,y1),PAINT+.0005,'white')
    def circle(x,y,r,a=0.,b=2*pi,z=PAINT+.001):
        n=max(6,ceil((b-a)*max(18,6*r)))
        for i in range(n+1):
            t=a+(b-a)*i/n
            j=len(p.v)
            p.v.extend((x+rr*cos(t),y+rr*sin(t),z) for rr in (r-.025,r+.025))
            if i:p.face((j-2,j-1,j+1,j),'white')
    def arc(x,y,r,d,t=0.):
        circle(x,y,r,t if d>0 else pi+t,pi-t if d>0 else 2*pi-t)
    def lane(x,b,d,full):
        w=(KEY if full else DRILL)*.5
        y=b+d*(FREE if full else SHORT)
        if full:patch(x-w,x+w,min(y,b),max(y,b),LEVEL+.002,'courtR')
        else:h(x-w,x+w,b)
        for sign in (-1.,1.):v(x+sign*w,b,y)
        h(x-w,x+w,y)
        arc(x,y,1.80 if full else 1.31,d)
        ry=b+d*RIM
        arc(x,ry,1.25,d)
        for sign in (-1.,1.):v(x+sign*1.25,ry-d*.37,ry)
        if full:
            start=pi if d>0 else 0.
            for j in range(13):
                a=start+pi*(j+.17)/13
                circle(x,y,1.8,a,a+pi*.59/13)
            for sign in (-1.,1.):v(x+sign*SHOT_X,b,b+d*SHOT_Y)
            arc(x,ry,SHOT_R,d,acos(SHOT_X/SHOT_R))
    # A single continuous red east practice lane, then the green safety strip.
    patch(APRON,EAST,SOUTH,NORTH,LEVEL+.001,'sportgreen')
    for cy in ROWS:
        lo,hi=cy-LENGTH*.5,cy+LENGTH*.5
        patch(LEFT,93.44,lo,hi,LEVEL+.001,'court')
        j=len(p.v)
        p.v.extend((W+1.8*cos(i*pi/48),cy+1.8*sin(i*pi/48),LEVEL+.002) for i in range(96))
        p.face(tuple(range(j,j+96)),'courtR')
        circle(W,cy,1.80)
        h(LEFT,SEAM,cy)
        v(LEFT,lo,hi)
        v(SEAM,lo,hi,.054)
        for b,d in ((lo,1.),(hi,-1.)):
            h(LEFT,SEAM,b)
            for x in (W,M,E):lane(x,b,d,x==W)
    return p

def tube(p,a,b,r,kind,n=6,caps=True):
    """Thin braces and net cords, using an actual world-space circular section."""
    dx,dy,dz=(b[i]-a[i] for i in range(3))
    h=hypot(dx,dy)
    span=hypot(h,dz)
    u=(-dy/h,dx/h,0.) if h>1.e-9 else (1.,0.,0.)
    v=(-dz*u[1]/span,dz*u[0]/span,(dx*u[1]-dy*u[0])/span)
    j=len(p.v)
    for pos in (a,b):
        for i in range(n):
            t=i*2*pi/n
            p.v.append(tuple(pos[k]+r*(u[k]*cos(t)+v[k]*sin(t)) for k in range(3)))
    if caps:
        p.face(tuple(range(j+n-1,j-1,-1)),kind)
        p.face(tuple(range(j+n,j+n+n)),kind)
    for i in range(n):
        a,b=j+i,j+(i+1)%n
        p.face((a,b,b+n,a+n),kind)

def rim(p,x,y):
    n,k=40,8
    j=len(p.v)
    for a in range(n):
        t=2*pi*a/n
        for i in range(k):
            s=2*pi*i/k
            r=.235+.0115*cos(s)
            p.v.append((x+r*cos(t),y+r*sin(t),RIM_Z+.0115*sin(s)))
    for a in range(n):
        q=j+a*k
        b=j+((a+1)%n)*k
        for i in range(k):
            t=(i+1)%k
            p.face((q+i,b+i,b+t,q+t),'orange')
    # Twelve anchor loops, knotted offset diamonds, a narrower loose lower hem.
    for i in range(12):
        def knot(j,side=0):
            t=(i+side*.5)*pi/6
            r=(.233,.218,.187,.141,.124,.116)[j]
            z=RIM_Z-(.006,.075,.155,.243,.322,.413)[j]
            return (x+r*cos(t),y+r*sin(t),z)
        for j in range(5):
            for s in (-1,1):
                tube(p,knot(j,s*(j%2)),knot(j+1,s*((j+1)%2)),.0032,'white',4,False)

def equipment():
    p=part('十八副篮架与篮网')
    for cy in ROWS:
        for d in (-1.,1.):
            b=cy-d*LENGTH*.5
            post=b-d*POLE
            basket=b+d*RIM
            board=basket-d*.384
            for x in (W,M,E):
                def box(u,v,y0,y1,z0,z1,kind):
                    p.box(x+u,x+v,min(y0,y1),max(y0,y1),z0,z1,kind)
                def plate(width,depth,at,z0,z1,kind,shift=0.):
                    box(shift-width/2,shift+width/2,at-depth/2,at+depth/2,z0,z1,kind)
                plate(.387,.373,post,LEVEL,.194,'zinc')
                plate(.344,.327,post,.194,.235,'sportgreen')
                plate(.157,.181,post,.235,3.577,'sportgreen')
                for sign in (-1,1):
                    for h in (-1,1):
                        p.post(x+.135*sign,post+.133*h,.015,.235,.258,'silver',6)
                    tube(p,(x,post+d*.22,3.485),(x+sign*.739,board-d*.024,3.963),.016,'sportgreen')
                    tube(p,(x,post+d*.20,3.435),(x+sign*.661,board-d*.045,3.094),.015,'teal')
                box(-.069,.069,post+d*.089,board-d*.017,3.373,3.499,'sportgreen')
                tube(p,(x,post+d*.068,3.05),(x,post+d*.56,3.39),.026,'sportgreen')
                # The photography shows the architecture through the backboards.
                plate(1.767,.014,board,3.082,4.071,'clearCase')
                plate(1.802,.059,board,3.039,3.087,'sportgreen')
                plate(1.802,.029,board,4.065,4.090,'silver')
                for sign in (-1,1):
                    plate(.025,.029,board,3.087,4.065,'silver',.889*sign)
                    plate(.041,.042,board,3.087,3.558,'sportgreen',.889*sign)
                    plate(.206,.021,board,3.854,4.065,'frame',.765*sign)
                    plate(.029,.009,board+d*.013,3.207,3.671,'sand',.288*sign)
                for z in (3.193,3.657):
                    plate(.603,.009,board+d*.013,z,z+.028,'sand')
                box(-.102,.102,board+d*.021,basket-d*.217,3.155,3.218,'orange')
                rim(p,x,basket)
    return p

def fences():
    """Rebuild only edges removed with the modern court body. The long east
    mesh and its kerb already belong to early_court.mesh_fence() and verge().
    """
    p=part('场边镀锌围网')
    def run(x,y,x1,y1,colour):
        span=hypot(x1-x,y1-y)
        dx,dy=(x1-x)/span,(y1-y)/span
        n=ceil(span/3.2)
        for j in range(n+1):
            u=x+(x1-x)*j/n
            v=y+(y1-y)*j/n
            p.box(u-.035,u+.035,v-.035,v+.035,.077,2.704,colour)
            p.box(u-.039,u+.039,v-.039,v+.039,2.704,2.732,'gun')
        for z in (.242,2.65):
            tube(p,(x,y,z),(x1,y1,z),.027,colour,8)
        # Two diagonal layers. Keep the grass, courtyard and trees visible.
        z0,z1=.271,2.619
        h=z1-z0
        step=.126
        for sign in (-1.,1.):
            for i in range(ceil((span+h)/step)):
                offset=i*step-(h if sign>0 else 0.)
                a,b=sorted((-offset*sign,(span-offset)*sign))
                a,b=max(0.,a),min(h,b)
                if b-a<.013:continue
                r=len(p.v)
                for z,w in ((a,-.0034),(a,.0034),(b,.0034),(b,-.0034)):
                    t=offset+sign*z+w
                    p.v.append((x+t*dx-.003*sign*dy,y+t*dy+.003*sign*dx,z0+z))
                p.face((r,r+1,r+2,r+3),colour)
    run(67.34,58.40,67.34,155.50,'zinc')
    run(67.43,155.52,105.39,155.52,'darkmetal')
    run(105.49,58.40,105.49,65.81,'darkmetal')
    return p

def layout():
    return [ground(),equipment(),fences()]

def dress(scene,id):
    """Swap the two court meshes only in the already-filtered old scene."""
    from early_court import VIEWS
    if id not in VIEWS:return []
    if any(o.name.startswith(PREFIX) for o in scene.objects):
        raise ValueError('The early outdoor courts are already present')
    original=[o for o in scene.objects if o.name in (CURRENT,CURRENT+' ‣ 细部')]
    if len(original)!=2:raise RuntimeError('Expected the two modern court meshes')
    parts=layout()
    result=[p.attach(scene) for p in parts]
    for ob in original:ob.hide_render=True
    print('STUDIO outdoor basketball',id,len(result),'meshes',sum(len(p.f) for p in parts),'faces',flush=True)
    return result

