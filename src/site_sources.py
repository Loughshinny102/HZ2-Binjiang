"""The recent-campus section of the offline evidence guide."""
from pathlib import Path
from PIL import Image
from html import escape
from webicons import down
from site_compare import notes,ROOT
import json

def block():
    def read(n):return json.loads((ROOT/'evidence'/(n+'.json')).read_bytes())
    curve=read('pool-curve')
    panel=(ROOT/'src/pool_curve.html').read_text('utf8').replace('__PC_SOURCE__',escape(curve['reference']))
    panel=panel.replace('__PC_DATA__',json.dumps(curve['views'],ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    t=read('timing-fit')
    august=read('august-sightline')
    early=read('early-baskets')
    seq=[
       ('grandstand','看台与膜棚','2026 年的校运会报道可以从另一面核对银色檐口与看台台阶。球场比赛照片则能核对棚内的拱架、围网和红砖长墙。早期操场全景只用于改建前的镜位。',
        [('十月校运会','grandstand'),('三月球场','courts')]),
       ('forecourt','泳馆与教师公寓','泳馆东南角留有内退的玻璃面，教师公寓前的黑顶白墙临时棚已从模型移除。现阶段没有同时拍到空地和整片屋面的新航拍。八道天窗依照旧航拍和侧视图，地面铺装暂按近处材料延续。',
        [('泳馆早期资料','poolvault'),('历史全景','forecourt')]),
       ('heqin','书院和西区原校舍','北弯道可见鹤琴书院的浅色基座、八层红砖和两层浅色顶楼。另一处斜向双门、石阶和玻璃拱棚，通过周边楼群与全景判断为西区原校舍。石阶左端宽度与后续建设进度仍待核实。',
        [('校外看操场','heqin'),('西区近景对照','#westcourt')])]
    def link(s,key):
        loc=('../preview/HZ2_Site.html'+key)if key.startswith('#')else notes[key][3][1]
        return f'<a target="_blank" rel="noopener noreferrer" href="{escape(loc)}">{escape(s)}</a>'
    items=[]
    for key,title,caption,refs in seq:
        with Image.open(ROOT/'renders/site'/(key+'.png'))as im:
            image=down(im,(912,684))
        items.append(f"""<article>
        <a href="../preview/HZ2_Site.html#{key}" class="rcard" target="_blank" rel="noopener"><img loading="lazy" src="{image}" alt="{title}的模型近景"><span>看近景 ↗</span></a>
        <h4>{title}</h4><p>{caption}</p><div class="links">{''.join(link(*a)for a in refs)}</div>
        </article>""")
    return f"""<section class="wrap" id="recent">
    <div class="heading"><h2><em>05</em>场地变化</h2><span>十个近景　/　按影像年代分别核对</span></div>
    <p>下图为三维渲染。点击图片可放大或拖入实拍比较。文字链接指向公开报道和历史全景，校外网页需联网。近期照片只校正能看到的部分。</p>
    <p>泳馆上空的影像日期需单独查。<a target="_blank" rel="noopener noreferrer" href="https://livingatlas.arcgis.com/wayback/#mapCenter=120.13423%2C30.18014%2C18&amp;mode=explore&amp;active=12718">Wayback</a> 在 2026 年 12 月发布的图层，<a target="_blank" rel="noopener noreferrer" href="https://metadata.maptiles.arcgis.com/arcgis/rest/services/World_Imagery_Metadata_2026_r12/MapServer/4/query?geometryType=esriGeometryPoint&amp;geometry=120.13423,30.18014&amp;inSR=4326&amp;outFields=SRC_DATE,SRC_RES,SRC_ACC,NICE_NAME,NICE_DESC,ReleaseName&amp;returnGeometry=false&amp;f=pjson">此处元数据</a>标注的采集日期为 2025 年 4 月 6 日。因此，临时棚的去留按更新的地面影像判断。</p>
    <div class="cols">{''.join(items)}</div>
    <p><b>在跑道上看教师公寓</b>　<a target="_blank" rel="noopener noreferrer" href="{escape(august['article'])}">杭州网 2026 年 8 月 25 日的军训照片</a>同时拍到两幢楼。用鹤琴书院的 24 个窗带端点反推机位，再核对教师公寓的 6 个屋顶特征，均方根误差为 {august['residence']['rmse_px']:.2f} 像素，原图宽 809 像素。第三组设备中心被书院挡住，地面也有遮挡。<a href="../evidence/august-sightline.json" target="_blank" rel="noopener">查看点位</a></p>
    <p><b>工程年代和场地数</b>　<a target="_blank" rel="noopener noreferrer" href="https://zfcg.czt.zj.gov.cn/site/detail?categoryCode=ZcyAnnouncement&amp;parentId=600007&amp;articleId=TgMEw/3k3gGPyIJpG8fQgA==">健康活动中心修缮</a>在 2026 年 10 月通过验收。装修资料指向教学综合楼。<a target="_blank" rel="noopener noreferrer" href="https://zfcg.czt.zj.gov.cn/site/detail?categoryCode=ZcyAnnouncement&amp;parentId=600007&amp;articleId=v%2B/lCgYXF7OPYhdAU608Uw==">物业采购文件</a>列出 6 片排球场，东南角航拍能定位其中 4 片，其他位置未定。</p>
    <div class="cols notes">
    <article><h4>新看台前的计时设备</h4><p>北端长臂按近照取五个小机头。对角弯道的短臂沿用 2024 年资料中的三个。把这两组设备分开查看，可以避免用旧照片覆盖北端的现状。</p>
    <div class="links">{link('北端长臂','#canopy')}{link('东南弯道','#timing')}{link('2024 年走访','timing')}</div></article>
    <article><h4>用跑道线反推位置</h4><p>从 1280 × 960 画面读出 {t['lane_samples']} 个跑道线点，结合屏幕、支脚和围网估计东南侧位置。六个屏幕与柱脚点轮流留出，均方根误差为 {t['leave_one_out_rms_px']:.2f} 像素。围网横移半米，推算的屏幕位置相应变动约 0.67 米。</p>
    <div class="links"><a href="timing-fit.json">拟合与敏感性</a><a href="sports-check.json">模型几何核验</a></div></article>
    <article><h4>旧球场的复核</h4><p>改建前的篮球场与现状分开建模。早期北望图用 {early['controls_in_fit']} 处标记调整相机，另留 {early['checks']['n']} 处核对柱脚和场线，均方根误差 {early['checks']['rms_xy_px']:.2f} 像素。单张照片能检验画面对齐程度，无法直接量出绝对尺寸。</p>
    <div class="links"><a href="#ref-northcourt">查看早期镜位</a><a href="early-baskets.json">旧场地测点</a></div></article>
    </div>
    {panel}
    </section>"""
