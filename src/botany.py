"""Deterministic branching, leaf sprays and flower beds for the campus.
Libraries use true mesh leaves and bark, not camera-facing cards. Each species has a reusable mesh."""
import numpy as np,math,random,time,sys,json
from math import *
from pathlib import Path
from geom import GROUPS,mesh,rod,part,ROOT,b,ell,zone
rng=random.Random(1419)
C={'cam0':['leaf','leaf','leaf2','leaf3','leaf2','leaf4'],'cam1':['leaf2','leaf','leaf','leaf','leaf3','leaf4'],'cam2':['leaf','leaf4','leaf2','leaf2','leaf3'],'platanus':['leaf2','leaf2','leaf3','leaf3','leaf5'],'orange':['leaf5','leaf5','leaf5','leaf6','leaf3'],'cherry':['petal4','petal2','petal4','petal4','leaf3'],'blossom':['petal4','petal2','petal2','petal4','petal4'],'willow':['willow','willow','leaf2','leaf3'],'conifer':['leaf','leaf4','leaf4','leaf2'],'bamboo':['bamboo','leaf','leaf2','leaf3']}
rnd=rng.uniform
def leaf(p,l,w,az,el,m,k=0):
    a,b,c=p;sa=sin(az);ca=cos(az);se=sin(el);ce=cos(el)
    x,y,z=ca*ce*l,sa*ce*l,se*l
    u,v=-sa*w*.5,ca*w*.5
    r=w*(k-.3)
    # Rising central crease and a gently turned tip
    v0=(a,b,c);v1=(a+x*.46-u,b+y*.46-v,c+z*.46+r)
    v2=(a+x,b+y,c+z-l*.085);v3=(a+x*.46+u,b+y*.46+v,c+z*.46-r)
    mesh([v0,v1,v2,v3],[(0,1,2,3)],m)
def blade(p,l,w,az,el,m,k=0,shrub=False):
    x,y,z=p;sa=sin(az);ca=cos(az);se=sin(el);ce=cos(el)
    vs=[];fs=[]
    # Taper the blade into a petiole, then bend the tip down and fold about a central vein.
    for j,(t,r) in enumerate([(0,.03),(.238,.78),(.56,1.),(.818,.63),(1.,.017)]):
        u=x+ca*ce*l*t;v=y+sa*ce*l*t
        h=z+se*l*t+l*((.323-.21*k)*sin(pi*t)-.189*t*t*t)
        side=(k-.5)*1.57+.31*t
        for s in [-1,0,1]:
            W=w*r*s*.5;F=abs(W)*(.134+.18*k)
            c=W*cos(side)-F*sin(side)
            q=W*sin(side)+F*cos(side)
            vs.append((u-c*sa-q*ca*se,v+c*ca-q*sa*se,h+ce*q))
        if j:
            a=(j-1)*3
            fs.extend([(a,a+3,a+4,a+1),(a+1,a+4,a+5,a+2)])
    mesh(vs,fs,m,True)
def bloom(x,y,z,r,m,az):
    # overlapping cup petals
    v=[(x,y,z)]
    for j in range(6):
        a=az+tau*j/6;h=r*rnd(.81,1.16)
        v.append((x+cos(a)*h,y+sin(a)*h,z+r*rnd(.12,.46)))
    mesh(v,[(0,1,2,3),(0,3,4,5),(0,5,6,1)],m)
def branch(ps,r0,r1,mat='bark',n=7):
    for i in range(1,len(ps)):
        rod(ps[i-1],ps[i],r0+(r1-r0)*(i-1)/(len(ps)-1),mat,n,r0+(r1-r0)*i/(len(ps)-1))
def canopy(spec):
    willow=spec=='willow';flower=spec in ('cherry','blossom');small=spec=='cam2'
    baseH=.30 if not flower else .19
    H=1.0
    X=rnd(-.037,.037);Y=rnd(-.031,.036)
    def trunk(u):return (u*X+.009*sin(u*5),u*Y+.011*sin(u*3.25),u*baseH)
    branch([trunk(v)for v in [0,.18,.36,.53,.81,1.10]],.031 if not flower else .024,.018,'bark',11)
    if not flower and not willow:branch([(trunk(t)[0],trunk(t)[1],trunk(t)[2])for t in [-.01,.17,.35,.43]],.0318,.026,'barkWhite',11)
    for j in range(7):
        a=tau*j/7
        # Taper under the planting surface without changing the normalised crown height.
        p=(.019*cos(a),.019*sin(a),.023)
        rod((.061*cos(a),.061*sin(a),-.0121),p,.00096785242,'bark',7,.012)
        rod(p,trunk(.36),.012,'bark',7,.007)
    colors=C[spec]
    n=11 if not small else 9
    for i in range(n):
        a=i*2.399+rnd(-.28,.28)
        t=i/(n-1)
        p0=trunk(.73+.31*t)
        r=(.32 if spec!='cam1' else .40)*sqrt(1-t*t)*rnd(.83,1.12);h=(.54+.31*t+rnd(-.08,.043))
        if willow:r*=.93;h-=.05
        x,y=r*cos(a),r*sin(a)
        mid=(x*.41+rnd(-.06,.06),y*.46+rnd(-.03,.032),baseH+.24*(h-baseH)+rnd(.01,.101))
        p2=(.82*x,.84*y,h-.078)
        p3=(x,y,h)
        branch([p0,mid,p2,p3],.0147-.003*t,.0054,'bark',8)
        for j in range(6):
            p=p3 if j==5 else (p2 if j>=3 else mid)
            dx=a+(j%2*2-1)*rnd(.28,1.61);dr=rnd(.067,.186)
            u,v=p[0]+dr*cos(dx),p[1]+dr*sin(dx)
            w=p[2]+rnd(.053,.141)
            p4=(u,v,w)
            branch([p,((p[0]+u)/2+.008,(p[1]+v)/2-.012,.63*p[2]+.37*w),p4],.0049,.0026,'bark',6)
            for k in range(4 if not willow else 3):
                az=dx+2.399*k;d=rnd(.047,.126)
                x0=u+d*cos(az);y0=v+d*sin(az);z0=w+rnd(-.053,.101)
                rod(p4,(x0,y0,z0),.0025,'bark',5,.00086)
                if willow:
                    for l in range(6):
                        a1=az+2.399*l;r1=rnd(.029,.103);length=min(z0-rnd(.135,.27),rnd(.18,.53))
                        xx=x0+cos(a1)*r1;yy=y0+sin(a1)*r1
                        def hang(t):
                            return (xx+.008*sin(a1+t*8)+t*t*.026,yy+.009*cos(a1+t*7)+.012*t,z0-length*t)
                        branch([(x0,y0,z0)]+[hang(t) for t in np.linspace(0,1,7)],.00086,.00031,'bark',4)
                        for m in range(34):
                            u2,v2,w2=hang(m/35)
                            leaf((u2,v2,w2),rnd(.009,.022),rnd(.0012,.0028),a1+m*2.39,rnd(-1.31,-.19),rng.choice(colors),rng.random())
                    continue
                for l in range(6):
                    a1=az+l*2.399;d1=rnd(.032,.119)
                    xx=x0+d1*cos(a1);yy=y0+d1*sin(a1);zz=z0+rnd(-.044,.063)
                    rod((x0,y0,z0),(xx,yy,zz),.00101,'bark',4,.00051)
                    cm=rng.choice(colors)
                    for j2 in range(22 if not flower else 15):
                        L=rnd(.013,.033) if not flower else rnd(.012,.022)
                        t1=rng.random()*tau;d2=rnd(.014,.065);v1=rnd(-1.,1.)
                        center=(xx+cos(t1)*d2*sqrt(1-v1*v1),yy+sin(t1)*d2*sqrt(1-v1*v1),zz+v1*d2*.81)
                        mm=cm if rng.random()<.71 else rng.choice(colors)
                        aa=t1+rnd(-.75,.75);ee=rnd(-.75,1.07)
                        if spec in ['cam0','cam1','cam2','platanus','cherry']:
                            blade(center,L*.91,L*rnd(.32,.68),aa,ee,mm,rng.random())
                        else:leaf(center,L,L*rnd(.32,.75),aa,ee,mm,rng.random())
                        if flower and j2%2==0:bloom(*center,rnd(.006,.016),mm,t1)
def conifer():
    rod((0,0,0),(0,0,1),.023,'bark',9,.002)
    for i in range(26):
        t=i/26;z=.11+.86*t
        for j in range(6):
            a=i*2.399+j*1.0472;r=.268*(1-t)**.72*rnd(.66,1.2)
            x,y=r*cos(a),r*sin(a)
            branch([(0,0,z),(.6*x,.6*y,z+.046),(x,y,z+.077)],.005*(1-t)+.001,.0014,'bark',5)
            for k in range(11):
                s=(k+2)/13;dir=a+(-1 if k%2 else 1)*.81
                p=(x*s,y*s,z+.066*s)
                for l in range(9):
                    aa=dir+l*2.399
                    X=p[0]+.03*cos(aa);Y=p[1]+.03*sin(aa);Z=p[2]+rnd(-.015,.036)
                    leaf((X,Y,Z),.052,.017,aa,rnd(-.29,1.2),rng.choice(C['conifer']),rng.random())
def bamboo():
    for k in range(15):
        a=k*2.399;d=rnd(.06,.29);h=rnd(.61,1.1)
        path=[]
        for z in np.linspace(0,h,11):
            q=(cos(a)*d*(1+z*z*1.01),sin(a)*d*(1+z*z),z)
            if path:
                rod(path[-1],q,.0073,'bamboo',6,.0063)
                rod(q,(q[0],q[1],q[2]+.008),.0083,'leaf3',6)
            path.append(q)
            if z<.23:continue
            for j in range(3):
                aa=a+j*2.399+z;u=rnd(.09,.23)
                end=(q[0]+cos(aa)*u,q[1]+sin(aa)*u,z+.088)
                rod(q,end,.002,'bamboo',5,.0008)
                for i in range(18):
                    A=aa+i*2.399;V=u*rnd(.02,.54)
                    leaf((end[0]+cos(A)*V,end[1]+sin(A)*V,end[2]+rnd(-.042,.063)),rnd(.05,.106),.014,A,rnd(-1.29,.31),rng.choice(C['bamboo']),rng.random())
def shrub(typ):
    red=typ in ['hedge','redtip'];flower=typ in ('flowers','bellflowers')
    clipped=typ in ['hedge','privet']
    rad=.475;zbase=.48
    v=['leaf4','leaf','leaf','leaf2','leaf2'] if not red else ['leaf6','leaf4','leaf','leaf6','leaf']
    if typ=='privet':v=['leaf4','leaf2','leaf3','leaf']
    fine=typ in ('redtip','privet','boxwood','hedge')
    count=317 if fine else (239 if not flower else 146)
    for j in range(count):
        a=j*2.399;t=rnd(.0,1.0);r=rad*sqrt(t)
        xx=cos(a)*r;yy=sin(a)*r;zz=zbase+.398*sqrt(1-t)+rnd(.01,.092)
        if clipped:
            xx=rnd(-.47,.47);yy=rnd(-.47,.47);zz=rnd(.33,.88)
            if j<count*.5:zz=rnd(.824,.905)
            else:
                if j%2:xx=copysign(.471,xx)
                else:yy=copysign(.471,yy)
        start=(.34*xx,.34*yy,.04)
        end=(xx,yy,zz)
        rod(start,end,.0075,'bark' if not flower else 'stem',4,.0031)
        for i in range(28 if fine else (25 if not flower else 10)):
            phi=2.399*i+a;d=rnd(.01,.093);l=rnd(.063,.158)
            if fine:l*=.722 if typ=='redtip' else .756
            v1=xx+d*cos(phi);v2=yy+d*sin(phi);v3=zz+rnd(-.111,.066)
            m=rng.choice(v)
            if typ=='redtip' and v3>.821:m=rng.choice(['leaf6','leaf5','leaf6'])
            if i%3==0:rod((xx,yy,zz),(v1,v2,v3),.0023,'stem',4,.0015)
            blade((v1,v2,v3),l,l*rnd(.267 if fine else .319,.498 if fine else .616),phi,rnd(-.64,1.33),m,rng.random(),True)
        if flower:
            h=zz+rnd(.093,.279)
            rod(end,(xx,yy,h),.0032,'stem',4)
            if j%2==0:
                if typ=='bellflowers':
                    bloom(xx,yy,h,.064,rng.choice(['petal5','petal4','petal3','petal5']),a)
                    bloom(xx,yy,h+.017,.044,'petal5',a+.47)
                    bloom(xx,yy,h+.03,.024,'petal3',a)
                    continue
                bloom(xx,yy,h,.072,rng.choice(['petal','petal','petal2','petal','petal3']),a)
                bloom(xx,yy,h+.018,.052,'petal',a+.47)
                bloom(xx,yy,h+.035,.027,'petal3',a)
def grove():
    for j in range(18):
        r=rnd(.0,.66);a=j*2.41;u,v=r*cos(a),r*sin(a);h=rnd(.43,.95)
        rod((u,v,-.02),(u,v,h*.67),.024,'bark',5)
        y0=rnd(.18,.3);base=rnd(.18,.3)
        pts=[];faces=[];m=[]
        clr=rng.choice(['leaf4','ever','leaf','fern','ever','leaf2','leaf4'])
        for it in range(5):
            for s in range(7):
                th=s*tau/7;rr=y0*[.13,.83,1.,.68,.019][it]*rnd(.8,1.22)
                pts.append((u+rr*cos(th),v+rr*sin(th),h*(.31+.17*it)*rnd(.924,1.09)))
                if it:
                    k=(it-1)*7+s;l=(it-1)*7+(s+1)%7
                    faces.append((k,l,l+7,k+7));m.append(rng.choice(['ever','leaf4']) if it<2 else clr)
        mesh(pts,faces,m,True)
        # Small fans conceal faceting in the middle distance.
        for k in range(210):
            az=rnd(0,tau);el=asin(rnd(-.86,1.));rr=rnd(.96,1.22)*y0
            p=(u+rr*cos(az)*cos(el),v+rr*sin(az)*cos(el),h*(.66+.32*sin(el)))
            leaf(p,rnd(.04,.125),rnd(.032,.11),az+rnd(-1.2,1.2),rnd(-.77,1.42),rng.choice([clr,clr,'leaf4','leaf2']),rnd(-.57,1.4))
def palm():
    for j in range(48):
        t=j/47
        rod((.027*t*t,0,.015*j),(.027*t*t,0,.015*(j+1)),.029*(1-.26*t),'bark' if j%3 else 'timber',9,.026*(1-.23*t))
    for j in range(36):
        a=j*2.4;X,Y=cos(a),sin(a);e=rnd(.6,1.6)+.11*j/36;L=rnd(.28,.44)
        h0=.72-.08*j/36
        def at(t):
            r=t*L*(.93-.56*cos(e))
            return (.027+X*r,Y*r,h0+L*(t*(1.38-.023*j)-t*t*(.87+.004*j)))
        branch([at(t/11) for t in range(12)],.007,.002,'bamboo',5)
        for s in [-1,1]:
            for k in range(38):
                t=.08+.918*k/38;u,v,w=at(t)
                l=.092*(.18+.89*sin(t*pi)**.79)*rnd(.86,1.23)
                leaf((u,v,w),l,.012,a+s*(1.31-.81*t),rnd(-.58,.1)-.6*t,rng.choice(['leaf2','leaf','leaf4','bamboo'] if j<31 else ['leaf4','leaf5','leaf']),rnd(-.41,.4))
def tulip():
    # Folded leaves and six separate, overlapping petals. Each mesh is a small clump.
    for j in range(19):
        a=j*2.401;r=.332*sqrt(j/19)
        x=r*cos(a);y=r*sin(a);h=rnd(.274,.396)
        q=rnd(0,tau)
        lean_x=.031*cos(q);lean_y=.031*sin(q)
        rod((x,y,.009),(x+lean_x,y+lean_y,h+.023),.004,'stem',6,.0026)
        for k in range(4):
            blade((x,y,.012+k*.029),rnd(.177,.318),rnd(.039,.064),q+k*2.47,rnd(.668,1.47),rng.choice(['teal','leaf','leaf2','willow']),rng.random(),True)
        color=rng.choice(['petal','petal2','petal','petal4','petal'])
        for k in range(6):
            ang=q+k*pi/3
            vs=[];fs=[]
            high=rnd(.063,.092)
            for row in range(7):
                t=row/6
                for i in range(5):
                    u=(i-2)*.5;d=ang+u*(.386+.459*sin(pi*t)**.637)
                    radius=.003+(.025 if k%2 else .021)*sin(t*pi*.83)**.52+.01*t**5
                    z=h+high*t-.013*u*u*t
                    vs.append((x+lean_x+radius*cos(d)+lean_x*.133*t,y+lean_y+radius*sin(d)+lean_y*.133*t,z))
                    if i and row:
                        ix=len(vs)-1;fs.append((ix-6,ix-5,ix,ix-1))
            mesh(vs,fs,color,True)
def garden_cherry():
    """Small open vase-form Prunus. Slender new wood, axillary clusters
    and alternating new leaves let light through the canopy in late March."""
    tr=[(0.,0.,.0),(-.006,.004,.084),(.004,.012,.196),(.001,.006,.265),(.012,.008,.337)]
    branch(tr,.021,.011,'bark',11)
    choice=rng.choice
    for j in range(6):
        a=j*2.399;branch([(.038*cos(a),.038*sin(a),.008),(.012*cos(a),.012*sin(a),.025),tr[1]],.009,.005,'bark',6)
    def extend(p,angle,run,rise):
        return (p[0]+cos(angle)*run,p[1]+sin(angle)*run,p[2]+rise)
    def floret(p,a,scale):
        ell0=rnd(-.78,.91)
        col=choice(('petal4','petal4','petal4','petal4','petal2','petal4','petal4'))
        tilt1,tilt2=sin(ell0),cos(ell0)
        u,v=cos(a),sin(a)
        # The outer pair of vertices is higher than the base of each petal.
        def xyz(a,h,z):
            return (p[0]+scale*(a*u-tilt2*v*h+tilt1*v*z),p[1]+scale*(a*v+tilt2*u*h-tilt1*u*z),p[2]+scale*(h*tilt1+z*tilt2))
        vv=[];ff=[]
        for i in range(5):
            q=i*tau/5+.32
            r=rnd(.81,1.116);h=rnd(.17,.59)
            k=len(vv)
            vv.extend((p,xyz(.567*cos(q-.64),.567*sin(q-.64),.27),
               xyz(r*cos(q-.31),r*sin(q-.31),h),xyz(r*cos(q+.31),r*sin(q+.31),h+.025)))
            ff.append((k,k+1,k+2,k+3))
        mesh(vv,ff,col)
    for j in range(9):
        a=j*2.399+rnd(-.353,.31)
        origin=tr[2+(j%3)]
        run=rnd(.193,.326) if j<7 else rnd(.068,.184)
        h=rnd(.244,.411) if j<7 else rnd(.478,.516)
        elbow=extend(origin,a+.17,run*.54,h*.32)
        knee=extend(elbow,a-.34,run*.26,h*.373)
        head=extend(knee,a+.15,run*.21,h*.312)
        branch([origin,elbow,knee,head],.0102,.0033,'bark',7)
        for k in range(8):
            d=a+rnd(-1.62,1.62)
            p=choice((elbow,knee,knee,head,head))
            join=extend(p,d,rnd(.033,.112),rnd(.023,.073))
            tip=extend(join,d+rnd(-.44,.55),rnd(.021,.062),rnd(.057,.13))
            branch([p,join,tip],.00294,.00094,'bark',5)
            density=rnd(.07,1.)
            for i in range(7):
                d2=d+2.399*i
                e0=tip if i in (0,3,6) else join
                e1=extend(e0,d2,rnd(.029,.079),rnd(.014,.094))
                e2=extend(e1,d2+rnd(-.51,.549),rnd(.014,.045),rnd(.018,.057))
                branch([e0,e1,e2],.00106,.00038,'bark',5)
                for v in range(4):
                    q=d2+v*2.399
                    base=e1 if v<2 else e2
                    node=extend(base,q,rnd(.016,.043),rnd(-.013,.057))
                    branch([base,node],.000578,.000197,'bark',4)
                    for t in range(3):
                        aa=q+t*2.399
                        b=extend(node,aa,rnd(.003,.013),rnd(.001,.016))
                        blade(b,rnd(.009,.027),rnd(.0041,.0094),aa,rnd(-.67,1.11),choice(('leaf3','leaf2','willow','leaf3','leaf3')),rng.random())
                        if rng.random()>density*.76:continue
                        for u in range(3):
                            az=u*2.399+aa
                            f=extend(b,az,rnd(.002,.0073),rnd(.0,.009))
                            floret(f,az,rnd(.0032,.0064))
def run():
    data={};specs={}
    names=['cam0','cam1','cam2','platanus','orange','cherry','willow','conifer','bamboo','hedge','boxwood','redtip','privet','flowers','grove','palm','tulip','bellflowers']
    for i,name in enumerate(names):
        rng.seed(9321+i)
        GROUPS.clear();part('种植资源',name)
        if name=='cherry':garden_cherry()
        elif name=='conifer':conifer()
        elif name=='bamboo':bamboo()
        elif name=='grove':grove()
        elif name=='palm':palm()
        elif name=='tulip':tulip()
        elif name in C:canopy(name)
        else:shrub(name)
        v,f,m,sm=next(iter(GROUPS.values()))
        ar=np.asarray(v,'f4');ext=np.ptp(ar,axis=0)
        ar[:,2]-=ar[:,2].min()
        mi=list(dict.fromkeys(m));idx={x:j for j,x in enumerate(mi)}
        spec={'w':float(max(ext[:2])),'h':float(ext[2]),'m':mi}
        specs[name]=spec
        data[name+'_v']=ar;data[name+'_f']=np.asarray(f,'i4')
        data[name+'_m']=np.fromiter((idx[j]for j in m),'i4')
        data[name+'_s']=np.asarray(sm,'u1')
        print(name,len(f),ext.round(3),flush=True)
    np.savez(ROOT/'work/plants.npz',**data)
    (ROOT/'work/plants.json').write_text(json.dumps(specs),'utf8')
if __name__=='__main__':run()
