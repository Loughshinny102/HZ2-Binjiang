"""Transient objects for the photography plates only. Distances are in metres.
The folded sheet, starting equipment and precipitation are artistic staging.
They do not enter the measured model or the comparison views.
"""
import bpy,math,random
from math import sin,cos,tau,radians
from mathutils import Vector,Matrix

def mesh(scene,name,verts,faces,mats,indices=None,smooth=False,bev=0.):
    data=bpy.data.meshes.new(name)
    data.from_pydata(verts,[],faces)
    data.update()
    ob=bpy.data.objects.new(name,data)
    scene.collection.objects.link(ob)
    for m in mats:data.materials.append(m)
    if indices:data.polygons.foreach_set('material_index',indices)
    if smooth:data.polygons.foreach_set('use_smooth',[True]*len(faces))
    if bev:
        mod=ob.modifiers.new('折边','BEVEL')
        mod.width=bev;mod.segments=3
        mod.harden_normals=True
        ob.modifiers.new('面法线','WEIGHTED_NORMAL')
    return ob

def material(name,col,rough=.49,metal=0.,thin=0.):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nt=m.node_tree
    p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*col,1.)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    if thin:
        out=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        trans=nt.nodes.new('ShaderNodeBsdfTranslucent')
        trans.inputs['Color'].default_value=(*col,1.)
        mix=nt.nodes.new('ShaderNodeMixShader')
        mix.inputs[0].default_value=thin
        nt.links.new(p.outputs[0],mix.inputs[1])
        nt.links.new(trans.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],out.inputs[0])
    return m

def film(name,col,strength,opacity):
    m=bpy.data.materials.new(name);m.use_nodes=True
    nt=m.node_tree;nt.nodes.clear()
    light=nt.nodes.new('ShaderNodeEmission')
    light.inputs[0].default_value=(*col,1.)
    light.inputs[1].default_value=strength
    trans=nt.nodes.new('ShaderNodeBsdfTransparent')
    mix=nt.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value=opacity
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(trans.outputs[0],mix.inputs[1])
    nt.links.new(light.outputs[0],mix.inputs[2])
    nt.links.new(mix.outputs[0],out.inputs[0])
    return m

def view(s):
    # Physical film gate. x,y are fractions of the image from lower left.
    c=Vector(s['pos']);f=(Vector(s['look'])-c).normalized()
    right=f.cross(Vector((0.,0.,1.))).normalized()
    up=right.cross(f)
    def pt(x,y,d):
        w=36./s['lens']*d;h=w*s['frame'][1]/s['frame'][0]
        return c+f*d+right*(w*(x-.5+s.get('sx',0)))+up*(h*(y-.5)+w*s.get('sy',0))
    return pt,f,right,up

def fold(scene,s,config):
    # A dart from a ruled exercise book. The two crimped layers in the keel
    # and the upturned tips are built as separate folded sections.
    pt,f,right,up=view(s)
    loc=pt(*config['at'])
    rot=Matrix.Rotation(radians(config['yaw']),3,'Z')@Matrix.Rotation(-radians(config['pitch']),3,'Y')@Matrix.Rotation(radians(config['bank']),3,'X')
    paper=material('练习本 · 纸面',(.919,.875,.763),.62,thin=.28)
    blue=material('水线墨',(.066,.276,.545),.68,thin=.21)
    red=material('订口墨',(.621,.139,.082),.65,thin=.2)
    marks=material('笔迹',(.081,.121,.161),.644)
    nt=paper.node_tree
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=451.
    bump=nt.nodes.new('ShaderNodeBump')
    bump.inputs['Distance'].default_value=.000035
    bump.inputs['Strength'].default_value=.32
    nt.links.new(n.outputs['Fac'],bump.inputs['Height'])
    nt.links.new(bump.outputs[0],next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED').inputs['Normal'])
    verts=[];faces=[];indices=[]
    def patch(pts,index=0,inv=False):
        i=len(verts);verts.extend(tuple(loc+rot@Vector(p))for p in pts)
        row=tuple(range(i,i+len(pts)))
        faces.append(row[::-1] if inv else row);indices.append(index)
    R=random.Random(2712)
    for sign in [1,-1]:
        def skin(u,t,r=0):
            return (.167-u*(.294-.021*t),sign*(.00028+u*(.005+.087*t)),.003+u*(.012+.015*t)+r)
        def keel(u,h):
            v=skin(u,0.)
            return v[0],v[1]*(.99-.948*h),v[2]-u*.037*h
        flip=sign>0
        patch([skin(.0005,0),skin(1,0),skin(1,1),skin(.0005,1)],inv=flip)
        patch([keel(.0005,1),keel(1,1),keel(1,0),keel(.0005,0)],inv=flip)
        patch([keel(.002,1),keel(.967,1),skin(.985,.147,-.001),skin(.005,.14,-.0007)])
        patch([skin(.003,1),skin(1,1),(-.096,.097*sign,.046),skin(.003,1,-.0002)])
        def line(u0,u1,t0,t1,idx,r):
            patch([skin(u0,t0,r),skin(u1,t0,r),skin(u1,t1,r),skin(u0,t1,r)],idx)
        # Printed strokes follow the two triangular creases.
        for i in range(1,34):
            u=.028+i*.0281
            line(u-.00047,u+.00047,0.,1.,2 if i in (1,29)else 1,.000115)
            line(u-.00047,u+.00047,.151,.987,1,-.000115)
        # A few short hand-drawn waves, dashes, and diagram axes.
        for row in range(17,26):
            if row in (19,22,23):continue
            u=.028+row*.0281
            for j in range(59):
                a=.087+j*.0103
                b=u-.009+.003*sin(36*a+row)+.0016*sin(57*a)
                if R.random()<.12 or a>.33+.38*(row%3):continue
                line(b-.00071,b+.00071,a,a+.011,3,.000179)
        line(.623,.651,.081,.091,3,.000177)
    ob=mesh(scene,'习题纸飞机',verts,faces,[paper,blue,red,marks],indices)
    # Keep the apparent scale of the ruled lines and thin edges in close-up.
    if config.get('dust',False):
        v=[];faces=[];k=[]
        for j in range(710):
            p=pt(R.uniform(-.08,1.08),R.uniform(-.08,1.08),R.uniform(.19,6.78))
            r=R.uniform(.00005,.00088)
            i=len(v);v.extend(tuple(p+r*(right*cos(t*tau/5)+up*sin(t*tau/5)))for t in range(5))
            faces.append(tuple(range(i,i+5)));k.append(R.choices([0,1,2],[14,5,1])[0])
        dust=mesh(scene,'光里的微尘',v,faces,[film('漂尘',(.98,.8,.62),p,.62)for p in (.74,2.1,8.5)],k)
        dust.visible_shadow=False;dust.visible_glossy=False;dust.visible_diffuse=False

def shower(scene,s,config):
    """Wind-blown line segments distributed per cubic metre, with transparent
    tails. Shutter duration controls length, depth of field is the camera's.
    Ring fronts on the actual lake are placed inside its top-surface triangles.
    """
    pt,f,right,up=view(s);R=random.Random(3401)
    duration=config.get('shutter',.018)
    wind=Vector(config.get('wind',(1.15,.72,0.)))
    dmin,dmax=config.get('range',(.41,19.))
    bright=config.get('value',1.)
    sh=[film('雨丝',(.691,.82,1.),a*bright,o) for a in (.47,1.16,2.6,7.6) for o in tuple(t*config.get('veil',1.) for t in (.056,.192,.372))]
    v=[];faces=[];k=[]
    # The covered walk behind the line of tables shelters the paving.
    line=config.get('shelter')
    for j in range(config.get('drops',6300)):
        d=(dmin**2+R.random()*(dmax**2-dmin**2))**.5
        xyz=pt(R.uniform(-.124,1.124),R.uniform(-.12,1.12),d)
        if xyz.z<.162:continue
        if line and xyz.y<line:continue
        r=(.00048+.00137*R.random()**1.7)*config.get('radius',1.)
        direction=duration*(wind+Vector((R.uniform(-.43,.43),R.uniform(-.32,.32),-5.6-1150*r)))
        u=f.cross(direction).normalized()*r
        b=len(v)
        for a,w in ((-.5,.348),(-.34,.842),(.34,1.),(.49,.24)):
            v.extend(tuple(xyz+direction*a+sign*w*u)for sign in (1,-1))
        shade=R.choices([0,1,2,3],[20,19,7,1])[0]
        for i in range(3):
            start=b+i*2
            faces.append((start,start+1,start+3,start+2));k.append(shade*3+([0,1,0]if r<.00114 else [0,2,1])[i])
    rain=mesh(scene,'对流雨',v,faces,sh,k)
    rain.visible_shadow=False;rain.visible_diffuse=False;rain.visible_glossy=False
    if not config.get('rings'):return
    mat=bpy.data.materials['HZ · lake']
    lake=next(o for o in scene.objects if o.type=='MESH' and '水体与山石' in o.name and mat.name in o.data.materials)
    h=lake.data.materials.find(mat.name)
    tri=[p for p in lake.data.polygons if p.material_index==h]
    weights=[p.area for p in tri]
    v=[];faces=[]
    for t in R.choices(tri,weights=weights,k=3100):
        corners=[lake.matrix_world@lake.data.vertices[i].co for i in t.vertices]
        a,b=R.random(),R.random()
        if a+b>1:a,b=1-a,1-b
        c=corners[0]+(corners[1]-corners[0])*a+(corners[2]-corners[0])*b
        depth=(c-Vector(s['pos'])).dot(f)
        if not .32<depth<14 or abs((c-Vector(s['pos'])).dot(right))>depth*.78:continue
        radius=R.uniform(.013,.166)
        count=40 if depth<6.6 else 23
        scale=R.uniform(.00043,.00118)
        for i in range(3 if radius>.079 and depth<8 else 1):
            rad=radius-.019*i
            phase=R.random()*tau
            for j in range(count):
                angle=j*tau/count
                ripple=cos(3.*angle+phase)*.0021
                for dr,amp in ((-.007,-.21),(-.0037,.36),(0.,.91),(.0037,.38),(.007,-.28)):
                    v.append((c.x+cos(angle)*(rad+dr+ripple),c.y+sin(angle)*(rad+dr+ripple),c.z+scale*amp*.76**i))
            base=len(v)-count*5
            for j in range(count):
                for w in range(4):
                    a=base+j*5+w;b=base+((j+1)%count)*5+w
                    faces.append((a,a+1,b+1,b))
    ob=mesh(scene,'湖面环纹',v,faces,[mat],smooth=True)
    ob.visible_shadow=False

def sycamore(scene,s,config):
    """Five principal lobes, serrated edges, folded veins and a bent petiole."""
    rng=random.Random(451)
    pt,f,right,up=view(s)
    basis=Matrix((right,up,-f)).transposed()
    verts=[];faces=[];mi=[]
    from mathutils import Euler
    mats=[]
    for name,light,faded,base in [
        ('琥珀',(.997,.61,.053),(.796,.286,.013),(.106,.028,.002)),
        ('橙红',(.971,.271,.024),(.579,.063,.008),(.127,.019,.006)),
        ('麦黄',(.941,.763,.161),(.749,.416,.055),(.171,.113,.016))
    ]:
        m=material('悬铃木 · '+name,light,.548,thin=.541)
        nt=m.node_tree;make=nt.nodes.new;link=nt.links.new
        leaves=[n for n in nt.nodes if n.type in ('BSDF_TRANSLUCENT','BSDF_PRINCIPLED')]
        coord=make('ShaderNodeTexCoord')
        noise=make('ShaderNodeTexNoise')
        link(coord.outputs['Object'],noise.inputs['Vector'])
        noise.inputs['Scale'].default_value=46.
        noise.inputs['Detail'].default_value=7.5
        noise.inputs['Roughness'].default_value=.618
        ramp=make('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].position=.27
        ramp.color_ramp.elements[0].color=(*base,1.)
        ramp.color_ramp.elements[1].position=.634
        ramp.color_ramp.elements[1].color=(*light,1.)
        ramp.color_ramp.elements.new(.472).color=(*faded,1.)
        link(noise.outputs['Fac'],ramp.inputs['Fac'])
        texture=make('ShaderNodeTexNoise')
        link(coord.outputs['Object'],texture.inputs['Vector'])
        texture.inputs['Scale'].default_value=824.
        texture.inputs['Detail'].default_value=3.83
        texture.inputs['Roughness'].default_value=.537
        bump=make('ShaderNodeBump')
        bump.inputs['Distance'].default_value=.00016
        bump.inputs['Strength'].default_value=.56
        link(texture.outputs['Fac'],bump.inputs['Height'])
        spots=make('ShaderNodeTexVoronoi');spots.distance='EUCLIDEAN'
        link(coord.outputs['Object'],spots.inputs['Vector'])
        spots.inputs['Scale'].default_value=119.
        st=make('ShaderNodeMapRange')
        st.inputs[1].default_value=.02;st.inputs[2].default_value=.137
        link(spots.outputs['Distance'],st.inputs[0])
        mix=make('ShaderNodeMixRGB')
        link(st.outputs[0],mix.inputs[0]);link(ramp.outputs[0],mix.inputs[2])
        mix.inputs[1].default_value=(*base,1.)
        for n in leaves:
            link(mix.outputs[0],n.inputs[0]);link(bump.outputs[0],n.inputs['Normal'])
        mats.append(m)
    mats.extend([material('金色脉络',(.871,.517,.105),.43,thin=.275),
       material('叶柄',(.438,.168,.011),.38,thin=.112)])
    lobes=[-92,-43,0,43,92]
    angles=[0,6,10,15.4,18,23.8,27.1,34,38,43,49,57,60,68,74,77,84,89,92,97,102,108,113,119,125,129,136,142]
    reach=[1.05,.856,.813,.842,.738,.536,.643,.785,.766,.969,.763,.677,.697,.428,.453,.531,.584,.573,.723,.579,.472,.484,.394,.373,.255,.247,.151,.041]
    def leaf(loc,tilt,rad,ink,hero=False):
        rot=basis@Euler(tuple(radians(x)for x in tilt),'XYZ').to_matrix()
        bend=rng.uniform(.28,.68)
        roll=rng.uniform(-.08,.113)
        phase=rng.random()*tau
        rmod=[rng.uniform(.951,1.057)for i in range(5)]
        def world(v):return tuple(loc+rot@Vector(v)*rad)
        def add(si,k):
            faces.append(si);mi.append(k)
        def point(angle,u,offset=0.):
            a=abs(angle);i=1
            while a>angles[i] and i<len(angles)-1:i+=1
            t=(a-angles[i-1])/(angles[i]-angles[i-1])
            d=(reach[i]*t+reach[i-1]*(1-t))
            near=min(range(5),key=lambda k:abs(lobes[k]-angle))
            d*=rmod[near]
            d*=1.+.0126*sin(4.981*angle)+.0063*cos(6.4*angle+phase)
            r=u*d
            x=sin(radians(angle))*r;y=cos(radians(angle))*r
            crease=math.exp(-((angle-lobes[near])*.144)**2)
            z=(bend*(x*x-.37*y*y)+.137*x*y+.074*sin(x*6.3+phase)*r*r+.032*cos(y*11.-x*3.)*r+
                .065*crease*r+.017*sin(x*21.+y*13.1)*u**4+.022*cos(angle*.77+phase)*u**6+roll*y+offset)
            return world((x,y,z))
        nr=34 if hero else 7
        nc=568 if hero else 84
        b=len(verts);verts.append(world((0,0,0)))
        for j in range(nc+1):
            a=-142+284*j/nc
            for i in range(1,nr+1):
                k=len(verts);verts.append(point(a,i/nr))
                if j and i>1:add((k-nr-1,k-1,k,k-nr),ink)
                elif j:add((b,k,k-nr),ink)
        def tube(nodes,radii,ink,sides):
            prev=None
            for i,mid in enumerate(nodes):
                shift=Vector(nodes[min(len(nodes)-1,i+1)])-Vector(nodes[max(0,i-1)])
                u=shift.cross(rot.col[2]).normalized()
                v=shift.normalized().cross(u)
                base=len(verts)
                for j in range(sides):
                    a=tau*j/sides
                    verts.append(tuple(Vector(mid)+radii[i]*(u*cos(a)+v*sin(a))))
                    if prev is not None:
                        k=(j+1)%sides;add((base+j,prev+j,prev+k,base+k),ink)
                prev=base
        # Main veins and alternate branches are raised just above the blade surface.
        if hero:
            for side in lobes:
                tube([point(side,i/nr,.001)for i in range(nr+1)],
                     [rad*(.0039-.00335*i/nr) for i in range(nr+1)],3,8)
                for j in range(7):
                    for sign in [-1,1]:
                        lo=.21+.094*j+(sign<0)*.032
                        a0=side+sign*rng.uniform(.65,1.5)
                        diff=(1.-lo)*rng.uniform(15.,28.)
                        axis=[point(a0+sign*diff*(i/16)**.844,lo+(.968-lo)*(i/16),.0006)for i in range(17)]
                        tube(axis,[rad*(.00192-.00166*i/16)for i in range(17)],3,5)
        tcount=18 if hero else 6
        curve=[world((.26*(i/tcount)**2,-.72*i/tcount,-.135*sin(i/tcount*3.)))for i in range(tcount+1)]
        tube(curve,[rad*(.0046+.008*(i/tcount)**8+.0011*cos(i/tcount*2.6)) for i in range(tcount+1)],4,9)
    for i in range(config.get('near',1)):
        leaf(pt(*config['at']),config['turn'],config.get('r',.1191),config.get('ink',0),True)
        if config.get('rim',0):
            # Small warm backlight aimed at the nearer leaf. Transmission,
            # folding shadows and veins are all solved by Cycles.
            loc=pt(*config['at'])
            lamp=bpy.data.lights.new('叶脉 · 逆光','SPOT')
            lamp.color=(1.,.93,.772)
            lamp.energy=config['rim']
            lamp.shadow_soft_size=.060
            lamp.spot_size=radians(47.);lamp.spot_blend=.42
            lamp.volume_factor=.025
            obj=bpy.data.objects.new(lamp.name,lamp)
            obj.location=loc+f*.507+up*.162+right*.183
            obj.rotation_euler=(loc-obj.location).to_track_quat('-Z','Y').to_euler()
            scene.collection.objects.link(obj)
    for i in range(config.get('count',49)):
        d=rng.uniform(3.,16.)
        x,y=rng.uniform(.12,1.03),rng.uniform(.06,1.078)
        pos=pt(x,y,d)
        if pos.z<.183:continue
        leaf(pos,[rng.uniform(-95,98),rng.uniform(-125,71),rng.uniform(-180,180)],
             rng.uniform(.058,.115),rng.randrange(3))
    mesh(scene,'风里的悬铃木叶',verts,faces,mats,mi,smooth=True)

def junction(scene,s,config):
    # Dongxin Avenue is a separate, coarser mesh for distant views.
    # Apply a sub-millimetre height for its paint in this wet, low-angle shot.
    road=next(ob for ob in scene.objects if '东信大道 · 车道与绿化带'==ob.name and ob.type=='MESH')
    marks=set()
    for poly in road.data.polygons:
        if poly.material_index in (2,3):marks.update(poly.vertices)
    z0=road.location.z
    moved=0
    for i in marks:
        v=road.data.vertices[i];z=v.co.z+z0
        if -.024<z<-.011:
            v.co.z=-.03179+(z+.023)*.014-z0
            moved+=1
    road.data.update()
    assert moved>120,moved
    print('STUDIO avenue paint',moved,flush=True)

def add(scene,s):
    for typ,config in s['extras'].items():
        {'fold':fold,'rain':shower,'blocks':blocks,'sycamore':sycamore,'junction':junction}[typ](scene,s,config)

def blocks(scene,s,config):
    """Staged training blocks aligned with the model's 0.30° track axis."""
    # A few millimetres of separation prevent z-fighting in the web
    # model. For a 25 cm high lens, lay the painted marks on the rubber.
    track=next(obj for obj in scene.objects if obj.type=='MESH' and
               '八道塑胶跑道' in obj.name and obj.data.materials.get('HZ · run'))
    deck=set();paint=set()
    for face in track.data.polygons:
        name=track.data.materials[face.material_index].name
        if name=='HZ · run':deck.update(face.vertices)
        elif name in ('HZ · trackPaint','HZ · yellow'):paint.update(face.vertices)
    assert deck and paint and deck.isdisjoint(paint)
    z0=track.location.z
    surface=max(track.data.vertices[i].co.z for i in deck)+z0
    lift=[track.data.vertices[i].co.z+z0-surface for i in paint]
    assert .0001<min(lift) and max(lift)<.0041
    for i in paint:
        v=track.data.vertices[i]
        v.co.z=surface-z0+.00110+(v.co.z+z0-surface)*.041
    track.data.update()
    numbers=[]
    for obj in scene.objects:
        if not (obj.name.startswith('字 · ') and obj.type=='MESH'
                and any(c.name.startswith('08  田径场')for c in obj.users_collection)
                and obj.data.materials.get('HZ · trackPaint')):continue
        assert abs(obj.location.z-surface)<.002 and abs(obj.rotation_euler.x)<.0001
        obj.location.z=surface+.00117
        obj.scale.z*=.023
        numbers.append(obj.name.removeprefix('字 · ')[0])
    assert sorted(numbers)==sorted('12345678'*2),numbers
    print('STUDIO track paint',len(numbers),'numbers',len(paint),'paint vertices, surface',round(surface,6),flush=True)
    metal=material('发丝铝',(.41,.47,.51),.316,.856)
    dark=material('固定销',(.075,.087,.093),.245,.729)
    shoe=material('防滑块',(.049,.055,.058),.693)
    pad=material('橡胶踏面',(.029,.168,.296),.571)
    yellow=material('调整标记',(.927,.589,.082),.419)
    ink=material('刻度',(.037,.038,.054),.713)
    ms=[metal,dark,shoe,pad,yellow,ink]
    theta=Matrix.Rotation(radians(.30),3,'Z');base=Vector((168.72,102.48,surface+.00008))
    for lane in config.get('lanes',[3,4,5]):
        anchor=base+theta@Vector((-.0-(120/math.pi-.30)-(lane-.5)*1.22,-40.56,0.))
        v=[];faces=[];k=[]
        def corner(pos):return tuple(anchor+theta@Vector(pos))
        def shape(points,sides,ink):
            b=len(v);v.extend(corner(p)for p in points)
            faces.extend(tuple(b+t for t in side)for side in sides);k.extend([ink]*len(sides))
        def box(pos,size,ink,slope=0.):
            R=Matrix.Rotation(radians(slope),3,'X')
            pts=[Vector(pos)+R@Vector((i*size[0]/2,j*size[1]/2,l*size[2]/2))for l in [-1.,1.]for i,j in ((-1,-1),(1,-1),(1,1),(-1,1))]
            shape(pts,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i)for i in range(4)],ink)
        def cyl(pos,r,thick,ink,angle=0,n=14):
            rot=Matrix.Rotation(radians(angle),3,'Y')
            pts=[Vector(pos)+rot@Vector((r*cos(tau*i/n),r*sin(tau*i/n),z))for z in [-thick/2,thick/2]for i in range(n)]
            shape(pts,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n)for i in range(n)],ink)
        box((0,0,.027),(.068,.836,.029),0)
        box((0,0,.041),(.032,.802,.0032),1)
        for a in (-.39,.39):
            box((0,a,.0065),(.259,.046,.013),2)
            box((0,a,.017),(.247,.04,.009),0)
            for x in (-.102,.102):cyl((x,a,.025),.008,.009,1,0,8)
        for j in range(22):
            y=(j-10.5)*.034
            box((0,y,.0428),(.032,.0095,.0028),5)
            for x in [-.026,.026]:box((x,y,.042),(.012 if j%5==0 else .006,.002,.002),4 if j%5==0 else 1)
        for sign in (-1,1):
            y=sign*.142+(lane-4)*.011
            x=sign*.104
            angle=-48 if sign>0 else -65
            pivot=Vector((x,y,.082))
            def place(dx,dy,dz):return pivot+Matrix.Rotation(radians(angle),3,'X')@Vector((dx,dy,dz))
            box((x,y-.041,.017),(.131,.203,.029),0)
            box((x,y-.038,.007),(.125,.218,.014),2)
            box(place(0,0,0),(.139,.174,.015),0,angle)
            box(place(0,0,.011),(.13,.166,.01),3,angle)
            for j in range(16):box(place(0,(j-7.5)*.0098,.017),(.128,.0047,.0021),3,angle)
            for side in (-1,1):
                box((x+side*.059,y-.065,.0551),(.011,.17,.026),0,31.)
                cyl((x+side*.064,y-.062,.055),.014,.018,1,90)
                cyl((x+side*.074,y-.062,.055),.009,.004,4,90,7)
                cyl((x+side*.065,y+.034,.032),.01,.02,1,90,8)
            box((sign*.026,y,.058),(.03,.051,.028),0)
            cyl((sign*.026,y,.076),.013,.017,1,0,8)
        mesh(scene,'起跑器 '+str(lane),v,faces,ms,k,bev=.00145)


