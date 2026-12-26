"""North end lighting island and perimeter, from track level observations."""
from architecture import *
from sports import COURTS
def mast(x,y,angle=52.5,z0=0):
    with local(x,y,angle,z0):
        b(0,0,.269,.909,.927,.217,'slate')
        cyl(0,0,.361,.417,.396,'gun',12)
        cyl(0,0,.395,22.986,.246,'canopyF',18,.103)
        for z in (1.091,6.364,11.903,17.442,22.616):
            radius=.246-(z-.395)*.143/22.591
            cyl(0,0,z,z+.083,radius+.019,'zinc',14)
        with zone(1):
            for i in range(8):
                a=i*pi/4
                cyl(.318*cos(a),.318*sin(a),.415,.533,.021,'silver',6)
            b(0,-.224,1.282,.197,.092,.523,'zinc')
            for i in range(63):
                z=2.291+i*.322
                r=.246-(z-.395)*.143/22.591
                sg=(-1)**i
                rod((0,sg*r*.91,z),(0,sg*(r+.122),z+.012),.016,'zinc',6)
        for z in (21.572,22.947,23.868):
            b(0,0,z,3.209,.104,.104,'zinc')
        for u in [-1.286,0.,1.286]:b(u,.022,23.409,.071,.073,.977,'zinc')
        rod((0,0,22.792),(0,0,24.377),.021,'silver',6)
        for i,u in enumerate([-1.145,-.386,.386,1.145]):
            # Individually raked housings, yokes and lenses.
            with local(u,-.131,(-1.5+i)*13.4,23.367):
                b(0,.079,-.371,.636,.154,.085,'gun')
                for s in [-1,1]:
                    b(s*.297,.039,-.175,.065,.129,.386,'gun')
                    rod((s*.218,0,0),(s*.328,0,0),.065,'zinc',8)
                theta=radians(31.+(i%2)*8.)
                t=np.array([0.,-cos(theta),-sin(theta)])
                v=np.array([0.,-sin(theta),cos(theta)])
                def panel(w,h,a1,a2,m):
                    V=[(np.array([u,0.,0.])+v*w1+t*a).tolist()for a in (a1,a2)
                       for u,w1 in ((-w,-h),(w,-h),(w,h),(-w,h))]
                    mesh(V,BOXF,m)
                panel(.264,.221,-.171,.124,'darkmetal')
                panel(.248,.202,.122,.164,'gun')
                panel(.218,.164,.163,.172,'zinc')
                with zone(1):
                    for ii in range(5):
                        z=(ii-2)*.069
                        rod(tuple(t*(-.189)+v*z-[.218,0,0]),tuple(t*(-.189)+v*z+[.218,0,0]),.017,'gun',6)
                    for j in range(-2,3):
                        a=t*.176+np.array([j*.077,0.,0.])
                        rod(tuple(a-v*.164),tuple(a+v*.164),.006,'zinc',5)
                    pipe([tuple(t*(-.172)-v*.178),(.036,.122,-.485),(.013,.111,-.594),(-.142,.129,-.455)],.016,'gun',5)
def north_lighting():
    part(COURTS,'司令台 · 北端灯岛与支路',bevel=.007)
    # Preserve the crossing south of the lamp island and narrow the spur past it.
    pad=Polygon([(106.249,155.64),(118.892,155.73),(120.701,167.204),
                 (119.381,173.676),(112.093,177.311),(107.722,177.55),(107.064,169.001),(106.33,162.91)])
    P(pad,'road',-.008,.091)
    for u in (107.46,112.782,117.915):
        ln(u-.924,161.965,u+.85,161.953,.091,.086,'white')
    # A clipped corner, small utility hydrant and stacked evergreen shrubs.
    bed=Polygon([(112.533,164.015),(119.86,165.21),(119.842,173.688),(120.458,175.341),(119.792,176.441),(118.341,175.918),
                 (116.19,171.276),(112.837,168.317),(112.223,165.674)]).buffer(-.41).buffer(.41,quad_segs=5)
    P(bed,'stoneCap',-.012,.197)
    P(bed.buffer(-.119),'turf',.174,.058)
    mast(113.405,165.686)
    x,y=113.917,163.843
    cyl(x,y,.074,.73,.106,'numberRed',10)
    cyl(x,y,.071,.176,.141,'numberRed',10)
    cyl(x,y,.637,.765,.122,'numberRed',12)
    cyl(x,y,.763,.809,.069,'gun',10)
    rod((x-.174,y,.48),(x+.174,y,.48),.072,'numberRed',9)
    for s in [-1,1]:rod((x+.164*s,y,.48),(x+.199*s,y,.48),.074,'silver',9)
    def plantOne(k,t,x,y,h,w,z=.229):
        plant(t,x,y,h,w,z,group=COURTS+' · 司令台',seed=99811+k,angle=.81+k*2.9)
    for i in range(9):plantOne(i,'hedge',114.045+i*.637,164.897+i*.094,.541,.996)
    for i in range(9):plantOne(i+10,'boxwood',119.312,166.247+i*.612,.571,.935)
    for i,(x,y,w,h) in enumerate([(114.773,165.643,1.922,1.531),(117.307,166.917,2.014,1.399),(118.411,169.187,1.508,1.592)]):
        plantOne(24+i,'boxwood',x,y,h,w)
    for j,(x,y,h,w)in enumerate([(115.744,166.851,5.271,3.313),(118.131,170.432,4.958,3.112)]):
        plantOne(31+j,'cam2'if j else'tree',x,y,h,w)
    for j in range(6):
        plantOne(38+j,'hedge',119.312+.172*j,173.034+.472*j,.559+.031*sin(j),.93)
    plantOne(48,'cam1',118.851,174.912,6.223,4.39)
    plantOne(49,'privet',119.561,175.583,1.818,2.053)
    plantOne(50,'boxwood',118.669,174.613,1.463,1.886)
    plantOne(51,'boxwood',118.871,173.061,1.585,1.974)
    # The west-side aisle below the V-frames is paved and open at the north end.
    with local(118.65,106.42,89.55,.149):
        B(-51.074,51.028,9.814,13.661,-.124,-.016,'courtR')
        B(50.847,53.102,13.661,49.715,-.112,-.017,'road')

