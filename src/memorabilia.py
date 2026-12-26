"""Architectural artefacts, decorative interpretations from campus reference photographs."""
from architecture import *
from campus import GARDEN,LAB,DORM
def gold_wall():
    part(GARDEN,'竺可桢长廊 · 西翼连廊',bevel=.011)
    with local(-89.71,134.49):
        for xx in [-6.82,-3.85,3.85,8.71]:
            cyl(xx,-.20,.2,3.75,.306,'pier',18)
            cyl(xx,-.20,.2,.47,.37,'stone',16)
            b(xx,-1.52,3.661,.318,3.51,.37,'plaster')
        for yy in [-2.42,-5.54]:
            b(0,yy,3.652,16.96,.37,.32,'plaster')
            for xx in [-5.9,.53,6.17]:cyl(xx,yy,3.37,3.51,.167,'light',16)
        part(GARDEN,'金牌之路 · 陈列墙位置推定',bevel=.011)
        b(0,0,1.924,7.08,.416,3.48,'brick')
        wall_panels(0,-.21,.25,7.11,1.01,'limestone',7,2)
        b(0,-.282,1.28,7.19,.147,.092,'stoneCap')
        b(0,-.234,2.303,7.106,.059,.197,'aged')
        b(-2.88,-.285,3.198,.277,.092,.283,'teal')
        label('奥林匹克',-2.243,-.292,3.238,.724,.139,'offwhite','hei',.019)
        label('金牌之路',-1.147,-.297,3.193,1.224,.241,'gold','script',.024)
        for i in range(17):
            x=-3.05+.234*i;z=2.675 if i%2==0 else 1.925
            b(x,-.286,z,.367,.075,.482,'gold')
            b(x,-.329,z+.067,.321,.018,.279,'patina')
            for u in [-.069,.069]:
                cyl(x+u,-.341,z+.048,z+.102,.037,'bronze',7)
                b(x+u,-.342,z+.006,.102,.013,.079,'bronze')
            b(x,-.33,z-.148,.236,.018,.021,'bronze')
            b(x,-.291,2.302,.14,.063,.042,'gold')
        with zone(1):
            for n in range(11):b(1.145+.201*n,-.289,2.31,.027,.072,.041,'gold')
        cyl(-3.23,-.49,.23,1.49,.185,'seal',15)
        cyl(-3.23,-.49,.23,.396,.195,'gun',15)
        cyl(-3.23,-.49,1.47,1.529,.241,'seal',14,.19)
        b(-3.23,-.673,1.21,.224,.035,.066,'inside')

def library_door():
    part(LAB,'达夫图书馆 · 南向书廊',bevel=.012)
    with local(-4.66,134.38):
        b(-.22,2.91,5.014,18.19,5.81,10.06,'brick')
        b(-.23,-.032,.697,18.35,.192,1.267,'stone')
        b(-.22,-.039,9.88,18.41,.37,.64,'limestone')
        b(-.22,-.061,10.23,18.43,.48,.137,'stoneCap')
        b(-.24,-.074,9.49,18.39,.48,.076,'slate')
        b(-.25,2.71,10.12,18.18,5.29,.12,'flat')
        for x in [-7.04,-4.25,-1.46,1.33,4.12,6.91]:
            win(x,-.048,7.57,2.422,.465,3,'glassTint','frame',False,0,.128,.041)
        for x in [-6.18,6.18]:
            win(x,-.031,1.18,2.98,3.414,3,'glass3','darkmetal',True,.79,.183)
        for x in [-2.17,2.17]:doubleDoor(x,-.057,1.18,4.06,3.396,4,'frameCu','glass3')
        b(.0,-.91,4.99,10.27,1.92,.28,'stoneCap')
        rod((-5.28,-1.89,5.071),(5.28,-1.89,5.071),.184,'offwhite',14,caps=True)
        for x in np.linspace(-4.73,4.73,10):
            rod((x,-.154,5.971),(x,-1.762,5.09),.022,'zinc',6)
            b(x,-.1,5.984,.089,.143,.142,'gun')
        for k,t in enumerate('达夫图书馆'):
            z=8.18-k*1.271
            b(-8.56,-.128,z,.52,.23,.53,'charcoal')
            label(t,-8.56,-.271,z,.341,.376,'gold','script',.024)
        for x in np.linspace(-8.54,8.31,10):b(x,.381,11.34,.143,.178,2.39,'timber')
        for z in [10.45,12.424]:b(-.1,.412,z,17.41,.185,.132,'timber')
        for x in np.arange(-8.73,8.43,.221):b(x,2.07,12.528,.104,4.88,.194,'timber')
        for y in [.27,2.2,4.16]:b(.0,y,12.371,17.66,.109,.166,'timber')
        for x in np.linspace(-7.88,7.97,12):
            plant('privet',x,1.11,1.1,1.91,10.07)
        for x in [-4.37,4.37]:
            cyl(x,-1.37,1.24,1.76,.264,'aged',14,.371)
            plant('palm',x,-1.37,1.63,1.94,1.64)
        B(-9.46,8.71,-2.48,.241,.073,1.24,'steps')
        # L-shaped steps continue towards the gallery in campus.py.
        # Upper reading room behind the pergola
        b(.06,5.42,14.25,16.68,.748,7.35,'brickD')
        for x in np.linspace(-6.95,6.95,5):win(x,5.039,13.86,2.32,2.65,3,'glass','frame',False)
        b(.16,5.03,18.07,17.36,.37,.278,'limestone')
        b(.16,5.09,18.239,17.48,.51,.127,'stoneCap')
    part(LAB,'达夫图书馆 · 书库与阅览楼',bevel=.018)
def landmarks():
    part('13  香樟林与庭院','立人雕塑 · 花岗石',bevel=.009)
    with local(60.66,86.25,-71):
        b(0,.31,.166,3.92,1.322,.318,'archstone')
        for s in [-1,1]:
            X=s*1.163;u=-s*.274
            t0=X-.307;t1=X+.311;z=3.138 if s>0 else 3.269
            v=[(t0,-.34,.018),(t1,-.34,.018),(t1,.28,.018),(t0,.28,.018),(u-.29,-.34,z),(u+.29,-.34,z),(u+.29,.28,z),(u-.29,.28,z)]
            mesh(v,BOXF,'stone')
        for j in range(5):
            u=j*.32-1
            v=2.75-j*.511
            rod((u,-.297,v),(u,-.641,v),.206,'archstone',14,caps=True)
    part(GARDEN,'艾青诗碑 · 轮廓示意')
    with local(-82.18,61.17,-19.17):
        rock(0,0,1.161,1.84,.446,1.458,'archstone',44,.076,21,11)
        ell(.66,-.396,1.881,.212,.051,.228,'patina',19,13)
        for i in range(3):
            for k in range(4):
                z=.747+i*.391+k*.065
                w=1.532 if i<2 else 1.19
                b(-.411,-.466,z,w,.011,.014,'stone')
        for i in range(17):plant('flowers',i*.252-2.093,-.54,.463,.91,.039)
        b(.0,-1.23,.139,.83,.627,.207,'stone')
        b(.0,-1.23,.263,.618,.417,.056,'bronze')
        label('艾青诗碑',0,-1.23,.297,.421,.093,'gold','hei',.006,True)
    part(LAB,'北廊 · 校园纪念墙',bevel=.004)
    # Narrow gallery wall with plaques, beside the seated sculpture
    with local(18.87,165.58,162):
        b(-.153,.911,.982,1.62,.213,1.896,'archstone')
        b(.01,.911,1.736,1.938,.268,.311,'stone')
        for k in range(9):b(-.648+k*.136,.79,1.276,.058,.061,.29,'stone')
        b(.0,-1.46,.136,.613,.467,.211,'stone')
        b(.0,-1.46,.26,.554,.401,.054,'bronze')
