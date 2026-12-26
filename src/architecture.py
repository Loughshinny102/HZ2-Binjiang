"""Facade components. Local +x runs along the elevation, +y points into the building."""
from geom import *
R=rand.Random(215)
G=['glass','glass','glass2','glass','glass2','glass3','glassTint']
def win(x,y,z,w,h,n=3,m=None,frame='frame',sill=True,div=.7,d=.13,th=.064,deep=False,curtains=False):
    m=m or R.choice(G)
    z1=z+h;x0=x-w/2;x1=x+w/2
    if deep:
        b(x,y+d+.06,z+h/2,w+.07,.10,h+.05,'inside')
    # Paint the reveal and set the glazed plane behind projecting trims.
    strip(x,y-.015,z+h/2,w+.10,h+.08,'inside')
    b(x,y-.045,z+h/2,w,.056,h,m)
    with zone(lod=0 if w>1.75 else 1):
        for u in [x0,x1]:
            b(u,y-d*.5-.025,z+h/2,th,d,h+th,frame)
        for iz in [z,z1]:
            b(x,y-d*.5-.025,iz,w+th,d,th,frame)
        if n>1:
            for k in range(1,n):b(x0+w*k/n,y-d*.52-.019,z+h/2,th*.75,d*.9,h,frame)
        if div>0:b(x,y-d*.55-.027,z+h*div,w,d*.85,th*.76,frame)
        if sill:b(x,y-d*.72-.024,z-.057,w+.21,d*1.58,.102,'limestone')
    with zone(1):
        if curtains and R.random()<.7:
            for sign in [-1,1]:
                f=R.uniform(.04,.24)*w
                strip(x+sign*(w*.5-f*.5-.04),y-.078,z+h*.46,f,h*.86,R.choice(['linen','linen','curtain','blind']))
        if deep and R.random()<.25:
            b(x,y-.14,z1-.17,w,.12,.24,'blind')
def doubleDoor(x,y,z,w,h=3.2,n=4,fr='darkmetal',m='glaze'):
    win(x,y,z,w,h,n,m,fr,False,.78,.2,.093)
    with zone(1):
        for i in range(n):
            xx=x-w*.5+w*(i+.5)/n
            b(xx,y-.148,z+.18,w/n-.10,.12,.23,fr)
            b(xx,y-.152,z+h*.41,w/n-.07,.09,.048,'gold')
            dx=(.34 if i%2==0 else -.34)*w/n
            b(xx+dx,y-.295,z+1.2,.048,.065,.8,'silver')
            for dz in [.9,1.5]:b(xx+dx,y-.22,z+dz,.048,.19,.046,'silver')
def rail(a,b1,y,z,h=1.12,m='darkmetal',space=.15,pattern=False):
    w=b1-a
    if w<.08:return
    for dh,v in [(.06,.064),(h-.07,.064),(h,.086)]:
        b((a+b1)/2,y,z+dh,w,.088,v,m)
    if pattern:b((a+b1)/2,y,z+h-.34,w,.045,.043,m)
    for j in np.linspace(a,b1,ceil(w/1.45)+1):b(j,y,z+h/2,.071,.081,h,m)
    with zone(1):
        for j in np.linspace(a,b1,ceil(w/space)+1):
            b(j,y,z+h*.52,.027,.035,h*.92,m)
        if pattern:
            for j in np.arange(a+.15,b1-.1,.33):
                for s in [-1,1]:
                    rod((j,y-.01,z+h-.11),(j+.13*s,y-.01,z+h-.29),.014,m,5)
def ac(x,y,z,s=1,cage=False):
    with zone(1,'空调与栏罩'):
        b(x,y-.36*s,z,1.02*s,.56*s,.69*s,'ac')
        with local(x,y-.655*s,0,z):
            if cage:
                for u in [-.625,.625]:b(u*s,.19*s,0,.038,.88*s,1.01*s,'darkmetal')
                for w in [-.49,.49]:b(0,.18*s,w*s,1.3*s,.86*s,.06,'darkmetal')
                for h in np.arange(-.42,.49,.09):b(0,-.23*s,h*s,1.29*s,.035,.051,'gun')
            else:
                rod((-.12*s,.04,0),(-.12*s,-.025,0),.284*s,'gun',16,caps=True)
                for a in np.linspace(0,pi,6,endpoint=False):
                    u,v=.275*s*sin(a),.275*s*cos(a)
                    rod((-.12*s+u,-.037,v),(-.12*s-u,-.037,-v),.012,'frame',4)
                b(.33*s,-.017,.175*s,.23*s,.026,.085*s,'teal')
                for u in [-.34,.36]:b(u*s,.36,-.387*s,.05,.68*s,.064,'gun')
def corn(x,y,z,w,depth=0.45,m='limestone',h=1.0):
    for f,t,d,ma in [(0,.115,1.19,'stoneCap'),(.115,.49,.91,m),(.49,.515,.875,'gun'),(.515,.92,.96,m),(.92,1,1.19,'stoneCap')]:
        b(x,y-depth*d/2,z+(f+t)*h*.5,w,depth*d,(t-f)*h,ma)
    with zone(1):
        for u in np.arange(x-w/2+.6,x+w/2,1.28):
            b(u,y-depth*.963-.001,z+h*.5,.012,.009,h*.84,'joint')
def hip(x,y,w,d,z,h,m='roof',top=0,caps=True):
    w2,d2=w/2,d/2
    top=min(top,d2-.05);u0=max(0,w2-d2+top)
    pts=[(x-w2,y-d2,z),(x+w2,y-d2,z),(x+w2,y+d2,z),(x-w2,y+d2,z)]
    vp=[(x-u0,y-top,z+h),(x+u0,y-top,z+h),(x+u0,y+top,z+h),(x-u0,y+top,z+h)]
    b(x,y,z-.14,w-.03,d-.03,.28,'roofedge' if m=='roof' else 'gun')
    for i in range(4):
        j=(i+1)%4
        if vp[i]==vp[j]:tri(pts[i],pts[j],vp[i],m)
        else:Q(pts[i],pts[j],vp[j],vp[i],m)
        if caps:rod(pts[i],vp[i],.105,'roofedge' if m=='roof' else 'zinc',8)
    if top>0:slab(x,y,z+h,w-2*(d2-top),2*top,m)
    if caps:
        for sign in ([1,-1] if top>0 else [1]):
            rod((x-u0,y+sign*top,z+h+.025),(x+u0,y+sign*top,z+h+.025),.14,'roofedge' if m=='roof' else 'zinc',10, caps=True)
def flat(x,y,w,d,z,trim='brick',h=.7,kit=False):
    b(x,y,z,w+.16,d+.16,.28,'flat')
    for s in [-1,1]:
        b(x+s*(w-.22)/2,y,z+h*.5,.22,d,h,trim)
        b(x,y+s*(d-.22)/2,z+h*.5,w,.22,h,trim)
        b(x+s*(w-.22)/2,y,z+h,.32,d+.1,.12,'stoneCap')
        b(x,y+s*(d-.22)/2,z+h,w+.1,.32,.12,'stoneCap')
    if kit:
        with zone(0,'屋面设备'):
            b(x-.24*w,y+.15*d,z+1.28,min(6,w*.34),min(5,d*.42),2.5,trim)
            b(x-.24*w,y+.15*d,z+2.56,min(6,w*.34)+.35,min(5,d*.42)+.35,.18,'flat')
            for j in range(max(1,min(7,int(w/8)))):
                xx=x+.08*w+j*1.57;yy=y+.16*d
                b(xx,yy,z+.64,1.3,1.63,1.04,'ac')
                cyl(xx,yy,z+1.16,z+1.21,.49,'gun',12)
                with zone(1):
                    for s in [-1,1]:
                        b(xx,yy+s*.818,z+.69,1.15,.032,.65,'louver')
            for k in range(2):
                b(x,y-.2*d+k*.32,z+.27,w*.67,.17,.16,'zinc')
            for xx in [x-w*.34,x+w*.23]:b(xx,y-.11*d,z+.46,2.32,1.52,.71,'concrete')
def fac(length,hfloor,levels,nb,z=0,y=0,x=0,typ='plain',cool=False,door=(),baysize=.71):
    u=length/nb
    for k in range(nb):
        X=x+(k+.5)*u;w=u*baysize
        for i in range(levels):
            Z=z+i*hfloor
            if i==0 and k in door:
                doubleDoor(X,y,Z,min(w+.5,u*.92),hfloor*.85,4)
            elif typ=='dorm':
                m=R.choice(['offwhite','glass','glass2','curtain'])
                win(X,y,Z+.32,w+.15,hfloor*.82,4,None,'frame',False,.8,.12,curtains=True)
                b(X,y-.65,Z+.06,u,1.35,.22,'limestone')
                b(X,y-1.24,Z+.46,u,.16,.49,'plaster')
                rail(X-u/2,X+u/2,y-1.24,Z+.68,.49,space=.16)
                if k%2==0:b(X-u*.5,y-.57,Z+hfloor*.5,.18,1.33,hfloor,'brickD')
            elif typ=='office':
                win(X,y,Z+hfloor*.234,w,hfloor*.594,4,curtains=True)
                b(X,y-.15,Z+.19,w,.31,.09,'brickL')
            elif typ=='long':
                win(X,y,Z+.95,w,2.18,4,curtains=True)
            elif typ=='slim':
                win(X,y,Z+.6,w,hfloor-.95,2,frame='gun',div=.61)
            else:
                win(X,y,Z+hfloor*.23,w,hfloor*.56,max(2,round(w/1.12)),curtains=True)
            if cool and k%2==0 and i>0:ac(X+u*.44,y,Z+.31,cage=typ=='office')
def block(x,y,w,d,n,u,mat='brick',front='plain',back='plain',sides=True,cool=False,z=0,roof='flat',bays=None,doors=None):
    h=u*n; m=bays or max(1,round(w/4.6))
    b(x,y,z+h/2,w,d,h,mat)
    if z>0 and z<2:
        b(x,y,z*.5,w+.1,d+.11,z+.03,'steps')
        if front:
            for k in (doors if doors!=None else [m//2]):
                dw=(w-.94)/m
                steps(x-w*.5+.47+dw*(k+.5),y-d*.5-z*2-.58,dw+.34,.037,z-.035,ceil(z/.17),z*2+.61)
    b(x,y,z+.26,w+.22,d+.22,.52,'stone')
    for i in range(1,n):b(x,y,z+i*u,w+.105,d+.105,.135,'brickL')
    if front:fac(w-.94,u,n,m,z,y-d/2,x-w/2+.47,front,cool,doors if doors!=None else [m//2])
    if back:
        with local(x+w/2-.47,y+d/2,180):fac(w-.94,u,n,m,z,typ=back,cool=cool)
    if sides:
        for s in [-1,1]:
            with local(x+s*w/2,y-s*(d-.8)/2,s*90):fac(d-.8,u,n,max(1,round(d/5)),z,typ='slim' if sides==True else sides,baysize=.59)
    b(x,y,z+h-.06,w+.5,d+.5,.37,'limestone')
    b(x,y,z+h+.23,w+.76,d+.76,.16,'stoneCap')
    if roof=='flat':flat(x,y,w,d,z+h+.32,mat,.57,True)
    elif roof=='hip':
        if w>d:hip(x,y,w+.65,d+.65,z+h+.42,min(d*.14,2.4),top=max(.0,d*.5-5))
        else:
            with local(x,y,90):hip(0,0,d+.65,w+.65,z+h+.42,min(w*.14,2.4),top=max(0,w*.5-5))
def glassbay(x,y,w,d,z,h,nx,ny,levels,mat='glaze',frame='gun'):
    b(x,y,z+h/2,w,d,h,mat)
    for s in [-1,1]:
        for xx in np.linspace(x-w*.5,x+w*.5,nx+1):
            b(xx,y+s*d*.5,z+h/2,.095,.16,h,frame)
        for yy in np.linspace(y-d*.5,y+d*.5,ny+1):
            b(x+s*w*.5,yy,z+h/2,.16,.095,h,frame)
    for zz in np.linspace(z,z+h,levels+1):
        b(x,y,zz,w+.2,d+.2,.105,frame)
def steps(x,y,w,z,h,n,depth,m='steps',taper=0):
    for i in range(n):
        dh=h/n;d=depth/n;front=y+i*d
        b(x,front+d*.5,z+(i+1)*dh/2,w-i*taper,d+.001,(i+1)*dh,m)
        with zone(1):
            b(x,front-.024,z+(i+1)*dh-.023,w-i*taper+.035,.066,.046,'stoneCap')
def wall_panels(x,y,z,w,h,m,cols,rows,gap=.014,depth=.1):
    for u in range(cols):
        for v in range(rows):
            b(x-w*.5+(u+.5)*w/cols,y-depth*.5,z+(v+.5)*h/rows,w/cols-gap,depth,h/rows-gap,m)

