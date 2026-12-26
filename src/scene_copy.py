"""Create a single, editable variant of a delivered shot. Inside Blender only.
Use --background --factory-startup --disable-autoexec --python ... -- path/to/render.png
The filename selects a trusted production recipe. The picture is never interpreted as code.
"""
from pathlib import Path
import sys,os,math,json,re,runpy,datetime,uuid,argparse,shutil,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from shotbook import ROOT,BLEND,catalog,select,arguments,GROUPS
import bpy

def check(ok,err):
    if not ok:raise ValueError(err)

def compose(row,cpu=False):
    earlier=sys.argv
    try:
        sys.argv=[str(HERE/'assemble.py'),'--',*arguments(row,cpu)]
        scene=runpy.run_path(str(HERE/'assemble.py'))['scene']
    finally:sys.argv=earlier
    check(Path(bpy.data.filepath).resolve()==BLEND,'主工程加载失败')
    check(bpy.context.scene==scene and scene.camera.name=='CAM_'+row['camera'],'相机不符')
    check([scene.render.resolution_x,scene.render.resolution_y]==row['frame'],'画幅不符')
    check(scene.cycles.samples==row['samples'] and abs(scene.cycles.adaptive_threshold-row['threshold'])<1e-6,'采样设置不符')
    check((scene.camera.data.type=='PANO')==('--sphere'in row['more']),'投影方式不符')
    return scene

def prepare_images():
    # Edition-only textures are either a generated leaf map or the checked snow mask.
    for im in bpy.data.images:
        if im.type in ('RENDER_RESULT','COMPOSITING') or im.packed_file:continue
        if im.source=='GENERATED':
            if not im.users:continue
            check(im.name.startswith('叶脉') and im.has_data,'动态材质缺失 '+im.name)
            im.filepath_raw='//扫描纹理/leaf-veins.png'
            im.file_format='PNG'
            im.pack()
        elif im.source=='FILE':
            fn=Path(bpy.path.abspath(im.filepath)).resolve()
            check(fn==ROOT/'assets/snow_height.png','无法确认外部纹理 '+im.name)
            im.pack()
            im.filepath_raw='//../assets/snow_height.png'
        else:continue
        check(bool(im.packed_file),'贴图打包失败 '+im.name)
        for item in im.packed_files:item.filepath=im.filepath_raw
    for im in bpy.data.images:
        if im.source in ('FILE','TILED')and im.users:
            check(bool(im.packed_files) and im.filepath_raw.startswith('//'),'贴图没有随文件保存 '+im.name)

def fingerprint(scene):
    cam=scene.camera;data=cam.data;r=scene.render;cy=scene.cycles
    def sig(nums):return [round(float(v),5)for v in nums]
    frames=[r.resolution_x,r.resolution_y,r.resolution_percentage]
    image_digest=hashlib.sha256()
    textures=0
    for im in sorted(bpy.data.images,key=lambda im:im.name):
        for p in im.packed_files:
            check(p.filepath.startswith('//'),'非相对贴图 '+p.filepath)
            image_digest.update(hashlib.sha256(p.packed_file.data).digest());textures+=1
    check(textures>=77 and not bpy.data.libraries,'工程仍有外部依赖')
    return dict(camera=cam.name,pose=sig(v for line in cam.matrix_world for v in line),
        projection=data.type,lens=sig([data.lens,data.sensor_width,data.shift_x,data.shift_y,data.ortho_scale]),
        dof=[data.dof.use_dof,*sig([data.dof.focus_distance,data.dof.aperture_fstop])],camera_frame=frames,
        world=scene.world.name,ev=round(scene.view_settings.exposure,5),settings=[r.engine,cy.samples,round(cy.adaptive_threshold,6)],
        meshes=sum(o.type=='MESH' for o in scene.objects),lights=sum(o.type=='LIGHT'for o in scene.objects),
        visible=sum(not o.hide_render for o in scene.objects),
        texture_count=textures,packed_sha256=image_digest.hexdigest())

def annotate(scene,row,stem):
    text=bpy.data.texts.new('当前布景 · '+row['title'])
    lines=['杭州二中   /   滨江校区','',GROUPS[row['section']]+'    '+row['title'],
           '原图    '+row['file'],'相机    '+scene.camera.name,
           '画幅    %s × %s    /    Cycles    /    %s 采样上限'%(*row['frame'],row['samples']),'',
           '本文件保留当前画面的布景、镜头、光照和渲染设置，可直接编辑或按 F12 渲染。',
           '此处的临时道具、天气与季相仅用于画面表现。部分早期对照镜位按拍摄年代隐藏构件。',
           '切换预设可能覆盖机位、灯光和湿度。要从其他成片起步，请单独生成对应场景。',
           '如需更快试拍，可将右侧输出属性中的分辨率百分比改为 25%。',
           '','复现参数',json.dumps(row,ensure_ascii=False,indent=2)]
    text.write('\n'.join(lines));text.use_fake_user=True;text.use_module=False
    text.cursor_set(0,character=0)
    scene['当前镜位']=row['camera']
    scene['当前布景']=row['title']
    scene['原图']=row['file']
    scene['用途']='公开资料复原与艺术布景。本文件仅用于编辑当前镜头。'
    scene.render.filepath='//'+stem+'.png'
    for screen in bpy.data.screens:
        for area in screen.areas:
            if area.type=='TEXT_EDITOR':
                area.spaces.active.text=text
            if area.type=='VIEW_3D':
                space=area.spaces.active
                space.camera=scene.camera
                space.overlay.show_overlays=False
                space.region_3d.view_perspective='CAMERA'
                space.region_3d.view_camera_zoom=0.
                space.region_3d.view_camera_offset=(0.,0.)
    bpy.context.view_layer.update()
    bpy.context.view_layer.objects.active=scene.camera

def save_copy(row,folder,cpu=False):
    folder=Path(folder).resolve()
    folder.mkdir(exist_ok=True,parents=True)
    check(shutil.disk_usage(folder).free>1200*1024*1024,'需要约 1.2 GB 本地可用空间')
    scene=compose(row,cpu)
    token=datetime.datetime.now().strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:6]
    name=re.sub(r'[^A-Za-z0-9\u4e00-\u9fff_· -]+','_',row['title'])[:36].strip()
    stem=GROUPS[row['section']]+'_'+name+'_'+token
    target=folder/(stem+'.blend')
    pending=folder/('staging_'+token+'.blend')
    check(not pending.exists() and not target.exists() and target.resolve()!=BLEND,'文件名重复')
    prepare_images()
    annotate(scene,row,stem)
    before=fingerprint(scene)
    bpy.context.preferences.filepaths.save_version=0
    print('STUDIO 0.0 正在另存',row['title'],flush=True)
    result=bpy.ops.wm.save_as_mainfile(filepath=str(pending),compress=True,relative_remap=False,check_existing=False)
    check('FINISHED'in result and pending.is_file(),'未能写入副本')
    bpy.ops.wm.open_mainfile(filepath=str(pending),load_ui=True,use_scripts=False)
    scene=bpy.context.scene
    after=fingerprint(scene)
    check(scene.get('原图')==row['file'] and scene.render.filepath=='//'+stem+'.png','保存路径不符')
    changed=[k for k,v in after.items() if v!=before.get(k)]
    check(before==after,'存盘回读差异 '+str({k:(before.get(k),after[k])for k in changed}))
    check(not target.exists(),'同名副本已存在')
    pending.rename(target)
    print('STUDIO 0.0 已回读检查',after['texture_count'],'张内嵌图像，',after['meshes'],'个网格对象',flush=True)
    print('STUDIO 0.0 已保存',target,flush=True)
    return target,after

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('image',nargs='?',type=Path)
    parser.add_argument('--cpu',action='store_true')
    parser.add_argument('--inventory',action='store_true')
    opt=parser.parse_args(sys.argv[sys.argv.index('--')+1:])
    table=catalog()
    if opt.inventory:
        print('STUDIO 0.0 布景目录',len(table),'个镜位。')
        return
    f=opt.image
    if f is None:
        from expose import choose_file
        f=choose_file('从本工程的 renders 或 panoramas 选择一张成片','校园成片 (*.png, *.jpg)\0*.png;*.jpg\0\0',ROOT/'renders')
        if not f:
            print('已取消，未创建副本。')
            return
    row=select(f,table)
    folder=ROOT/'我的布景'
    check(folder.resolve()==folder,'请选择本地工程，布景输出目录不能重定向。')
    save_copy(row,folder,opt.cpu)
if __name__=='__main__':main()

