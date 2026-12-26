"""Project roof callouts using the physical sensor settings in season.py.
Positions are labels on the replica. The tower survey panel uses the separate
manual marks, not any of these label positions.
"""
from pathlib import Path
from math import sin,cos,radians
import json
import numpy as np
root=Path(__file__).resolve().parents[1]
built=json.loads((root/'evidence/north-fit.json').read_bytes())['adopted']
def heqin(x,y,z):
    t=radians(.25);s,c=sin(t),cos(t)
    y+=built[3]*.5
    return [float(built[0])+x*c-y*s,float(built[1])+x*s+y*c,z]
markers={
    'roofbay':[
        (heqin(-18,-2,47.18),'西侧屋面','航拍能看到一片连续的浅色屋面。模型在西侧留出空地，设备主要布置在东侧和中间。'),
        (heqin(-11,8.4,50.8),'机房','后排和中部各有浅色凸起。立面背后的门窗、通风口和设备高度按照片比例估计。'),
        (heqin(1,-1,48.31),'中部蓝色板组','颜色比东边浅，与主阵列之间有一道空隙。公开照片看不出具体设备类型。'),
        (heqin(17,4.42,48.61),'东侧光伏阵列','深色板面集中在东侧。参照施工照片做出金属边框、前后高度差和下方支架，排数与角度为估计。'),
        (heqin(1.83,-9.50,48.82),'南侧设备带','沿南缘布置一排浅色箱体。数量与风口造型为示意，机房之间的管线按可见走向补足。')],
    'panels':[
        (heqin(10.672,-2.70,48.35),'金属边框','每块板单独倾斜，银色外框处能看到板面接缝。竖向细线是模型中的电池片分隔。'),
        (heqin(13.272,-4.19,48.16),'分排与间隙','主阵列在模型中朝南，倾角约 9°。间距从影像估算，保留了支承轨道和混凝土基座。'),
        (heqin(17.,4.418,48.61),'板数与装机量','供应商的页面列出 335 瓦和 378 块，换算为 126.63 千瓦，与同页的 300.16 千瓦不一致。这里按照片分组，不能从模型统计实装容量。')],
    'crowns':[
        ([86.36,289.60,93.69],'南塔近角','航拍正面可以看出檐口在近角下折。这里按地图底面定位，再沿影像中的折线重建斜顶。'),
        ([70.73,361.80,102.19],'北塔外角','南北两座塔的高点错开。图中仅表示模型所用标高，转到“塔高对照”可查看原始读点。'),
        ([86.903,323.431,102.19],'斜顶与桁架','三角形支撑在屋顶内缘露出。按照片保留了开口，背面构架和内部机组为推定。'),
        ([108.,305.,94.43],'屋顶设备','这组双塔位于校园北侧的中控科技园。建模范围限于视野内的建筑外观，楼顶设备只做了概括。')]
}
def projected(pose,pt):
    eye=np.array(pose['eye'])
    d=np.array(pose['aim'])-eye
    d/=np.linalg.norm(d)
    r=np.cross(d,[0.,0.,1.]);r/=np.linalg.norm(r)
    u=np.cross(r,d);rel=np.array(pt)-eye
    assert rel@d>0
    px=rel@np.array([r,-u]).T/(rel@d)*1880*pose['lens']/36+[940,640]
    assert np.all(px>[56,56]) and np.all(px<[1824,1224])
    return px.round(3).tolist()
def article(photos,aerial,trial):
    data=json.loads((root/'evidence/north-silhouette.json').read_bytes())
    studies=json.loads((root/'assets/editions.json').read_bytes())['studies']
    table={row['id']:row for row in studies if row.get('station')}
    assert set(table)==set(markers)
    views=[]
    for k,row in table.items():
        location=(root/('work/edition-proof' if trial else 'renders')/'studies'/(k+'.png'))
        assert location.is_file(),location
        views.append(dict(image='../'+location.relative_to(root).as_posix(),key=k,title=row['title'],
                          points=[dict(xy=projected(row['station'],p),label=l,text=s)for p,l,s in markers[k]]))
    data['views']=views
    z={p['key']:p['src'] for p in photos}
    for q,ref in zip(data['skyline']['observations'],[aerial,z['northfield'],z['northcourt']],strict=True):
        q['image']=ref
    return data

