"""South court, the diagonal administration wing, Zhongyun and Xiwen teaching wings."""
from architecture import *
from lettering import inscription
import osmdata as osm
ADM='02  行政楼与玻璃塔'
SCH='03  仲云楼与希文楼'
FRONT='01  南门与涌泉广场'
A=(-62.85,31.91); angle=46.06; L=54.27
def admin():
    part(ADM,'西翼 · 办公楼',bevel=.022)
    block(-87.36,40.08,46.63,14.35,4,4.12,'brick','office','plain',False,True,.38,'none',12,[0,1])
    flat(-87.40,40.10,46.78,14.44,17.12,'brickD',.36)
    hip(-87.41,44.39,46.73,6.21,17.33,1.91,top=.43)
    for xx in np.arange(-106,-64,4.42):b(xx,35.57,17.43,.23,5.06,.24,'stone')
    b(-87.57,32.8,17.56,46.72,.52,1.52,'limestone')
    b(-87.57,32.84,18.33,46.79,.74,.16,'roofedge')
    steps(-106.37,29.98,9.47,.055,.39,3,3.02)
    with local(-110.675,46.95,-90):
        fac(13.7,4.12,4,3,.38,typ='slim')
    # entry annex and the low glass passage on the west side
    glassbay(-105.7,33.12,10,4.35,.4,9.56,7,3,6,'glassTint')
    b(-105.7,33,10.14,10.6,4.78,.55,'limestone')
    b(-104.6,34,11.65,3.7,3.1,2.89,'brickD')
    for z in [1.4,5.6,9.7,13.8]:
        b(-96.6,32.28,z,1.0,.55,2.22,'joint')
    # masoned joint to the diagonal gallery
    P([(-65.1,35.2),(-63.17,32.81),(-61.05,34.76),(-60.4,41.27),(-65.1,46.36)],'brick',.10,16.72)
    with local(*A,angle):
        part(ADM,'过厅 · 石阶与铺地',bevel=.018)
        from terrace import terrace
        terrace()
        B(-.45,L+.25,-.08,13.72,.0,1.03,'steps')
        # The rear platform widens into the two curved ends of the garden stair.
        for k in range(8):
            pts=[(8.84-k*.26,13.3),(41.28+k*.26,13.3)]
            for t in np.linspace(1.,-1.,43):
                pts.append((25.06+(16.22+.26*k)*t,14.84+.369*k+2.76*t*t))
            P(pts,'steps',0,1.035-.124*k if k==0 else 1.029-.124*k)
        B(39.37,52.41,8.48,13.02,1.01,6.98,'brick')
        with local(45.94,13.04,180):
            for xx in [-4.28,.0,4.28]:
                win(xx,0,2.07,3.36,2.72,4,'glass3','frame',True,.71,.21,curtains=True)
                win(xx,0,5.14,3.18,1.12,3,'glass2','frame',False,0,.174)
        # through opening, end walls
        part(ADM,'架空门廊 · 主体',bevel=.018)
        B(-1,9.1,0,12.8,1.01,20.82,'brick')
        B(9.1,50.44,.0,12.8,6.94,13.48,'brick')
        B(50.44,L,0,12.8,1.02,16.67,'brick')
        B(9.1,50.44,1.06,12.22,15.25,16.9,'brick')
        B(9.0,50.53,1.07,12.33,13.10,16.97,'brickD')
        B(9.1,50.44,-.035,12.95,6.73,7.03,'limestone')
        B(9.1,50.44,.27,12.75,6.69,6.76,'soffit')
        for s in [0,12.81]:
            for z in [8.02,11.94,16.06]:
                b(26.65,s,z,54.46,.064,.20,'brickL')
            b(4.22,s,20.96,10.15,.72,.57,'limestone')
        b(4.1,6.4,21.32,10.7,13.49,.16,'stoneCap')
        flat(4.04,6.42,10.04,12.8,20.78,'limestone',.36)
        B(9.1,L,-.05,12.89,16.47,16.94,'limestone')
        for s in (0,12.82):
            with local(30.03,s,180 if s else 0):
                corn(1.6 if not s else -1.6,0,16.55 if not s else 16.90,45.25,.24,h=.95 if not s else 1.22)
        flat(31.65,6.42,45.33,13.09,17.32,'stone',.37)
        hip(31.65,10.07,45.5,6.31,17.89,1.91,top=.465)
        Q((8.86,-.37,17.50),(54.51,-.37,17.50),(54.51,2.53,19.98),(8.86,2.53,19.98),'roof')
        b(31.65,-.293,17.506,45.66,.26,.152,'roofedge')
        b(31.65,2.53,19.94,45.61,.34,.19,'roofedge')
        b(31.65,2.52,18.7,45.59,.17,2.5,'stone')
        for xx in (8.86,54.51):
            tri((xx,-.37,17.50),(xx,2.53,19.98),(xx,2.53,17.50),'roof')
            rod((xx,-.37,17.52),(xx,2.53,20.),.108,'roofedge',8,caps=True)
        with zone(1,'檐下滴水'):
            for xx in np.arange(9.0,54.43,.172):
                rod((xx,-.376,17.516),(xx,2.5,19.99),.026,'roofedge',6)
            for i in range(1,10):
                q=i/10.; b(31.65,-.37+q*2.90,17.52+q*2.48,45.61,.06,.048,'roofedge')
        b(31.65,12.82,17.51,45.65,.65,1.01,'limestone')
        # recessed clerestory, and the narrow ribbon below it
        part(ADM,'高窗 · 条窗 · 遮阳板',bevel=.01)
        pitch=3.235
        for i in range(13):
            x=9.13+(i+.5)*pitch
            b(x,0,13.04,pitch+.003,.08,1.40,'brick')
            b(x,0,13.63,pitch,.57,.116,'limestone')
            B(x-pitch*.5-.235,x-pitch*.5+.235,-.15,1.15,13.61,16.84,'brick')
            b(x,.56,16.63,pitch,1.26,.24,'plaster')
            win(x,.93,13.74,pitch-.46,2.39,4,R.choice(['glass','glass3','glassTint']),'frame',True,.72,.072)
            win(x,0,11.39,pitch-.43,.74,2,'glass2','frame',False,0,.092)
            b(x-pitch*.5,-.196,11.79,.55,.49,1.06,'limestone')
            b(x,12.79,15.02,pitch+.12,.31,3.15,'brick')
            with local(x,12.99,180):
                win(0,0,13.55,2.53,2.35,4,curtains=True)
                win(0,0,9.02,2.57,2.49,4,sill=True,div=.72,curtains=True)
                if i%3==1:ac(1.41,0,12.57,1.19,True)
                if i%2:ac(1.31,0,8.48,.81,False)
        for i in range(4):
            with local(3.75,12.81,180):
                win(0,0,1.89+i*4.19,5.73,2.62,5)
        # slab panels, illuminated coffered ceiling and stone piers
        part(ADM,'门廊 · 双柱',bevel=.026)
        for y in [.32,5.64,11.86]:
            for x in [15.1,18.37,31.35,34.57,42.87]:
                b(x,y,3.86,1.19,1.29,5.69,'pier')
                b(x,y,1.21,1.34,1.38,.36,'stone')
                b(x,y,6.59,1.33,1.52,.27,'limestone')
                if y<1:b(x,-.39,6.88,.56,.64,1.03,'stoneCap')
                with zone(1):
                    for z in np.arange(1.65,6.4,.65):
                        b(x,y,z,1.202,1.303,.015,'joint')
                    for d in [-.36,.36]:b(x+d,y-.65,3.9,.014,.01,5.46,'joint')
        for y in [1.18,5.64,10.74]:
            b(28,y,6.55,38.8,.6,.34,'plaster')
            for x in np.arange(11,45,2.57):
                b(x,y,6.366,1.23,.147,.028,'light')
        for x in [9.12,50.43]:
            with local(x,6.46,90 if x<11 else -90):
                B(-6.39,6.36,0,.31,1.03,6.744,'pier')
                doubleDoor(.23,0,1.03,3.96,3.2)
                label('浙江省杭州第二中学',0,-.079,5.5,5.25,.53,'ink','hei',.04)
        for x in [10.55,15.1,18.37,31.35,34.57,38.91]:
            end=x<11 or x>38
            mat='charcoal' if end else 'stoneCap'
            cyl(x,-.83,1.035,1.22,.398,mat,20,.39)
            cyl(x,-.83,1.22,1.67,.37,mat,20,.76)
            cyl(x,-.83,1.67,1.745,.803,mat,20)
            plant('boxwood' if end else 'flowers',x,-.83,1.21 if end else .53,1.75,1.67)
        for x0 in [15.1,31.35]:
            b(x0+1.62,-.883,1.102,4.97,.536,.132,'limestone')
            for j in range(10):
                plant('flowers',x0-.53+j*.486,-1.022,.351,.756,1.168,seed=int(300*x0+j*11),angle=j*2.184)
        # rounded glass west stair and the hour markers
        part(ADM,'时钟 · 弧形玻璃梯厅',bevel=.015)
        b(1.62,.14,11,3.23,2.19,20,'frameCu')
        ringwall(1.66,-.91,1.67,180,360,1.02,20.76,'glaze')
        for i in range(12):
            for j in range(2):
                z=1.361+i*1.735+j*.080
                pipe([(u,v,z) for u,v in arc(1.66,-.92,1.716,1.716,179,361,19)],.078,'frameCu')
        for x,y in arc(1.66,-.92,1.722,1.722,180,360,7):
            cyl(x,y,1.02,21.69,.073,'frameCu',8)
        for z,h,r,mat in [(1.02,1.05,2.08,'stone'),(19.27,2.42,2.046,'frameCu'),(21.69,.16,2.13,'gun'),(21.85,.21,2.20,'frameCu')]:
            cyl(1.66,-.91,z,z+h,r-.3,mat,36)
        # The clock sits on the brick, without a dial disk.
        cx=5.92;cz=18.18
        for j in range(12):
            t=j*tau/12
            u,v=sin(t),cos(t)
            rod((cx+1.15*u,-.115,cz+1.15*v),(cx+1.6*u,-.115,cz+1.6*v),.147,'charcoal',4,caps=True)
        rod((cx,-.15,cz-0.02),(cx-.77,-.19,cz+.30),.115,'charcoal',6,caps=True)
        rod((cx+.13,-.29,cz+.22),(cx-.51,-.34,cz-1.11),.070,'charcoal',5,caps=True)
        rod((cx,-.015,cz),(cx,-.36,cz),.17,'charcoal',16,caps=True)
        b(8.27,-.07,2.42,1.21,.16,.52,'bronze')
        label('行政楼',8.27,-.161,2.42,1.01,.32,'gold')
        # sign board & seasonal display on steps
        part(ADM,'迎宾花台',bevel=.015)
        b(24.85,-15.54,.851,6.16,.581,.609,'greenSign')
        for dz in [.565,1.132]:b(24.85,-15.54,dz,6.19,.609,.024,'gold')
        label('二 中 欢 迎 您',24.85,-15.843,.851,3.41,.378,'gold','hei')
        for i in range(8):plant('flowers',22.26+i*.739,-15.53,.357,.816,1.137)
        for amp,phase,m in [(.33,1,'gold'),(.31,.54,'copper'),(.39,-.5,'offwhite')]:
            pipe([(21.86+v,-15.48,1.245+sin(pi*v/5.92)*(.55+amp*sin(v*1.8+phase))) for v in np.linspace(0,5.92,41)],.033,m)
        with local(43.44,-.18):
            tower()
def tower():
    part(ADM,'阶梯塔 · 砖砌框架',bevel=.024)
    for s in [-1,1]:
        b(s*2.795,0,10.13,1.33,6.42,18.24,'brick')
        b(s*2.49,0,9.64,.16,6.58,16.74,'brickL')
        for z in [4.96,8.97,13.03,17.12]:
            b(s*2.795,-3.225,z,1.35,.052,.19,'brickL')
    b(0,0,18.87,6.92,6.47,2.47,'brick')
    # The sun hood has a rolled leading edge in both front and oblique views.
    b(0,-3.185,17.95,4.88,.66,.339,'stoneCap')
    rod((-2.44,-3.515,17.95),(2.44,-3.515,17.95),.171,'stoneCap',20,caps=True)
    b(0,3.06,9.31,4.55,.28,16.77,'plaster')
    b(0,0,.518,6.95,6.5,1.026,'limestone')
    for j in range(4):
        z=1.07+4.033*j
        b(0,-1.85,z,4.4,1.9,.34,'plaster')
        b(0,1.89,z+2.011,4.39,2.05,.30,'plaster')
        for s in [-1,1]:
            # Existing internal flights, independent of the external transoms.
            for k in range(12):
                b(s*1.055,s*(-1.427+.255*k),z+.167*k+(0 if s==1 else 2.01),2.068,.29,.306,'pier')
            for v in [.16,1.96]:
                rod((s*v,-1.5*s,z+.91+(0 if s==1 else 2.01)),(s*v,1.5*s,z+2.94+(0 if s==1 else 2.01)),.034,'gun')
    tower_screen()
    # four paired piers above the eaves, thin wraparound fins, stepped glazed lantern
    part(ADM,'玻璃灯塔 · 遮阳构件',bevel=.019)
    glassbay(0,0,5.74,5.7,19.92,4.88,4,4,3,'glaze','zinc')
    for x in [-2.762,2.762]:
        for y in [-2.60,2.60]:
            b(x,y,22.21,1.36,1.24,4.21,'brick')
    for z in [20.06,21.08,22.13,23.23]:
        b(0,0,z,7.18,6.76,.16,'silver')
        b(0,0,z-.106,7.09,6.74,.051,'gun')
    glassbay(0,0,5.40,5.4,24.24,3.96,4,4,4,'glassSky','zinc')
    for z in [24.01,24.95,25.92,26.9,27.91]:
        b(0,0,z,6.19,6.2,.158,'silver')
    for u in [-2.49,1.26,2.52]:
        for y in [-2.66,2.66]:
            b(u,y,25.96,.304,.35,5.58,'silver')
    for y in [-2.99,2.99]:
        b(1.28,y,24.23,.42,.61,9.06,'silver')
        b(1.57,y,24.23,.08,.62,9.02,'gun')
    # asymmetric inverted fold in the roof
    for a,c,z,Z in [(-4.01,1.29,29.88,28.84),(1.29,3.71,28.84,29.77)]:
        w=3.54
        v=[(a,-w,z),(c,-w,Z),(c,w,Z),(a,w,z)]
        mesh(v+[(x,y,zz+.325)for x,y,zz in v],BOXF,['soffit','zinc','silver','silver','silver','silver'])
        with zone(1):
            for i in range(5):
                k=i/5;xx=a+(c-a)*k;zz=z+(Z-z)*k
                b(xx,0,zz+.143,.017,w*2+.023,.343,'joint')
            for u in [-2.85,-1.42,0,1.42,2.85]:rod((a,u,z-.010),(c,u,Z-.01),.017,'joint',4)

def tower_screen():
    """South glazing. Vertical proportions from SC33/34 and SC35, registered
    between the middle landing and the existing brick lintel. Dimensions in m.
    The three middle bays each have six centre lights but three side lights.
    This is an exterior reconstruction, not a surveyed circulation layout.
    """
    panels=[(1.03,3.51,4),(4.04,7.55,6),(8.11,11.58,6),(12.16,15.57,6),(16.11,17.63,2)]
    # Recess and two white returns. Keep the steel on the outside of the glass.
    strip(0,-2.843,9.33,4.26,16.60,'inside')
    for s in (-1,1):
        b(s*2.103,-3.048,9.33,.073,.42,16.60,'darkmetal')
        b(s*1.888,-3.190,9.33,.359,.19,16.60,'offwhite')
    for i,(low,high,rows) in enumerate(panels):
        h=high-low;mid=(low+high)*.5
        strip(0,-3.226,mid,3.437,h,'clearblue')
        for x in [-1.70,-.645,.645,1.70]:
            b(x,-3.270,mid,.062,.085,h,'frame')
        for z in [low,high]:b(0,-3.280,z,4.14,.117,.093,'frame')
        for k in range(1,rows):
            # A thin centre rail half-way through every broader outer pane.
            z=low+h*k/rows
            b(0,-3.282,z,1.29 if k%2 else 3.435,.075,.060,'frame')
            if not k%2:
                for s in (-1,1):b(s*1.888,-3.293,z,.362,.022,.016,'joint')
        if rows==6:
            # Framed side sashes. Their open angle changes between exposures.
            a=low+h/3+.046;d=h/3-.092
            for s in (-1,1):
                for z in (a,a+d):b(s*1.173,-3.309,z,.988,.046,.034,'silver')
                for x in (.694,1.65):b(s*x,-3.309,a+d*.5,.033,.046,d,'silver')
                b(s*1.15,-2.944,low+.51,.026,.03,.978,'silver')
            for z in (.252,.529,.819):b(0,-2.949,low+z,3.588,.031,.033,'silver')
        if i:
            h=low-panels[i-1][1]
            # The upper strip is dark glazing, the lower three are pale spandrels.
            b(0,-3.206,low-.5*h,4.122,.141,h-.087,'glaze' if i==4 else 'stoneCap')
            b(0,-3.284,low-.080,4.13,.034,.034,'darkmetal')
            if i==4:
                for x in (-1.70,-.645,.645,1.70):b(x,-3.293,low-.5*h,.045,.06,h-.076,'silver')
    # A single broad white diagonal is visible through the penultimate bay.
    # The lower landings show horizontal guardrails, not this same white band.
    def top(x):return 14.555-.496*x
    X=1.801
    Q((-X,-3.004,top(-X)-1.132),(X,-3.004,top(X)-1.132),
      (X,-3.004,top(X)),(-X,-3.004,top(-X)),'offwhite')
    for dh,m,r in [(0,'silver',.032),(.462,'gun',.040),(-1.132,'stoneCap',.021)]:
        rod((-X,-3.017,top(-X)+dh),(X,-3.017,top(X)+dh),r,m,8,caps=True)
    for i in range(23):
        x=-1.65+.15*i
        b(x,-3.009,top(x)+.231,.024,.026,.462,'silver')

def teaching():
    for ii,(x0,y0,x1,name) in enumerate([(-25.3,70.82,34.0,'仲云楼'),(-26.66,103.12,32.2,'希文楼')]):
        part(SCH,name+' · 教室',bevel=.016)
        w=x1-x0;depth=9.46 if ii else 9.34;top=16.57
        with local(x0,y0,.58 if ii else -.1):
            B(0,w,2.59,depth,0,top,'brick')
            B(.0,w,.0,depth,.02,.68,'stone')
            B(.05 if not ii else -1.7,6.2,.0,depth,.58,top,'brick')
            if not ii:B(-1.68,.35,3.33,depth,.37,16.58,'brick')
            B(w-5.31,w+.6,.001,depth,.4,top+.24,'brick')
            # Upper enclosure over Zhongyun projects west beyond the end bay.
            wtop=9.32 if ii==0 else 6.55
            endcap=60.34 if ii==0 else w+.935
            soff=endcap-wtop*.5;dh=.555 if ii==0 else 0.
            B(endcap-wtop+.32,endcap-.32,.001,depth,16.08,19.72+dh,'brick')
            b(soff,depth/2+.02,19.84+dh,wtop-.33,depth+.7,.45,'limestone')
            b(soff,depth/2+.02,20.22+dh,wtop-.05,depth+.82,.26,'stoneCap')
            b(soff,depth/2+.02,20.43+dh,wtop,depth+.87,.13,'roofedge')
            b(w/2,depth*.5-.04,16.16,w+.49,depth+.52,.54,'limestone')
            for y in [0,depth]:
                with local(w/2,y,180 if y else 0):
                    corn(0,0,16.57,w+.47,.425,h=1.04)
            flat(w*.5-1.24,depth*.5+.03,w-1.61,depth-.06,17.39,'stone',.34)
            hip(w*.5-1.3,depth-3.28,w-1.34,6.89,17.75,2.03,top=.51)
            Q((-.6,-.34,17.81),(w-2.6,-.34,17.81),(w-4.36,2.56,19.70),(-.6,2.56,19.70),'roof')
            b(w*.5-2.47,2.53,18.535,w-3.81,.23,2.40,'roof')
            b(w*.5-2.47,2.53,19.59,w-3.81,.26,.46,'stone')
            b(w*.5-1.56,-.058,17.71,w-1.97,.57,.307,'roofedge')
            for endx in [-.535,w-2.68]:
                tri((endx,-.34,17.81),(endx-(1.68 if endx>0 else 0),2.56,19.70),(endx,2.56,17.63),'roof')
            for xx in np.arange(.79,w-4.75,4.72):b(xx,2.48,18.46,.41,.26,2.17,'stone')
            # stair enclosure and the projecting green-glazed east landing
            glassbay(w+.95,depth-(5.33 if ii else 4.36),2.17,6.81 if ii else 7.24,2.75,14.85,2,6,9,'glassTint','teal')
            for k in range(4):
                b(w+.88,depth-(5.33 if ii else 4.36),2.93+k*4,2.66,7.16 if ii else 7.67,.49,'gun')
            for i in range(3):b(w-.44,-.04,16.64+i*.7,1.95,.13,.13,'limestone')
            if ii==1:
                with local(w+.64,6.74,90):
                    rod((0,.032,18.98),(0,-.095,18.98),1.087,'stoneCap',24,caps=True)
                    for k in range(12):
                        a=k*pi/6;rod((.76*cos(a),-.124,18.98+.76*sin(a)),(.98*cos(a),-.124,18.98+.98*sin(a)),.041,'gun',5)
                    rod((0,-.15,18.98),(.36,-.15,19.51),.055,'ink')
                    rod((0,-.15,18.98),(-.48,-.15,19.12),.041,'ink')
            label(name,w-1.83,-.055,3.67,2.08,.59,'ink','kai')
            # 5 double bays, recessed galleries and white edge beams
            part(SCH,name+' · 南廊',bevel=.012)
            start=6.20;end=w-5.31;pitch=(end-start)/5
            for k in range(5):
                x=start+(k+.5)*pitch
                for i in range(4):
                    z=.67+i*3.965
                    b(x,1.34,z+.02,pitch,2.77,.235,'pier')
                    b(x,1.38,z+3.81,pitch,2.60,.14,'soffit')
                    b(x,2.578,z+2.54,pitch,.056,2.27,'plaster')
                    b(x,2.553,z+1.27,pitch,.052,.093,'slate')
                    b(x,1.39,z+3.698,2.65,.16,.058,'light')
                    if i==3:
                        b(x,.31,z+.66,pitch,.62,1.35,'brick')
                        b(x,.31,z+3.61,pitch,.62,.94,'brick')
                    b(x,.175,z+1.89,.48,.43,3.9,'plaster' if i!=3 else 'brick')
                    for sign in [-1,1]:
                        xx=x+sign*pitch*.21
                        if (k*2+(sign==1))%2==0:
                            doubleDoor(xx-1.01,2.57,z+.13,1.20,2.88,1,'timber','glass3')
                            b(xx-1.01,2.399,z+.571,1.157,.029,.81,'timber')
                            b(xx-1.91,2.148,z+2.61,.04,.58,.27,'copper')
                            for zz in [z+2.49,z+2.743]:b(xx-1.91,2.14,zz,.06,.61,.018,'silver')
                            b(xx-1.01,2.393,z+2.45,1.066,.07,.253,'greenSign')
                            win(xx+.70,2.57,z+1.12,1.89,1.95,2,curtains=True)
                        else:
                            win(xx-.24,2.57,z+1.10,3.45,1.97,4,curtains=True)
                        if i==3:
                            rail(xx-pitch*.204,xx+pitch*.204,.19,z+1.28,.44,space=.17)
                        elif i>0:
                            rail(xx-pitch*.207,xx+pitch*.207,.175,z+.16,1.155,pattern=True)
                        if i==1 or i==2:
                            b(xx,.14,z+.065,pitch*.428,.62,.34,'limestone')
                        if i<3:
                            b(xx,.33,z+3.68,pitch*.436,.67,.38,'limestone')
                    with zone(1,'木格栅'):
                        for u in np.arange(x-pitch*.427,x+pitch*.43,.18):
                            b(u,1.36,z+3.736,.049,2.33,.065,'timber')
                for z in [4.40,8.32,12.22]:
                    b(x,-.052,z,pitch,.20,.18,'brickL')
            for k in range(6):
                xx=start+k*pitch
                b(xx,.45,8.34,1.49,.92,15.73,'brick')
                for i in range(4):
                    z=.69+i*3.965
                    b(xx,-.016,z+2.12,.154,.047,2.38,'joint')
                    b(xx,-.052,z+.29,1.49,.12,.075,'brickL')
            for xx in [start-.64,end+.64]:
                b(xx,.063,8.43,.49,.31,15.8,'brick')
            for xx in [w-6.32,6.95]:
                steps(xx,-1.34,3.31,.035,.72,5,1.33)
            b(w-5.49,-1.03,3.73,4.54,2.27,.19,'awning')
            # courtyard face with long air-conditioner screens
            part(SCH,name+' · 北窗与百叶',bevel=.012)
            with local(w,depth,180):
                for i in range(4):
                    z=.57+i*3.963
                    b(w/2,0,z+.84,w,.13,.114,'brickL')
                    for k in range(11):
                        dx=(w-.94)/11
                        xx=.47+(k+.5)*dx
                        win(xx,0,z+.88,dx*.748,2.29,5,'glass' if k%3 else 'glass2',curtains=True)
                        if i and (ii or 0<k<10):
                            b(xx,-.37,z+.176,dx,.78,.11,'gun')
                            b(xx,-.74,z+.634,dx,.055,.891,'louver')
                            for j in range(3):
                                pos=xx+(j-1)*dx*.332
                                b(pos,-.782,z+.639,dx*.243,.046,.863,'balconyMesh')
                                b(pos+dx*.121,-.818,z+.647,.041,.048,.922,'zinc')
                                b(pos-dx*.121,-.818,z+.647,.046,.049,.922,'zinc')
                            for h in [.181,1.09]:b(xx,-.817,z+h,dx,.047,.048,'zinc')
                            for a in [-1,1]:b(xx+a*dx*.47,-.779,z+.64,.051,.084,.93,'zinc')
                            with zone(1):
                                for a in np.arange(-dx*.469,dx*.47,.103):
                                    b(xx+a,-.788,z+.64,.021,.025,.86,'teal')
                            if k%2==0:ac(xx,.092,z+.484,.945)
                        if not i and k in [3,8]:
                            doubleDoor(xx,-.106,z,2.5,3.18,2)
                            steps(xx,-1.83,3.36,.047,.52,4,1.89)
    part(SCH,'西侧公共交通廊',bevel=.011)
    with local(-26.2,75,90):
        block(18.48,3.12,37.22,6.22,4,4.12,'brick','plain',None,False,False,.36,'flat',8)
        B(-.08,37.14,6.21,8.74,.018,1.022,'stone')
        B(-.11,2.96,6.21,8.81,.421,17.20,'brickD')
        B(29.18,37.05,6.21,8.82,.388,17.21,'brick')
        b(18.52,7.51,17.13,37.48,2.97,.44,'flat')
        b(18.54,8.78,17.37,37.54,.46,.81,'limestone')
        b(18.49,8.81,17.79,37.6,.58,.19,'stoneCap')
        b(18.49,8.998,17.33,37.54,.073,.078,'joint')
        # Register the five openings to the footprint and the two views in arcade-fit.json.
        with local(29.22,8.819,180):
            pitch=5.285
            for ix in range(6):
                x=pitch*ix
                b(x,.16,8.83,1.27,.85,16.73,'brick')
                b(x,.05,.777,1.352,.75,1.556,'stoneCap')
                for h,w in [(1.52,1.478),(1.61,1.386)]:
                    b(x,.035,h,w,.88,.107,'stone')
            for k in range(4):
                z=1.042+k*4.11
                b(13.21,1.31,z-.321,26.44,2.82,.621,'limestone')
                b(13.21,1.31,z+.006,26.43,2.82,.048,'brickwalk')
                b(13.21,2.49,z+2.414,26.51,.27,2.94,'plaster')
                b(13.21,2.49,z+.51,26.5,.261,.966,'brickD')
                for j in range(5):
                    xx=pitch*(.5+j)
                    b(xx,1.27,z+3.42,pitch,2.64,.114,'soffit')
                    if k==3:
                        b(xx,.009,z+.371,pitch,.492,.769,'brick')
                        b(xx,-.015,z+.77,pitch,.529,.096,'stoneCap')
                        b(xx,.054,z+3.27,pitch,.591,1.136,'brick')
                    for direction in (-1,1):
                        xx1=xx+direction*1.245
                        if j in (0,3) and direction==1 or j==4 and direction==-1:
                            win(xx1,2.339,z+1.17,1.437,1.94,2,'glass2','frame',True)
                        elif (j%2)*2-1==direction or j==1:
                            doubleDoor(xx1,2.321,z+.079,1.146,2.9,1,'timber','glass2')
                            b(xx1,2.132,z+1.008,1.096,.122,1.931,'chestnut')
                            b(xx1-.427,2.029,z+1.049,.059,.089,.252,'silver')
                            b(xx1,2.049,z+1.752,.705,.04,.197,'teal')
                            for q in range(4):b(xx1-.182+q*.121,2.024,z+1.752,.041,.019,.071,'limestone')
                        elif j in (2,4):
                            b(xx1,2.28,z+1.26,1.81,.16,2.47,'timber')
                            b(xx1,2.177,z+1.26,1.62,.06,2.31,'ink')
                        elif k==0:
                            b(xx1,2.261,z+1.722,1.796,.092,1.441,'chestnut')
                            b(xx1,2.186,z+1.722,1.674,.059,1.313,'stoneCap')
                            for i in range(4):
                                b(xx1-.57+i*.382,2.145,z+1.588,.335,.028,.625,'offwhite')
                            b(xx1,2.145,z+2.145,1.66,.032,.251,'banner')
                    if k in (1,2):rail(xx-2.051,xx+2.051,.044,z,1.19,m='gun',space=.141,pattern=True)
                    with zone(1):
                        for tx in np.arange(.08,2.34,.107):
                            b(xx,tx,z+3.351,pitch-.113,.064,.021,'timber')
                    b(xx,1.16,z+3.31,1.27,.21,.064,'frame')
            for i in range(7):
                p=rect(.22,-2.61+.345*i,26.21,.097).buffer(.39-.032*i,quad_segs=7)
                P(p,'steps',.05,.142*(i+1))
        for xx in [1.49,33.15]:
            with local(xx,8.83,180):
                for j in range(4):win(0,0,1.81+4.11*j,2.39,2.27,3,'glass','frame',True)
    part(SCH,'北端天桥与钟廊',bevel=.018)
    with local(-18.27,112.4,90):
        B(0,19.4,.0,6.4,4.04,8.47,'brick')
        B(.0,19.4,-.16,6.56,8.47,8.88,'limestone')
        B(.0,19.4,-.16,6.56,8.88,8.97,'flat')
        for y in [0.,6.41]:
            with local(9.7,y,180 if y>1 else 0):
                win(0,0,4.73,17.82,2.62,11,'glassTint','teal',False)
        for x in [1.6,17.9]:
            for y in [.64,5.76]:b(x,y,2.1,.57,.57,4.2,'limestone')

def gate():
    import pennant
    pennant.court(FRONT)
    part(FRONT,'校名石 · 红花岗石与浅色石板',bevel=.018)
    with local(4.05,6.08,.85):
        b(0,.598,1.164,12.146,.91,2.309,'joint')
        b(0,.594,1.424,8.655,.986,2.822,'granite')
        for s in (-1,1):
            for i in range(2):
                for j in range(3):
                    b(s*(4.34+.87*(i+.5)),.574,.388333+.776666*j,.864,.975,.770,'redstone')
        b(0,.59,.119,12.23,1.31,.238,'stone')
        part(FRONT,'校训石碑 · 校内侧',bevel=.009)
        with local(0,1.18,180):
            for i in range(6):
                for j in range(3):
                    b((i-2.5)*8.68/6,.035,[.36,1.241,2.297][j],8.68/6-.009,.129,[.711,1.048,1.058][j],'mottoStone')
            label('立志　努力　为公',0,-.055,1.772,7.47,1.058,'ink','script',.038)
            b(0,-.88,.14,12.64,1.79,.213,'stone')
            for i in range(23):
                plant('boxwood',-5.85+i*.528,-.796,.71,.96,.21)
                for u in [-.17,.17]:plant('flowers',-5.85+i*.53+u,-1.43,.46,.77,.24)
        inscription(FRONT)
        part(FRONT,'南门 · 锻铁门扇',bevel=.006)
        for s in [-1,1]:
            for j in [7.2,13.19]:
                b(j*s,.74,1.49,.26,.31,2.98,'iron')
                b(j*s,.74,3.019,.32,.365,.082,'iron')
                b(j*s,.74,.123,.34,.4,.245,'iron')
            # Side screens return behind the stone, between the plinth and the square posts.
            for z in (.14,.46,1.12,1.39,1.625):
                b(6.55*s,.91,z,1.28,.079,.051,'iron')
            for i in range(7):
                xx=s*(5.974+i*.178)
                b(xx,.91,.896,.037,.046,1.64,'iron')
                with zone(1):
                    for z in [.21,.46,1.12,1.36,1.618]:
                        b(xx,.91,z,.093,.091,.079,'iron')
                    pipe([(u,.91,v) for u,v in arc(xx,1.248,.071,.105,0,360,13)],.018,'iron',6)
            from wrought import iron_rail,finials
            finials(s)
            if s==1:
                def arch(t):return 2.978+.211*cos((t-.139)*pi*1.346)
                iron_rail(4.54,7.12,arch,.926,True)
                b(7.39,-.026,.678,.435,.56,1.356,'orange')
                b(7.39,-.026,1.378,.443,.57,.049,'gun')
                b(9.65,.0,1.114,4.38,.10,.141,'plaster')
                for u in np.arange(8.12,11.87,.84):b(u,-.056,1.108,.54,.029,.058,'seal')
                for u in [8.47,9.85,11.23]:
                    cyl(u,.74,0,.70,.152,'silver')
                    cyl(u,.74,.69,.76,.162,'gun')
                continue
            def height(t):return 2.98-.205*cos(t*pi*1.14)
            for dz in [.17,.52,1.18,1.70]:
                b(s*10.20,.74,dz,5.97,.114,.058,'iron')
            iron_rail(-7.288,-13.08,height,.74,False)
            with zone(1):
                for k in range(33):
                    xx=-7.288-k*(13.08-7.288)/32
                    for zz in [.14,.49,1.16,1.72]:b(xx,.74,zz,.083,.075,.066,'iron')
                    if k%2==0:
                        for u in [-.072,.072]:
                            pipe([(xx+u,.74,1.39),(xx,.74,1.59),(xx-u,.74,1.39)],.011,'iron',5)
        part(FRONT,'校名石 · 花池',bevel=.025)
        bed=rect(-5.66,-2.80,5.66,.014).buffer(.24,quad_segs=5)
        P(bed,'steps',.018,.153)
        P(bed.buffer(-.162),'soil',.17,.05)
        for i in range(19):
            for j in range(2):plant('privet',-5.22+i*.582,-.701-j*.637,.692+rand.random()*.067,1.06,.189)
        for i in range(32):
            for y in [-1.99,-2.49]:plant('flowers',-5.42+i*.349,y,.202,.559,.204)
        for i in range(2):
            for x in [-7.76,8.16]:
                b(x,i*1.21+.39,.065,2.24,.19,.119,'stone')
        part(FRONT,'南门 · 门房',bevel=.016)
    for x,y,w,d in [(-12.03,8.355,6.24,3.62),(21.01,7.11,4.36,7.88)]:
        part(FRONT,('南门西侧门房' if x<0 else '南门东侧门房'),bevel=.018)
        b(x,y,1.70,w,d,3.4,'brickD')
        for k in [0,180,90,270]:
            with local(x,y,k):
                l,D=(w,d) if k%180==0 else (d,w)
                win(0,-D/2,.98,l-.79,1.78,4,'glassTint','gun')
        if x<0:
            b(x,y,3.53,w+.42,d+.30,.41,'limestone')
            b(x,y,3.803,w+.47,d+.39,.164,'stoneCap')
            b(x,y,3.91,w+.36,d+.26,.065,'flat')
        else:
            # The 2024 and 2025 sightlines rule out an overhead driveway canopy here.
            outline=osm.ways[544751446][0]
            P(outline,'stone',.012,.057)
            roof=outline.intersection(rect(17.02,2,24,12))
            P(roof.buffer(.078,join_style=2),'limestone',3.321,.428)
            P(roof.buffer(.112,join_style=2),'stoneCap',3.749,.135)
            P(roof.buffer(-.04,join_style=2),'flat',3.888,.067)
            b(17.99,9.32,1.67,1.69,3.87,3.34,'brickD')
            with local(17.13,9.3,-90):win(0,0,.94,3.23,1.84,3,'glassTint','gun')
            for yo in [7.69,10.97]:
                b(17.045,yo,1.68,.27,.29,3.36,'brickD')
                b(17.045,yo,3.19,.38,.46,.29,'limestone')
    part(FRONT,'南门 · 灯柱',bevel=.016)
    for x in [-16,24.4]:
        b(x,6.99,1.97,.93,.89,3.95,'brick')
        b(x,6.99,3.97,1.055,1.01,.166,'limestone')
        ell(x,6.99,4.29,.275,.275,.275,'light')
def pool():
    part(FRONT,'涌泉池 · 水镜',bevel=.014)
    cx,cy=6.25,35.63
    with local(cx,cy,.52):
        b(0,0,.204,15.093,15.093,.318,'poolstone')
        b(0,0,.3696,14.86,14.86,.058,'water')
        for s in [-1,1]:
            for i in range(13):
                b((i-6)*1.16,s*7.456,.233,1.153,.178,.42,'poolstone')
                b(s*7.456,(i-6)*1.132,.233,.178,1.125,.42,'poolstone')
        part(FRONT,'涌泉池 · 泉石')
        r=rand.Random(983)
        cx0,cy0=1.08,-.122
        from quarry import detailed,chosen
        n=140;levels=45
        all_rings=detailed(chosen,n,levels)
        for ix,(rings,m) in enumerate([(all_rings[:levels+1],'boulder'),(all_rings[levels:],'mirror')]):
            v=rings.reshape(-1,3).tolist()
            f=[]
            for k in range(levels):
                for j in range(n):
                    l=k*n+j;q=k*n+(j+1)%n
                    f.append((l,q,q+n,l+n))
            mesh(v,f,m,True)
            if ix:
                for u in range(n):tri(v[-n+u],v[-n+(u+1)%n],tuple(rings[-1].mean(0)),'mirror')
            else:
                for u in range(n):
                    tri(v[(u+1)%n],v[u],(cx0-.142,cy0,.435),'boulder')
                cyl(cx0-.12,cy0,.161,.656,.832,'poolstone',22,.967)
        with zone(1,'金石交界'):
            pipe(all_rings[levels].tolist()+[tuple(all_rings[levels,0])],.0102,'zinc',6)
        # 17 visible sprays inferred from SC35 and SC39, in local pool metres.
        # See nozzles.py for the image planes and the elliptical prior.
        spray_centres=[[-1.46,-3.843],[-0.186,-3.982],[1.064,-3.883],[2.232,-3.587],[3.226,-2.984],[4.136,-2.453],[4.833,-1.543],[4.005,1.615],[3.607,2.668],[2.536,3.585],[1.651,4.025],[0.571,4.247],[-0.66,4.352],[-3.564,2.831],[-4.089,1.932],[-4.464,0.769],[-4.412,-0.335]]
        with zone(1,'泉眼与细沫'):
            for j,(x,y) in enumerate(spray_centres):
                cyl(x,y,.333,.411,.099,'silver',12)
                cyl(x,y,.372,.423,.074,'gun',12)
                h=r.uniform(.142,.264)
                # Aerated core, with the relatively narrow footprint seen in
                # the 2021 photographs. Short peripheral droplets fall back
                # at their own ballistic ranges.
                def plume(u,v,w):
                    phase=j*1.327+u*5.126
                    a=(1.-.32*w)*(1.+.15*sin(5.*v+7.*u+phase)+.086*sin(13.*w+v+phase))
                    return .19*sin(w*3.34+phase)*(.5+.5*w)+a*u,a*v,w+.073*cos(6.8*u+phase)*cos(7.*v)
                ell(x,y,.4+.42*h,.058,.059,h*.55,'jet',13,10,plume)
                for k in range(12):
                    vel=r.uniform(.69,1.01)*sqrt(2*9.81*h)
                    u=2*vel/9.81;theta=r.random()*tau;speed=r.uniform(.061,.207)
                    def spray(f):
                        dt=u*f;d=speed*dt
                        return (x+d*cos(theta)+.011*sin(6*f+j),y+d*sin(theta),.405+vel*dt-4.905*dt**2)
                    ray=[spray(f) for f in [0,.1,.24,.39,.54,.69,.82,.93,1.]]
                    for i,(a0,b0) in enumerate(pairwise(ray)):
                        if i>4 and r.random()<.55:continue
                        rod(a0,b0,.0126-i*.00099,'stream' if i%3==0 else 'jet',5)
                    for i in range(7):
                        X,Y,Z=spray(r.uniform(.4,1));rad=r.uniform(.0031,.012)
                        ell(X+r.gauss(0,.022),Y+r.gauss(0,.022),Z+r.gauss(0,.014),rad,rad,rad*1.67,'jet' if i%3==0 else 'stream',4,3)
                    for i in range(6):
                        e=r.uniform(.005,.021)
                        ell(x+r.gauss(0,.083),y+r.gauss(0,.083),.403+r.random()**4*.049,e,e,e*1.26,'foam',4,3)
                for rr in [.114,.192,.318,.533,.873,1.26]:
                    ribbon(arc(x,y,rr,rr*.961,r.uniform(-70,59),r.uniform(137,336),24),.0063,.401,'stream')
        from riverstones import design,shape
        for idx,(x,y,k,v,h,z,ang) in enumerate(design):
            with local(x,y,ang):
                mat='caprock' if idx==2 else 'rock'
                ell(0,0,z,k,v,h,mat,41,26,lambda u,w,t:shape(idx,u,w,t),True)
                with zone(1,'石畔涟漪'):
                    for q in [1.057,1.21,1.367]:
                        ribbon(arc(0,0,q*k,q*v,n=53),.0026,.4005,'stream')
        for s in [-1,1]:
            with zone(1,'落水口'):
                for i in range(14):
                    b((i-6.5)*1.05,s*7.327,.398,1.044,.081,.059,'iron')
                    b(s*7.327,(i-6.5)*1.05,.398,.081,1.044,.059,'iron')
                    for j in range(14):
                        b((i-6.5)*1.05+j*.075-.486,s*7.327,.429,.017,.084,.009,'gun')
                        b(s*7.327,(i-6.5)*1.05+j*.075-.486,.429,.084,.017,.009,'gun')
        for x,y,r in [(8.76,6.17,.315),(8.93,-7.35,.368),(-7.15,-9.32,.391),(-6.71,8.67,.295)]:
            rock(x,y,r*.51,r*1.18,r*.81,r*.8,'rock',4,.16,14,9,True)
    part(FRONT,'滴水壁 · 弧形水槽',bevel=.013)
    def bend(x):return 54.03-.0186*x*x
    pts=[(7.60+x,bend(x))for x in np.linspace(-12.5,12.5,81)]
    curve=LineString(pts)
    w=curve.buffer(1.97,cap_style=2).buffer(.15)
    P(w,'stone',.04,.197)
    P(w.buffer(-.144),'poolstone',.24,.104)
    P(w.buffer(-.25),'lake',.349)
    part(FRONT,'滴水壁 · 竖纹石与浮雕')
    r=rand.Random(5584)
    for k in range(193):
        u=(k-96)*.1295
        a,b1=7.60+u,bend(u)
        with local(a,b1,degrees(atan(-.0372*u))):
            b(0,.04,1.32,.141,1.39,2.581,'rust')
            if abs(u)<3.57:continue
            h=r.uniform(2.38,2.69)
            b(0,-.654,1.35,.137,r.uniform(.28,.64),h,r.choice(['boulder','boulder','rust','rust','rust','rock']))
            if not k%2:
                rock(0,-.69,h-.041,.26,.345,.095,'rock',k,.114,8,4)
                with zone(1):
                    if k%6==0:
                        u1=r.uniform(-.07,.06)
                        pipe([(u1,-.937,2.38),(0,-.99,1.84),(u1,-1.09,.366)],.013,'stream',5)
                        for m in [.06,.21,.16]:ribbon(arc(0,-1.089,m,n=14),.014,.355,'stream')
    b(7.60,53.54,1.423,7.248,1.49,2.738,'granite')
    b(7.60,53.4,2.77,7.487,1.69,.113,'stoneCap')
    with zone(1,'水景石刻'):
        # Low-relief silhouettes, leaving the inscription as engraved striations.
        with local(7.60,52.779):
            for i in range(36):
                u=(i-17.5)*.19
                h=r.uniform(.24,.51)+(.36 if i%13==0 else 0)
                b(u,-.037,.38+h/2,.196,.104,h,'stone')
                b(u,-.107,.43+h,.213,.12,.06,'steps')
                for j in range(3):b(u,-.102,.47+j*.12,.081,.027,.05,'joint')
                rock(u,-.194,.38,.265,.227,.133,'rock',i,.22,8,5)
            for i in range(39):
                if i%13<2:continue
                u=(i-19)*.168
                for j in range(r.randrange(5,14)):
                    b(u,-.011,2.47-j*.102,.053,.014,.057,'stone')
                    if j%5==0:b(u,-.019,2.46-j*.102,.081,.009,.012,'joint')
    for i in range(30):
        x=-8.5+i*1.033
        plant('hedge',x,55.24+1.28*sin(i/30*pi),R.uniform(1.55,2.4),1.91,.06)
    for x,y in [(-6.45,50.28),(-8.32,49.55),(21.41,50.5),(23.08,49.95)]:
        cyl(x,y,.05,.56,.422,'redstone',19,.6)
        cyl(x,y,.55,.627,.62,'redstone',19)
        plant('flowers',x,y,.67,1.39,.58)
