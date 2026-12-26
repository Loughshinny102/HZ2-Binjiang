"""Late spring macro pass, using petal topology from lilies.py, on the in-memory scene.
All coordinates in metres, including the water bead radii.
"""
import math,random
from math import sin,cos,pi,sqrt,tau
from mathutils import Vector
import bpy
import numpy as np
from snowfield import geometry
centre=Vector((-65.941,91.841,.278))
def beads(scene,petals,pads):
    R=random.Random(1771998)
    beads=[];verts=[];faces=[]
    def bead(p,n,r):
        if any((p-q).length_squared<(r+rad)**2*1.75 for q,rad in beads):return
        beads.append((p,r))
        # Sessile spherical cap, tilted in the tangent frame toward gravity.
        normal=n.normalized()
        if normal.z<0:normal=-normal
        a=normal.orthogonal().normalized()
        b=normal.cross(a)
        slope=Vector((0.,0.,1.))-normal.z*normal
        p=p+normal*r*.276
        stretch=R.uniform(.77,.97)
        rod=R.uniform(.91,1.1)
        rows,cols=(10,16) if r>.0009 else (7,10)
        first=len(verts)
        verts.append(tuple(p+normal*r*stretch))
        for j in range(1,rows+1):
            w=(j/rows)*2.245
            for k in range(cols):
                t=k*tau/cols
                offset=r*(a*cos(t)+b*(sin(t)*rod))*sin(w)
                pt=p+offset+normal*r*stretch*cos(w)-slope*r*.095*cos(w)
                verts.append(tuple(pt))
                i=first+1+cols*(j-1)+k
                link=i+1 if k+1<cols else i-(cols-1)
                if j==1:faces.append((first,i,link))
                else:faces.append((i-cols,i,link,link-cols))
        end=len(verts)
        verts.append(tuple(p-normal*r*.419))
        for j in range(cols):
            faces.append((end,end-cols+(j+1)%cols,end-cols+j))
    # The first 27 whorled tepals in the mesh belong to the specimen in focus.
    bpy.context.view_layer.update()
    mesh=petals.data
    for j in range(27):
        a=R.randrange(3,7);c=R.randrange(11,20)
        for k in range(R.randrange(4,10)):
            row=min(21,max(6,round(R.gauss(c,3.56))))
            col=min(8,max(1,round(R.gauss(a,1.91))))
            f=mesh.polygons[j*230+row*10+col]
            xyz=petals.matrix_world@f.center
            if (xyz-centre).length>.24:raise ValueError('Unexpected lily topology')
            size=(R.uniform(.00131,.00248) if k<=1 else R.uniform(.00034,.00114))
            n=f.normal
            if abs(n.z)>.241:bead(xyz,n,size)
    for f in pads.data.polygons:
        if f.index>5650:break
        if f.material_index not in (0,3,4,5):continue
        xyz=pads.matrix_world@f.center
        if (xyz-centre).length>.547 or R.random()>.145:continue
        if f.normal.z<.54:continue
        r=(R.uniform(.00141,.00401)if R.random()<.138 else R.uniform(.00037,.00131))
        bead(xyz,f.normal,r)
    glass=bpy.data.materials.new('晨露 · 水')
    glass.use_nodes=True
    nt=glass.node_tree;nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial')
    brdf=nt.nodes.new('ShaderNodeBsdfGlass');brdf.inputs['IOR'].default_value=1.333
    brdf.inputs['Roughness'].default_value=.007;brdf.inputs['Color'].default_value=(.973,.993,.997,1)
    nt.links.new(brdf.outputs[0],out.inputs[0])
    obj=geometry(scene.collection,'荷心 · 晨露',verts,faces,glass)
    obj.visible_shadow=False
    print('STUDIO dew',len(beads),'water beads',flush=True)
def _separate_macro_leaves(pads,veins):
    # Both objects are origin-rebased independently by assemble.py.
    def read(obj):
        mesh=obj.data
        coords=np.empty((len(mesh.vertices),3),np.float32)
        mesh.vertices.foreach_get('co',coords.ravel())
        M=np.asarray(obj.matrix_world,dtype=np.float64)
        world=coords@M[:3,:3].T+M[:3,3]
        counts=np.empty(len(mesh.polygons),np.int32)
        slots=np.empty_like(counts)
        indices=np.empty(len(mesh.loops),np.int32)
        mesh.polygons.foreach_get('loop_total',counts)
        mesh.polygons.foreach_get('material_index',slots)
        mesh.loops.foreach_get('vertex_index',indices)
        kinds=('lilypale','lilyolive','lilyvein')
        labels=np.asarray([next((k for k in kinds if k in m.name),'') for m in mesh.materials])
        mat=np.full(len(coords),-1,np.int32)
        mat[indices]=np.repeat(slots,counts)
        return world,np.where(mat<0,'',labels[mat])
    bpy.context.view_layer.update()
    xyz,mat=read(pads);vxyz,vmat=read(veins)
    from macro_placement import _macro_leaf_moves
    edits=_macro_leaf_moves(xyz,vxyz,mat,vmat)
    for layer,block,delta in edits:
        obj=(pads,veins)[layer]
        inv=obj.matrix_world.to_3x3().inverted()
        for i,offset in enumerate(delta,block.start):
            obj.data.vertices[i].co+=inv@Vector(tuple(offset))
        obj.data.update()
    print('STUDIO macro: separated two overlapping lily pads and their veins',flush=True)

def sculpt(scene):
    lilies=[o for o in scene.objects if o.type=='MESH' and '睡莲与荷花'in o.name]
    obj=next(o for o in lilies if '粉荷'in o.name)
    pads=next(o for o in lilies if any('lilypad'in m.name for m in o.data.materials))
    veins=next(o for o in lilies if any('lilyvein'in m.name for m in o.data.materials))
    _separate_macro_leaves(pads,veins)
    unit=obj.data;count=27*24*11
    buffer=np.empty(3*len(unit.vertices),'f4');unit.vertices.foreach_get('co',buffer)
    cor=buffer.reshape(-1,3)[:count]
    w=cor.reshape(27,24,11,3)
    # Nerves and very slight asymmetry. Keep the original whorl and basal attachment.
    g=random.Random(188203)
    for j,face in enumerate(w):
        offset=g.uniform(0.,tau)
        heading=g.uniform(.00097,.00221)
        for i,row in enumerate(face):
            s=i/23
            for k,v in enumerate(row):
                a=(k-5)*.2
                delta=(.00044*sin(3.74*a+offset)+.00033*cos(12.72*s+2*a+offset))*s
                lip=.00131*sin(13*s+offset)*abs(a)**3*sin(pi*s)
                v[2]+=lip+delta+heading*s**3*sin(offset)
    unit.vertices.foreach_set('co',buffer);unit.update()
    sm=obj.modifiers.new('花瓣 · 柔和边缘','SUBSURF')
    sm.render_levels=2;sm.levels=1
    # A shallow translucent membrane stops the outer edge looking like a cutout.
    thick=obj.modifiers.new('花瓣 · 透光薄缘','SOLIDIFY')
    thick.thickness=.000146;thick.offset=-.7
    sm=pads.modifiers.new('浮叶 · 圆边','SUBSURF')
    sm.render_levels=1;sm.levels=1
    for leaf in pads.data.materials:
        if not any(k in leaf.name for k in ('lilypad','lilyolive','lilygreen','lilypale')):continue
        nt=leaf.node_tree;q=nt.nodes.new('ShaderNodeNewGeometry')
        noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=584.;noise.inputs['Detail'].default_value=3.52
        nt.links.new(q.outputs['Position'],noise.inputs['Vector'])
        bump=nt.nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.182
        bump.inputs['Distance'].default_value=.000116
        nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
        p=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        nt.links.new(bump.outputs['Normal'],p.inputs['Normal'])
        p.inputs['Coat Weight'].default_value=.137
        p.inputs['Coat Roughness'].default_value=.294
        p.inputs['Specular IOR Level'].default_value=.288
        p.inputs['Roughness'].default_value=.439
    beads(scene,obj,pads)
    world,deg,focal,ap,ev,shift=('sky · -14',-154,104,5.74,.185,.015)
    cam=scene.camera.data
    cam.lens=focal;cam.shift_y=shift
    cam.dof.aperture_fstop=ap
    cam.dof.aperture_blades=9
    cam.dof.focus_distance=(scene.camera.location-centre).length
    w=scene.world=bpy.data.worlds[world].copy()
    rot=next(n for n in w.node_tree.nodes if n.bl_idname=='ShaderNodeVectorRotate')
    rot.inputs['Angle'].default_value=math.radians(-35-deg)
    scene.view_settings.exposure=ev
    # Small warm reflector on the shadow side, for a catchlight in the beads.
    area=bpy.data.lights.new('微距 · 柔光反射','AREA')
    area.shape='DISK';area.size=.33;area.energy=.446
    area.color=(1.,.886,.82)
    lamp=bpy.data.objects.new(area.name,area);scene.collection.objects.link(lamp)
    lamp.location=centre+Vector((.27,-.41,.19))
    lamp.rotation_euler=(centre-lamp.location).to_track_quat('-Z','Y').to_euler()
    scene.cycles.transmission_bounces=max(scene.cycles.transmission_bounces,5)
    scene.cycles.max_bounces=max(scene.cycles.max_bounces,6)
