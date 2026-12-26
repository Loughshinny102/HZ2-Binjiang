"""Native-file usability layer. Full plants render in Cycles and small solid proxies are visible in the viewport."""
import bpy,math,random,json
from pathlib import Path
from mathutils import Vector
import numpy as np
from surfaces import material
ROOT=Path(__file__).resolve().parents[1]
def proxies(db,col,addobj):
    geo=np.load(ROOT/'work/saplings.npz')
    spec=json.loads((ROOT/'work/saplings.json').read_text('utf8'))
    lib={}
    for t in spec:
        me=bpy.data.meshes.new('轻量树冠 · '+t)
        for mat in spec[t]:me.materials.append(material(mat))
        v,f,m,sm=(geo[t+k]for k in 'vfms')
        me.from_pydata(v.tolist(),[],[[j for j in row if j>=0]for row in f.tolist()])
        me.polygons.foreach_set('material_index',m)
        me.polygons.foreach_set('use_smooth',sm)
        me.update();lib[t]=me
    geo.close()
    rng=random.Random(1188)
    for typ,x,y,z,h,w,a,seed,grp in db['plants']:
        k={'tulip':'flowers','bellflowers':'flowers','tree':'cam1','grass':'shrub','fern':'shrub','twig':'shrub','privet':'hedge','boxwood':'shrub'}.get(typ,typ)
        vr=rng.uniform(.86,1.08)
        ang=(rng.uniform(-.04,.04),rng.uniform(-.04,.04),a)
        if k not in lib:continue
        ob=addobj('预览 · '+typ,lib[k],grp[:2]+' · 视口树冠')
        ob.location=(x,y,z-h*.014);ob.scale=(w,w*vr,h);ob.rotation_euler=ang
        ob.hide_render=True
        ob.hide_select=True
    for group in list(bpy.data.collections):
        if group.name.endswith(' · 植栽'):group.hide_viewport=True
        if '视口树冠' in group.name:group.hide_render=True
def group_scene(scene,col):
    # One switch per precinct including all detailed and proxy plants.
    parents={}
    groups=list(scene.collection.children)
    for group in groups:
        if not group.name[:2].isdigit():continue
        k=int(group.name[:2])
        if not k or ' · 植栽' in group.name or '视口树冠' in group.name:continue
        parents[k]=group
    for g in groups:
        if not g.name[:2].isdigit():continue
        k=int(g.name[:2])
        if k not in parents or g==parents[k]:continue
        p=parents[k]
        p.children.link(g);scene.collection.children.unlink(g)
    main=col('A  滨江本部 · 室外')
    west=col('B  西区 · 原有校舍')
    urban=col('C  校外街景与地形')
    for i in sorted(parents):
        c=parents[i]
        p=main if i<=13 else west if i==14 else urban
        p.children.link(c);scene.collection.children.unlink(c)
    main.color_tag='COLOR_04';west.color_tag='COLOR_03';urban.color_tag='COLOR_05'
def explain(scene,camdict):
    info=bpy.data.texts.new('开始阅读 · 使用说明')
    info.write('''浙江省杭州第二中学    滨江校区
HANGZHOU NO. 2 HIGH SCHOOL    BINJIANG

单位为米，X 向东，Y 向北，Z 向上。学校建筑、邻近地块和周边环境分组存放。
本项目根据校园照片、全景及开放地图重建。属于艺术复原，未进行现场测绘。
园林、屋面设备和雕像造型含推定。窗后的空间只用于玻璃的透视与反射。
碎心湖岸线、石桥和教学综合楼以多视角照片为主，与地图旧轮廓有局部偏差。
A 组的风雨球场与看台按近年图像和现场近照复原。泳馆旁已撤去的临时棚未保留。
B 组展示西区原有校舍，改扩建状态及使用边界请见随附说明。
简化树冠仅用于视口和浏览，F12 正式渲染会使用完整植栽。
植物和视口树冠共享位置，不需要在渲染前对调集合的可见性。
相机位于 00 集合。在大纲视图内选中相机后，用 Ctrl 加小键盘 0 切换。
完整预设切换方式
1. 打开 Scripting 工作区，在文本编辑器里选择“切换镜位.py”，将鼠标置于代码区并按 Alt + P。
2. 返回 Layout，在三维视图中按 N，打开“杭二中”选项卡，选择镜位并点击“应用镜位与光照”。
3. 按 F12 渲染。下拉框只改变选择，点击应用才会更新环境、窗灯、湿度与曝光。
面板只在本次会话生效。该脚本不自动运行，没有安装扩展或插件。
直接切换相机可以保留当前光照。正射镜位中上方为北方。
默认出图分辨率为 3840 × 2160，AgX 中高对比度，Cycles 路径追踪。
如果机器未配置 Cycles 渲染设备，可在渲染属性中选择 CPU。

地图和建筑轮廓使用 © OpenStreetMap contributors / ODbL 1.0。
邻近区域数据由 OpenFreeMap 和 OpenMapTiles 提供。远山使用 AWS Terrain Tiles。
材质、部分扫描植物和光照来自 Poly Haven / CC0。
入口题字参考 Huandy618 于 2025 年拍摄的 CC0 南门照片。题字原作权利另属其权利人。
原创建模与图像 CC BY 4.0，切换镜位面板 GPL-3.0-or-later。\n项目源码与署名 https://github.com/Loughshinny102/HZ2-Binjiang

镜位及光照
''')
    for k,t in camdict.items():
        if bpy.data.objects.get('CAM_'+k):
            info.write('CAM_%-14s   %s    %s · %s    EV %+.2f\n'%(k,t['title'],t['sun'],t['rot'],t['ev']))
    info.use_fake_user=True
    info=bpy.data.texts.new('镜位数据库.json')
    info.write(json.dumps({k:t for k,t in camdict.items() if bpy.data.objects.get('CAM_'+k)},ensure_ascii=False,indent=1));info.use_fake_user=True
    scene['预览']='视口树冠仅可见于操作视图。完整植栽用于最终渲染。'
