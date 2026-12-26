"""Photo registration. Solar position from the NOAA fractional-year formula.
Camera times use Hangzhou civil time, UTC+8, latitude 30.1786 N and longitude 120.1332 E.
A clear-sky gradient and one angular sun are used just for the timestamped studies.
No photograph, backplate, panorama or painted shadow is used by this renderer.
"""
from datetime import datetime
from math import sin,cos,asin,atan2,radians,degrees,tau
from calendar import isleap
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
TIMES=('2025-02-24 16:33:36','2024-03-29 09:26:39','2025-01-18 13:18:54','2024-03-29 09:35:05','2021-12-01 11:17:40','2021-12-01 14:03:56',None,'2024-03-29 10:57:53','2021-12-01 13:14:14')
def sun_position(when,lat=30.1786,lon=120.1332,utc=8):
    dt=datetime.fromisoformat(when)
    hours=dt.hour+dt.minute/60+dt.second/3600
    g=tau/(366 if isleap(dt.year) else 365)*(dt.timetuple().tm_yday-1+(hours-12)/24)
    eq=229.18*(.000075+.001868*cos(g)-.032077*sin(g)-.014615*cos(2*g)-.040849*sin(2*g))
    d=.006918-.399912*cos(g)+.070257*sin(g)-.006758*cos(2*g)+.000907*sin(2*g)-.002697*cos(3*g)+.00148*sin(3*g)
    ph=radians(lat)
    h=radians((hours*60+eq+4*lon-60*utc)*.25-180)
    east=-cos(d)*sin(h)
    north=sin(d)*cos(ph)-cos(d)*cos(h)*sin(ph)
    up=sin(d)*sin(ph)+cos(d)*cos(h)*cos(ph)
    return dict(local_time=when,utc_offset_h=utc,azimuth_north_clockwise=round(degrees(atan2(east,north))%360,4),
                elevation=round(degrees(asin(up)),4),enu=[east,north,up])
def panel_camera(scene,idx,width,apply_sun=True):
    import bpy
    from mathutils import Vector,Matrix
    fp='entry-fit' if idx<4 else 'pool-fit' if idx<7 else 'bell-fit'
    view=json.loads((root/'evidence'/(fp+'.json')).read_text('utf8'))['views'][idx if idx<4 else idx-4 if idx<7 else idx-7]
    cam=scene.camera
    M=Matrix(view['camera_to_world']).to_4x4()
    M.translation=Vector(view['pose'][:3])
    cam.matrix_world=M
    d=cam.data
    d.type='PERSP';d.sensor_fit='HORIZONTAL';d.sensor_width=36
    d.lens=view['lens_mm_at_36mm'];d.shift_x=view['horizontal_shift'];d.shift_y=view['vertical_shift']
    d.dof.use_dof=False
    w,h=view['size_px']
    scene.render.resolution_y=round(width*h/w)
    if not apply_sun or idx>=len(TIMES):return
    from plate_light import finish
    if not TIMES[idx]:
        finish(scene,idx)
        return
    from winter import setting
    setting(scene,idx)
    photo_daylight(scene,idx,TIMES[idx])
def photo_daylight(scene,idx,timestamp):
    import bpy
    from mathutils import Vector
    from plate_light import finish
    sun=sun_position(timestamp)
    print('STUDIO 0.0 Solar geometry',sun,flush=True)
    # Direct sunlight follows the photo timestamp. Radiometry is artistic: site
    # cloud cover, haze, camera tone curve and white balance are not observed.
    keylight=bpy.data.lights.new('日照 · '+timestamp,'SUN')
    keylight.energy=[7.22,6.65,4.95,6.94,6.59,6.81,0,6.27,4.23][idx];keylight.angle=radians([.74,.62,1.7,.64,.68,.73,0,.82,1.67][idx])
    keylight.color=[(1.,.664,.339),(1.,.922,.806),(1.,.891,.792),(1.,.921,.792),(1.,.879,.735),(1.,.875,.69),(1,1,1),(1.,.895,.79),(1.,.894,.712)][idx]
    ob=bpy.data.objects.new(keylight.name,keylight)
    scene.collection.objects.link(ob);ob.location=Vector(sun['enu'])*180
    ob.rotation_euler=(-Vector(sun['enu'])).to_track_quat('-Z','Y').to_euler()
    world=scene.world=bpy.data.worlds.new('春与冬 · '+timestamp)
    world.use_nodes=True
    t=world.node_tree;t.nodes.clear()
    def new(name,x,y):
        b=t.nodes.new('ShaderNode'+name);b.location=(x,y);return b
    uv=new('TexCoord',-1090,0);xyz=new('SeparateXYZ',-870,0);rng=new('MapRange',-680,0)
    rng.interpolation_type='SMOOTHSTEP';rng.inputs[1].default_value=.016
    rng.inputs[2].default_value=.52 if idx else .60
    link=t.links.new
    link(uv.outputs['Generated'],xyz.inputs[0]);link(xyz.outputs[2],rng.inputs[0])
    sky=new('MixRGB',-460,0)
    link(rng.outputs[0],sky.inputs[0])
    sky.inputs[1].default_value=(.601,1.33,2.18,1) if idx==0 else (.442,.795,1.98,1)
    sky.inputs[2].default_value=(.108,.462,.989,1) if idx==0 else (.023,.128,.728,1)
    below=new('MapRange',-620,-390);below.interpolation_type='SMOOTHERSTEP'
    below.inputs[1].default_value=-.122;below.inputs[2].default_value=.004
    link(xyz.outputs[2],below.inputs[0])
    final=new('MixRGB',-210,0);final.inputs[1].default_value=(.112,.119,.128,1)
    link(below.outputs[0],final.inputs[0]);link(sky.outputs[0],final.inputs[2])
    bg=new('Background',30,0);out=new('OutputWorld',291,0)
    link(final.outputs[0],bg.inputs[0]);link(bg.outputs[0],out.inputs[0])
    path=new('LightPath',-445,-741)
    if idx==0:
        # Bright winter sky seen by the camera. Softer coloured ground and
        # urban bounce near the shaded granite help approximate local adaptation.
        indirect=new('MixRGB',-190,-716)
        indirect.blend_type='MULTIPLY';indirect.inputs[0].default_value=1.
        indirect.inputs[2].default_value=(3.831,1.132,.539,1)
        link(final.outputs[0],indirect.inputs[1])
        front=new('MixRGB',0,-718)
        link(path.outputs['Is Camera Ray'],front.inputs[0])
        link(indirect.outputs[0],front.inputs[1]);link(final.outputs[0],front.inputs[2])
        link(front.outputs[0],bg.inputs[0])
    power=new('Math',-51,-330);power.operation='MULTIPLY_ADD'
    power.inputs[2].default_value=[1.06,.514,.67,.46,.47,.54,0,.644,.847][idx]
    power.inputs[1].default_value=[-.137,.29,.40,.18,.33,.34,0,.17,.503][idx]
    link(path.outputs['Is Camera Ray'],power.inputs[0]);link(power.outputs[0],bg.inputs[1])
    scene.view_settings.exposure=[.77,.095,.162,.198,.185,.25,0,.33,.375][idx]
    finish(scene,idx)
    bpy.context.view_layer.update()
if __name__=='__main__':
    for ts in TIMES:
        if ts:print(sun_position(ts))
