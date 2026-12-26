"""Artistic phenology for a set of independent stills. Affects this render only."""
from pathlib import Path
import math,random,numpy as np
import bpy
from mathutils import Vector,Euler
from snowfield import geometry,solid
R=Path(__file__).resolve().parents[1]

def rgb(code):
    def f(x):return x/12.92 if x<.04045 else ((x+.055)/1.055)**2.4
    return tuple(f(int(code[j:j+2],16)/255.)for j in (0,2,4))

def tint_material(src,name,code,glint=.042):
    c=(*rgb(code),1.)
    m=src.copy();m.name=name;m.diffuse_color=c
    for n in m.node_tree.nodes:
        if n.type=='BSDF_PRINCIPLED':
            s=n.inputs['Base Color']
            if s.links:
                k=s.links[0].from_node
                if k.type=='MIX_RGB'and not k.inputs[1].is_linked:k.inputs[1].default_value=c
            else:s.default_value=c
            n.inputs['Emission Color'].default_value=c
            n.inputs['Emission Strength'].default_value=glint
        if n.type=='BSDF_TRANSLUCENT':n.inputs['Color'].default_value=c
    return m

def herbarium(phase):
    # Keep broadleaved evergreens distinct from the deciduous canopies. This
    # expresses the season, not a historical or botanical survey of cultivars.
    warm={'platanus':{'leaf5':'bb5521','leaf3':'d99028','leaf2':'ddb650'},
          'orange':{'leaf6':'a53c29','leaf5':'ca5d22','leaf3':'e4a02b'},
          'cherry':{'leaf2':'955530','leaf3':'d57824','petal2':'c74e26','petal4':'ed9836','willow':'a76d2c'},
          'willow':{'willow':'a6974e','leaf3':'bc9b39','leaf2':'9f842b'},
          'cam0':{'leaf':'535927','leaf2':'969338','leaf3':'cb9832','leaf4':'424e27'},
          'cam1':{'leaf':'545e26','leaf2':'8c8330','leaf3':'b79d36','leaf4':'444d21'},
          'cam2':{'leaf':'555423','leaf2':'999035','leaf3':'b5822a','leaf4':'51461e'}}
    fresh={'platanus':{'leaf5':'ab9c51','leaf3':'9eaf50','leaf2':'84923c'},
           'orange':{'leaf6':'894330','leaf5':'b48b3c','leaf3':'91a444'},
           'cherry':{'leaf2':'97ae5c','leaf3':'bcb362','petal2':'e979a3','petal4':'fccdd9','willow':'939351'},
           'cam0':{'leaf':'596c2f','leaf2':'838f39','leaf3':'a6af56','leaf4':'4b5c29'},
           'cam1':{'leaf':'566929','leaf2':'8b9938','leaf3':'a9aa47','leaf4':'3f511f'},
           'cam2':{'leaf':'4d6628','leaf2':'84983a','leaf3':'adad45','leaf4':'394a22'}}
    rich={'cherry':{'leaf2':'638439','leaf3':'90a64b','petal2':'81943c','petal4':'879c47','willow':'6e8d38'},
          'platanus':{'leaf5':'72953c','leaf3':'91b54b','leaf2':'5a8c39'},
          'orange':{'leaf6':'4e661c','leaf5':'685e2e','leaf3':'7e973c'}}
    species=warm if phase=='harvest'else fresh if phase=='early'else rich
    for sp,colors in species.items():
        me=bpy.data.meshes.get('四季 · '+sp)
        if not me:continue
        for i,m in enumerate(me.materials):
            if not m:continue
            k=m.name.replace('HZ · ','')
            if k not in colors:continue
            new=tint_material(m,'物候 · '+sp+' · '+k,colors[k],.176 if k.startswith('petal')and phase=='early'else .056)
            me.materials[i]=new

def extras(scene,label,spring):
    with np.load(R/'assets/season-seeds.npz')as z:
        if label not in z.files:return
        specs=z[label].copy()
    if not len(specs):return
    col=bpy.data.collections.new('花时 · 吹落'if spring else'风与叶')
    scene.collection.children.link(col)
    tones=['efc6d4','fcddd8','f7dfda','e8a6b8']if spring else ['a13518','ca6926','da9829','c89846']
    # Fold each side along a central vein. Small petals have a notch at the far end.
    material=[]
    for i,tone in enumerate(tones):
        mat=solid(('落英 · 'if spring else'落叶 · ')+str(i),rgb(tone),.115 if spring else .054)
        material.append(mat)
    stages=[(0.,.001),(.212,.174),(.604,.328),(.856,.316),(.994,.142)]if spring else [(0.,.006),(.194,.142),(.402,.219),(.711,.152),(1.,.005)]
    pts=[]
    for u,w in stages:
        arc=.121*math.sin(math.pi*u)
        pts.extend([(u-.5,-w,.069+.079*math.sin(4.4*u)+arc*.21),
                    (u-.5-(.112 if u>.97 and spring else 0.),0.,.029+arc*.31),
                    (u-.5,w,.025+.062*math.sin(3.72*u)+arc*.493)])
    p=np.array(pts,'f4')
    faces=[]
    for j in range(len(stages)-1):
        for k in [0,1]:
            i=j*3+k;faces.append([i,i+3,i+4,i+1])
    mats=np.array([Euler((float(a),float(b),float(c))).to_matrix()for c,b,a in specs[:,4:7]],dtype='f4')
    xyz=specs[:,None,:3]+np.einsum('lij,kj->lki',mats,p)*specs[:,None,3:4]
    q=(np.arange(len(specs))[:,None,None]*len(pts)+np.int32(faces))
    obj=geometry(col,'花雨'if spring else'金叶',xyz.reshape(-1,3).tolist(),q.reshape(-1,4).tolist(),material[0])
    for m in material[1:]:obj.data.materials.append(m)
    obj.data.polygons.foreach_set('material_index',np.repeat(np.int32(specs[:,-1]),len(faces)))
    obj.data.update()

def change_world(scene,new,ev):
    world=bpy.data.worlds.get(new)
    if not world:raise RuntimeError('Missing environment '+new)
    scene.world=world
    scene.view_settings.exposure=ev

def season(scene,label):
    phase='harvest' if label.startswith('harvest')else'early' if label.startswith('early')else'green'
    herbarium(phase)
    if phase!='green':
        extras(scene,label,phase=='early')
        for ob in scene.objects:
            if any(t in ob.name for t in ('睡莲与荷花','粉荷')):ob.hide_render=True
    if phase=='harvest':
        # Late afternoon light without swapping any of the perspective settings.
        world=scene.world=scene.world.copy()
        nodes=world.node_tree.nodes
        bg=next(n for n in nodes if n.type=='BACKGROUND')
        slot=bg.inputs['Color'];links=world.node_tree.links
        if slot.links:
            inp=slot.links[0].from_socket
            mix=nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY'
            mix.location=(-180,70);mix.inputs[0].default_value=1.
            mix.inputs[2].default_value=(1.124,.964,.781,1)
            links.new(inp,mix.inputs[1]);links.new(mix.outputs[0],slot)
        scene.view_settings.exposure+=.073
    if label=='earlyblue':
        from blossoms import branch
        branch(scene)
    if label=='earlybank':scene.view_settings.exposure+=.184
    if label=='earlyarch':scene.view_settings.exposure-=.143
    if label=='daybreak':
        # Use the packed morning light, rotated onto the faculty elevation.
        w=scene.world=scene.world.copy()
        n=next(n for n in w.node_tree.nodes if n.type=='VECT_ROTATE' or n.bl_idname=='ShaderNodeVectorRotate')
        n.inputs['Angle'].default_value=math.radians(-23.)
        scene.view_settings.exposure+=.244
    if label=='showers':scene.view_settings.exposure+=.168
    if label=='lily':
        # Three-quarter macro study. Keep the focus point on the centre of the flower.
        camera=scene.camera.data;camera.dof.use_dof=True
        camera.dof.aperture_blades=9;camera.dof.aperture_fstop=10.83
        camera.dof.focus_distance=(scene.camera.location-Vector((-65.941,91.841,.278))).length
        scene.view_settings.exposure+=.081
        from dewdrops import sculpt
        sculpt(scene)
