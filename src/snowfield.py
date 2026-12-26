"""Snowfall and snow caps on exposed geometry. The overhang mask is baked
with heightfield.py on the campus triangles, not drawn from a photograph.
"""
from pathlib import Path
import math,random,numpy as np
import bpy
from mathutils import Vector
R=Path(__file__).resolve().parents[1]
def create_shader():
    g=bpy.data.node_groups.new('落雪 · 向上表面与遮挡','ShaderNodeTree')
    inputs=[('原表面','Shader'),('雪量','Float'),('坡度下限','Float'),('化雪','Float')]
    for label,k in inputs:g.interface.new_socket(name=label,in_out='INPUT',socket_type='NodeSocket'+k)
    g.interface.new_socket(name='表面',in_out='OUTPUT',socket_type='NodeSocketShader')
    def node(ty,x,y,label=''):
        n=g.nodes.new(ty);n.location=x,y;n.label=label
        return n
    def new(ty,*args):return node('ShaderNode'+ty,*args)
    link=g.links.new
    def assign(src,dest):
        if isinstance(src,(float,int,tuple)):dest.default_value=src
        else:link(src,dest)
    def nmath(op,x,y,a,b,c=None):
        n=new('Math',x,y)
        n.operation=op
        assign(a,n.inputs[0]);assign(b,n.inputs[1])
        if c is not None:assign(c,n.inputs[2])
        return n.outputs[0]
    def step(x,y,a,lo,hi,start=0.,stop=1.,label=''):
        n=new('MapRange',x,y,label);n.interpolation_type='SMOOTHSTEP'
        for d,inp in zip(n.inputs,(a,lo,hi,start,stop)):assign(inp,d)
        return n.outputs[0]
    def calc(op,x,y,s,t):
        n=new('VectorMath',x,y);n.operation=op
        assign(s,n.inputs[0]);assign(t,n.inputs[1]);return n.outputs[0]
    def noise(x,y,s,scale,detail,rough):
        n=new('TexNoise',x,y);link(s,n.inputs[0]);n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=rough
        return n.outputs[0]
    base=node('NodeGroupInput',-1310,-140);out=node('NodeGroupOutput',1510,219)
    geo=new('NewGeometry',-2110,520);pos=geo.outputs['Position']
    normal=new('SeparateXYZ',-1860,70);link(geo.outputs['True Normal'],normal.inputs[0])
    z=new('SeparateXYZ',-1342,718);link(pos,z.inputs[0])
    uv=calc('MULTIPLY',-1615,508,calc('ADD',-1847,565,pos,(208.,32.,0.)),(1./448.,1./288.,0.))
    depth=new('TexImage',-1382,530,'垂直遮挡图 · 12.5 cm')
    depth.image=bpy.data.images.load(str(R/'assets/snow_height.png'),check_existing=True)
    depth.image.colorspace_settings.name='Non-Color';depth.interpolation='Closest';depth.extension='CLIP'
    link(uv,depth.inputs[0])
    delta=nmath('MULTIPLY_ADD',-1041,633,depth.outputs[0],-65.535,z.outputs[2])
    exposed=step(-830,676,delta,-.236,-.044,0,1,'屋檐投影')
    n0=noise(-1617,-311,pos,1.49,5.2,.65)
    n1=noise(-1616,-712,pos,.163,6.2,.728)
    n2=noise(-1616,-1118,pos,51.,3.83,.583)
    q=nmath('MULTIPLY_ADD',-1061,-298,n0,.813,-.407)
    h=nmath('ADD',-842,-197,normal.outputs[2],q)
    threshold=nmath('SUBTRACT',-619,-161,h,base.outputs[2])
    active=step(-397,-101,threshold,0.,.257)
    shade=nmath('MULTIPLY',-153,239,active,exposed)
    patch=nmath('MULTIPLY_ADD',-868,-618,n0,.38,nmath('MULTIPLY',-1132,-868,n1,.62))
    wet=nmath('SUBTRACT',-555,-632,patch,base.outputs[3])
    melting=step(-329,-564,wet,-.031,.054,.035,1.,'融雪')
    amount=nmath('MULTIPLY',95,123,nmath('MULTIPLY',-104,-297,melting,base.outputs[1]),shade)
    rough=new('Bump',32,-870,'雪面肌理');rough.inputs[0].default_value=.264;rough.inputs[1].default_value=.011
    link(n2,rough.inputs['Height'])
    crystal=new('BsdfPrincipled',367,-286,'新雪')
    crystal.inputs['Base Color'].default_value=(.878,.922,.982,1.)
    crystal.inputs['Roughness'].default_value=.714;crystal.inputs['IOR'].default_value=1.32
    crystal.inputs['Sheen Weight'].default_value=.218
    link(rough.outputs[0],crystal.inputs['Normal'])
    mix=new('MixShader',1104,201)
    link(amount,mix.inputs[0]);link(base.outputs[0],mix.inputs[1]);link(crystal.outputs[0],mix.inputs[2])
    link(mix.outputs[0],out.inputs[0])
    return g
def surfaces(scene,deep=False):
    g=create_shader()
    for m in list(bpy.data.materials):
        if not m.node_tree or not m.name.startswith('HZ · '):continue
        k=m.name[5:]
        if k in ('water','lake','river','springsteel','springbase','jet','foam','stream','ink','led','seal','clearblue','curtain','blind','light','citylite','inside','scriptPaint') or k.startswith(('glass','led','cityg','cityw')):continue
        nt=m.node_tree
        target=next((p for p in nt.nodes if p.type=='GROUP' and p.node_tree.name.startswith('空气透视')),None)
        if not target or not target.inputs[0].is_linked:continue
        patch=.262;f=.974;s=.335
        if k.startswith('leaf') or k in ['willow','bamboo']:
            s=.163;patch=.362 if deep else .463;f=.952
        if k.startswith('petal'):
            s=-.271;patch=.131;f=1.
        if k in ['soil','grass','turf','rock','springrock','caprock','boulder','ever','fern','field','field2','archstone']:
            s=.193;patch=.251 if deep else .334
        if k in ['piazza','paving','walk','steps','road','path','brickwalk','cityroad','darkPave','stonePath']:
            patch=.503 if deep else .615
            if k in ['road','path','cityroad']:patch+=.066
            if k in ['steps','walk']:patch-=.038
        if k=='poolstone':s=.68;patch=.446
        if k=='bark':s=.159;patch=.51
        if k in ['hill','urban','city2','city','city3','cityDark']:f=.706
        src=target.inputs[0].links[0].from_socket
        n=nt.nodes.new('ShaderNodeGroup');n.node_tree=g;n.location=target.location
        target.location.x+=260
        for j,q in enumerate((f,s,patch)):n.inputs[j+1].default_value=q
        for end in nt.nodes:
            if end.type=='OUTPUT_MATERIAL':end.location.x+=260
        nt.links.new(src,n.inputs[0]);nt.links.new(n.outputs[0],target.inputs[0])
    for ob in list(scene.objects):
        if ob.type=='MESH' and (any(k in ob.name for k in ('泉眼与细沫','石畔涟漪','睡莲与荷花')) or ob.name.split('.')[0] in ('tulip','bellflowers','flowers','cherry')):ob.hide_render=True
    for m in bpy.data.materials:
        if not m.node_tree:continue
        k=m.name[5:] if m.name.startswith('HZ · ')else ''
        v=m.node_tree.nodes.get('雨后湿度')
        if v:v.outputs[0].default_value=.71 if deep else .869
        for n in list(m.node_tree.nodes):
            if k in ('water','lake') and n.type=='BUMP':
                n.inputs['Strength'].default_value=.011 if k=='water' else .134
                n.inputs['Distance'].default_value=.035 if k=='water' else .054
            if n.type=='BSDF_PRINCIPLED':
                if k=='water':
                    n.inputs['Base Color'].default_value=(.004,.006,.008,1)
                    n.inputs['Roughness'].default_value=.018
                    n.inputs['Coat Roughness'].default_value=.012
                    n.inputs['Coat Weight'].default_value=.915
                    n.inputs['Metallic'].default_value=.272
                if k in ('springbase','springsteel'):
                    n.inputs['Coat Weight'].default_value=.82
                    n.inputs['Coat Roughness'].default_value=.041
                if k=='springbase':
                    pin=n.inputs['Base Color']
                    dark=m.node_tree.nodes.new('ShaderNodeVectorMath');dark.operation='SCALE'
                    dark.inputs['Scale'].default_value=.214
                    m.node_tree.links.new(pin.links[0].from_socket,dark.inputs[0])
                    m.node_tree.links.new(dark.outputs[0],pin)
                if k=='light' and not deep:n.inputs['Emission Strength'].default_value=.416
def solid(name,albedo,light=0.):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.cycles.emission_sampling='NONE'
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    p.inputs['Base Color'].default_value=(*albedo,1.)
    p.inputs['Roughness'].default_value=.829
    p.inputs['IOR'].default_value=1.328
    p.inputs['Sheen Weight'].default_value=.25
    if light:
        p.inputs['Emission Color'].default_value=(*albedo,1)
        p.inputs['Emission Strength'].default_value=light
    if not light:
        nt=m.node_tree
        n=nt.nodes.new('ShaderNodeTexNoise')
        q=nt.nodes.new('ShaderNodeNewGeometry')
        nt.links.new(q.outputs['Position'],n.inputs['Vector'])
        n.inputs['Scale'].default_value=86.;n.inputs['Detail'].default_value=5.4
        b=nt.nodes.new('ShaderNodeBump')
        b.inputs['Strength'].default_value=.247;b.inputs['Distance'].default_value=.016
        nt.links.new(n.outputs[0],b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
    return m
def geometry(col,k,v,f,m):
    d=bpy.data.meshes.new(k);d.from_pydata(v,[],f);d.materials.append(m)
    d.polygons.foreach_set('use_smooth',np.ones(len(f),dtype=np.bool_))
    d.update()
    ob=bpy.data.objects.new(k,d);col.objects.link(ob)
    return ob
def crust(col):
    from quarry import detailed,chosen
    a=np.radians(.52);N=386;H=124
    cap=detailed(chosen,N,H)[H:]
    v=cap@np.array([[np.cos(a),np.sin(a),0],[-np.sin(a),np.cos(a),0],[0.,0.,1.]])+[6.25,35.63,0.]
    tang=np.roll(v,-1,axis=1)-np.roll(v,1,axis=1)
    normal=np.cross(tang,np.gradient(v,axis=0))
    normal/=np.linalg.norm(normal,axis=-1,keepdims=True).clip(min=1.e-8)
    x,y,z=v.transpose(2,0,1)
    def bump(s):
        return (.37*np.sin(s*(x+.32*z)+1.33)*np.cos(s*(y*1.731-.69*x))+
                 .38*np.sin(s*(y-.433*z-.78*x))*np.sin(s*(1.33*y+x-.411*z))+
                 .201*np.cos(s*(1.634*x+y-z))+.182*np.sin(s*(y-.454*x+z)))
    bn=bump(4.15);n2=bump(12.01);n3=bump(26.28);n4=bump(54.1)
    f=normal[:,:,2]*.617+(z-1.75)*.562+.461*bn+.331*n2+.191*n3+.106*n4-.367
    cov=np.clip(f/.38,0.,1.)
    amt=np.clip(.112+.045*bn+.023*n2+.015*n3+.007*n4,.038,.194)
    edge=.014*np.minimum(f,0.)
    dist=amt*cov**.646
    v2=v+normal*(dist*.694+edge-.006)[:,:,None]
    v2[:,:,2]+=(.361+.61*np.clip(z-2.684,0,1))*dist+.0014*n4
    v2[-1,:,2]=v2[-3,:,2].mean()-.015
    face=[]
    for j in range(H):
        for i in range(N):
            i0=j*N+i;i1=j*N+(i+1)%N
            if min(f[j,i],f[j+1,i])>-.173:
                face.append((i0,i1,i1+N,i0+N))
    vs=v2.reshape(-1,3).tolist()
    k=len(vs);vs.append(np.mean(v2[-1],axis=0).tolist())
    for i in range(N):face.append((N*H+i,N*H+(i+1)%N,k))
    snow=solid('初雪 · 积雪',(.851,.905,1.))
    geometry(col,'金属岩 · 风积雪帽',vs,face,snow)
def winter(scene,deep=False):
    col=bpy.data.collections.new('冬日 · 覆雪与飞雪')
    scene.collection.children.link(col)
    bpy.context.view_layer.update()
    surfaces(scene,deep);crust(col);grains(col,scene,deep);drifts(col)
    if not deep:
        w=scene.world=scene.world.copy();tr=w.node_tree
        bg=next(n for n in tr.nodes if n.type=='BACKGROUND')
        for port in bg.inputs[:2]:
            for l in list(port.links):tr.links.remove(l)
        xyz=tr.nodes.new('ShaderNodeSeparateXYZ')
        coords=next(n for n in tr.nodes if n.type=='TEX_COORD')
        tr.links.new(coords.outputs['Generated'],xyz.inputs[0])
        a=tr.nodes.new('ShaderNodeMapRange')
        a.inputs[1].default_value=-.063;a.inputs[2].default_value=.653
        tr.links.new(xyz.outputs[2],a.inputs[0])
        tint=tr.nodes.new('ShaderNodeMixRGB')
        tint.inputs[1].default_value=(.531,.719,.87,1.)
        tint.inputs[2].default_value=(1.31,1.503,1.718,1.)
        tr.links.new(a.outputs[0],tint.inputs[0]);tr.links.new(tint.outputs[0],bg.inputs[0])
        bg.inputs[1].default_value=1.021
        scene.view_settings.exposure=.387
        scene.view_settings.look='AgX - High Contrast'
        sun=bpy.data.lights.new('隔云日光','SUN')
        sun.energy=1.349;sun.angle=.554;sun.color=(1.,.94,.884)
        source=bpy.data.objects.new('隔云日光',sun);col.objects.link(source)
        source.rotation_euler=Vector((.61,.51,-.659)).to_track_quat('-Z','Y').to_euler()
    N=bpy.data.node_groups['空气透视 · 逐光线'].nodes
    N['清晰带'].inputs[1].default_value=11.
    N['消光系数'].inputs[1].default_value=-.00139 if not deep else -.00127
    N['空气色'].inputs[1].default_value=(.359,.564,.825,1.) if not deep else (.066,.103,.194,1.)
def _snow_camera(camera,deep):
    '''Stable per-view snowfall and an aperture for the architectural subject.'''
    lens=camera.data.lens
    if lens>=44.:
        # SC42 is a registered comparison; keep the original distribution,
        # focus and aperture on the fountain and the motto wall.
        return 5043,16.37,9.
    key=camera.name.split('.')[0].removeprefix('CAM_')
    # Axial distances from each lens to the sign, fountain and bridge centre.
    if key=='gate':return 5148,13.83,2.80
    if key=='hero' or lens<18.:return 5059,22.95,2.
    if key=='reflect' or deep:return 5066,19.50,2.20
    return 5050,19.50,2.50

def _crystal_mesh(pt,length,a,b,depth,lens,seed):
    '''Resolve the in-focus outline where it can span several final pixels.
    The switch uses a fixed 1024 px review plane so draft and 4K layouts agree.
    '''
    span=np.maximum(np.linalg.norm(length,axis=1),np.linalg.norm(a,axis=1))
    near=span*(2.*1024.*lens/36.)>.88*depth
    p,axis,u,v=(q[~near] for q in (pt,length,a,b))
    verts=np.stack([p-axis,p+u,p+v,p-u,p-v,p+axis],axis=1).reshape(-1,3)
    tris=np.asarray([[0,2,1],[5,1,2],[0,3,2],[5,2,3],[0,4,3],[5,3,4],[0,1,4],[5,4,1]],dtype=np.int32)
    faces=(np.arange(len(p),dtype=np.int32)[:,None,None]*6+tris).reshape(-1,3)
    if not near.any():return verts,faces
    # Keep the original 3-D fall vector, particle centres and the local
    # wind-aligned basis. A few soft lobes break the regular diamond silhouette.
    p,axis,u,v=(q[near,None,:] for q in (pt,length,a,b))
    n=len(p); sides=10
    rng=np.random.default_rng(seed+117631)
    spin=rng.uniform(0.,math.tau,(n,1,1))
    phi=spin+np.arange(sides)[None,:,None]*(math.tau/sides)
    major=rng.uniform(.88,.958,(n,1,1))*axis
    squash=rng.uniform(.888,1.01,(n,1,1))
    radial=np.cos(phi)*u+np.sin(phi)*v*squash
    rings=[p-major]
    for h in (-.686,0.,.686):
        lobes=1.+.084*np.sin(3.*phi-spin*1.133+h)+.042*np.cos(5.*phi+spin*.731-h)
        rings.append(p+h*major+radial*(.821*math.sqrt(1.-h*h))*lobes)
    rings.append(p+major)
    detail=np.concatenate(rings,axis=1).reshape(-1,3)
    last=1+3*sides
    polys=[]
    for i in range(sides):
        left=1+i;right=1+(i+1)%sides
        polys.append((0,right,left))
        for j in range(2):
            A,B=left+sides*j,right+sides*j
            polys.extend(((A,B,B+sides),(A,B+sides,A+sides)))
        polys.append((last,left+2*sides,right+2*sides))
    mesh=(len(verts)+np.arange(n,dtype=np.int32)[:,None,None]*(last+1)
          +np.array(polys,dtype=np.int32)).reshape(-1,3)
    return np.vstack((verts,detail)),np.vstack((faces,mesh))

def grains(col,scene,deep=False):
    # Distribute three-dimensional flakes inside and around the current lens.
    camera=scene.camera;data=camera.data
    seed,focus,stop=_snow_camera(camera,deep)
    rng=np.random.default_rng(seed)
    dim=np.asarray([np.asarray(v)[:2]/(-v.z) for v in data.view_frame(scene=scene)])
    lo=dim.min(axis=0);hi=dim.max(axis=0);ext=hi-lo
    far=min(76.,86./max(1.,ext[0]))
    near=1.38 if data.lens>=44. else .801
    count=4216 if data.lens>=44. else 13202
    d=near+(far-near)*rng.random((count,1))**.799
    uv=lo+(rng.random((count,2))*1.152-.076)*ext
    local_xyz=np.column_stack([uv*d,-d])
    M=np.asarray(camera.matrix_world)
    pt=local_xyz@M[:3,:3].T+M[:3,3]
    keep=pt[:,2]>.216
    pt=pt[keep];depth=d[keep,0];count=len(pt)
    rad=(.00125+.00331*rng.random((count,1))**1.77)*(1.18 if data.lens>=44. else 1.74)
    angle=.929*np.cos(pt@np.array([.123,.028,-.306]))
    drift=np.column_stack([-.246+rng.normal(0,.134,count)+angle*.11,
                           .34+rng.normal(0,.085,count)-angle*.226,
                           -.68-rng.random(count)*.651])
    length=drift*(.0016+rad*1.068)
    n=drift/np.linalg.norm(drift,axis=-1,keepdims=True)
    a=np.cross(n,np.array([1.,0.,0.]))
    a*=rad/np.linalg.norm(a,axis=-1,keepdims=True)
    b=np.cross(n,a)
    verts,faces=_crystal_mesh(pt,length,a,b,depth,data.lens,seed)
    crystal=solid('雪 · 近远光点',(.843,.948,1.),.104 if deep else .826)
    fl=geometry(col,'飞雪 · 风向与下落',verts.tolist(),faces.tolist(),crystal)
    fl.visible_shadow=False;fl.visible_diffuse=False
    fl.visible_transmission=False;fl.visible_glossy=False
    data.dof.use_dof=True
    data.dof.focus_distance=focus
    data.dof.aperture_fstop=stop
    data.dof.aperture_blades=8
    print('STUDIO snowfall',camera.name,seed,'focus',focus,'f-stop',stop,
          'flakes',count,'faces',len(faces),flush=True)
def drifts(col):
    # Soft scalloped snow lips on the coping and on top of the sign.
    snow=solid('晨雪 · 台沿',(.881,.939,.998))
    v=[];f=[]
    def edge(start,stop,h,rad,y,x0,y0,degrees,seed):
        a=math.radians(degrees);c,s=math.cos(a),math.sin(a)
        rng=np.random.default_rng(seed)
        count=round((stop-start)/.028)
        m=16;offset=len(v)
        u=np.linspace(start,stop,count+1)[:,None]
        v0=y+rad*(.039*np.sin(5.33*u)+rng.uniform(-.006,.006,u.shape))
        height=h+.004*np.sin(9.*u)+rng.uniform(-.002,.002,u.shape)
        d=np.sin(5.7*u)+.36*np.sin(15.4*u+.33)+.18*np.sin(21.*u)
        q=np.linspace(0,math.tau,m,endpoint=False)[None,:]
        sy=v0+np.cos(q)*rad*(1.+d*.069)
        z=height+(.019+.012*np.sqrt(rad*7.))*np.sin(q)*(1.+d*.123)+rng.uniform(-.0017,.0017,sy.shape)
        cells=np.stack([x0+c*u-s*sy,y0+c*sy+s*u,z],axis=-1)
        v.extend(cells.reshape(-1,3).tolist())
        k=np.arange(count*m).reshape(-1,m)+offset
        l=np.roll(k,-1,axis=1)
        f.extend(np.stack((k,l,l+m,k+m),axis=-1).reshape(-1,4).tolist())
    for i,(x0,x1,h) in enumerate([(-6.08,-4.34,2.321),(-4.34,4.34,2.832),(4.34,6.08,2.321)]):
        edge(x0,x1,h,.42,.814,4.05,6.08,.85,137+i)
    for i,s in enumerate((-1,1)):
        edge(-7.51,7.51,.447,.097,7.454*s,6.25,35.63,.52,61+i)
        edge(-7.51,7.51,.447,.097,7.454*s,6.25,35.63,90.52,71+i)
    geometry(col,'校训与池沿 · 薄雪',v,f,snow)
