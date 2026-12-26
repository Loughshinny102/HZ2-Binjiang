"""An original relief of runners and ball games for the perforated metal facing
visible on the 2024-03-29 grandstand photo. Simplified outlines and rhythms."""
from architecture import *
def relief(first,last,face,foot,head):
    from sports import COURTS
    part(COURTS,'司令台 · 铝板运动浮雕')
    def athlete(x0,z0,k,h,sign=1):
        # Coordinates measure local outline in metres. Construction in mirrored
        # display space keeps left/right variation without changing face normals.
        def marker(p):return (x0+p[0]*h*sign,face-.059,z0+p[1]*h)
        def segment2(a,b,r,R=None):
            az=atan2(b[1]-a[1],b[0]-a[0])
            m=R if R!=None else r
            coords=[(a[0]-r*sin(az),a[1]+r*cos(az)),(a[0]+r*sin(az),a[1]-r*cos(az)),
                   (b[0]+m*sin(az),b[1]-m*cos(az)),(b[0]-m*sin(az),b[1]+m*cos(az))]
            if sign<0:coords.reverse()
            Q(*[marker(p)for p in coords],'frieze')
        def circle(p,r):
            u,v=p
            for i in range(12):
                a=i*pi/6;b=(i+1)*pi/6
                tri(marker(p),marker((u+r*cos(a),v+r*sin(a))),marker((u+r*cos(b),v+r*sin(b))),'frieze')
        def limb(ps,rr):
            for i,(a,b)in enumerate(pairwise(ps)):segment2(a,b,rr[i],rr[i+1])
            for a,t in zip(ps,rr):circle(a,t)
        xc=.095 if k!=2 else .014
        limb([(.0,.498),(.037,.653),(xc,.766),(xc+.017,.847)],[.077,.064,.102,.04])
        circle((xc+.036,.922),.073)
        if k==0:
            lines=[[(xc,.787),(-.133,.683),(-.236,.544)],[(xc,.778),(.224,.634),(.383,.748)],
                [(0,.49),(.248,.434),(.192,.215),(.29,.183)],[(0,.504),(-.182,.268),(-.376,.097),(-.372,.021)]]
        elif k==1:
            lines=[[(xc,.787),(-.124,.659),(-.228,.743)],[(xc,.775),(.256,.844),(.34,1.069)],
                [(.0,.514),(.072,.274),(.049,.046),(.134,.021)],[(0,.482),(-.144,.205),(-.301,.262),(-.327,.161)]]
            circle((.377,1.168),.087)
        elif k==2:
            lines=[[(xc,.751),(-.101,.911),(-.158,1.091)],[(xc,.752),(.164,.941),(.028,1.100)],
                [(.0,.489),(.126,.264),(.17,.035),(.24,.0)],[(0,.495),(-.078,.238),(-.249,.162),(-.238,.086)]]
            circle((-.262,1.189),.084)
        else:
            lines=[[(xc,.746),(-.13,.809),(-.285,.858)],[(xc,.753),(.29,.813),(.403,.759)],
                [(.0,.482),(.253,.428),(.459,.531),(.537,.541)],[(0,.494),(-.085,.233),(-.087,.033),(.008,.024)]]
            circle((.664,.597),.097)
        for path in lines[:2]:limb(path,[.039,.031,.023])
        for path in lines[2:]:limb(path,[.067,.049,.025,.022])
    for s in [-1,1]:
        parts=20
        pitch=(last-first)/parts
        h=head-foot
        for i in range(parts):
            x=s*(first+(i+.5)*pitch)
            b(x,face+.133,(head+foot)/2,pitch-.014,.262,h,'punched')
            b(x-s*pitch*.5,face-.009,(head+foot)/2,.025,.037,h,'silver')
            for v in [.469,.483]:
                b(x,face-.018,foot+v*h,pitch-.011,.045,.017,'frieze')
        b(s*(first+last)*.5,face-.018,foot+.004,last-first,.084,.061,'stoneCap')
        for k in range(10):
            x=s*(first+(.5+k)*(last-first)/10.)
            a=((4-k) if s<0 else (k+2))%4
            athlete(x,foot+h*(.123+.052*sin(k*2.52)),a,h*(.611 if a in [1,2] else .704),1 if k%3==0 else -s)
        # Two subtle continuous sweeps engraved across the perforated panels.
        for j in range(2):
            ps=[(s*u,face-.031,foot+h*(.488+.349*cos(.428*u+1.297*j)+.025*j)) for u in np.linspace(first+.012,last-.012,144)]
            for (a,y,z),(a1,Y,z1) in pairwise(ps):
                pts=[(a,y,z),(a1,Y,z1),(a1,Y,z1+.029),(a,y,z+.029)]
                if s<0:pts.reverse()
                Q(*pts,'frieze')
