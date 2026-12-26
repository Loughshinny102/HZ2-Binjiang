"""Nymphaea leaves, water lilies and tiny pollen heads in world space."""
from geom import *
from campus import GARDEN
from jade import lake,ripples,walk
focus=(-65.941,91.841)
def water_garden():
    part(GARDEN,'水面 · 睡莲与荷花')
    gen=rand.Random(146381)
    u=gen.uniform; choice=gen.choice
    x0,y0,x1,y1=ripples.bounds
    used={}
    colors=['lilypad','lilypad','lilyolive','lilyolive','lilygreen','lilypale']
    def pad(x,y,r,forced=False):
        key=floor(x*4),floor(y*4)
        if any(hypot(x-U,y-V)<.812*(r+R)for a in range(key[0]-2,key[0]+3)for b1 in range(key[1]-2,key[1]+3)for U,V,R in used.get((a,b1),[])):return
        used.setdefault(key,[]).append((x,y,r))
        offset=u(.0,tau)
        col=choice(colors)
        z=u(.121,.134)
        h=u(.016,.087)*r
        drift=u(.061,.139)
        twist=u(.0,tau)
        gap=u(.092,.44)
        def pt(t,ratio):
            phi=offset+t*(tau-gap)
            f=ratio*r*(.948-.073*cos(phi-offset)+.024*sin(4*phi+twist)+.011*cos(14*phi))
            xx=x+f*cos(phi)
            yy=y+f*sin(phi)
            zz=z+ratio*(h+f*.044*(sin(3*phi)+.314*cos(7*phi)))
            return xx,yy,max(.1172,zz+ratio**3*r*drift*(.35+.32*sin(5*phi+twist)+.125*cos(14*phi+twist)))
        n=72 if hypot(x-focus[0],y-focus[1])<1.17 else (34 if y<93.5 else 18)
        v=[(x,y,z)]
        for j in range(n+1):
            for rr in [.66,1.]:v.append(pt(j/n,rr))
        f=[]
        for j in range(n):
            i=1+2*j
            f.extend([(0,i,i+2),(i,i+1,i+3,i+2)])
        mesh(v,f,col,True)
        with zone(1):
            for k in range(8):
                q=(k+.56)/8.;p=pt(q,.651)
                rod((x,y,z+.001),p,r*.006,'lilyvein',4,r*.00268)
                if n>20:
                    for direction in (-1,1):
                        rod(pt(q,.423),pt(q+.048*direction,.808),r*.0025,'lilyvein',4,r*.0012)
            if n>60:
                for k in range(19):
                    q=(k+.16)/19.
                    for t in range(3):
                        rod(pt(q,.044+.255*t),pt(q,.321+.255*t),r*.0016,'lilyvein',4,r*.0011)
            if y<93 and gen.random()<.343:
                for t in range(gen.randrange(1,4)):
                    k,l,m=pt(gen.random(),.514)
                    ri=u(.0021,.0057)
                    ell(k,l,m+ri*.71,ri,ri,ri*.76,'dew',9,5)
        if forced or (r>.128 and gen.random()<.025):flower(x,y,r,forced)
    def flower(x,y,r,forced):
        scale=u(.654,1.176) if not forced else 1.263
        height=u(.035,.108)*scale if not forced else (.117 if (x,y)==focus else .094)
        z=.116+height
        def stem(t):
            return (x+.044*(1.-t)**1.36-.0058*sin(pi*t),y-.023*(1.-t)+.0066*sin(pi*t),.093+t*(z-.091))
        pipe([stem(j/11)for j in range(12)],.00351*scale,'stem',9)
        tilt=u(-.106,.108)
        layer=choice([['lilycoral','lilypink','lilycream'],['lilyrose','lilypink','lilycream'],['lilypink','lilycream','lilycream']])
        if forced:layer=['lilyrose','lilycoral','lilycream']
        with local(x,y,u(0,360),z):
            for band,(count,length,span,slope) in enumerate([(10,.093,.024,.027),(9,.083,.022,.053),(8,.054,.015,.073)]):
                for k in range(count):
                    a=k*tau/count+.49*band+u(-.11,.11)
                    radius=length*scale*u(.84,1.096)
                    steep=slope*scale*u(.767,1.111)
                    wid=span*scale*u(.857,1.171)
                    offset=u(-.075,.075)
                    v=[];f=[];uv=[]
                    levels,half=(23,5) if (x,y)==focus else ((12,3) if forced else (7,2))
                    # Elliptical, cupped tepals. Outer whorl flares back, centre retains a pointed profile.
                    for i in range(levels+1):
                        q=i/levels
                        r0=.0067*scale+(q**(1.16-band*.12)+.03*sin(pi*q))*radius
                        w=wid*(.016+max(0.,sin(q*pi))**(.602+band*.069))*(1.09-.16*q)
                        theta=a+offset*(q*q)
                        D=.0037*band+steep*(q+.281*sin(pi*q)+.037*sin(2*pi*q))
                        D+=tilt*r0*cos(a)+scale*(.00743*band-.00371)*q**5
                        for j in range(-half,half+1):
                            t=j/half
                            # Curved edges, fine ribs, and a gently rolled tip.
                            dz=D+w*(.346*t*t+.036*sin(a+q*7)*t+.021*cos(13*t+q)*sin(pi*q))
                            side=w*t
                            rd=r0-w*(.192*t*t+.037*t)
                            v.append((rd*cos(theta)-side*sin(theta),rd*sin(theta)+side*cos(theta),dz))
                            uv.append((t*.5+.5,q))
                        if i:
                            n=2*half+1
                            for j in range(n-1):
                                s=(i-1)*n+j
                                f.append((s,s+n,s+n+1,s+1))
                    with zone(suffix='粉荷'):mapped_mesh(v,f,layer[band],True,uv)
            ell(0.,0.,.024*scale,.021*scale,.021*scale,.0141*scale,'petal3',19,9)
            with zone(1):
                for k in range(68 if forced else 19):
                    q=tau*.6180339*k
                    uv=u(.014,.025)*scale;dz=u(.031,.054)*scale
                    rod((.45*uv*cos(q),.45*uv*sin(q),.019*scale),(uv*cos(q),uv*sin(q),dz),.00086,'petal3',5,.000691)
                    ell(uv*cos(q),uv*sin(q),dz,.00131,.00131,.00301,'pollen',7,4)
    sh.prepare(ripples);sh.prepare(lake)
    # Isolated rosettes along the water's edge in front of the two observation banks.
    for x,y,r in [(*focus,.184),(-67.016,91.647,.165),(-65.44,92.391,.173),(-66.804,93.717,.142),(-68.662,91.759,.163),(-69.057,95.84,.152),(-66.133,98.679,.213)]:
        pad(x,y,r,True)
    for x,y,n in [(-65.96,92.15,73),(-65.642,91.45,16),(-66.672,93.42,21),(-68.505,91.904,32),(-71.131,94.569,29),(-63.652,93.61,31)]:
        for j in range(n):
            xx,yy=x+gen.gauss(0,.684),y+gen.gauss(0,.454)
            if sh.contains_xy(lake,xx,yy):pad(xx,yy,u(.096,.21))
    for bed,attempts in enumerate([5821,473]):
        for i in range(attempts):
            x,y=(u(x0,x1),u(y0,y1)) if bed==0 else (u(-74.7,-52.),u(88,117.))
            if not sh.contains_xy(ripples if bed==0 else lake,x,y):continue
            if bed and walk.distance(Point(x,y))<1.88:continue
            pad(x,y,u(.093,.191) if not bed else u(.049,.143))
