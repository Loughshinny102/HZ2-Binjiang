"""Teaching tower roof. Aerial grouping and empty western deck from 46373557.
Frames and stands informed by the two project photos on p.13 of the supplier's
May 2021 presentation. Pitch, duct runs, module divisions and counts are
representative, not an as-built electrical layout or an installed-power survey.
"""
from geom import *
DECK = 47.18
# lower-left corner, columns, pairs of portrait modules, same-table row pitch, module spacing, tilt
# The two dark banks share one alignment. The bluer centre group is separate.
BANKS = (
    ('东侧南组', 9.63, -9.31, 15, 2, 4.34, 1.029, 8.8, 'solar'),
    ('东侧北组', 9.63,   .52, 15, 2, 4.34, 1.029, 8.8, 'solar'),
    ('中部蓝色板组', -3.51, -5.677, 9, 2, 4.184, 1.02, 6.8, 'blueWall'))
RISERS=((-11.05,8.40,8.54,4.083,50.774),(-7.71,-.82,5.38,4.13,50.535))
STEP=1.941
def field_limits(row):
    name,x,y,n,count,step,px,tilt,m=row
    return x,y,x+px*n,y+(count-1)*step+2*STEP
def module_field(row):
    title,x,y,n,rows,py,px,deg,colour=row
    slope=tan(radians(deg))
    # Medium-wide anodized rails. The glazing projects slightly above the frame.
    for r in range(rows):
        y0=y+py*r
        def Z(t):return DECK+.842+t*slope
        def pt(x0,t,off=0):return x0, y0+t, Z(t)+off
        def quad(X,X1,Y,Y1,off,mat):
            Q(pt(X,Y,off),pt(X1,Y,off),pt(X1,Y1,off),pt(X,Y1,off),mat)
        def plate(X,X1,Y,Y1,z,h,m):
            mesh([pt(a,v,z+b) for b in (-h,0) for a,v in ((X,Y),(X1,Y),(X1,Y1),(X,Y1))],BOXF,m)
        for k in range(n):
            lo=x+k*px; hi=lo+px
            for j in range(2):
                a=j*STEP;c=a+STEP
                plate(lo+.006,hi-.006,a+.006,c-.006,0,.052,'silver')
                quad(lo+.028,hi-.028,a+.026,c-.026,.0032,colour)
                with zone(1):
                    # Inlaid cell boundaries, with a slightly heavier centre line.
                    for u in range(1,6):
                        xx=lo+.029+(px-.058)*u/6
                        quad(xx-.0029,xx+.0029,a+.029,c-.029,.0056,'zinc')
                    for u in range(1,12):
                        yy=a+.029+(STEP-.058)*u/12
                        w=.0048 if u==6 else .0026
                        quad(lo+.029,hi-.029,yy-w,yy+w,.0068,'roofblue' if colour=='solar' else 'silver')
            if k%2==0:
                mid=lo+px*(1. if k+1<n else .52)
                plate(mid-.037,mid+.037,.021,2*STEP-.024,-.122,.071,'gun')
                for v,side in ((.464,1),(2*STEP-.464,-1)):
                    b(mid,y0+v,DECK+.082,.497,.448,.166,'concrete')
                    b(mid,y0+v,DECK+.18,.26,.245,.038,'silver')
                    B(mid-.041,mid+.041,y0+v-.037,y0+v+.037,DECK+.176,Z(v)-.174,'zinc')
                    with zone(1):
                        rod((mid,y0+v,DECK+.251),pt(mid,v+.897*side,-.161),.027,'silver',6)
                        for i in (-1,1):cyl(mid+i*.093,y0+v,DECK+.198,DECK+.223,.014,'gun',6)
        for v in (.464,STEP-.448,STEP+.448,2*STEP-.464):
            plate(x+.043,x+px*n-.043,v-.032,v+.032,-.052,.073,'zinc')
def hut(x,y,w,d,top):
    b(x,y,(DECK+top-.204)/2,w,d,top-.204-DECK+.006,'limestone')
    b(x,y,DECK+.122,w+.092,d+.093,.246,'concrete')
    b(x,y,top-.147,w+.251,d+.251,.157,'stoneCap')
    b(x,y,top-.061,w+.344,d+.344,.122,'zinc')
    b(x,y,top+.009,w-.11,d-.081,.021,'flat')
    for s in (-1,1):
        with local(x+s*(w*.5+.021),y,90*s):
            b(0,0,DECK+1.94,1.817,.049,.944,'gun')
            with zone(1):
                for k in range(8):b(0,-.067,DECK+1.51+k*.119,1.728,.118,.039,'zinc')
    for a in (-.28,.286):
        b(x+a*w,y-d*.5-.034,DECK+1.90,1.273,.073,.96,'stoneCap')
        b(x+a*w,y-d*.5-.079,DECK+1.90,1.097,.026,.788,'louver')
        with zone(1):
            for j in range(6):b(x+a*w,y-d*.5-.114,DECK+1.59+j*.122,1.094,.072,.04,'gun')
def condensers(x,y,n,angle=0):
    with local(x,y,angle):
        d=1.21*n
        b(d/2,0,DECK+.131,d+.13,1.351,.266,'concrete')
        for x in np.arange(n)*1.21+.59:
            b(x,0,DECK+.913,1.112,1.236,1.31,'ac')
            b(x,0,DECK+1.598,1.16,1.273,.078,'stoneCap')
            cyl(x,0,DECK+1.634,DECK+1.652,.465,'darkmetal',16)
            cyl(x,0,DECK+1.647,DECK+1.664,.114,'silver',10)
            with zone(1):
                for angle in range(0,180,45):
                    with local(x,0,angle):b(0,0,DECK+1.664,.899,.025,.023,'silver')
                for s in (-1,1):
                    b(x,s*.624,DECK+.931,.963,.03,1.044,'louver')
                    for i in range(8):b(x,s*.642,DECK+.48+i*.13,.954,.038,.033,'silver')
def pipe_run(xs,z=DECK+.462,r=.131):
    for (x,y),(X,Y) in pairwise(xs):
        with segment((x,y),(X,Y)):
            d=hypot(x-X,y-Y)
            rod((-.023,0,z),(d+.023,0,z),r,'ac',10,caps=True)
            with zone(1):
                for m in range(ceil(d/2.49)):
                    u=d*(m+.5)/ceil(d/2.49)
                    rod((u-.041,0,z),(u+.041,0,z),r+.017,'silver',10,caps=True)
                    B(u-.069,u+.069,-.081,.081,DECK,z-r*.72,'zinc')
    for a,b0 in xs:
        cyl(a,b0,z-r,z+r,r+.009,'ac',10)
def plant_room():
    # Three groups with the same keys as the old room and screens, no generic flat() kit.
    with zone(0,'屋面设备',.004):
        for p in RISERS:hut(*p)
        condensers(-22.89,9.841,5)
        condensers(-4.982,9.843,6)
        condensers(-3.177,4.296,6)
        condensers(-4.465,-9.52,9)
        condensers(-14.675,-9.29,4)
        condensers(-10.06,-5.436,4)
        condensers(10.81,10.276,6)
        for row in BANKS:module_field(row)
        # Pale pipework, short bends and pipe shoes on open maintenance strips.
        for n in (0.,.432):
            pipe_run([(-10.352,.584+n),(-13.938-n,.584+n),(-13.938-n,-4.627-n),(-10.56,-4.627-n)])
            pipe_run([(-9.41+n,6.44),(-9.41+n,4.62+n),(-4.14+n,4.62+n),(-4.14+n,3.36)])
            pipe_run([(-5.14,-2.1+n),(-4.753+n,-2.1+n),(-4.753+n,-7.81+n),(7.685+n,-7.81+n),(7.685+n,8.78+n),(9.37,8.78+n)])
        for s in (-1,1):
            x=4.142+s*.683
            b(x,8.83,DECK+.098,1.31,2.172,.201,'concrete')
            cyl(x,8.83,DECK+.185,DECK+1.77,.538,'zinc',14)
            cyl(x,8.83,DECK+1.77,DECK+1.93,.58,'ac',14,.499)
            cyl(x,8.83,DECK+1.93,DECK+1.97,.172,'gun',10)
        for x,y in [(25.56,9.83),(-23,-10)]:
            b(x,y,DECK+.178,.48,.48,.359,'concrete')
            cyl(x,y,DECK+.34,50.29,.044,'gun',8)
            cyl(x,y,50.29,50.80,.022,'silver',8,.0044)

