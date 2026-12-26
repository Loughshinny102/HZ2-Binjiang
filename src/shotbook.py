"""Camera recipes for the flat renders and GPano pictures. No Pillow, only stdlib.
Inputs are edition and production tables shipped with this project.
Original photo filenames only select a supported recipe. No input image is decoded.
"""
from pathlib import Path
from produce import ROOT,PROD,BLEND,PANO,PAIRED
from editions import DATA,dimensions,dest
import json,re

from site_angles import VIEWS as SITE,TITLES as SITE_TITLES,dimensions as study_frame
from cloud_light import frames as CLOUDS
GROUPS={'overcast':'阴天对照','site':'场地近景','still':'校园主片','paired':'同机位暮色','matched':'影像对照','seasons':'四季','large':'8K 精选',
        'visions':'光影手记','studies':'视角研究','day':'日间全景','dusk':'暮色全景'}

def catalog():
    output={}
    def add(path,t,k,title,cam,shape,cfg,more=()):
        p=path.relative_to(ROOT).as_posix()
        if not re.fullmatch(r'(renders|panoramas)/(?:[a-z]+/)?[A-Za-z0-9_-]+\.(?:png|jpg)',p):
            raise ValueError(p)
        if p in output or cam not in PROD['keep'] or not re.fullmatch('[A-Za-z0-9_-]+',k):
            raise ValueError((p,k,cam))
        output[p]=dict(file=p,section=t,key=k,title=title,camera=cam,frame=list(shape),
                    samples=int(cfg['samples']),threshold=float(cfg['threshold']),more=list(more))
    matched=[('gate','gate','南门题字 · 2025'),('sc34','gate','校名石正面'),('south','gate','南门近景'),
             ('sc33','tower','行政楼'),('sc35','hero','涌泉广场'),('sc39','mirror','泉石与体育馆'),
             ('sc12','mirror','水池全貌'),('sc31','bell','赤子之钟'),('sc36','bell','赤子广场')]
    study=json.loads((ROOT/'evidence/study-index.json').read_bytes())
    paired=['--relight','assets/dusk.json']
    rows={a['key']:a for a in PROD['stills']}
    for t,keys in (('still',list(rows)),('paired',PAIRED)):
        w=PROD['render']['width']
        for k in keys:
            a=rows[k];p=ROOT/('renders/dusk' if t=='paired' else 'renders')/a['file']
            add(p,t,k,a['title'],k,(w,round(w*9/16)),PROD['render'],paired if t=='paired' else ())
    for i,(k,cam,title) in enumerate(matched):
        w,h=study[k]['size']
        add(ROOT/'renders/matched'/(k+'.png'),'matched',k,title,cam,(4096,round(4096*h/w)),
              {'samples':320,'threshold':.0075},['--photo-index',str(i)])
    for t,items in DATA.items():
        for q in items:
            k=q['id'];cam=q['cam']
            if t=='large':
                title=rows[k]['title']
                args=['--edition','close_'+k] if k in ('hero','lakepath','gilt','reflect') else []
                cfg=dict(samples=248,threshold=.0082)
            else:
                title=q['title']
                args=['--edition',('art_' if t=='visions' else '')+k]
                cfg=dict(samples=340,threshold=.0074)
            add(dest(q,t),t,k,title,cam,dimensions(q,t),cfg,args)
    for k,(_,cam,ev,pose) in SITE.items():
        add(ROOT/'renders/site'/(k+'.png'),'site',k,SITE_TITLES[k],cam,study_frame(k,3840),
            {'samples':256,'threshold':.0085},['--site-angle',k])
        if k in CLOUDS:
            add(ROOT/'renders/overcast'/(k+'.png'),'overcast',k,SITE_TITLES[k]+' · 阴天',cam,study_frame(k,3840),
                {'samples':256,'threshold':.0082},['--site-angle',k,'--overcast'])
    for t,f in [('day','panoramas'),('dusk','panoramas/dusk')]:
        w=PROD['pano']['width']
        args=['--sphere']+(paired if t=='dusk' else [])
        for a in PANO:
            add(ROOT/f/a['file'],t,a['key'],a['title'],a['key'],(w,w//2),PROD['pano'],args)
    if len(output)!=172 or len(set((q['section'],q['key']) for q in output.values()))!=172:
        raise RuntimeError('镜位目录不完整，请检查 assets 和 evidence 里的相机数据。')
    return output

def select(src,table):
    src=Path(src).resolve(strict=True)
    try:p=src.relative_to(ROOT).as_posix()
    except ValueError:p=''
    if p not in table or not src.is_file():
        raise ValueError('请选择本工程 renders 或 panoramas 目录内的原图，保留原文件名。')
    return table[p]

def arguments(row,cpu=False):
    return ['--open',str(BLEND),'--setup-only','--cams',row['camera'],'--width',str(row['frame'][0]),
            '--samples',str(row['samples']),'--threshold',str(row['threshold']),'--tile','1536',
            *row['more']]+(['--cpu']if cpu else [])

def check_records(records):
    table=catalog()
    assert len(records)==len(table) and set(table)=={r['file']for r in records}
    for a in records:
        q=table[a['file']]
        assert (a['camera'],a['key'],a['section'],a['subject'],a['width'],a['height'],a['samples_cap'])==(
            'CAM_'+q['camera'],q['key'],GROUPS[q['section']],q['title'],*q['frame'],q['samples']),a['file']
    return len(table)

