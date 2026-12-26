"""Photographic studies of the packed campus, with their own lens and atmosphere.
None of these changes are saved back into the master. Angles use azimuth east
of true north in the model's local X-east, Y-north coordinate system.
"""
import bpy, math, json
from pathlib import Path
from mathutils import Vector
from math import radians, sin,cos
ROOT=Path(__file__).resolve().parents[1]
BEARING={'sky':124.23,'wet':126.08,'warm':126.08,'fresh':126.08,'last':125.99,
         'dusk':125.95,'rose':128.98,'blue':129.68,'gold':127.75,'embers':125.9,
         'rain':130.30,'azure':130.30}

def light(scene,spec):
    az,alt,power,color,soft=spec
    src=bpy.data.lights.new('低日','SUN')
    src.energy=power;src.color=color;src.angle=radians(soft)
    lamp=bpy.data.objects.new(src.name,src)
    a,b=radians(az),radians(alt)
    sun=Vector((sin(a)*cos(b),cos(a)*cos(b),sin(b)))
    lamp.location=sun*130
    lamp.rotation_euler=(-sun).to_track_quat('-Z','Y').to_euler()
    scene.collection.objects.link(lamp)

def vapor(scene,spec):
    """Finite homogeneous scattering volume in metres. Shade is cast by the mesh."""
    ctr,size,density,g,colour=spec
    mesh=bpy.data.meshes.new('近地雾')
    points=[(x*size[0]/2,y*size[1]/2,z*size[2]/2) for z in (-1,1)
            for x,y in ((-1,-1),(1,-1),(1,1),(-1,1))]
    sides=[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
    mesh.from_pydata(points,[],[(3,2,1,0),(4,5,6,7),*sides]);mesh.update()
    ob=bpy.data.objects.new('晨雾',mesh)
    ob.location=ctr;scene.collection.objects.link(ob)
    mat=bpy.data.materials.new('散射');mat.use_nodes=True
    nt=mat.node_tree;nt.nodes.clear()
    v=nt.nodes.new('ShaderNodeVolumeScatter')
    v.inputs['Color'].default_value=(*colour,1.)
    v.inputs['Density'].default_value=density
    v.inputs['Anisotropy'].default_value=g
    out=nt.nodes.new('ShaderNodeOutputMaterial');out.location=(350,0)
    nt.links.new(v.outputs[0],out.inputs['Volume'])
    ob.data.materials.append(mat)
    scene.cycles.volume_bounces=1
    if hasattr(mat.cycles,'homogeneous_volume'):mat.cycles.homogeneous_volume=True

def setup_light(scene,s):
    world=scene.world=scene.world.copy()
    kind=world.name.split(' · ')[0]
    nt=world.node_tree
    n=next(n for n in nt.nodes if n.bl_idname=='ShaderNodeVectorRotate')
    n.inputs['Angle'].default_value=radians(s['az']-BEARING[kind])
    if 'tint'in s:
        bg=next(n for n in nt.nodes if n.type=='BACKGROUND')
        c=bg.inputs['Color']
        previous=c.links[0].from_socket
        tint=nt.nodes.new('ShaderNodeMixRGB')
        tint.blend_type='MULTIPLY'
        tint.inputs[0].default_value=1.
        tint.inputs[2].default_value=(*s['tint'],1.)
        nt.links.new(previous,tint.inputs[1]);nt.links.new(tint.outputs[0],c)
    if 'sun' in s:light(scene,s['sun'])
    if 'mist' in s:vapor(scene,s['mist'])
    if 'wet' in s:
        for mat in bpy.data.materials:
            if mat.node_tree and (node:=mat.node_tree.nodes.get('雨后湿度')):
                node.outputs[0].default_value=s['wet']
    group=bpy.data.node_groups['空气透视 · 逐光线'].nodes
    group['清晰带'].inputs[1].default_value=s.get('clear',4.)
    if 'haze' in s:
        density,near,far=s['haze']
        group['消光系数'].inputs[1].default_value=-density
        group['空气色'].inputs[1].default_value=(*near,1.)
        group['空气色'].inputs[2].default_value=(*far,1.)
    glow=scene.compositing_node_group.nodes['高光柔晕']
    glow.inputs['Strength'].default_value=s.get('glow',.15)
    glow.inputs['Threshold'].default_value=s.get('threshold',1.24)
    glow.inputs['Size'].default_value=s.get('size',.51)
    scene.cycles.sample_clamp_direct=s.get('clamp',21.)
    scene.cycles.sample_clamp_indirect=6.
    scene.render.filter_size=1.13

def art(scene,key,width):
    db=json.loads((ROOT/'assets/visions.json').read_text('utf8'))
    s=db[key]
    c=scene.camera
    assert c.name=='CAM_'+s['cam']
    c.location=s['pos']
    c.rotation_euler=(Vector(s['look'])-c.location).to_track_quat('-Z','Y').to_euler()
    lens=c.data
    lens.type='PERSP';lens.sensor_fit='HORIZONTAL';lens.sensor_width=36.
    lens.lens=s['lens'];lens.clip_start=.023
    lens.shift_x=s.get('sx',0.);lens.shift_y=s.get('sy',0.)
    if 'stop' in s:
        dof=lens.dof
        dof.use_dof=True;dof.aperture_fstop=s['stop']
        dof.aperture_blades=s.get('blades',9)
        dof.focus_distance=s.get('distance',(Vector(s['look'])-c.location).length)
    else:lens.dof.use_dof=False
    scene.render.resolution_y=round(width*s['frame'][1]/s['frame'][0])
    if s.get('phase'):
        from leaves import season
        season(scene,s['phase'])
    setup_light(scene,s)
    if s.get('finish'):
        from finery import finish_greenery
        finish_greenery(scene,s['finish'])
    if s.get('extras'):
        from photo_props import add
        add(scene,s)
    scene.view_settings.exposure=s['ev']
    bpy.context.view_layer.update()
    print('STUDIO art',key,scene.render.resolution_y,lens.lens,lens.dof.focus_distance,s['az'],flush=True)

