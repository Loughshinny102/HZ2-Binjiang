"""Exterior of the swimming hall, adjacent residence and the open forecourt.
Two ends of the curved roof and the south bays are keyed to the fitted dimensions.
Fenestration on the hidden north wall is inferred from the exposed sides."""
from architecture import *
from sports import GYM
from fit_north import built
def northpair():
    _,_,_,_,_,_,_,px,py,pw,pd,ph,rise,fx,fy,fw,fd,fh,_,_=built
    rd=rand.Random(618)
    part(GYM,'游泳馆 · 南侧四跨深窗',bevel=.015)
    half=pw*.5;bay=.133*pw
    with local(px,py,0.):
        # Keep an open, deep notch under the south-east return rather than
        # boxing in the unroofed forecourt next to building 12.
        B(-half,half-3.91,1.297,pd-1.166,.132,ph,'brick')
        B(half-3.91,half,9.936,pd-1.166,.132,ph,'brick')
        B(half-3.91,half,1.297,9.936,ph-1.975,ph,'brick')
        B(-half-.04,half+.04,.0,pd,.0,.772,'slate')
        for end in [0.,180.]:
            with local(0,pd if end else 0,end):
                B(-half,-2*bay,.0,1.32,.72,ph,'brick')
                B(2*bay,half-(0 if end else 1.786),.0,1.32,.72,ph,'brick')
                if not end:
                    B(half-.631,half,.0,1.366,.72,ph,'brick')
                    B(half-1.804,half,.0,1.35,ph-1.97,ph,'brick')
                    b(half-1.788,.679,3.774,.151,1.42,5.824,'brickD')
                B(-2*bay,2*bay,.0,1.34,ph-1.969,ph,'brick')
                b(0,-.028,ph-.074,pw+.178,.224,.187,'roofedge')
                b(0,-.039,.793,pw+.21,.146,.104,'gun')
                for i in range(-2,3):
                    b(i*bay,.661,(ph-1.15)*.5,.565,1.345,ph-1.91,'brick')
                    b(i*bay,.617,.92,.7,1.446,.186,'slate')
                    b(i*bay,.638,4.531,.629,1.327,.078,'brickD')
                for k in range(4):
                    x=(k-1.5)*bay
                    win(x,1.281,1.142,bay-.463,4.042,5,'glassTint','zinc',True,.719,.149,.073)
                    b(x,1.06,5.56,bay-.48,.468,.681,'gun')
                    b(x,.791,5.519,bay-.479,.073,.626,'glassSky')
                    b(x,1.166,2.718,bay-.497,.166,.061,'zinc')
                    for m in range(4):
                        b(x+(m-1.5)*.826,1.162,3.157,.032,.198,3.883,'zinc')
                    b(x,1.038,5.891,bay-.46,.526,.073,'silver')
                    win(x,1.28,5.98,bay-.47,1.961,4,'glass2','zinc',True,.0,.172,.075)
                    b(x,.72,8.234,bay-.39,1.164,.14,'limestone')
                    for t in [-1.,1.]:
                        b(x+t*(bay*.5-.237),1.2,4.255,.111,.291,6.504,'zinc')
                # Secondary window strips in the two end panels.
                for j in range(3):
                    win(-10.913,-.015,5.01+j*1.316,3.115,.807,4,'glassTint','frame',False,.0,.124,.071)
                win(12.101,-.015,6.695,5.741,1.532,8,'glass','frame',False,.0,.159,.066)
                for i in range(3):win(10.829+1.287*i,-.011,5.256,.287,.442,1,'glass3','zinc',True,.0,.138,.039)
                if not end:
                    b(-half+2.181,-.109,ph-1.958,1.047,.211,1.147,'numberOlive')
                    label('11',-half+2.181,-.23,ph-1.958,.705,.675,'white','num',.023)
                # The vault ends over an inset on the east. Mirror the offset at the far end.
                ys=.446
                mid=-1.968 if not end else 1.968
                bar=half-2.073
                def endRise(t):return ph+.553+(rise-.553)*(1.-t*t)
                for i in range(28):
                    t=i/14.-1.;v0=t+1/14.
                    x0=mid+bar*t;x1=mid+bar*v0
                    z0,z1=endRise(t),endRise(v0)
                    Q((x0,ys,ph-.023),(x1,ys,ph-.023),(x1,ys,z1),(x0,ys,z0),'glassSky' if i%7 else 'glass2')
                    rod((x0,ys-.041,z0),(x1,ys-.041,z1),.093,'zinc',8)
                    b(x0,ys-.067,(z0+ph)*.5,.052,.101,z0-ph+.015,'zinc')
                    top=min(z0,z1)
                    if top>ph+.913:b((x0+x1)/2,ys-.043,ph+.756,x1-x0+.016,.081,.051,'gun')
                    if i in (10,17,18,19):
                        h=(top-ph-.206)*.64
                        b((x0+x1)/2,ys-.087,top-h*.5-.11,x1-x0-.077,.055,h,'inside')
                        b((x0+x1)/2,ys-.162,top-.193,x1-x0-.026,.243,.112,'frame')
                b(mid+bar,ys-.064,ph+.267,.071,.123,.544,'zinc')
                b(mid,ys-.081,ph+.094,bar*2+.124,.216,.162,'zinc')
        # Main pedestrian entrance faces west, towards the dormitory and lawn.
        with local(-half,pd,-90):
            b(pd/2,-.055,.618,pd+.05,.162,.537,'slate')
            for j in range(11):
                x=3.88+j*5.284
                win(x,-.014,5.525,4.52,2.867,5,'glass2','gun',True,.721,.159,.075)
                b(x,-.218,8.488,4.73,.517,.147,'limestone')
                b(x+2.64,-.153,4.667,.459,.352,7.997,'brickD')
                if j>=8:
                    doubleDoor(x,-.06,.414,3.73,3.52,4,'darkmetal','glassTint')
                    steps(x,-1.36,4.38,.035,.41,3,1.335)
                    b(x,-1.08,4.31,4.93,2.192,.207,'slate')
                    for side in (-1,1):rod((x+side*1.88,-.122,5.79),(x+side*1.88,-1.907,4.38),.038,'gun',6)
                elif j<6:win(x,-.022,1.637,3.813,1.991,4,'glassTint','gun',True)
        # The previous photographs show the eastern recess, behind the brick return.
        # Only the upper beam and two end piers run to the outer facade plane.
        with local(half,0,90):
            win(5.2,3.911,1.361,6.01,4.108,6,'glass2','zinc')
            win(5.2,3.911,5.741,6.01,2.343,6,'glassTint','zinc')
            b(5.2,3.765,5.62,6.131,.426,.261,'brickD')
            for i in range(4):
                u=1.775+2.049*i
                b(u,3.722,4.526,.229,.604,7.6,'brick')
            b(5.039,.711,.498,8.86,1.422,.942,'slate')
            b(5.102,1.009,1.048,8.90,2.006,.175,'limestone')
            for j in range(4):
                b(5.242,.241,8.552+j*.39,9.799,.521,.045,'brickD')
        part(GYM,'游泳馆 · 筒拱和条形天窗')
        mid=-1.968;bar=half-2.073
        def roof(x):return ph+.553+(rise-.553)*(1-((x-mid)/bar)**2)
        v=[];f=[]
        for i in range(113):
            x=mid+(i/56.-1.)*bar
            z=roof(x)
            v.extend([(x,y,z)for y in [.397,pd-.397]])
            if i:f.append((i*2-2,i*2,i*2+1,i*2-1))
            if i%2==0:
                with zone(1):b(x,pd*.5,z+.009,.029,pd-.789,.039,'roofLine')
        mesh(v,f,'vaultPanel',True)
        for s in (-1,1):
            x=mid+s*bar
            b(x,pd/2,ph+.276,.223,pd-.774,.551,'silver')
            b(x,pd/2,ph+.517,.324,pd-.744,.163,'roofedge')
        # Paired longitudinal strips, under eight transverse skylights.
        for x in (-8.179,3.682):
            b(x,pd/2,roof(x)+.024,.193,pd-.848,.066,'gun')
        for j,y in enumerate((4.91,10.58,17.18,24.08,31.08,38.24,45.39,52.49)):
            for i in range(16):
                x0=mid+(i-8)*1.116;x1=x0+1.116
                z0,z1=roof(x0)+.158,roof(x1)+.158
                Q((x0,y-.534,z0),(x1,y-.534,z1),(x1,y+.534,z1),(x0,y+.534,z0),'glass2' if (i+j*2)%5 else 'glassSky')
                for s in (-1,1):
                    dy=y+s*.533
                    rod((x0,dy,z0-.039),(x1,dy,z1-.039),.077,'silver',6)
                rod((x0,y-.54,z0),(x0,y+.54,z0),.029,'frame',5)
            rod((x1,y-.54,z1),(x1,y+.54,z1),.028,'frame',5)
        # Recessed maintenance gutter: the projection of the stair tower interrupts the east strip.
        k=mid+bar+.154
        B(k,half-.171,.29,pd-.29,ph-.011,ph+.062,'flat')
        for x in (half-.154,half-.559,k+.221):
            b(x,pd*.5,ph+.127,.143,pd-.245,.125,'zinc')
        for y in np.linspace(.297,pd-.297,19):
            b((k+half)/2,y,ph+.106,half-k,.049,.075,'silver')
        for y in (0.12,pd-.12):b((k+half)/2,y,ph+.11,half-k+.08,.24,.223,'stoneCap')
    part(GYM,'教师公寓 · 东侧客房',bevel=.011)
    with local(fx,fy,90):
        B(.0,fd,.0,fw,.16,fh-.43,'brickD')
        B(-.071,fd+.07,-.07,fw+.06,.0,.75,'slate')
        flat(fd*.5,fw*.5,fd+.022,fw+.021,fh-.455,'brick',.401)
        # Three white louvred housings on runners along the roof, visible in two aerials.
        for X in [7.08,19.92,33.42]:
            y=fw*.50
            for dy in [-.98,.98]:b(X,y+dy,fh-.132,4.981,.183,.441,'slate')
            b(X,y,fh+.548,3.82,2.875,1.573,'plaster')
            b(X,y,fh+1.356,4.004,3.037,.132,'vaultPanel')
            for s in (-1,1):
                for j in (-1,1):
                    x=X+j*.873
                    b(x,y+s*1.459,fh+.684,1.393,.064,.782,'glass3')
                    with zone(1):
                        for z in np.arange(.376,1.03,.097):
                            b(x,y+s*1.506,fh+z,1.395,.076,.025,'zinc')
            with zone(1):
                b(X-2.347,y+1.186,fh-.111,.222,1.638,.196,'silver')
                for s in [-1,1]:cyl(X-2.347,y+1.18+s*.521,fh-.237,fh+.31,.071,'zinc')
        for m in (-1,1):b(fd*.5,fw*.5+2.109*m,fh-.21,fd-1.11,.165,.175,'zinc')
        for X in np.arange(2.48,fd-1.,3.243):
            b(X,fw*.5,fh-.289,.049,fw-.578,.061,'zinc')
        # Six paired bays on the east return. In the three middle storeys a pair
        # of brick slots replaces the upper storey's wide paired central pier.
        for y in [0.,fw]:
            with local(fd*.5,y,180 if y else 0.):
                pitch=(fd-1.168)/6
                for j in range(6):
                    x=(j-2.5)*pitch
                    for k in range(5):
                        if y and (k<3 or j==5):continue # shared wall with the pool
                        z=.218+k*3.592
                        if k==0:
                            if j in (0,5):
                                doubleDoor(x,-.035,z,2.157,2.716,2)
                            else:
                                win(x,-.03,z+1.07,2.322,1.517,3,'glass3','gun',True,.721,.136,.073)
                            for sign in [-1,1]:ac(x+sign*1.791,-.048,z+1.761,.822)
                            continue
                        if k==4:
                            b(x,-.149,z+3.113,6.098,.381,.196,'brick')
                            b(x,-.18,z+3.245,6.162,.418,.082,'stoneCap')
                            b(x,-.092,z+1.545,5.857,.241,2.386,'brick')
                        elif not y:
                            for sign in (-1,1):
                                b(x+sign*.329,-.021,z+1.726,.217,.084,1.842,'brickD')
                                b(x+sign*.329,-.066,z+1.726,.101,.055,1.762,'inside')
                                b(x+sign*.329,-.084,z+.823,.261,.122,.061,'brick')
                        for sign in [-1,1]:
                            u=x+sign*(1.511 if k==4 else 1.99)
                            w=2.593 if k==4 else 1.874
                            h=2.171 if k==4 else 2.185
                            yy=-.218 if k==4 else -.044
                            win(u,yy,z+.521,w,h,3,'glass2' if (j+k+sign)%3 else 'glass','gun',False,.756,.122,.049,curtains=True)
                            b(u,yy-.189,z+.429,w+.235,.488,.135,'limestone')
                            rail(u-w*.49,u+w*.49,yy-.344,z+.504,.547,'gun',space=.167)
                        if j<5:
                            u=x+pitch*.5
                            for sign in (-1,1):
                                ac(u+sign*.458,-.237,z+.226,.791)
                                b(u+sign*.466,-.517,z-.096,.924,.766,.071,'stoneCap')
                                with zone(1):
                                    rod((u+sign*.458,-.112,z-.419),(u+sign*.458,-.735,z-.119),.029,'gun',5)
                            if k==1:b(u,-.138,10.761,1.197,.249,14.037,'brick')
                b(0.,-.114,fh-.198,fd+.025,.252,.222,'brick')
                b(0.,-.154,fh-.043,fd+.093,.298,.093,'stoneCap')
        with local(fd,0,90.):
            for i in range(5):win(fw*.51,-.035,1.65+i*3.562,3.411,2.143,4,'glassSky','frame')
    # The temporary black awning and its white enclosure in the pre-construction
    # photography have been dismantled. The present-day forecourt is open.
    part(GYM,'教师公寓 · 楼梯塔与南侧端墙',bevel=.011)
    with local(fx-fw,fy,0.):
        B(-3.52,1.922,.25,4.603,ph-.078,21.322,'brick')
        b(-.799,2.427,21.393,5.708,4.602,.168,'roofedge')
        for u in [-3.02,.042]:b(u,.192,15.783,.154,.21,10.966,'brickD')
        win(-1.163,.226,10.791,1.736,9.476,2,'glassSky','gun',False,.0,.167,.081)
        for i in range(3):
            z=10.662+i*3.256
            b(-1.161,.061,z,1.881,.256,.592,'limestone')
            for k in range(2):
                rod((-1.961,-.008,z+.32+k*.59),(-.389,-.008,z+1.278+k*.59),.032,'silver',5)
        # The slot is dark and continuous, whereas the three lit strips are short and horizontal.
        B(-.017,fw-.001,-.107,.014,.718,fh-.044,'brick')
        b(2.039,-.181,9.133,.473,.181,15.229,'inside')
        for i in range(4):b(2.039,-.287,5.062+3.284*i,.38,.084,.139,'zinc')
        b(2.302,-.209,9.128,.112,.196,15.313,'brickD')
        # The two end lights are one L-shaped assembly. The lower sill stops
        # at the shared jamb. Give the upper strip its own lintel and return.
        win(5.973,-.116,1.245,3.066,4.837,3,'glass3','frame',True,(4.731-1.245)/4.837,.161,.065)
        b(8.291,-.161,5.4065,1.57,.056,1.351,'glass2')
        b(9.076,-.2215,5.4065,.065,.161,1.416,'frame')
        for q in (4.731,6.082):
            b(8.291,-.2215,q,1.571,.161,.065,'frame')
        with zone(1):
            for q in [8.03,8.553]:b(q,-.2197,5.4065,.049,.145,1.351,'frame')
            b(8.322,-.256,4.674,1.621,.254,.102,'limestone')
        for i in range(3):
            win(7.803,-.127,8.812+3.254*i,2.589,.623,3,'glass3','zinc',True,.0,.175,.058)
            b(7.803,-.225,9.517+3.254*i,2.746,.277,.114,'brickD')
        b(4.33,-.212,14.041,1.128,.211,1.133,'numberRed')
        label('12',4.33,-.331,14.041,.761,.653,'white','num',.018)
        b(fw*.5,-.137,fh-.088,fw+.046,.318,.158,'stoneCap')
        # The re-opened approach and a low planting strip along the return.
        B(.063,1.192,-9.562,-.63,.121,.218,'stoneCap')
        B(.156,1.089,-9.476,-.719,.218,.231,'turf')
        B(.022,fw+.056,-9.764,-.106,.052,.123,'stone')
        for i in range(1,9):b(fw*.5,-.419-i*1.082,.125,fw-.088,.019,.006,'joint')
        for i in range(1,8):b(i*1.228,-4.931,.125,.019,9.614,.006,'joint')
    # A small corner grove and the staked evergreen tree seen from the southwest.
    part(GYM,'泳馆前 · 园路与树池',bevel=.009)
    p=rect(62.81,163.452,95.728,168.24).buffer(-.78).buffer(.78,quad_segs=8)
    P(p,'stone',.031,.132);P(p.buffer(-.211),'grass',.147,.04)
    for i,(x,y,h,w,t)in enumerate([(65.164,166.092,6.31,4.681,'cam2'),(71.431,165.66,5.763,4.39,'orange'),(74.368,166.01,4.593,4.736,'orange'),(78.279,165.88,5.124,4.634,'cherry'),(82.116,166.11,4.311,4.641,'cam2'),(87.13,165.75,4.821,4.391,'orange'),(91.58,166.015,5.211,4.941,'cam2')]):
        if i!=1:plant(t,x,y,h,w,.181,rd.randint(0,150488),rd.uniform(0,6.28318))
        if i==0:
            for q in [1.13,3.27,5.4]:
                rod((x+1.11*cos(q),y+1.11*sin(q),.15),(x+.083*cos(q),y+.083*sin(q),2.312),.043,'bark',7)
                rod((x+1.11*cos(q),y+1.11*sin(q),.15),(x+1.11*cos(q),y+1.11*sin(q),.51),.043,'bark',7)
    # Rounded junction, dormitory-side marker and double lens light post.
    from sitework import road
    apron=rect(36.172,151.32,56.742,163.761).buffer(.008).union(Polygon([(46.,151.96),(55.72,150.69),(59.43,157.91),(61.64,157.677),(62.11,159.116),(48.564,159.11)]))
    apron=apron.intersection(Polygon([(37.71,158.42),(45.42,152.11),(48.72,148.92),(53.77,149.521),(60.42,156.74),(61.16,160.22),(51.436,160.42),(38.26,161.18)])).buffer(1.819).buffer(-.527).buffer(.23)
    area=apron.union(road.intersection(rect(39.,145.33,67.094,170.23))).buffer(2.324).buffer(-2.324)
    P(area,'road',-.007,.062)
    island=rect(44.4,161.41,53.227,170.374).buffer(-1.32).buffer(1.42)
    P(island,'stone',-.011,.157)
    P(island.buffer(-.153),'grass',.151)
    for x in (49.52,):
        y=161.58
        cyl(x,y,.136,2.596,.041,'zinc',10)
        cyl(x,y,.151,.287,.089,'silver',10)
        rod((x-.358,y,2.523),(x+.358,y,2.523),.024,'silver',7)
        for s in [-1,1]:
            cyl(x+s*.321,y,2.417,2.524,.103,'silver',10)
            cyl(x+s*.321,y,2.403,2.427,.093,'white',10)
    plant('cam0',61.21,156.18,7.483,6.613,.034,166344,2.41)
    for x,y in [(60.11,176.55),(98.561,166.79)]:
        b(x,y,.89,.553,.297,1.782,'gun')
        b(x,y,1.784,.576,.319,.043,'zinc')
        for k in range(3):
            b(x,y-.161,1.61-.207*k,.401,.047,.132,['numberOlive','numberRed','stoneCap'][k])
            for i in range(4):b(x-.11+i*.068,y-.188,1.608-.207*k,.045,.03,.038,'white')
