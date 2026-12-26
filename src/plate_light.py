"""Lighting for the photograph studies. No source image or plate texture is loaded.
A camera sky is separated from the diffuse sky for local white balance.
Response, wet surfaces, seasonal foliage and temporary displays are approximate.
"""
import math
# Camera view of the horizon, higher sky, radiance for indirect paths, diffuse
# sky tint, exposure adjustment and optional high cloud layer (per reference).
styles=[
 ((.562,1.238,2.018),(.117,.475,1.028),1.08,(1,1,1),.15,0.),
 ((.349,.636,1.61),(.042,.146,.914),.711,(.819,.867,1.109),.143,0.),
 ((.302,.651,1.55),(.024,.141,.717),.838,(.861,.971,.816),.19,0.),
 ((.363,.72,1.773),(.024,.119,.724),.506,(.937,.897,1.084),.055,0.),
 ((.297,.582,1.19),(.103,.242,.632),.74,(.824,.943,1.141),.142,0.),
 ((.272,.669,2.051),(.046,.201,1.003),.67,(.863,.987,1.141),.244,0.),
 ((.032,.443,2.411),(.012,.213,1.227),1.,(1,1,1),.312,.003),
 ((.361,.548,1.652),(.069,.199,.981),.741,(.695,.809,1.173),.184,.003),
 ((.795,1.204,2.32),(.057,.302,1.295),.936,(.722,.913,1.179),.308,.405)]
def finish(scene,idx):
    import bpy
    from mathutils import Vector
    world=scene.world
    st=styles[idx]
    lo,hi,ind,tint,ev,cloud=st
    t=world.node_tree
    nodes=list(t.nodes)
    def add(n,x,y):
        p=t.nodes.new('ShaderNode'+n);p.location=(x,y);return p
    link=t.links.new
    bg=next(n for n in nodes if n.type=='BACKGROUND')
    path=next((p for p in nodes if p.type=='LIGHT_PATH'),None) or add('LightPath',-860,-1060)
    coord=next(n for n in nodes if n.type=='TEX_COORD')
    if idx==6:
        # Date unknown. Keep the original HDRI for direct and diffuse light.
        world=scene.world=scene.world.copy()
        t=world.node_tree;nodes=list(t.nodes);link=t.links.new
        bg=next(n for n in nodes if n.type=='BACKGROUND')
        path=next((p for p in nodes if p.type=='LIGHT_PATH'),None) or add('LightPath',-860,-1060)
        coord=next(n for n in nodes if n.type=='TEX_COORD')
        xyz=add('SeparateXYZ',-1270,-525);rng=add('MapRange',-1022,-516)
        rng.interpolation_type='SMOOTHSTEP';rng.inputs[1].default_value=.019;rng.inputs[2].default_value=.47
        link(coord.outputs['Generated'],xyz.inputs[0]);link(xyz.outputs[2],rng.inputs[0])
        sky=add('MixRGB',-773,-650);link(rng.outputs[0],sky.inputs[0])
    else:
        sky=next(n for n in nodes if n.type=='MIX_RGB' and n.location.x==-460)
    sky.inputs[1].default_value=(*lo,1.);sky.inputs[2].default_value=(*hi,1.)
    picture=sky.outputs[0]
    if cloud>0:
        stretch=add('VectorMath',-1396,-1275);stretch.operation='MULTIPLY'
        stretch.inputs[1].default_value=(1.63,.63,1.45)
        link(coord.outputs['Generated'],stretch.inputs[0])
        n=add('TexNoise',-1134,-1347)
        link(stretch.outputs[0],n.inputs['Vector'])
        n.inputs['Scale'].default_value=2.59 if idx==8 else 3.41
        n.inputs['Detail'].default_value=7.;n.inputs['Roughness'].default_value=.694
        n.inputs['Distortion'].default_value=.393
        ramp=add('MapRange',-806,-1351);ramp.interpolation_type='SMOOTHERSTEP'
        ramp.inputs[1].default_value=.342 if idx==8 else .426;ramp.inputs[2].default_value=.677
        ramp.inputs[4].default_value=cloud
        link(n.outputs[0],ramp.inputs[0])
        cirrus=add('MixRGB',-529,-1345);cirrus.inputs[2].default_value=(1.34,1.556,1.967,1.)
        link(picture,cirrus.inputs[1])
        if idx==8:
            # A bank of high cirrus near the rooflines with clearer sky above.
            atten=add('MapRange',-511,-1834);atten.interpolation_type='SMOOTHERSTEP'
            atten.inputs[1].default_value=.217;atten.inputs[2].default_value=.697
            atten.inputs[3].default_value=1.41;atten.inputs[4].default_value=.111
            split=add('SeparateXYZ',-784,-1953)
            link(coord.outputs['Generated'],split.inputs[0]);link(split.outputs[2],atten.inputs[0])
            m=add('Math',-235,-1731);m.operation='MULTIPLY'
            link(atten.outputs[0],m.inputs[0]);link(ramp.outputs[0],m.inputs[1])
            link(m.outputs[0],cirrus.inputs[0])
        else:link(ramp.outputs[0],cirrus.inputs[0])
        picture=cirrus.outputs[0]
    if idx!=0:
        oldcolor=bg.inputs[0].links[0].from_socket
        balance=add('MixRGB',-470,-970)
        balance.inputs[2].default_value=(*tint,1)
        balance.inputs[0].default_value=.924 if idx!=6 else 0.
        link(oldcolor,balance.inputs[1])
        result=add('MixRGB',-215,-987)
        link(path.outputs['Is Camera Ray'],result.inputs[0])
        link(balance.outputs[0],result.inputs[1]);link(picture,result.inputs[2]);link(result.outputs[0],bg.inputs[0])
        if idx!=6:
            power=next(p for p in nodes if p.type=='MATH' and p.operation=='MULTIPLY_ADD')
            camera_power=[0,.861,.851,.594,.632,.76,1.,.863,.813][idx]
            power.inputs[2].default_value=ind
            power.inputs[1].default_value=camera_power-ind
    if idx in (4,5):
        # For the polished stainless cap, use the master's observed sky
        # radiance, limiting the sun peak as direct sun is modelled separately.
        r=add('VectorRotate',-1310,-1760);r.rotation_type='Z_AXIS'
        r.inputs['Angle'].default_value=math.radians(168)
        link(coord.outputs['Generated'],r.inputs[0])
        gloss=add('TexEnvironment',-1044,-1710)
        gloss.image=next(i for i in bpy.data.images if i.name.startswith('kloofendal'))
        link(r.outputs[0],gloss.inputs['Vector'])
        cap=add('VectorMath',-704,-1710);cap.operation='MINIMUM'
        cap.inputs[1].default_value=(9.,9.,9.)
        link(gloss.outputs[0],cap.inputs[0])
        s=add('VectorMath',-491,-1710);s.operation='SCALE'
        s.inputs['Scale'].default_value=1.44
        link(cap.outputs[0],s.inputs[0])
        refl=add('MixRGB',-247,-1560)
        link(path.outputs['Is Glossy Ray'],refl.inputs[0])
        link(balance.outputs[0],refl.inputs[1]);link(s.outputs[0],refl.inputs[2])
        link(refl.outputs[0],result.inputs[1])
    scene.view_settings.exposure+=ev
    if idx in (2,4,5,6,8):
        scene.view_settings.look='AgX - Medium High Contrast' if idx!=2 else 'AgX - Base Contrast'
    def mult(k,clr):
        mat=bpy.data.materials.get('HZ · '+k)
        if mat is None:return
        tr=mat.node_tree
        p=next(n for n in tr.nodes if n.type=='BSDF_PRINCIPLED')
        inp=p.inputs['Base Color']
        if inp.is_linked:
            q=tr.nodes.new('ShaderNodeVectorMath');q.operation='MULTIPLY'
            q.inputs[1].default_value=clr
            tr.links.new(inp.links[0].from_socket,q.inputs[0]);tr.links.new(q.outputs[0],inp)
        else:inp.default_value=(*(a*b for a,b in zip(inp.default_value,clr)),1.)
    if idx in (0,1,2):
        mult('scriptPaint',(.831,.519,.562) if idx==0 else (.516,.319,.466) if idx==1 else (2.018,.665,.611))
        mult('granite',[(1.121,1.153,1.139),(1.134,1.28,1.48),(1.062,1.236,.936)][idx])
        mult('grout',(.296,.331,.287))
        mult('steps',(.869,.841,.792))
        mult('paving',[(1.221,1.192,1.068),(.813,.856,1.012),(.919,1.027,.792)][idx])
    if idx in (1,2,3,4,5,7):
        mult('brick',(1.024,1.147,1.116))
        mult('brickD',(1.03,1.089,1.043))
    if idx in (1,3,7,8):
        mult('stoneCap',(.65,.66,.72));mult('steps',(.641,.664,.736))
    if idx in (4,5,6):
        mult('water',(.838,.849,.529) if idx!=6 else (.751,.684,.419))
        mult('springbase',(1.132,1.31,1.56) if idx!=6 else (1.23,1.03,.756))
        mult('roofblue',(1.12,1.42,1.47))
        for k in ('water','springsteel'):
            mat=bpy.data.materials['HZ · '+k];tr=mat.node_tree
            for n in tr.nodes:
                if n.type=='BUMP':
                    n.inputs['Strength'].default_value=.578 if k=='water' else .424
                    n.inputs['Distance'].default_value=.082 if k=='water' else .073
                if n.type=='TEX_NOISE' and k=='springsteel' and n.inputs['Scale'].default_value>3.:n.inputs['Scale'].default_value=3.8
                if n.type=='BSDF_PRINCIPLED' and k=='springsteel':
                    n.inputs['Roughness'].default_value=.093
        if idx==6:
            for ob in scene.objects:
                if any(s in ob.name for s in ('泉眼与细沫','落水口','石畔涟漪')):
                    ob.hide_render=True
            mult('caprock',(2.237,2.094,1.956))
            mult('brick',(1.251,1.236,1.209))
            mult('springrock',(1.205,1.089,.986))
        if idx==5:mult('caprock',(.624,.67,.736))
    if idx in (7,8):
        floor=(.696,.757,.798) if idx==7 else (.293,.309,.362)
        mult('piazza',floor);mult('paving',floor)
        mult('grass',(.551,.53,.564))
        for n in bpy.data.materials['HZ · light'].node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED':n.inputs['Emission Strength'].default_value=.049
    if idx==8:
        mult('brick',(.926,1.019,1.053))
        key=next(s for s in scene.objects if s.type=='LIGHT' and s.name.startswith('日照'))
        key.data.energy=5.891
    if idx==3:
        mult('apron',(.81,.852,.887))
        mult('steps',(.497,.51,.516))
        mult('piazza',(.83,.826,.873))
    bpy.context.view_layer.update()
