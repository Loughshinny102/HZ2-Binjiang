"""South-east reading rooms and the flanking brick bays on the bell court.
Map-aligned rear rooms, rounded southern stair and stepped brick returns studied
from school images SC31, SC36 and SC37. Construction details are estimates.
"""
from architecture import *
LAB='04  钱宁楼与达夫图书馆'
def shifted_portico():
    from memorabilia import library_door
    # Fit the existing modular library doors into the revised stepped envelope.
    startL=len(LABELS);startP=len(PLANTS);prev={key:len(row[0]) for key,row in GROUPS.items()}
    library_door()
    h=.872
    def act(x,y,z):return -13.89+(x+13.89)*h,y-1.59,z if z<1.241 else 1.24+(z-1.24)*.968
    for key,(v,f,m,s) in GROUPS.items():
        off=prev.get(key,0)
        if len(v)>off:v[off:]=[act(*p) for p in v[off:]]
    for a in LABELS[startL:]:
        a[1:4]=act(*a[1:4])
        a[5]*=h;a[6]*=.968
    for a in PLANTS[startP:]:
        a[1:4]=act(*a[1:4])
        a[5]*=h
    for x in [-11.51,-9.78,-6.437,-4.93,-.384]:
        q=.32 if x>-.5 else .227
        cyl(x,131.12,1.232,1.56,q,'aged',12,q+.04)
        plant('palm',x,131.12,.85 if q<.32 else 1.43,1.17,1.52,seed=round(78551+x*71),angle=x*1.67)
def rooms():
    part(LAB,'达夫图书馆 · 书库与阅览楼',bevel=.018)
    block(-1.12,151.37,20.58,17.72,4,4.207,'brick',None,'long','slim',False,.52,'flat',6)
    # Stepped upper floor recessed from the east parapet.
    b(-1.11,151.44,18.18,19.97,16.84,.88,'brick')
    b(.71,143.02,9.24,14.15,5.61,18.131,'brick')
    b(.71,143.02,18.46,14.47,5.93,.28,'limestone')
    b(-2.817,140.82,8.64,15.19,3.18,16.75,'brick')
    b(-2.817,140.82,17.113,15.53,3.5,.28,'stoneCap')
    b(11.38,149.91,6.7,10.34,16.75,13.36,'brick')
    b(11.38,149.91,13.41,10.82,17.13,.23,'limestone')
    with local(11.43,158.35,180):
        for j in range(3):
            for x in (-3.37,.0,3.37):win(x,.0,1.38+4.13*j,2.86,2.34,4,'glass2','teal')
    with local(16.389,144.876,90):win(0,-.14,9.03,4.69,2.078,5,'glassTint','frame')
    b(-1.11,151.44,18.76,20.26,17.16,.33,'limestone')
    hip(-1.11,151.44,20.11,17.06,18.92,1.25,'roof',8.78)
    b(-1.04,151.19,20.17,10.38,6.18,1.35,'plaster')
    b(-1.04,151.19,20.91,10.59,6.32,.19,'limestone')
    shifted_portico()
    part(LAB,'达夫图书馆 · 弧面楼梯间',bevel=.009)
    # South-east quadrant of the stair drum. The other three sides abut rooms.
    X,Y,R,H=1.31,137.11,5.196,19.58
    def curve(rad,outer=.0):
        return Polygon([(X-.77,Y+4.16+outer),(X-.77,Y-rad)]+arc(X,Y,rad,rad,-90,0,58)+[(X+rad,Y+4.16+outer)])
    P(curve(R),'brickP',.084,H-.942)
    P(curve(R+.059),'stone',.04,.942)
    z=H-.91
    for mat,a,t in [('limestone',.057,.19),('joint',.073,.032),('limestone',.108,.272),('slate',.127,.063),('limestone',.191,.292),('stoneCap',.29,.086)]:
        P(curve(R+a,.09),mat,z,t);z+=t
    P(curve(R-.064),'flat',z,.018)
    # Narrow window visible on the cylindrical return and a dark coping.
    with local(1.627,131.943,5.3):
        for i in range(4):
            win(.0,0,2.146+i*4.11,.482,2.349,1,'glassTint','frame',True,.71,.084,.036)
    with local(6.102,134.818,70.76):
        b(.62,-.048,17.57,1.338,.096,1.297,'blueWall')
        label('5',.508,-.099,17.48,.633,.886,'white','num',.018)
        label('号楼',1.022,-.105,17.183,.313,.14,'white','hei',.012)
    part(LAB,'达夫图书馆 · 退台阅览室',bevel=.015)
    def return_wing(x1,x2,y1,y2,ht):
        a=(x2+x1)/2;b1=(y1+y2)/2
        dx=x2-x1;dy=y2-y1
        b(a,b1,(ht-.68)/2,dx,dy,ht-.68,'brick')
        b(a,b1,.55,dx+.11,dy+.11,.912,'stone')
        b(a,b1,1.02,dx+.163,dy+.168,.118,'brickL')
        z=ht-.842
        for m,e,h in [('limestone',.061,.217),('joint',.075,.036),('limestone',.119,.346),('stoneCap',.173,.12),('slate',.195,.122)]:
            b(a,b1,z+h/2,dx+e*2,dy+e*2,h,m);z+=h
        b(a,b1,z+.012,dx-.24,dy-.24,.021,'flat')
    return_wing(5.36,13.26,134.98,141.15,13.274)
    return_wing(11.81,16.38,141.05,149.03,13.407)
    # A small glazed corner to the right of the bamboo.
    with local(13.29,139.03,90):
        win(0,0,10.137,1.337,.725,2,'glassTint','frame',False,0,.083,.051)
    with local(6.97,134.936):
        win(0,0,1.248,1.214,3.68,2,'glass2','frame',True,.62,.116,.064)
        win(0,0,10.481,1.67,.472,3,'glassTint','frame',False,0,.1,.05)
    with local(16.396,144.69,90):
        win(.0,0,8.57,4.31,2.63,6,'glass3','teal',False,.8)
    for xx,yy,rr,ht in [(13.63,147.02,5.57,12.45),(4.01,157.18,4.855,15.83)]:
        cyl(xx,yy,.16,ht,rr,'brick',52)
        cyl(xx,yy,.05,.99,rr+.065,'stone',52)
        for dh,w,m in [(0,.13,'limestone'),(.154,.23,'stoneCap'),(.401,.27,'joint'),(.489,.293,'limestone')]:
            cyl(xx,yy,ht+dh,ht+dh+.239,rr+w,m,54)
    # South-facing steps wrap east into the bell court.
    part(LAB,'达夫图书馆 · 台阶与石材收边',bevel=.006)
    B(-18.55,-1.18,129.00,131.23,.055,1.236,'steps')
    B(-2.84,9.78,129.,135.41,.051,1.235,'steps')
    for i in range(9):
        x=3.67-.534*i;y=125.43+.397*i
        h=.09+.1275*(i+1)
        B(x-.54,x,113.66,y+.4,.079,h,'steps')
        B(x,9.53,y,y+.4,.079,h,'steps')
        with zone(1):
            B(x-.051,x+.014,113.66,y,h-.048,h+.008,'stoneCap')
            B(x,9.53,y-.013,y+.039,h-.048,h+.008,'stoneCap')
            B(x-.049,x+.006,113.66,y,h-.064,h-.045,'joint')
            B(x,9.53,y-.007,y+.039,h-.064,h-.045,'joint')
    # Light granite cheek separating the two perpendicular flights.
    for y0 in np.arange(113.78,127.77,1.153):
        b(-.969,y0+.574,.731,.412,1.143,1.29,'stone')
        b(-.969,y0+.574,1.387,.468,1.147,.072,'limestone')
        b(-.969,y0+.574,1.437,.47,1.144,.029,'stoneCap')
    for x in (4.34,5.34,6.36,7.37):
        plant('boxwood',x,116.981,.754,1.268,.205,seed=12236+int(x*12),angle=2.7*x)
    # Finish the lower wedge between the angled paving and the western set of steps.
    B(-17.97,-.827,127.37,129.01,.091,1.233,'steps')
    for i in range(8):
        B(-13.91,-.888,124.551+.354*i,124.912+.354*i,.071,.226+.1437*i,'steps')
        B(-13.91,-.888,124.538+.354*i,124.602+.354*i,.186+.1437*i,.23+.1437*i,'stoneCap')
def bell_court():
    # Managed as one module: ornaments, lettering and links retain their proportions.
    from campus import bell
    X,Y,H=28.09,122.916,.903
    top=.291
    startL=len(LABELS);startP=len(PLANTS);prev={key:len(row[0]) for key,row in GROUPS.items()}
    bell()
    def adjust(x,y,z,lift=0.):
        return (X+(x-22.61)*H,Y+(y-122.09)*H,top+(z-.301)*H+lift)
    for key,(v,f,m,s) in GROUPS.items():
        off=prev.get(key,0)
        extra=.136 if '青铜钟体' in key[1] else 0.
        if len(v)>off:v[off:]=[adjust(*p,extra) for p in v[off:]]
    for a in LABELS[startL:]:
        a[1:4]=adjust(*a[1:4],.136)
        a[5]*=H;a[6]*=H
    for a in PLANTS[startP:]:
        a[1:4]=adjust(*a[1:4])
        a[4]*=.662;a[5]*=.802
        a[0]='bellflowers'
    part(LAB,'赤子之钟 · 青石分缝',1)
    for i in range(48):
        a=i*tau/48
        rod((X+3.734*cos(a),Y+3.734*sin(a),.295),(X+4.448*cos(a),Y+4.448*sin(a),.295),.004,'joint',5)
        rod((X+4.455*cos(a),Y+4.455*sin(a),.104),(X+4.455*cos(a),Y+4.455*sin(a),.273),.005,'joint',5)
    part(LAB,'赤子广场 · 花海')
    g=Polygon([(32.44,117.03),(33.62,115.55),(42.05,113.63),(47.76,114.63),(47.49,119.21),(40.06,119.79),(34.04,119.15)])
    g=g.buffer(.611,quad_segs=8)
    P(g,'stone',-.01,.182)
    P(g.buffer(-.103),'grass',.172,.018)
    rng=rand.Random(9165)
    for y in np.arange(114.1,120.7,.587):
        for x in np.arange(32.4,47.9,.63):
            if g.buffer(-.312).contains(Point(x,y)):
                plant('tulip',x+rng.uniform(-.041,.041),y+rng.uniform(-.054,.054),rng.uniform(.377,.564),rng.uniform(.76,.96),.187,seed=rng.randrange(1<<20),angle=rng.uniform(0,tau))
    for x,y in [(35.41,119.92),(41.71,120.15),(35.56,125.92)]:
        b(x,y,.335,.196,.213,.48,'teal')
        cyl(x,y,.487,.55,.111,'light',12)
        b(x,y,.55,.213,.216,.07,'gun')
