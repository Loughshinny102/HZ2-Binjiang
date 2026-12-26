"""Two documented states of the pitch in early photographs, for comparison plates only.
The date and time of exposure are not known. These are artistic reconstructions,
with no image projection and no changes to the packed exterior scene.
"""
import math

def apply(scene,view):
    import bpy
    contractor=view=='northline'
    if not contractor and view not in ('northa','northfield','northcourt','flightfit','westfit'):return
    # The VR series shows a dormant straw-coloured pitch. The contractor's
    # photographs show green grass and a saturated red track. Retain all of
    # the 3-D grass / wear masks, surface relief and projected shadows.
    def colour(name,weights):
        m=bpy.data.materials.get('HZ · '+name)
        if not m:return
        tree=m.node_tree
        bg=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        dst=bg.inputs['Base Color']
        old=dst.links[0].from_socket if dst.is_linked else None
        tint=tree.nodes.new('ShaderNodeMixRGB')
        tint.label='早期影像 · 场地颜色'
        tint.location=(bg.location.x-210,bg.location.y+480)
        tint.blend_type='MULTIPLY'
        tint.inputs[0].default_value=1.
        if old:tree.links.new(old,tint.inputs[1])
        else:tint.inputs[1].default_value=dst.default_value
        tint.inputs[2].default_value=(*weights,1.)
        tree.links.new(tint.outputs[0],dst)
    for n in ('field','field2'):
        colour(n,(.472,.678,.255) if contractor else (2.22,1.234,1.742))
    if contractor:
        colour('run',(.975,.387,.358))
        colour('turf',(.615,.635,.382))
        scene.view_settings.exposure-=.42
        # Clear sky on the horizon. Rotate only the exterior HDRI of the
        # period shot. No other scene uses this temporary world.
        scene.world=scene.world.copy()
        scene.world.name='直道 · 午后'
        for n in scene.world.node_tree.nodes:
            if n.type=='VECTOR_ROTATE':
                n.inputs['Angle'].default_value=math.radians(94.)
            if n.type=='MIX_RGB' and n.blend_type=='MIX' and not n.inputs[2].is_linked:
                n.inputs[2].default_value=(.182,.469,.899,1.)
        group=bpy.data.node_groups.get('空气透视 · 逐光线')
        if group and '空气色' in group.nodes:
            group.nodes['空气色'].inputs[1].default_value=(.184,.351,.643,1.)
            group.nodes['空气色'].inputs[2].default_value=(.475,.784,1.092,1.)
    elif view in ('northa','northfield','northcourt'):
        scene.view_settings.exposure+=.13
        scene.world=scene.world.copy()
        scene.world.name='北区 · 冬末'
        for n in scene.world.node_tree.nodes:
            if n.type=='MATH' and n.operation=='MULTIPLY_ADD' and n.inputs[0].is_linked:
                n.inputs[1].default_value=1.51

