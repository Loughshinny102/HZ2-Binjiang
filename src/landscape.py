"""Distant valley for the aerial views. Only the school itself is the architectural study."""
from geom import *
from shapely.geometry import shape
from sitework import VISTA
from scipy.ndimage import gaussian_filter,zoom
from scipy.interpolate import RegularGridInterpolator

def panorama():
    data=json.loads((ROOT/'assets/skyline.json').read_text('utf8'))
    part(VISTA,'群山 · 杭州西湖以南与钱塘两岸')
    d=np.load(ROOT/'assets/terrain.npz');x,y,z=d['x'],d['y'],d['z']
    rng=np.random.default_rng(3321)
    h=gaussian_filter(np.clip(z,0,478),.473)
    h=zoom(h,1.55,order=3)
    x=np.linspace(x[0],x[-1],h.shape[1]);y=np.linspace(y[0],y[-1],h.shape[0])
    xx,yy=np.meshgrid(x,y)
    # Limit high-rise and bridge returns on the plain. Preserve Yuelun Shan on the far bank.
    a=np.clip((np.hypot(xx,yy)-1274)/422,0,1)
    a*=np.clip((h-19)/19,0,1)
    rise=np.maximum(h-14,0)*a
    rise+=(rng.normal(0,1.38,h.shape)+gaussian_filter(rng.normal(0,4.53,h.shape),1.13))*np.clip(rise/46,0,1)
    water=shape(json.loads((ROOT/'assets/region.json').read_text('utf8'))['water']).buffer(16.5)
    sh.prepare(water);rise[sh.contains_xy(water,xx,yy)]=0
    zz=(rise-.93).clip(-1,500)
    v=np.column_stack([xx.ravel(),yy.ravel(),zz.ravel()]).tolist()
    n=len(x)
    f=[];m=[]
    elevation=.25*(zz[1:,1:]+zz[1:,:-1]+zz[:-1,1:]+zz[:-1,:-1])
    for r in range(len(y)-1):
        for c in range(n-1):
            t=r*n+c
            f.append((t,t+n,t+n+1,t+1))
            m.append('plains' if elevation[r,c]<2.66 else 'hill')
    mesh(v,f,m,True)
    interp=RegularGridInterpolator((y,x),zz,fill_value=0,bounds_error=False)
    points=np.array([[p[0][1],p[0][0]] for h,p in data])
    base=interp(points)
    r=rand.Random(570)
    part(VISTA,'天际线 · 远处街坊')
    for (h,p),ground in zip(data,base):
        g=Polygon(p)
        if not g.is_valid:g=g.buffer(0)
        if g.area<17 or g.is_empty:continue
        c=g.centroid;d=hypot(c.x,c.y)
        if sh.contains_xy(water,c.x,c.y):continue
        if h<6:
            if ground>18:h=r.choice([5,8.6,11.9])
            else:h=r.choice([12,18.5,22,25.7,31,42,51.3]) if g.area>338 else r.choice([5.8,8.9,11.4,15.4,18.7])
        elif h>135:h*=.92
        z0=max(-1.61,ground-6.4)
        H=max(ground,-.21)+h
        c0=r.choice(['city','city2','city3','urban','city2','citylite'])
        P(g,c0,z0,H-z0)
        if h>37 and d<6540 and g.geom_type=='Polygon':
            if h>67:
                w=max(5,min(17,sqrt(g.area)*.48))
                b(c.x,c.y,H+1.6,w,w*.89,3.66,c0)
            clr=r.choice(['cityDark','citywin','cityglass','citylite'])
            for a,q in pairwise(g.exterior.coords):
                L=dist(a,q)
                if L<4.5:continue
                with segment(a,q):
                    if h>59 and L>13.7:
                        for xx in np.arange(3.14,L-1.45,6.6):
                            b(xx,0,H-h*.51,3.96,.157,h*.922,clr)
                    else:b(L/2,0,H-h*.51,L*.836,.13,h*.883,clr)
                    if h>74 and d<4830:
                        step=h/max(1,round(h/5.01))
                        for z1 in np.arange(H-h+step*1.48,H-step*.45,step):
                            b(L/2,0,z1,L+.27,.27,.886,c0)
    liuhe(float(interp([[2178.31,-637.27]])[0]))
    # Tree crowns at the foot of the hills, markers for riverside vegetation.
    part(VISTA,'山脚 · 林冠')
    u=rng.uniform(-3960,3830,16540);v=rng.uniform(1433,4860,16540)
    heights=interp(np.stack([v,u],axis=1))
    for xx,yy,hh in zip(u,v,heights):
        if hh<5.2 or hypot(xx+637,yy-2178.3)<37:continue
        w=r.uniform(7.2,17.8)
        rock(xx,yy,hh-.213,w,w*.861,r.uniform(4.7,9.8),r.choice(['hill','hill','ever','leaf4']),int(w*17),.49,5,3,True)

def liuhe(base):
    # Yuelun Hill. Distant octagonal silhouette, with the thirteen external cornices.
    part(VISTA,'月轮山 · 六和塔')
    with local(-637.27,2178.31,22.5,base):
        cyl(0,0,-8,.13,16,'stone',8,14.71)
        cyl(0,0,.13,.53,14.81,'stoneCap',8,14.38)
        for j in range(13):
            z=.53+j*3.98;r=11.11-j*.301
            cyl(0,0,z,z+3.07,r-.35,'bronze',8,r-.49)
            cyl(0,0,z-.21,z+.31,r+.12,'stone',8)
            for k in range(8):
                with local(0,0,22.5+k*45):
                    R=(r-.34)*cos(pi/8)
                    strip(0,-R-.083,z+1.514,(r-.21)*.39,2.42,'charcoal')
                    b(.29*r,-R,z+1.411,.319,.34,2.87,'rust')
                    b(-.29*r,-R,z+1.411,.319,.34,2.87,'rust')
            cyl(0,0,z+2.49,z+2.82,r+2.08,'rust',8,r+2.08)
            cyl(0,0,z+2.82,z+4.04,r+2.31,'charcoal',8,r-.71)
        cyl(0,0,52.01,55.27,8.41,'charcoal',8,1.13)
        cyl(0,0,55.24,59.89,1.01,'bronze',8,.053)
def qiantang_bridge():
    part(VISTA,'钱塘江大桥 · 十六孔双层桁架与引桥')
    a=(-177.5,2563.4);q=(378.4,1294.9);L=dist(a,q)
    with segment(a,q):
        # Projected OSM rail alignment. The exact offsets of the abutments are approximate.
        pitch=65.84;span=pitch*16
        u0=241.94;u1=u0+span
        b(L*.5,0,18.82,L,9.14,1.25,'city2')
        b(L*.5,0,10.96,L,7.41,1.44,'gun')
        for s in [-1,1]:
            b(L*.5,s*4.39,19.75,L,.42,.84,'concrete')
            b((u0+u1)*.5,s*3.54,18.05,span,.41,.82,'gun')
            for j in range(16):
                u=u0+pitch*j
                for k in range(8):
                    x=u+k*pitch/8.0
                    rod((x,s*3.48,10.83),(x+pitch/16,s*3.48,18.22),.272,'gun',4)
                    rod((x+pitch/16,s*3.48,18.22),(x+pitch/8,s*3.48,10.83),.272,'gun',4)
        for u in np.linspace(u0,u1,17):
            b(u,0,4.91,3.57,12.26,12.16,'stone')
            b(u,0,9.47,5.48,12.68,1.24,'concrete')
            b(u,0,2.68,4.21,13.22,5.72,'stone')
        for n,offset in [(3,u0-169.3),(1,u1+17.3)]:
            for j in range(n):
                u=offset+50*j
                b(u,0,8.65,3.16,10.71,19.11,'stone')
                for side in [-3.52,3.52]:
                    ps=[(u+x,side,5.47+11.63*(1-((x-25)/25)**2)) for x in np.linspace(0,50,16)]
                    pipe(ps,1.06,'city2',6)
            b(offset+n*50,0,8.65,3.16,10.71,19.11,'stone')
        for u in list(np.arange(0,67,10.1))+list(np.arange(L-13,L,9.2)):
            b(u,0,8.55,2.41,9.41,18.57,'stone')

