"""Southeast courts after a projective check against the public aerial and
the contractor photograph. The western walkway and the northwest transfer
between the running track and the courts are visible on both views.
"""
from architecture import *
from fit_court import placement,adopted
def courts_se():
    from sports import fence,hoop,court,TRACK
    X,Y,A=placement;w,d,east,inner,sy,ny,width,length,xx,yy,hy,hw=adopted
    part(TRACK,'东南角排球与小球场')
    with local(X,Y,A):
        B(.0,w,.0,d,.02,.147,'courtR')
        B(-.187,w+.103,-.115,d+.147,.012,.124,'stone')
        # Observe the four 9x18 m courts separated by a red cross aisle.
        for x in [inner,east]:
            for y in [sy,ny]:
                slab(x,y,.155,width+.062,length+.072,'court')
                ribbon([(x-4.5,y-9),(x+4.5,y-9),(x+4.5,y+9),(x-4.5,y+9)],.062,.16,'white',True)
                for a in [-3.,0.,3.]:ln(x-4.49,y+a,x+4.49,y+a,.062,.161,'white')
                for s in (-1,1):
                    dx=s*5.048
                    cyl(x+dx,y,.15,2.661,.056,'sportgreen',10)
                    cyl(x+dx,y,.147,.205,.101,'gun',10)
                    cyl(x+dx,y,2.404,2.633,.059,'white',10)
                    cyl(x+dx,y,2.626,2.684,.065,'silver',10,.04)
                    rod((x+4.828*s,y,1.59),(x+4.828*s,y,3.469),.014,'white',6)
                    for n in range(4):cyl(x+4.828*s,y,2.713+n*.2,2.817+n*.2,.015,'orange',6)
                def band(dx,z):return (x+dx,y,z-.056*(1-(dx/5.05)**2))
                curve=np.linspace(-5.046,5.046,13)
                pipe([band(dx,2.568)for dx in curve],.024,'white',6)
                pipe([band(dx,1.572)for dx in curve],.013,'white',5)
                with zone(1):
                    for z in np.arange(1.661,2.531,.098):pipe([band(dx,z)for dx in curve],.0056,'darkmetal',4)
                    for u in np.arange(-4.835,4.857,.10):
                        rod(band(u,1.572),band(u,2.572),.005,'darkmetal',4)
        # Basketball court and a separate red practice area. In the photo the
        # pavement is weathered, with additional yellow lines on the north half.
        court(xx,yy)
        ribbon(arc(xx,yy,1.826),.067,.171,'white')
        for i in range(48):
            a=i*tau/48
            tri((xx,yy,.162),(xx+1.781*cos(a),yy+1.781*sin(a),.162),
                (xx+1.781*cos(a+tau/48),yy+1.781*sin(a+tau/48),.162),'courtR')
        for x,y in [(xx-7.5,yy+10.11),(xx+7.5,yy-9.78)]:
            direction=1 if x<xx else -1
            ln(x,y,x+direction*2.98,y,.071,.174,'yellow')
            ln(x+direction*2.98,y,x+direction*2.98,y+direction*2.62,.07,.174,'yellow')
        with local(xx,hy,0):
            hoop(0.,0.,0.)
            ln(-hw/2,0,hw/2,0,.061,.164,'white')
            for s in [-1.,1.]:
                ln(s*hw*.5,0.,s*hw*.5,8.354,.068,.164,'white')
                ln(s*2.45,0,s*2.45,5.81,.059,.164,'white')
            ln(-hw*.5,8.354,hw*.5,8.354,.053,.166,'white')
            ln(-2.45,5.81,2.45,5.81,.067,.164,'white')
            ribbon(arc(0,5.81,1.812),.061,.166,'white')
            ribbon(arc(0,1.56,6.76,6.76,10,170),.062,.167,'white')
        hoop(2.245,33.764,-90.)
        ribbon([(xx-hw*.5-.68,33.272),(xx-1.38,33.272),(xx-1.38,37.741),(xx-hw*.5-.68,37.741)],.051,.171,'yellow',True)
        # Tall blue rebound wall, open at the northwest corner.
        b(w*.5,d+.007,1.991,w+.132,.208,3.89,'seaWall')
        b(w*.5,d+.007,3.957,w+.22,.304,.086,'silver')
        for i in np.linspace(.028,w-.028,17):
            b(i,d+.135,2.061,.124,.161,3.766,'gun')
            b(i,d-.106,2.135,.054,.018,3.594,'blueLite')
        for i in range(4):
            b(w*.5,d-.113,1.443+i*.329,w-.042,.021,.031,'ruleWall')
        fence([(0,d-2.589),(0.,0.),(w,0.),(w,d)],3.833,2.91)
        for x,y in [(0,d-2.59),(.0,d)]:
            cyl(x,y,.095,3.975,.062,'sportgreen',9)
        # Blue fencing stops short of the running track. Lay a flush concrete tie-in.
        P([(-.019,d+.157),(-1.384,d+.139),(-2.659,d-5.01),(-4.474,d-10.697),(-6.979,d-16.3),(-5.961,d-16.863),(-3.044,d-10.87),(-.019,d-3.975)],'stone',-.006,.069,'stone')
        P([(-.011,d-2.56),(-1.732,d-2.532),(-1.417,d+.08),(-.011,d+.22)],'stoneCap',-.006,.076,'stoneCap')
        for y0 in [5.6,20.36,31.71]:
            plant('cam2',-1.785,y0,8.286 if y0<8 else 6.339,5.883,.07,6702+round(46*y0),y0)

