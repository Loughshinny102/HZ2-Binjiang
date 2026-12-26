"""Lighting studies based on the modelled lamp positions. All scenic lighting is switchable."""
from math import radians,sin,cos,atan2,pi
from mathutils import Vector
import bpy,numpy as np
collection='光 · 暮色照明'
def build_lights(db,data,addobj):
    def area(p,w,h,watts,c,name='廊灯',angle=0,target=None):
        d=bpy.data.lights.new(name,'AREA')
        d.shape='RECTANGLE';d.size=w;d.size_y=h
        d.energy=watts;d.color=c;d.spread=2.46
        o=addobj(name,d,'光 · 展陈' if name.startswith(('铭牌','小食')) else collection);o.location=p
        if target is not None:o.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler()
        else:o.rotation_euler.z=angle
        o.hide_select=True
    def spot(p,target,watts,c,degrees,name):
        l=bpy.data.lights.new(name,'SPOT')
        l.energy=watts;l.color=c;l.spot_blend=.76;l.spot_size=radians(degrees);l.shadow_soft_size=.28
        ob=addobj(name,l,collection);ob.location=p
        ob.rotation_euler=(Vector(target)-Vector(p)).to_track_quat('-Z','Y').to_euler();ob.hide_select=True
    warm=(1.,.557,.264);ivory=(1.,.785,.571);pearl=(1.,.897,.806)
    for g in db['groups']:
        if 'light' not in g['mats']:continue
        V=data[g['key']+'v'];f=data[g['key']+'f'][data[g['key']+'m']==g['mats'].index('light')]
        p=V[f[f[:,3]!=-1]]
        n=int(g['col'][:2]);name=g['name']
        if not len(p):continue
        normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);sel=normal[:,2]<-.029
        for poly in p[sel]:
            x,y,z=map(float,poly.mean(0))
            if z<.783:continue
            a,b=poly[1]-poly[0],poly[2]-poly[1]
            angle=atan2(a[1],a[0])
            w,h=np.linalg.norm(a),np.linalg.norm(b)
            energy,clr={2:(26,ivory),3:(25,pearl),4:(3.6,warm),9:(104,pearl),12:(71.3,ivory),15:(273,warm)}.get(n,(16,ivory))
            area((x,y,z-.042),w,h,energy,clr,name+' · 光',angle)
        if n==7:
            # Round lights under the covered walkway.
            groups={}
            for pp in p:
                x,y,z=pp.mean(0)
                key=tuple(round(float(q)*.75) for q in (x,y))
                groups.setdefault(key,[]).append(pp.mean(0))
            used=[]
            for points in groups.values():
                if len(points)<8:continue
                center=np.mean(points,axis=0)
                if any(np.linalg.norm(center-q)<1.9 for q in used):continue
                used.append(center)
                area((center[0],center[1],center[2]-.174),.31,.31,13.14,ivory,'长廊 · 筒灯')
    area((-89.71,131.19,3.32),5.92,1.09,110,pearl,'铭牌 · 洗墙',target=(-89.81,134.23,1.83))
    for i,x in enumerate([-101,-94.24,-86.38,-78.76]):
        area((x,226.89+(x+101)*.011,2.306),3.91,.33,11.6,warm,'小食 · 餐车',target=(x,227.79+(x+101)*.011,1.42))
        area((x,227.94+(x+101)*.011,1.984),3.79,.21,15.61,ivory,'小食 · 展柜',target=(x,227.61+(x+101)*.011,1.31))
    for y in [220.27,226.31]:
        for i in range(5):
            area((-97.78+i*5.71,y,2.916),1.4,.31,54,warm,'美食街 · 廊灯')
    for x in [-16.,24.4]:area((x,6.99,4.45),1.7,.67,41,ivory,'南门 · 柱灯')
    for x in [-.6,3.58,7.64]:
        area((x,2.973,1.34),2.82,.41,28.3,ivory,'校名 · 线光',target=(x,6.1,1.6))
    for x in [-21.65,28.66]:
        area((x,63.6,3.72),2.31,.62,82,ivory,'教学楼 · 花坛灯',target=(x,72,4.1))
    for x in [7.33-3.43,7.33+3.43]:
        spot((x,32.52,.78),(7.33,35.51,1.48),230,(.786,.912,1.),66,'涌泉 · 水光')
    for x in [-3.56,.53,4.31,11.06,15.08,18.21]:
        spot((x,51.7-.0186*(x-7.60)**2,.47),(x,53.3-.0186*(x-7.60)**2,1.45),42,warm,71,'竖壁 · 洗墙')
    # Grazing light on the diagonal brick entry facade and clock.
    a=radians(46.06)
    def loc(x,y,z):return (-62.85+x*cos(a)-y*sin(a),31.91+x*sin(a)+y*cos(a),z)
    for x in [1.9,6.31,52.32]:
        spot(loc(x,-3.05,1.13),loc(x,.12,8.6),432,warm,57,'门厅 · 洗墙')
    for x in [12.1,24.51,36.35,48.27]:
        area(loc(x,-1.39,6.03),5.3,.61,43.5,warm,'檐下 · 反射',target=loc(x,-.14,9.42))
    spot(loc(5.32,-6.4,15.48),loc(5.92,.0,18.18),345,ivory,66,'钟面')
    for x in [40.7,46.18]:
        spot(loc(x,-7.38,16.31),loc(x,-4.12,23.32),537,ivory,55,'塔楼 · 檐口')
        spot(loc(x,-7.23,2.43),loc(x,-4.18,10.92),344,warm,44,'塔楼 · 侧翼')
    for z in [4.53,8.56,12.59,16.62]:
        area(loc(43.44,-2.18,z),2.1,.47,21,pearl,'转角 · 楼梯间')
    area(loc(43.44,-5.38,26.42),6.2,.51,88,ivory,'塔尖',target=loc(43.44,-2.21,28.10))
    area(loc(24.74,-3.75,1.51),7.81,.28,14.1,ivory,'迎宾花台',target=loc(24.74,-1.25,1.43))
    for x in [-17,-7,3,13,23]:
        spot((x,66.62,.51),(x,70.86,8.2),294,warm,52,'教学楼 · 立面')
    for x,y in [(-6.8,22.36),(-18.31,41.41),(23.44,46.8),(19.8,43.36),(-77.4,100.6),(-53.67,88.16),(-68.71,111.719)]:
        spot((x,y,.61),(x+1.63,y+.67,6.21),118,ivory,66,'树木 · 地灯')
    for x,y,z,qx,qy,qz in [(-68.8,86.97,2.31,-72.36,92.7,2.27),(-58.3,92.4,1.14,-54.3,95.22,3.36),(-61,97.1,2.37,-55.2,102.54,4.6),(-52,103.21,1.28,-55.11,110.41,4.54)]:
        area((x,y,z),1.69,.38,24,(1.,.746,.536),'花径 · 侧光',target=(qx,qy,qz))
    area((-63.54,102.19,1.21),3.66,.32,54.2,ivory,'月桥',target=(-59.77,105.4,1.29))
    for x,y in [(-62.66,108.7),(-58.49,101.04)]:
        area((x,y,1.35),.57,.29,8.3,warm,'桥边 · 路缘灯')
    spot((-61.38,103.71,.33),(-59.77,105.4,.912),36,ivory,68,'拱洞 · 石桥')
    for x in [-72,-67,-62,-57,-52]:
        spot((x,114.782,.67),(x,120.37,3.49),149,ivory,56,'长廊 · 步道')
    for x,y,X,Y in [(-75.5,87.21,-70.2,93),(-54.22,91.4,-59.31,96.7),(-66.28,106.58,-62.25,108.28),(-54,111,-53,105)]:
        spot((x,y,.42),(X,Y,1.6),143,warm,54,'园路 · 石桥')
    # Theatre lettering, timber reading kiosk and freestanding bronze bell.
    # Grazing sources are artistic dusk lighting, not an electrical plan.
    def stage(x,y,z):
        a=radians(35.57)
        return -99.782+x*cos(a)-y*sin(a),101.897+x*sin(a)+y*cos(a),z
    for x in [-2.65,.0,2.65]:
        area(stage(x,-5.81,3.89),1.94,.53,36,ivory,'箴华 · 门灯',angle=radians(35.57))
    area(stage(0,-6.47,4.163),4.84,.15,18.,ivory,'箴华 · 匾额',target=stage(0,-5.79,4.69))
    for x in [-5.31,5.31]:
        spot(stage(x,-8.23,.362),stage(x,-5.31,4.71),342,warm,54,'箴华 · 花台')
    for x in [-2.63,3.56]:
        spot(stage(x,-4.93,5.91),stage(x,-1.14,10.16),394,ivory,59,'箴华 · 山墙')
    for x in [-10.14,-6.21]:
        area((x,179.61,2.897),2.51,.22,26,warm,'书亭 · 书架',target=(x,181.83,1.66))
        area((x,178.15,2.903),2.32,.17,15,ivory,'书亭 · 扉页')
    for x in [-12.51,-3.91]:
        spot((x,177.64,.422),(x,180.48,3.62),124,ivory,51,'书亭 · 树冠')
    for sy in (-1,1):
        spot((30.44,122.92+sy*2.58,.393),(28.09,122.92+sy*.37,3.13),174,ivory if sy<0 else pearl,43,'赤子之钟 · 青铜')
        spot((25.23,122.92+sy*2.13,.42),(28.11,122.92+sy*.986,3.76),114,warm,47,'赤子之钟 · 轮廓')
        spot((18.89,122.09+sy*5.22,.398),(15.16,122.09+sy*8.81,4.51),165,ivory,49,'赤子广场 · 竹影')
    spot((23.44,128.43,.522),(20.79,129.97,1.21),93,warm,43,'画架 · 洗墙')
    # Warm reflected strip at the gallery, with a faint high rim.
    area((32.71,119.19,4.08),1.44,4.17,226,ivory,'赤子之钟 · 廊下反光',target=(28.09,122.92,2.93))
    area((29.54,127.037,3.34),1.06,3.74,88,warm,'赤子之钟 · 侧光',target=(28.09,122.92,2.86))
    area((26.21,125.14,4.97),.83,1.92,106,ivory,'赤子之钟 · 夕晖',target=(28.09,122.92,3.57))
    area((31.42,122.31,3.12),.22,1.82,11,pearl,'赤子之钟 · 铭文',target=(28.09,122.92,2.9))
    spot((25.91,128.18,.62),(22.11,131.17,3.74),312,ivory,57,'赤子广场 · 竹林')
    spot((-73.61,103.19,2.166),(-71.32,101.56,1.028),39,ivory,49,'湖岸 · 坐像')
    # Stone portico, ground-level stairs and suspended linear pool lights.
    for x in (140.47,148.41,156.35):
        area((x,197.64,8.06),4.48,1.021,103.7,ivory,'鹤琴书院 · 门廊')
        area((x,197.44,7.903),3.1,.42,61,pearl,'鹤琴书院 · 玻璃',target=(x,200.36,4.158))
    for x in (125.26,136.54,144.46,152.38,160.31,171.65):
        spot((x,191.82,.561),(x,196.67,7.331),537,warm,36,'综合楼 · 柱身')
    for x in (132.68,140.46,148.41,156.35,164.14):
        spot((x,194.16,10.624),(x,199.72,17.911),482,ivory,33,'综合楼 · 线脚')
    for x in (70.77,75.61,80.11,84.69,89.16):
        area((x,168.71,8.02),1.57,.52,42.7,pearl,'泳馆 · 框架')
        spot((x,162.44,.49),(x,168.49,7.034),288,ivory,43,'泳馆 · 砖墙')
    for y in (174.38,185.13,195.66,206.87,217.77):
        if y<178:area((96.52,y-.39,8.172),1.438,.64,37,warm,'泳馆 · 侧廊')
        else:area((108.11,y,4.01),1.313,.63,29,warm,'公寓 · 檐侧',target=(106.74,y,2.811))
        area((115.04,y+5.15,4.763),1.106,.57,51,ivory,'教师公寓 · 过道')
    for x,y in ((49.52,161.58),(61.642,164.628),(94.453,164.86),(116.663,179.11),(131.71,184.241),(160.67,192.711),(180.36,196.1)):
        area((x,y,4.96),.938,.684,132,pearl,'北径 · 路灯')
    for x in [53.,65.,75.,88.]:area((x,155.74,7.52),4.42,.7,37,pearl,'球场北径')
    for y in [25.,30.,35.,40.,45.]:area((45,y,4.88),2,.73,21,ivory,'君复体育馆')
    for y in [23.73,45.83]:
        spot((43.29,y,.472),(48.27,y,8.67),558,ivory,61,'体育馆 · 砖墙')
    for x in [-42.,-26.,-10.,6.,23.,37.]:
        area((x,186,4.68),2.4,.53,24.6,ivory,'公寓 · 入口')
    for x in [-110.,-104.,-98.,-92.]:
        area((x,156.45,3.31),1.54,.36,17.5,ivory,'餐厅 · 入口')
    for x in [-105.6,-99.74,-93.97]:
        area((x,157.84,4.423),4.1,.46,73,ivory,'餐厅 · 门廊')
        spot((x,154.78,.51),(x,157.41,5.18),210,ivory,53,'餐厅 · 台阶')
    for x in [-108.6,-102.79,-96.85,-90.77]:
        area((x,156.69,6.08),2.66,.33,62,warm,'餐厅 · 二层',target=(x,159.78,8.25))
    for x in [-8.,-4.1]:
        area((x,131.44,4.59),3.3,.38,52,ivory,'达夫 · 门廊')
    for z in [3.65,6.67]:
        area((-13.51,131.27,z),.209,2.827,12.1,ivory,'达夫 · 匾额',target=(-13.281,132.43,z+.25))
    for x in [-12.32,-6.22,.893,3.02]:
        spot((x,130.43,1.36),(x,132.71,8.31),193,warm,44,'达夫 · 阅览楼')
    for y in [206.53,215.44]:
        spot((200.37,y,.474),(195.69,y+1.74,3.18),241,ivory,63,'东侧 · 砖墙')
        area((197.33,y,5.28),1.41,1.17,226,ivory,'东侧 · 路灯')
    for x,y in [(-106.71,148.23),(-88.61,150.81),(201.8,201.1),(196.1,220.81)]:
        spot((x,y,.62),(x+.62,y-1.16,5.17),187,warm,49,'林荫 · 行道树')
    col=bpy.data.collections.get(collection)
    if col:col.hide_render=col.hide_viewport=True
def set_lights(typ):
    enabled=typ in ['blue','rose','embers','azure','gold']
    col=bpy.data.collections.get(collection)
    if col:col.hide_render=col.hide_viewport=not enabled
    for mat in bpy.data.materials:
        if not mat.node_tree:continue
        n=mat.node_tree.nodes
        q=n.get('窗内灯光')
        if q:q.outputs[0].default_value=q['夜值']*(.55 if typ in ('blue','azure') else .47) if enabled else 0.
        if mat.name=='HZ · light':
            for p in n:
                if p.type=='BSDF_PRINCIPLED':
                    p.inputs['Emission Strength'].default_value=12.36 if enabled else 2.65
        if mat.name in ['HZ · leaf','HZ · leaf2','HZ · leaf3','HZ · leaf4','HZ · willow','HZ · bamboo','HZ · petal','HZ · petal2','HZ · petal3','HZ · petal4','HZ · petal5']:
            for p in n:
                if p.type=='BSDF_PRINCIPLED':
                    p.inputs['Emission Strength'].default_value=.009 if enabled else (.24 if 'petal' in mat.name else .058)
