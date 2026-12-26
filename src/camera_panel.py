"""杭州二中滨江校区 | Blender 5.3
打开 Scripting 工作区，选中此文本，按 Alt + P 运行。返回布局，按 N 打开侧栏「杭二中」。
脚本只在本次 Blender 会话注册面板，不写入偏好设置，不联网，不自动运行。
"""
import bpy, json, math
from types import SimpleNamespace
args=SimpleNamespace(nofog=False)
collection='光 · 暮色照明'
# Preset functions are copied here from the same source the render farm uses.
# <RENDER_FUNCTIONS>
def read_cameras():
    return json.loads(bpy.data.texts['镜位数据库.json'].as_string())
camDict=read_cameras()
scene=bpy.context.scene
choices=[(k,str(i+1).zfill(2)+'  '+v['title'],k+'  /  '+v['sun'])for i,(k,v) in enumerate(camDict.items())]
def apply_view(key):
    global scene,camDict
    scene=bpy.context.scene
    camDict=read_cameras()
    if not bpy.data.objects.get('CAM_'+key):raise ValueError('相机已移除')
    worldpreset(key)
    scene['当前镜位']=key
    scene.render.resolution_x=3840;scene.render.resolution_y=2160;scene.render.resolution_percentage=100
    scene.render.filepath='//../renders/personal_'+key+'.png'
    if bpy.context.screen:
        for a in bpy.context.screen.areas:
            if a.type=='VIEW_3D':a.spaces.active.region_3d.view_perspective='CAMERA'
    return scene.camera
class HZ2_OT_switch(bpy.types.Operator):
    bl_idname='hz2.switch'
    bl_label='应用镜位与光照'
    bl_options={'REGISTER','UNDO'}
    key:bpy.props.StringProperty()
    def execute(self,context):
        key=self.key or context.scene.hz2_preset
        try:
            apply_view(key)
            context.scene.hz2_preset=key
            self.report({'INFO'},camDict[key]['title'])
        except Exception as e:
            self.report({'ERROR'},str(e))
            return {'CANCELLED'}
        return {'FINISHED'}
class HZ2_PT_views(bpy.types.Panel):
    bl_label='滨江校区'
    bl_space_type='VIEW_3D'
    bl_region_type='UI'
    bl_category='杭二中'
    @classmethod
    def poll(cls,context):
        return bpy.data.texts.get('镜位数据库.json') is not None
    def draw(self,context):
        s=context.scene
        lay=self.layout
        box=lay.box()
        box.label(text='相机  /  氛围',icon='CAMERA_DATA')
        box.prop(s,'hz2_preset',text='')
        q=camDict.get(s.hz2_preset)
        if q:box.label(text=q['sun'].upper()+'   ·   '+('正射' if q['ortho'] else '%.1f mm'%q['lens'])+'   ·   EV %+.2f'%q['ev'])
        row=box.row()
        row.scale_y=1.35
        row.operator('hz2.switch',icon='OUTLINER_OB_CAMERA')
        lay.label(text='常用镜位')
        for pair in [[('cover','鸟瞰'),('ortho','总图')],[('hero','涌泉'),('lakepath','碎心湖')],[('bell','赤子钟'),('sprint','起跑线')],[('warm','雨后'),('gilt','暮色')]]:
            row=lay.row(align=True)
            for k,n in pair:
                if k in camDict:row.operator('hz2.switch',text=n).key=k
        lay.separator()
        lay.label(text='F12  渲染当前相机')
        lay.prop(s.render,'resolution_percentage',text='分辨率百分比')
        lay.prop(s.cycles,'samples',text='采样上限')
        lay.prop(s.view_settings,'exposure',text='曝光')
def unregister():
    if hasattr(bpy.types.Scene,'hz2_preset'):del bpy.types.Scene.hz2_preset
    for cls in ['HZ2_PT_views','HZ2_OT_switch']:
        prev=getattr(bpy.types,cls,None)
        if prev:bpy.utils.unregister_class(prev)
def register():
    unregister()
    bpy.types.Scene.hz2_preset=bpy.props.EnumProperty(name='镜位',items=choices,default=next(iter(camDict)))
    for cls in [HZ2_OT_switch,HZ2_PT_views]:bpy.utils.register_class(cls)
    if scene.camera and scene.camera.name[4:] in camDict:scene.hz2_preset=scene.camera.name[4:]
register()

