"""Make the ten-view local comparison desk. No user image is read or stored."""
from pathlib import Path
from site_angles import ROOT,VIEWS,TITLES,dimensions
from cloud_light import frames as CLOUDS
from webicons import syms,down
import re,json,sys
from PIL import Image
s=ROOT/'src'
sports=('2026 · 秋季运动会','https://www.dskb.cn/articles/2026-10-22/d5lvWQnREjt')
basket=('2026 · 篮球场比赛','https://www.dskb.cn/articles/2026-03-19/rBVpvBbZBZm')
aerial=('历史全景 · 南门上空','https://www.720yun.com/t/dfvksyqms2y?scene_id=46373557')
building=('运动场工程 · 航拍','https://www.hzhaige.com/index.php?c=show&id=90')
track=('2024 · 智慧跑道','https://tidenews.com.cn/news.html?id=2909804')
sitepics=('2025 · 校外看运动场','https://commons.wikimedia.org/wiki/File:Hangzhou_No._2_High_School_05.jpg')
# Descriptions are tied to the camera keys, independently of their order on the page.
notes={
'heqin':('place-13','浅色基座和顶层夹着八层红砖。对照中央五组双联窗与两侧竖窗，再看弯道和入口前的绿地。','砖色与反光随天气变化。背面和树冠之间被遮挡的细节按其他视角推定。',sitepics),
'westcourt':('lens-atlas','从斜向入口向下看，石阶分成两段，共辨出 21 条踏步前缘。玻璃挑檐后面是开敞的拱顶庭院。','这里按西区原校舍表现。石阶左边缘、庭院标高与后续改造范围尚待核实。',aerial),
'grandstand':('place-14','先看大屏和两侧看台的高差，再沿红砖柱列找到银色悬挑檐口。右侧露出球场膜棚的端拱。','这张图让大屏待机，便于核对边框。运动人物是按外墙图案重新概括的。',sports),
'canopy':('place-14','近处计时杆上有五个小机头。沿看台端墙向后看，能分清银色檐口、张拉膜和球场围网。','两片顶棚分别建模。被檐口遮挡的连接做法与膜面曲率为推定值。',basket),
'courts':('place-14','从篮球架下方回望南端，能看到拱架、围网、练习篮架与君复体育馆之间的层次。','取景参考校方篮球场照片，并用近期比赛图核对。膜棚的支点间距按透视估计。',basket),
'forecourt':('place-11','从东南侧检查泳馆的内退玻璃、墙角与教师公寓之间的空地。旧影像里的黑顶白墙临时棚已移除。','空地现状只确认到临时棚已消失，地面铺装与小型设施仍待近照补实。',aerial),
'poolvault':('place-11','把视线移向泳馆上方，核对筒拱屋面、八道天窗和相邻平屋顶的关系。','旧报道记载场馆高 15 米，未给出测高起点。现有模型按影像比例估算，屋顶设备也做了简化。',('2015 · 泳馆报道','https://mqjwb.tidenews.com.cn/epaper/article/2015-08-19/3134178')),
'timing':('place-15','从东南弯道看另一组计时设备，短横臂与看台北端的长横臂形成对照。','这一处沿用 2024 年报道中的三个机头。位置由跑道线和围网反推，近期是否换装还未证实。',track),
'gym':('place-1','从涌泉池方向看君复体育馆。可核对水平窗带、门楣、馆名位置和入口台阶。','西门有正面影像。长侧墙的完整分格与东门暗部按多角度资料推定。',('2025 · 君复体育馆','https://www.dskb.cn/articles/2025-05-29/Z4Trqlhq_zG')),
'redbrick':('place-14','从田径场横看主看台。对照红砖开间、楼梯、中央大屏和校名墙的左右位置。','大屏采用校史主题示意画面。现场播放内容、天空、光照与植物季相会变化。',sports)
}
ORDER=['grandstand','canopy','courts','redbrick','timing','heqin','forecourt','poolvault','gym','westcourt']
assert set(ORDER)==set(VIEWS)==set(TITLES)==set(notes)
assert set(CLOUDS) <= set(ORDER)
def path(key,trial=False):
    p=ROOT/'renders/site'/(key+'.png')
    if trial and not p.is_file():p=ROOT/'work/site-preview'/p.name
    return p
def build(trial=False):
    rows=[]
    for k in ORDER:
        dest,desc,note,link=notes[k]
        f=path(k,trial)
        cloud=ROOT/'renders/overcast'/f.name
        has_cloud=k in CLOUDS and (not trial or cloud.is_file())
        with Image.open(f)as im:
            if not trial:assert im.size==dimensions(k,3840),(f,im.size)
            if has_cloud:
                with Image.open(cloud)as other:
                    if not trial:assert other.size==im.size,(cloud,other.size)
                    else:has_cloud=other.size==im.size
            rows.append(dict(id=k,title=TITLES[k],cloud='../renders/overcast/'+f.name if has_cloud else None,
               file='../'+f.relative_to(ROOT).as_posix(),lines='../drawings/site/'+k+'.png',width=im.width,height=im.height,
               image=down(im,(420,280)),note=note,desc=desc,link=link,to=dest))
    page=(s/'site.html').read_text('utf8')
    mark=re.search('<symbol id="mark".+?</symbol>',(s/'preview.html').read_text('utf8')).group()
    for tag,text in [('DEFS',mark+syms),('APP',(s/'site.js').read_text('utf8')),('STYLE',(s/'site.css').read_text('utf8')),('JSON',json.dumps(rows,ensure_ascii=False,separators=(',',':')))]:
        page=page.replace('__'+tag+'__',text)
    assert '../work/' not in page or trial
    out=ROOT/'preview'/('场地试阅.html'if trial else 'HZ2_Site.html')
    tmp=out.with_suffix('.html.tmp')
    tmp.write_bytes(page.encode('utf8'))
    tmp.replace(out)
    print(out.name,len(rows),'views',out.stat().st_size)
if __name__=='__main__':build('test'in sys.argv or '--interim'in sys.argv)
