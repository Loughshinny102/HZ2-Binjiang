"""Parallax projection for exterior glazing. UVs and room groups are scoped to a pane.
Only the handful of architectural glass materials references this node group.
"""
import bpy,numpy as np
from pathlib import Path
root=Path(__file__).resolve().parents[1]
glazing=['glass','glass2','glass3','glassTint','glaze']
def panes(me,km,v,f,material,start,lengths):
    sel=np.array([k in glazing for k in km])[material]
    if not np.any(sel):return
    uv=me.uv_layers.new(name='室内投影')
    uf=np.zeros((len(me.loops),2),dtype=np.float32);vals=np.zeros(len(f),'f4')
    idx=np.where(sel&(lengths==4))[0]
    if len(idx):
        p=v[f[idx]]
        n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        a=np.linalg.norm(n,axis=1)
        center=p.mean(axis=1)
        valid=(a>.254)&(np.abs(n[:,2])<a*.27)
        m1=np.linalg.norm(p[:,1]-p[:,0],axis=1)
        m2=np.linalg.norm(p[:,3]-p[:,0],axis=1)
        # Local UV relative to the aperture. The origin is the pane centre.
        W=np.clip(m1*.89,.42,5.82)
        H=np.clip(m2*.93,.52,2.94)
        X,Y,Z=center.T
        key=np.sin(np.floor((X+1.45)/6.8)*942.187+np.floor(Y/6.35)*259.72+np.floor(Z/3.65)*18.374)*7387.75
        intensity=np.mod(key,1.)
        vals[idx]=np.where(valid,np.where(intensity>.29,.54+.46*intensity,.036),.003)
        for k,(u,w) in enumerate([(-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)]):
            uf[start[idx]+k,0]=u*W+.5
            uf[start[idx]+k,1]=w*H+.5
    uv.data.foreach_set('uv',uf.ravel())
    attr=me.attributes.new('窗内明度','FLOAT','FACE')
    attr.data.foreach_set('value',vals);me.uv_layers.active_index=0
    me.uv_layers[0].active_render=True
def projection():
    name='窗内视差 · 室内光场'
    if name in bpy.data.node_groups:return bpy.data.node_groups[name]
    group=bpy.data.node_groups.new(name,'ShaderNodeTree')
    group.interface.new_socket(name='方向',in_out='OUTPUT',socket_type='NodeSocketVector')
    link=group.links.new
    def node(k,x,y,label=''):
        n=group.nodes.new('ShaderNode'+k);n.location=(x,y)
        if label:n.name=n.label=label
        return n
    def assign(n,s,slot):
        if isinstance(s,(tuple,float,int)):n.inputs[slot].default_value=s
        else:link(s,n.inputs[slot])
    def vec(op,a,b,x,y):
        k=node('VectorMath',x,y);k.operation=op
        assign(k,a,0)
        if b is not None:assign(k,b,'Scale' if op=='SCALE' else 1)
        return k.outputs['Value' if op=='DOT_PRODUCT' else 'Vector']
    def maxn(a,b,x,y):
        k=node('Math',x,y);k.operation='MAXIMUM';assign(k,a,0);assign(k,b,1)
        return k.outputs[0]
    geom=node('NewGeometry',-2420,70);inc=geom.outputs['Incoming'];n=geom.outputs['Normal']
    z=(0,0,1.)
    t=vec('CROSS_PRODUCT',z,n,-2200,0)
    A=vec('DOT_PRODUCT',inc,n,-1950,154)
    B=vec('DOT_PRODUCT',inc,t,-1950,-56)
    C=vec('DOT_PRODUCT',inc,(0.,0.,-1.),-1950,-250)
    direction=node('CombineXYZ',-1710,-16,'入射方向')
    for j,k in enumerate([A,B,C]):link(k,direction.inputs[j])
    dr=direction.outputs[0]
    pane=node('UVMap',-2470,560);pane.uv_map='室内投影'
    sep=node('SeparateXYZ',-2240,560);link(pane.outputs[0],sep.inputs[0])
    origin=node('CombineXYZ',-2030,510)
    link(sep.outputs[0],origin.inputs[1]);link(sep.outputs[1],origin.inputs[2])
    rel=vec('SUBTRACT',origin.outputs[0],(0.,.5,.5),-1820,480)
    pos=vec('MULTIPLY',rel,(0.,-1.,1.),-1610,500)
    # Analytical ray / room-box intersection. Inset boundaries avoid parallel ray singularities.
    absdir=vec('ABSOLUTE',dr,None,-1500,-346)
    flip=vec('DIVIDE',dr,absdir,-1480,50)
    half=vec('SUBTRACT',(7.97,3.48,1.724),vec('MULTIPLY',flip,pos,-1260,270),-1020,334)
    rel=vec('DIVIDE',vec('ABSOLUTE',dr,None,-1120,-100),half,-807,28)
    sep=node('SeparateXYZ',-597,47);link(rel,sep.inputs[0])
    inv=maxn(maxn(sep.outputs[0],sep.outputs[1],-381,179),sep.outputs[2],-175,35)
    tim=node('Math',43,51);tim.operation='DIVIDE';assign(tim,1,0);link(inv,tim.inputs[1])
    point=vec('ADD',pos,vec('SCALE',dr,tim.outputs[0],272,0),480,222)
    out=group.nodes.new('NodeGroupOutput');out.location=(714,224);link(point,out.inputs[0])
    return group
def behind(k,node,link,mathn,mul,p):
    if k not in glazing:return
    coords=node('Group',-1706,-802);coords.node_tree=projection()
    tex=node('TexEnvironment',-1445,-710,'窗内 · 展示空间')
    key='office' if k in ['glassTint','glass2','glaze'] else 'class'
    tex.image=bpy.data.images.load(str(root/'work'/('room_'+key+'.exr')),check_existing=True)
    link(coords.outputs[0],tex.inputs[0])
    attr=node('Attribute',-1210,-1147,'灯光分组');attr.attribute_name='窗内明度'
    # The texture is a generic view-through detail, never a measured floor plan.
    gain=node('Value',-1135,-1512,'窗内灯光');gain.outputs[0].default_value=.0
    gain['夜值']={'glass3':1.58,'glass2':2.16,'glass':2.92,'glassTint':1.53,'glaze':.926}[k]
    amount=mathn('MULTIPLY',attr.outputs['Fac'],gain.outputs[0],-744,-1216)
    tint={'glass2':(1.,.725,.494),'glass3':(.769,.82,.946),'glass':(1.,.816,.568),'glassTint':(.814,.872,1.),'glaze':(1.,.798,.652)}[k]
    layer=mul(tex.outputs[0],tint,-652,-663)
    daylight=.034 if k!='glassTint' else .013
    illum=mathn('ADD',amount,daylight,-333,-890)
    link(layer,p.inputs['Emission Color']);link(illum,p.inputs['Emission Strength'])
def urban(k,node,link,mathn,p):
    if k not in ['citywin','cityglass','citylite','cityDark','blueWall','blueLite']:return
    a=node('NewGeometry',-1960,-1140)
    b=node('VectorMath',-1750,-1040);b.operation='MULTIPLY';link(a.outputs['Position'],b.inputs[0]);b.inputs[1].default_value=(.291,.307,.292)
    f=node('VectorMath',-1506,-1070);f.operation='FLOOR';link(b.outputs[0],f.inputs[0])
    noise=node('TexWhiteNoise',-1275,-1040);link(f.outputs[0],noise.inputs[0])
    if k in ['citywin','cityglass','citylite']:
        # Keep continuous curtain walls calmer than flats.
        m=node('MixRGB',-1082,-679,'玻璃疏密')
        link(noise.outputs['Value'],m.inputs[0])
        tint=tuple(p.inputs['Base Color'].default_value)[:3]
        mild=k=='cityglass'
        m.inputs[1].default_value=tuple(v*(.669 if mild else .241)for v in tint)+(1.,)
        m.inputs[2].default_value=tuple(v*f for v,f in zip(tint,(1.07,1.01,.97)if mild else(1.581,1.326,1.126)))+(1.,)
        link(m.outputs[0],p.inputs['Base Color'])
    lit=mathn('GREATER_THAN',noise.outputs['Value'],.796,-1008,-1207)
    gain=node('Value',-865,-1445,'窗内灯光');gain.outputs[0].default_value=0.
    gain['夜值']=.148 if 'blue' in k else (.245 if k=='citylite' else .46)
    p.inputs['Emission Color'].default_value=(1.,.697,.474,1.) if k not in ['cityglass','blueWall'] else (.577,.813,1.,1.)
    link(mathn('MULTIPLY',lit,gain.outputs[0],-470,-1211),p.inputs['Emission Strength'])

