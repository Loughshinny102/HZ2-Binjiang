"""Two seated and three standing bronze sculptures. Approximate silhouettes of garden monuments, built as implicit surfaces."""
from geom import *
import sys
def bake(who):
    sys.path.insert(0,str(ROOT/'work/geo_deps'))
    from scipy.ndimage import gaussian_filter
    from skimage.measure import marching_cubes
    spacing=.00475 if who==0 else (.0067 if who==1 else .0101)
    bounds=np.array([[-.425,-.896,-.052],[.425,.36,1.55]])
    if who>=2:bounds=np.array([[-.45,-.61,-.052],[.45,.44,1.87]])
    zmove=0.
    N=np.ceil(np.ptp(bounds,axis=0)/spacing).astype(int)
    grid=np.full(N,-2.,dtype='f4')
    def add(p,q,R,T=None,v=0,subtract=False,flatten=None):
        p=np.array(p,'f4');q=np.array(q,'f4');p[2]+=zmove;q[2]+=zmove;delta=q-p
        R=np.broadcast_to(np.array(R,'f4'),(3,))
        T=R if T==None else np.broadcast_to(np.array(T,'f4'),(3,))
        d=np.maximum(T,R)
        lo=np.maximum(0,np.int32((np.minimum(p,q)-d-bounds[0])/spacing)-5)
        hi=np.minimum(N,np.int32((np.maximum(p,q)+d-bounds[0])/spacing)+5)
        if (hi<=lo).any():return
        cut=tuple(slice(a,b) for a,b in zip(lo,hi))
        xyz=np.mgrid[cut]*np.float32(spacing)
        for i in range(3):xyz[i]+=bounds[0,i]-p[i]
        nrm=np.sum((delta/d)**2)
        t=np.zeros(xyz.shape[1:],'f4')
        if nrm>.00001:
            t=sum(xyz[i]*(delta[i]/(d[i]*d[i]))for i in range(3))/nrm
            t=np.clip(t,0,1)
        dv=0.
        for i in range(3):
            dv=dv+((xyz[i]-t*delta[i])/(R[i]+(T[i]-R[i])*t))**2
        s=(1.-np.sqrt(dv))*(np.median(d))
        if flatten!=None:
            s=np.minimum(s,xyz[2]+p[2]-flatten)
        src=-grid[cut] if subtract else grid[cut]
        if v>0:
            weight=np.maximum(v-np.abs(src-s),0)/v
            u=np.maximum(src,s)+weight**2*(.25*v)
        else:u=np.maximum(src,s)
        grid[cut]=-u if subtract else u
    def sph(p,r,v=.008,**opts):add(p,p,r,v=v,**opts)
    def line(ps,r,v=.005):
        for a,b in pairwise(ps):add(a,b,r,v=v)
    if who>=2:
        mid=.012
        # A standing artist, a scholar with a hat, and a long coat with clasped arms.
        sph((0,0,.929),(.211,.143,.133),.023)
        add((0,.008,.911),(0,mid,1.349),(.208,.154,.089),(.194,.141,.131),.019)
        add((-.151,mid,1.36),(.153,mid,1.36),(.078,.126,.102),v=.022)
        for s in [-1,1]:
            z0=.19 if who!=4 else .296
            x=s*(.105 if who==2 else .128)
            fy=-.095 if s<0 else .027
            if who==4:fy=-.131*s
            add((s*.098,0,.875),(s*.099,fy*.68-.037,.471),(.115,.134,.125),(.096,.106,.104),.015)
            add((s*.099,fy*.68-.037,.48),(x,fy,.117),(.096,.101,.112),(.087,.086,.061),.018)
            add((x,fy+.02,.074),(x+s*.037,fy-.147,.044),(.059,.079,.051),(.072,.086,.044),.008,flatten=.006)
            add((x,fy+.022,.023),(x+s*.037,fy-.148,.022),(.061,.081,.018),(.071,.092,.017),.003,flatten=0)
            for j in range(3):
                add((x-.02,fy-.024,.135+j*.038),(x+.028,fy+.023,.171+j*.034),(.066,.081,.043),v=.009)
            sh=(s*.195,mid,1.367);el=(s*.238,.023,1.066)
            if who==2:
                wrist=(s*.215,-.214,1.082 if s<0 else .895)
                if s>0:el=(s*.235,.02,1.102)
            elif who==3:
                wrist=(s*.094 if s<0 else .25,-.204 if s<0 else -.02,1.061 if s<0 else .827)
            else:
                wrist=(s*.05,-.194,1.101)
            fore=np.array(wrist)-el
            hand=np.array(wrist)+.316*fore
            add(sh,el,.083,.07,.016)
            sph(el,.071,.013)
            add(el,wrist,.074,.057,.011)
            for k in range(3):
                v=np.array(el)+.056*k*fore/.25
                add(v-[.02,.013,.018],v+[.02,.033,.009],(.054,.062,.055),v=.007)
            add(wrist,hand,.041,.036,.007)
            for i in range(4):
                a=hand+np.array([-.026+.017*i,0,0])
                add(a,a+[.005*s,-.037,-.041],.011,.01,.004)
            add(hand+[-s*.031,.031,.01],hand+[-s*.043,-.012,-.023],.014,v=.004)
            if who==4:
                add((s*.194,.032,1.332),(s*.191,.083,z0),(.082,.162,.105),(.094,.177,.025),.011)
            add((s*.072,-.086,1.429),(s*.034,-.14,1.144),(.046,.03,.023),(.021,.016,.017),.004)
            add((s*.124,-.110,1.36),(s*.039,-.141,1.149),(.04,.019,.012),(.022,.014,.018),.003)
            add((s*.064,-.135,.956),(s*.171,-.092,.957),(.014,.018,.089),(.035,.026,.08),v=.006)
        for j in range(4):sph((0,-.14,.926+.085*j),.013,.002)
        zmove=.389
    else:
        # An open book or clasped hands on a folded knee
        mid=-.041 if who else -.079
        sph((0,-.054,.544),(.192,.176,.141),.016,flatten=.443)
        add((0,-.034,.655),(0,mid,.939),(.169,.128,.165),(.196,.133,.173),.035)
        add((-.14,mid,.98),(.143,mid,.98),(.085,.123,.096),v=.024)
        add((0,.012,.528),(0,mid+.08,.903),(.188,.078,.083),(.186,.053,.148),.026)
        for s in [-1,1]:
            cross=(s==1 and not who)
            hip=(s*.103,-.076,.551)
            if who:
                knee=(s*.119,-.43 if s<0 else -.375,.53 if s<0 else .569)
                foot=(s*.157,-.516 if s<0 else -.347,.098)
            else:
                knee=(.023 if cross else -.076,-.41 if cross else -.388,.697 if cross else .547)
                foot=(-.147 if cross else -.054,-.632 if cross else -.406,.245 if cross else .101)
            add(hip,knee,(.103,.137,.117),(.092,.097,.098),.016)
            add(knee,foot,(.086,.086,.08),(.073,.077,.070),.019)
            line([np.array(knee)+[0,-.079,.009],np.array(foot)*.77+np.array(knee)*.23+[.004,-.068,.013],np.array(foot)+[0,-.054,.032]],.007,.003)
            # Soft diagonal folds above a tailored cuff.
            for direction,t in [(-1,.633),(1,.794)]:
                pt=np.array(knee)*(1-t)+np.array(foot)*t
                a1=pt+np.array([-.048,-.042,.022*direction])
                a2=pt+np.array([.048,-.041,-.022*direction])
                add(a1,a2,(.017,.022,.016),(.015,.021,.014),.006)
            a=np.array(foot)+np.array([.0,.005,.071])
            add(a-[.003,.0,.018],a+[.005,.0,.024],(.073,.078,.011),(.074,.074,.021),.005)
            heel=(foot[0],foot[1]+.02,foot[2]-.051)
            toe=(foot[0]+s*.036,foot[1]-.148,foot[2]-(.073 if cross else .061))
            add(heel,toe,(.056,.059,.046),(.062,.071,.044),.014,flatten=foot[2]-.094)
            add(np.add(heel,[0,0,-.037]),np.add(toe,[0,0,-.025]),(.06,.066,.01),(.067,.075,.012),.003)
            add((heel[0],heel[1]+.021,heel[2]-.055),(toe[0],toe[1]-.012,toe[2]-.027),(.061,.056,.014),(.069,.075,.014),.004,flatten=foot[2]-.099)
            for j in range(4):
                pt=np.array(foot)+[.0,-.066-j*.012,.009-j*.006]
                add(pt+[-.035,.0,-.004],pt+[.031,.001,.004],.005,v=.002)
            # sleeves, forearms, hands, individual folded fingers
            sh=(s*.183,mid,.972);el=(s*.235,mid-.049,.711 if who else .739)
            wrist=(s*.101,-.335,.696 if who else .751)
            palm=(s*.071,-.39,.663 if who else .758)
            add(sh,el,.081,.066,.015)
            sph(el,.076,.012)
            add(el,wrist,.069,.048,.014)
            add(wrist,palm,.036,.041,.009)
            for j in range(4):
                t=.128+j*.11
                a=np.array(el)*(1.-t)+np.array(wrist)*t
                b1=np.array([s*.043,.023-.003*j,-.012])
                add(a-b1,a+b1,(.026,.015,.061),(.038,.018,.05),.006)
            for j in range(3):
                t=.707+j*.076
                a=np.array(el)*(1.-t)+np.array(wrist)*t
                sph(a+[s*.051,.016,.007],.008,.002)
            add((s*.158,-.071,1.037),(s*.123,-.169,.99),(.02,.05,.028),(.021,.028,.033),.006)
            # Collar and lapels, tapered to the button line.
            add((s*.075,mid-.012,1.067),(s*.104,mid-.093,.993),(.026,.036,.019),(.052,.042,.024),.005)
            add((s*.108,mid-.104,.993),(s*.029,mid-.144,.843),(.059,.032,.026),(.011,.018,.015),.005)
            add((s*.071,mid-.133,.968),(s*.013,mid-.15,.847),(.027,.03,.021),(.011,.018,.012),.004)
            add((s*.149,mid-.09,.862),(s*.071,mid-.144,.854),(.017,.016,.011),(.022,.011,.013),.004)
            add((s*.151,mid-.072,.838),(s*.064,mid-.126,.823),(.017,.019,.016),(.021,.015,.019),.004)
            for i1 in range(3):
                zz=.69+i1*.045
                add((s*.185,mid-.044,zz-.038),(s*.121,mid-.113,zz),(.014,.022,.011),(.02,.01,.012),.003)
            for i in range(4):
                q=(-.029+i*.016)
                start=(palm[0]+q,palm[1]-.007,palm[2])
                end=(palm[0]+q-.008*s,palm[1]-.054,palm[2]-.063)
                add(start,end,.012,.009,.006)
            add((palm[0]-.025*s,palm[1]+.015,palm[2]-.006),(palm[0]-.061*s,palm[1]-.015,palm[2]-.021),.015,v=.006)
            add((s*.081,mid-.11,1.035),(s*.038,mid-.133,.874),(.043,.015,.023),(.024,.013,.034),.004)
            if who:
                add((s*.137,mid-.112,.869),(s*.06,mid-.136,.865),(.036,.019,.045),v=.002)
                add((s*.137,mid-.121,.913),(s*.063,mid-.143,.912),(.024,.012,.013),v=.002)
        line([(0,mid-.132,.582),(.006,mid-.127,.71),(.009,mid-.147,.877)],.009,.003)
        for j in range(4):sph((.006,mid-.143,.62+.075*j),(.013,.016,.013),.002)
        if not who:
            add((.0,mid-.083,1.052),(.0,mid-.143,.914),(.016,.024,.019),(.039,.027,.027),.004)
            sph((.0,mid-.105,1.021),.026,.006)
    # neck and face, angled slightly down toward the path
    add((0,mid,1.017),(0,mid-.027,1.151),.074,.064,.01)
    h=mid-.069
    sph((0,h+.017,1.232),(.098,.115,.125),.014)
    add((0,h-.01,1.219),(.012,h-.044,1.15),(.092,.089,.104),(.068,.068,.054),.009)
    sph((.007,h-.09,1.128),(.039,.037,.026),.009)
    sph((0,h+.019,1.285),(.101,.118,.09),.005)
    for i in range(8):
        x=(i-3.5)*.019
        z=1.373-abs(x)*.37
        add((x-.012,h+.079,z-.037),(x+.009,h-.031,z-.014),.017,.021,.006)
    for s in [-1,1]:
        sph((s*.096,h+.007,1.206),(.019,.026,.037),.009)
        sph((s*.044,h-.093,1.226),(.031,.017,.017),.005,subtract=True)
        add((s*.02,h-.102,1.248),(s*.066,h-.079,1.245),.012,.01,.005)
        sph((s*.044,h-.089,1.224),(.024,.013,.006),.003)
        line([(s*.017,h-.116,1.186),(s*.038,h-.104,1.161)],.005,.003)
    add((.0,h-.101,1.241),(.003,h-.124,1.188),.011,.016,.004)
    sph((0,h-.109,1.182),(.023,.017,.012),.004)
    add((-.024,h-.114,1.154),(.033,h-.112,1.157),.006,.007,.004)
    # low-amplitude roughness, kept off the eyelids and nose
    rnd=np.random.default_rng(who+235)
    grid=gaussian_filter(grid,.681)+gaussian_filter(rnd.normal(0,.0021 if who<2 else .0027,grid.shape).astype('f4'),.65)
    v,f,n,_=marching_cubes(grid,0,spacing=(spacing,)*3,allow_degenerate=False)
    v+=bounds[0];ns=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    if (n[f[:,0]]*ns).sum()<0:f=f[:,::-1]
    print(who,len(v),len(f),v.min(0),v.max(0))
    return v.astype('f4'),f.astype('i4')
def cast():
    db=np.load(ROOT/'assets/figures.npz')
    from campus import GARDEN,LAB
    for i,(x,y,ang,name,col) in enumerate([(-71.28,101.56,-88,'竺可桢坐像 · 近似',GARDEN),(18.87,165.58,162,'陈鹤琴坐像 · 近似',LAB)]):
        part(col,name)
        with local(x,y,ang,.061):
            if i:
                b(0,0,.094,1.89,1.53,.178,'stone')
                b(0,0,.217,1.72,1.39,.104,'steps')
                b(0,0,.274,1.57,1.28,.043,'stoneCap')
                b(0,.14,.434,1.28,.56,.358,'stone')
                b(0,.139,.636,1.47,.63,.135,'archstone')
            else:
                with zone(0,'湖岸石凳',.008):
                    # Paving is shared with the west bank in drops.py, top at +0.1095.
                    for t in [-.671,.668]:b(t,.115,.219,.111,.492,.366,'bridgeGranite')
                    b(0,.115,.447,1.71,.561,.111,'archstone')
            with zone(1,'铜像'):
                v=db[f'v{i}'];f=db[f'f{i}']
                v[:,2]+=.254 if i else .049
                mesh(v.tolist(),f.tolist(),'aged',True)
                h=-.112 if i else -.146
                dz=0 if i else -.202
                for s in [-1,1]:
                    pipe([(u,h-.114,z)for u,z in arc(s*.046,1.478+dz,.036,.023,n=16)],.0032,'bronze',5)
                    rod((s*.078,h-.099,1.474+dz),(s*.106,h+.013,1.481+dz),.0037,'bronze',5)
                rod((-.012,h-.113,1.48+dz),(.012,h-.113,1.48+dz),.0036,'bronze',5)
    for i,(x,y,ang,role) in enumerate([(23.616,130.98,-53,'董希文 · 画架'),(26.47,141.74,13,'钱宁 · 持帽'),(25.55,81.74,24,'冯仲云 · 石壁')],2):
        part(LAB if i!=4 else '03  仲云楼与希文楼',role+' · 位置推定')
        with local(x,y,ang,.209 if i==2 else .08):
            b(0,.02,.053,1.06,.917,.145,'stone')
            b(0,.02,.157,1.015,.862,.078,'archstone')
            v=db[f'v{i}'];f=db[f'f{i}']
            if i==2:v*=1.133
            v[:,2]+=.169
            with zone(1,'铜像'):mesh(v.tolist(),f.tolist(),'aged',True)
            if i==2:
                with local(.124,-1.117,117):
                    for s in [-1,1]:
                        rod((s*.415,-.039,.03),(s*.196,0,1.919),.036,'aged',6,caps=True)
                    rod((0,.632,.03),(0,0,1.717),.032,'aged',6)
                    b(0,0,1.329,1.382,.071,1.04,'aged')
                    b(0,-.05,.794,1.436,.11,.061,'bronze')
                    with zone(1):
                        for m in range(15):
                            X=-.588+m*.083
                            z=.98+.066*cos(m*.96)
                            b(X,-.043,z+.113,.066,.017,.226,'bronze')
                            ell(X,-.046,z+.258,.026,.021,.042,'bronze',7,5)
                        for t in [-1,1]:
                            b(t*.68,-.05,1.24,.031,.032,.873,'bronze')
                            b(0,-.044,1.244+t*.428,1.39,.038,.025,'bronze')
                ell(-.21,-.34,1.264,.211,.173,.029,'bronze',13,5)
                rod((.23,-.176,1.035),(.176,-.594,1.012),.009,'bronze',6)
            if i==3:
                ell(-.071,-.292,1.239,.203,.042,.196,'bronze')
                ell(-.071,-.316,1.239,.15,.111,.133,'aged')
                rock(.141,.706,1.056,.771,.26,1.19,'archstone',21,.09,11,7)
            if i==4:
                b(-.2,.61,1.129,1.91,.235,2.281,'archstone')
                for u in range(4):b(.35+.379*u,.61,1.69,.397,.281,3.68-.234*u,'stone')
                b(.813,.431,1.632,.925,.17,.63,'aged')
                b(-.62,.436,1.615,.986,.11,.697,'aged')
if __name__=='__main__':
    data={}
    for j in range(5):data['v'+str(j)],data['f'+str(j)]=bake(j)
    np.savez_compressed(ROOT/'assets/figures.npz',**data)
