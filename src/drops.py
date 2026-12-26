"""The polished water-drop sculpture on the small lawn. The geometry consists
of three spun profiles, a splash sheet and a shallow puddle with nine lobes.
Positions are approximate, using the public garden views of the campus.
"""
from geom import *
from campus import GARDEN
from scipy.interpolate import PchipInterpolator
sx,sy=-62.13,77.05
def drop(x,y,z,h,w,bend,phase):
    profile=PchipInterpolator([.0,.006,.022,.051,.108,.182,.247,.331,.423,.572,.735,.86,.945,1.],
                [.0,.265,.483,.696,.887,.982,1.,.971,.859,.621,.346,.161,.054,0.])
    v=[];f=[];n=80;nz=72
    for i in range(nz+1):
        t=(1-cos(pi*i/nz))*.5
        a=x+bend*t**1.29
        b=y+.019*sin(phase+pi*t)
        r=profile(t)*w
        for k in range(n if 0<i<nz else 1):
            q=tau*k/n
            u=r*(1+.0045*sin(3*q+.9*t+phase)+.0027*cos(6*q-1.2*t))
            v.append((a+u*cos(q),b+u*sin(q),z+t*h))
    for j in range(nz):
        for i in range(n):
            L=1+(j-1)*n;u=(i+1)%n
            if j==0:f.append((0,1+u,1+i))
            elif j==nz-1:f.append((L+i,L+u,len(v)-1))
            else:f.append((L+i,L+u,L+n+u,L+n+i))
    mesh(v,f,'nickel',True)
def puddle():
    n=394;k=32
    def wrap(a,q):return (a-q+pi)%tau-pi
    lobes=[(-2.89,1.02,.106),(-2.245,.684,.112),(-1.59,1.21,.153),(-.51,1.24,.113),(.03,.63,.133),(.624,1.02,.166),(1.06,.51,.167),(2.08,.87,.121),(2.53,.688,.081)]
    vv=[];ff=[]
    for j in range(n):
        q=j*tau/n
        R=1.164+.05*sin(3*q)+.077*cos(6*q+.107)
        R+=sum(w*exp(-.5*(wrap(q,a)/s)**2) for a,w,s in lobes)
        for i in range(k+1):
            p=i/k
            x=R*(1-(1-p)**1.6)
            z=.035+.136*sqrt(1.-(x/R)**6)+.026*sin(11*x+1.7*sin(5*q))*exp(-3.8*(x-.89)**2)
            z+=.024*sin(4*q)*sin(p*pi)
            vv.append((x*cos(q),x*.925*sin(q),z))
    for j in range(n):
        s=j*(k+1);t=(j+1)%n*(k+1)
        ff.append((s,s+1,t+1))
        for i in range(1,k):ff.append((s+i,s+i+1,t+i+1,t+i))
    mesh(vv,ff,'nickel',True)
    for a,length,rx in lobes:
        x=1.179+length-.095
        with local(x*cos(a),x*.925*sin(a),degrees(a)):
            ell(0,0,.08,(rx+.18)*1.07,(rx+.154)*1.04,.119,'nickel',29,12)
    for x,y,r in [(-2.12,.45,.148),(-1.95,-.59,.186),(-.97,.98,.121),(.864,-1.72,.107),(1.562,-1.588,.079),(.64,-2.82,.28),(.887,-2.9,.133),(1.38,.51,.18)]:
        ell(x,y,.043,r*1.16,r,r*.44,'nickel',27,11)
    n=226;k=15
    heads=[(.16,.531,.115),(.53,.344,.166),(1.37,.558,.138),(2.19,.33,.135),(2.87,.45,.094),(3.66,.281,.125),(4.58,.218,.067),(5.06,.145,.096),(5.65,.326,.125)]
    def spray(q):
        return sum(h*exp(-.5*(wrap(q,a)/s)**2)for a,h,s in heads)
    def at(q,r):
        h=spray(q);z=.123+.134*r+h*r**3
        u=.565+.287*r+(.19+h*.271)*r**2+.065*cos(5*q)*r
        return (cos(q)*u,sin(q)*u,z)
    vs=[at(j*tau/n,i/k)for j in range(n)for i in range(k+1)]
    fs=[]
    for j in range(n):
        t=j*(k+1);b1=(j+1)%n*(k+1)
        for i in range(k):fs.append((t+i,t+i+1,b1+i+1,b1+i))
    mesh(vs,fs,'nickel',True)
    pipe([at(j*tau/n,1.)for j in range(n+1)],.018,'nickel',6)
    for a,h,s in heads:
        x,y,z=at(a,1.)
        ell(x,y,z,.066,.064,.079,'nickel',19,10)
def build():
    part(GARDEN,'三水一生 · 镜面水滴')
    with local(sx,sy,91.4):
        drop(0.,-.045,.113,3.426,.701,.009,1.92)
        drop(-.821,.147,2.253,2.354,.474,.043,.937)
        drop(.949,.207,1.286,1.786,.368,.019,3.46)
        puddle()
def convex_rings(center,r1,r2,a,b,steps,m,depth=.13):
    x,y=center
    v=[];f=[]
    for i in range(steps+1):
        q=radians(a+(b-a)*i/steps)
        for r,z in [(r1,0),(r1,depth),(r2,depth),(r2,0)]:v.append((x+r*cos(q),y+r*sin(q),z))
    for i in range(steps):
        j=i*4
        for k in range(4):
            l=(k+1)%4
            f.append((j+k,j+l,j+l+4,j+k+4))
    f.extend([(0,3,2,1),(steps*4,steps*4+1,steps*4+2,steps*4+3)])
    mesh(v,f,m)
def paths():
    part(GARDEN,'花园台阶 · 弧形石阶与压顶',bevel=.0067)
    c=(-71.893,85.459)
    for step in range(7):
        convex_rings(c,24.09+step*.351,24.451+step*.351,-83.43,-23.406,78,'stone' if step%2 else 'bridgePale',.144*(step+1))
    def outline(r):return [(c[0]+r*cos(a),c[1]+r*sin(a))for a in np.linspace(radians(-83.43),radians(-23.406),80)]
    t=Polygon(outline(26.548)+[(-43.87,70.35),(-65.2,50.32),(-69.17,53.27)]).buffer(0)
    P(t,'paving',.01,1.002,'steps')
    for a in (-83.43,-23.406):
        with local(*c,a):
            b(25.38,0,.622,2.756,.385,1.219,'limestone')
            b(25.38,0,1.256,2.82,.423,.088,'stoneCap')
    # Stone flagging returns along the two sides of the grove.
    rd=rand.Random(93379)
    part(GARDEN,'花园石径 · 踏步与拼缝',bevel=.0065)
    def paving(ps,width):
        line=LineString(ps);n=round(line.length/.636)
        for i in range(n):
            t=(i+.5)*line.length/n
            p=line.interpolate(t);q=line.interpolate(t+.11)
            a=degrees(atan2(q.y-p.y,q.x-p.x))
            with local(p.x,p.y,a):
                b(0,0,.059,line.length/n-.071,width+rd.uniform(-.12,.12),.086,rd.choice(['stone','bridgePale','stone','archstone']))
    paving([(-67.4,62.48),(-65.73,62.81),(-63.61,63.62),(-61.37,64.77),(-57.1,66.04),(-54.91,67.36),(-52.22,70.61),(-49.81,74.98),(-48.8,78.58)],1.27)
    paving([(-55.26,67.16),(-54.34,72.63),(-54.71,78.98),(-55.8,85.43),(-57.49,89.17),(-56.46,92.88)],1.19)
    paving([(-58.32,90.23),(-62.53,87.4),(-67.31,85.93),(-72.72,84.34),(-77.92,84.1),(-79.04,88.45),(-79.22,96.83),(-77.45,101.84)],1.44)
    paving([(-63.91,58.2),(-70.25,62.05),(-75.34,72.41),(-77.82,83.33)],1.64)
    # The viewpoint on the west bank is a small irregular spread of slabs with grass joints.
    from jade import lake
    for i in range(21):
        for j in range(6):
            if j>=4 and (i<3 or i>17):continue
            y=99.156+i*.568+.276*(j%2)
            x=-78.662+1.462*j-.086*(y-105.)
            p=rect(x-.704,y-.264,x+.704,y+.264)
            if p.intersects(lake.buffer(.469)) and not(99.98<y<103.11 and x<-70.68):continue
            b(x,y,.058,1.411,.529,.103,rd.choice(['bridgeGranite','bridgePale','bridgeGranite','archstone']))
            b(x,y+.282,.056,1.44,.053,.079,'turf')
            b(x-.731,y,.053,.061,.562,.077,'turf')
            if x>-77. and 100<y<105:
                with zone(1,'石径 · 草缝'):
                    for k in range(158):
                        vx=x+rd.uniform(-.693,.693);vy=y+.282+rd.uniform(-.019,.019)
                        z=rd.uniform(.117,.152)
                        Q((vx-.004,vy,.092),(vx+.004,vy,.091),(vx+.008,vy+.009,z),(vx+.007,vy+.01,z+.002),rd.choice(['leaf','leaf2','leaf3','leaf4']))
    paving([(-77.02,110.6),(-76.34,111.92),(-76.20,117.63),(-75.92,125.55)],1.36)
    for x,y in [(-68.8,64.48),(-68.01,77.82),(-61.11,82.78),(-70.63,74.83),(-55.88,82.07),(-56.45,71.63),(-73.14,82.09),(-69.32,83.56)]:
        for k in range(17):
            a=x+rd.gauss(0,.83);b1=y+rd.gauss(0,.41)
            if hypot(a-sx,b1-sy)<3.24:continue
            plant(rd.choice(['grass','fern','redtip','privet']),a,b1,rd.uniform(.291,.703),rd.uniform(.456,1.375),.036)
    # Fine lawn blades below the mirrored drops. All are real geometry.
    part(GARDEN,'三水一生 · 草茎',lod=1)
    v=[];f=[];m=[]
    for i in range(9375):
        x=sx+rd.uniform(-4.3,5.81);y=sy+rd.uniform(-4.9,4.72)
        if hypot(x-sx,y-sy)<1.25:continue
        z=.013;h=rd.uniform(.042,.085)
        mat=rd.choice(['leaf','leaf3','leaf2','leaf3','bamboo'])
        for j in range(3):
            a=rd.uniform(0,tau);l=rd.uniform(.003,.013);dx=cos(a);dy=sin(a);s=len(v)
            v.extend([(x+dy*l,y-dx*l,z),(x-dy*l,y+dx*l,z),(x+dx*h*.77,y+dy*h*.77,z+h)])
            f.append((s,s+1,s+2));m.append(mat)
    mesh(v,f,m)
    part(GARDEN,'草坡 · 樱与槭')
    for x,y,h,w,t in [(-68.91,72.21,4.17,4.12,'cherry'),(-69.77,82.79,3.19,4.37,'cherry'),(-57.26,72.21,4.29,4.07,'orange'),(-75.11,68.46,4.2,3.7,'cherry')]:
        plant(t,x,y,h,w)
