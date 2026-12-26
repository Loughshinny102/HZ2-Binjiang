"""The laboratory wing facing the garden. Paired upper windows and the
transoms over the wide and split bays are laid out from garden-fit.json.
The hidden northern windows, masonry returns and roof court are inferred.
"""
from architecture import *
from campus import LAB
def study():
    from jade import d
    x0,y0=-77.91+d[39],131.498+d[40]
    first,bay,gap,ww,z5,wh,z4,wd,zt,floor,wing=d[22:33]
    part(LAB,'钱宁楼 · 碎心湖立面',bevel=.011)
    w=57.65;dep=20.46;upper=z5+1.021
    front=first+5*bay+gap+ww+.47
    with local(x0,y0,-.39):
        B(.0,w,.0,dep,.07,upper,'brick')
        B(-.08,w+.08,-.05,dep+.07,.021,.68,'stone')
        # Side link between the old music building end and the laboratory.
        with local(-3.18,8.83,0):
            block(0,0,6.43,22.17,4,4.055,'brick','plain','plain',True,False,.48,'flat',1)
            for k in range(3):
                win(-1.81,-11.142,5.3+4.03*k,1.15,2.28,2,'glassTint','frame',True)
        for k in range(6):
            a=first+k*bay
            for j in (0,1):
                x=a+ww*.5+gap*j
                win(x,0,z5-wh,ww,wh,3,'glass' if k%2 else 'glass2','frame',True,.71,.148,.067,False,True)
            if k in (1,2,3,4):
                x=a+(gap+ww)*.5+(.611 if k==1 else (-1.11 if k in (3,4) else 1.032))
                ac(x,0,z5-wh-.422,1.015 if k!=1 else 1.161,True)
            for i in range(4):
                lift=(3-i)*floor
                z=z4-wd-lift
                if i==0 and k in [1,3,5]:
                    doubleDoor(a+(gap+ww)*.5,-.022,.367,3.68,3.18,4)
                    steps(a+(gap+ww)*.5,-1.16,4.11,.012,.361,3,1.28)
                    continue
                if 2<=k<=3:
                    for j in (0,1):
                        x=a+ww*.5+gap*j
                        win(x,0,z,ww,zt-z4+wd,3,'glass2' if (i+j+k)%2 else 'glass','frame',True,.668,.167,.058,False,True)
                        b(x,-.045,z-.844,ww+.056,.112,1.574,'plaster')
                        if i and j==k-2:ac(x,0,z-.611,1.129,True)
                    b(a+ww+.5*(gap-ww),-.117,zt-lift-.972,gap-ww-.043,.316,3.832,'brickP')
                    if i:
                        for dh in [0,.706]:ac(a-.507,-.042,z+.293+dh,.976)
                else:
                    wt=gap+ww
                    win(a+wt*.5,0,z,wt,wd,6,'glass' if (i+k)%3 else 'glass2','frame',True,.0,.147,.072,False,True)
                    for j in range(2):
                        x=a+ww*.5+j*gap
                        win(x,0,zt-lift-.675,ww,.675,2,'glass2','frame',False,.0,.109,.057)
                    b(a+wt*.5,-.069,z-.423,wt,.141,.745,'limestone')
                    for j in [0.,wt]:
                        b(a+j,-.123,z+.678,.067,.183,wd+.25,'offwhite')
                    if i:
                        ac(a-.601,-.016,z+wd*.54,.913)
                        if (k+i)%2==0:
                            for j in range(2):ac(a+.44,0,z-.509+j*.666,.896)
                        elif k!=1:ac(a+wt-.59,-.09,z-.362,1.18,True)
            if k<5:
                b(a+gap+ww+.61,-.049,8.71,.127,.174,16.41,'brickD')
        for i in range(4):win(2.665,0,zt-.659-(3-i)*floor,1.39,.659,2,'glass2','frame',True,.0,.131,.062)
        for k in range(4):
            a=front+1.97+4.32*k
            for i in range(5):
                z=1.426+3.958*i
                win(a,0,z,3.033,2.34,4,'glass','frame',True,.68,.139,.066,False,True)
        # North side, stairs, and two short return walls.
        with local(w,dep,180):
            for k in range(13):
                x=(k+.5)*w/13
                for i in range(5):
                    z=.612+i*4.03
                    if i==0 and k in [1,7,10]:
                        doubleDoor(x,0,.48,3.2,3.1,4)
                        steps(x,-1.51,3.86,.02,.475,3,1.59)
                    else:
                        win(x,0,z+.897,3.312,2.267,4,'glass' if k%3 else 'glass2',curtains=True)
                        if k%2==1 and i:ac(x-1.96,0,z+.425,.878)
            corn(w*.5,0,upper-.85,w+.39,.32,h=.944)
        with local(0,dep,-90):
            fac(dep-.14,4.115,5,5,.45,typ='plain')
        with local(w,0,90):
            fac(dep-.14,4.115,5,5,.45,typ='plain')
        corn(w*.5,0,upper-.842,w+.412,.289,h=.878)
        flat(w*.5,dep*.5,w+.031,dep,upper,'stone',.22)
        # Sloping tiled eave over the white face band.
        for k in range(2):
            with local(w*.5,dep if k else 0,180 if k else 0):
                W=w*.5+.216
                q=.0 if k==0 else -.109
                Q((-W,-.355,upper+.021),(W,-.355,upper+.021),(W,2.895,upper+1.935+q),(-W,2.895,upper+1.935+q),'roof')
                b(0,-.32,upper+.06,w+.476,.29,.118,'roofedge')
                b(0,2.91,upper+1.872+q,w+.511,.323,.173,'roofedge')
                b(0,2.94,upper+.894,w+.357,.12,1.874+q,'stone')
                for xx in (-W,W):
                    tri((xx,-.355,upper+.021),(xx,2.895,upper+1.935+q),(xx,2.895,upper+.01),'roof')
                with zone(1,'屋面瓦楞'):
                    for x in np.arange(-W,W,.146):
                        rod((x,-.373,upper+.034),(x,2.884,upper+1.95+q),.021,'roofedge',5)
                    for j in range(1,13):
                        u=j/13
                        b(0,-.355+3.25*u,upper+.021+(1.914+q)*u,w+.463,.058,.036,'roofedge')
        for x in (9.73,35.41,51.08):
            b(x,12.57,upper+1.045,5.237,6.82,2.43,'brick')
            b(x,12.57,upper+2.284,5.651,7.174,.246,'stoneCap')
            for j in (-1,1):win(x+j*1.245,9.11,upper+.841,1.53,.945,2,'glass2','teal')
        # Short perpendicular west-facing wall in the right side of SC29.
        with local(front,0.,-90.):
            part(LAB,'钱宁楼 · 花园东翼',bevel=.012)
            B(-.03,21.28,0.,14.39,.0,wing-.2,'brickP')
            B(.0,21.41,-.086,14.47,.0,.86,'stone')
            for i in range(4):
                for k in range(5):
                    x=2.176+k*4.206;z=1.792+i*4.013
                    win(x,-.015,z,3.153,2.491,5,'glass' if k<4 else 'glassTint','frame',True,.74,.114,.06,False,True)
                    if i in (1,2):
                        b(x,-.112,z+.751,3.264,.079,.067,'teal')
                        b(x,-.11,z+.433,3.266,.066,.057,'teal')
            corn(10.56,0,wing-.882,21.67,.257,h=.882)
            b(10.58,7.14,wing-.152,21.5,14.57,.322,'flat')
            B(21.21,21.43,-.179,14.48,wing-.87,wing,'limestone')
