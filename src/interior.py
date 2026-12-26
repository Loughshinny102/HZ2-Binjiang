"""Generate a small equirectangular light field behind the layered facade glass.
These are generic set pieces, not inferred room plans. No textures are needed.
"""
import bpy,math,sys,random,argparse
from pathlib import Path
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
def stage(office=False,*,out=root/'work',cpu=False):
    out.mkdir(exist_ok=True,parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    rng=random.Random(137)
    mats={}
    def material(col):
        if col in mats:return mats[col]
        m=bpy.data.materials.new(name=col);m.use_nodes=True
        lights=col.startswith('+')
        c=col.strip('+')
        rgb=[(int(c[a:a+2],16)/255.)**2.15 for a in [0,2,4]]
        p=m.node_tree.nodes.get('Principled BSDF')
        p.inputs['Base Color'].default_value=(*rgb,1)
        p.inputs['Roughness'].default_value=.51
        if lights:
            p.inputs['Emission Color'].default_value=(*rgb,1)
            p.inputs['Emission Strength'].default_value=8.8
        mats[col]=m
        return m
    def rect(x,y,z,dx,dy,dz,m):
        bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
        q=bpy.context.object;q.scale=(dx,dy,dz);q.data.materials.append(material(m))
        return q
    def area(x,y,z,w,h,pwr,clr=(1.,.915,.797),toward=None):
        l=bpy.data.lights.new('漫射','AREA');l.shape='RECTANGLE'
        l.size=w;l.size_y=h;l.energy=pwr;l.color=clr
        obj=bpy.data.objects.new('灯带',l);scene.collection.objects.link(obj)
        obj.location=(x,y,z)
        if toward: obj.rotation_euler=(Vector(toward)-obj.location).to_track_quat('-Z','Y').to_euler()
    # X inward, Y left as seen from the facade, Z up.
    rect(3.8,0,-.09,8.6,7.21,.18,'777878')
    rect(4,0,3.77,8.5,7.31,.22,'ebe9e3')
    for y in [-3.6,3.6]:
        rect(4,y,1.83,8.41,.19,3.77,'e6e1d6')
        rect(4,y,.47,8.38,.25,.92,'bbb6ac')
        rect(4,y,.14,8.4,.26,.28,'81838a')
    rect(8.1,0,1.83,.22,7.41,3.73,'d4d1c2')
    rect(7.961,0,.43,.12,7.26,.85,'9c9d93')
    for x in [1.4,4.11,6.79]:
        for y in [-2,0,2]:
            rect(x,y,3.38,1.46,.26,.076,'cccacd')
            rect(x,y,3.332,1.36,.194,.035,'+fff2da')
            for dx in [-.57,.57]:rect(x+dx,y,3.51,.027,.027,.31,'b7b7b3')
            area(x,y,3.24,1.43,.23,39)
    rect(4,0,3.614,8.21,.13,.099,'c6cac7')
    for x in [1.82,4.47,7.15]:
        rect(x,0,3.53,.223,7.25,.32,'e0dfd8')
    for j in range(7):
        y=-2.9+j*.97
        rect(7.91,y,2.028,.129,.968,1.86,'bfbeb3')
        rect(7.825,y,2.063,.065,.899,1.674,rng.choice(['454541','515559','a49e90']))
        rect(7.782,y,2.46,.045,.94,.068,'e5e3d9')
        rect(7.759,y,2.91,.023,.904,.216,'bdbeb6')
        if j in [1,4,5]:rect(7.68,y,2.269,.072,.951,.97,'ccc7b3')
    rect(3.91,3.411,1.934,5.86,.131,1.61,'a2a69b')
    rect(3.91,3.319,1.925,5.701,.081,1.451,'213836' if not office else 'c2c9c8')
    for x in [1.25,6.1]:
        rect(x,-3.323,.956,2.39,.36,1.89,'735944')
        for z in [.47,.924,1.29,1.74]:
            rect(x,-3.067,z,2.4,.21,.044,'b09a7c')
            for j in range(7):
                rect(x-.97+j*.282,-3.041,z-.141,.216,.178,.25,rng.choice(['72706b','49595d','c0b9a8','874635']))
    for i in range(5 if not office else 3):
        for j in range(5 if not office else 3):
            x=.945+i*1.468 if not office else 1.55+i*2.32
            y=-2.321+j*1.041 if not office else -2.3+j*1.86
            w=1.113 if not office else 1.762
            rect(x,y,.756,w,.51,.067,'c7ad7b' if not office else 'afa797')
            rect(x,y,.643,w*.89,.44,.157,'897960')
            for k in [-1,1]:
                rect(x+w*.396*k,y,.359,.058,.332,.703,'605e56')
                rect(x+.21*k,y-.48,.262,.053,.06,.49,'494741')
            rect(x,y-.45,.476,.507,.435,.058,'ae9568')
            rect(x,y-.68,.745,.491,.063,.465,'b58853')
            if office:
                rect(x,y+.15,1.067,.68,.11,.443,'313638')
                rect(x,y+.15,.86,.072,.12,.22,'404043')
            if rng.random()<.58:rect(x+.23,y-.064,.833,.359,.248,.087,'cac7b7')
    area(-.17,0,2.04,5.9,2.61,206,(.784,.857,1),(4,0,1.55))
    area(7.54,0,2.12,4.47,1.63,77,(.854,.937,1),(3,0,1.64))
    cam=bpy.data.cameras.new('窗边');cam.type='PANO';cam.panorama_type='EQUIRECTANGULAR'
    ob=bpy.data.objects.new('窗边',cam);scene.collection.objects.link(ob)
    ob.location=(.02,0,1.901);ob.rotation_euler=(math.pi*.5,0,-math.pi*.5)
    scene.camera=ob
    scene.render.engine='CYCLES'
    cy=scene.cycles;cy.samples=96;cy.use_denoising=True
    if cpu:
        cy.device='CPU'
        if hasattr(cy,'denoising_use_gpu'):cy.denoising_use_gpu=False
    else:
        cp=bpy.context.preferences.addons['cycles'].preferences
        try:
            cp.compute_device_type='OPTIX';cp.get_devices()
            if any(d.type=='OPTIX' for d in cp.devices):
                for d in cp.devices:d.use=d.type=='OPTIX'
                cy.device='GPU'
        except Exception as exc:
            print('OptiX unavailable, using CPU:',exc)
            cy.device='CPU'
    cy.max_bounces=6;cy.diffuse_bounces=4;cy.sample_clamp_indirect=11.
    scene.render.resolution_x=1536;scene.render.resolution_y=768;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='OPEN_EXR'
    scene.render.image_settings.color_mode='RGB';scene.render.image_settings.color_depth='16'
    scene.render.image_settings.exr_codec='ZIP'
    name='office' if office else 'class'
    scene.render.filepath=str(out/('room_'+name+'.exr'))
    bpy.ops.render.render(write_still=True)
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_depth='8'
    scene.view_settings.exposure=1
    bpy.data.images['Render Result'].save_render(str(out/('room_'+name+'.png')),scene=scene)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cpu',action='store_true')
    p.add_argument('--out',type=Path,default=root/'work')
    options=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    for office in (False,True):stage(office,out=options.out,cpu=options.cpu)

