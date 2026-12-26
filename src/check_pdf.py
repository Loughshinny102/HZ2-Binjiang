# SPDX-License-Identifier: AGPL-3.0-or-later
"""Inspect the A3 sheet set, cover labels, link destinations, font embedding and page composition."""
from pathlib import Path
import json,sys,hashlib,subprocess,shutil
from collections import Counter
from pypdf import PdfReader
import pymupdf
root=Path(__file__).resolve().parents[1]
trial='test' in sys.argv
cache=root/'work/tmp/pdfs'
file=cache/'sample.pdf' if trial else root/'output/pdf/滨江校区导览与图册.pdf'
profile=cache/'proof.json' if trial else root/'evidence/pdf-check.json'
mm=72/25.4
def data(n):return json.loads((root/'assets'/(n+'.json')).read_text('utf8'))
shots=data('production')['stills']
places=data('places')
headings=['杭州二中 · 滨江校区']+[shots[n]['chapter']for n in range(0,36,6)]+['四时 · 春夏','四时 · 秋冬','一昼一暮','南门 · 实拍与复原','桥与石 · 看见形状','北部校舍与运动场','蕙兰之厅前','校园漫游','钱塘江畔','三组南立面','西区旧貌','屋面高度对照','轮廓与校核']+['光影手记 · '+d for d in ['晨光','课间','斜阳','入夜']]
from site_pages import SPREADS,HEADS
from site_angles import dimensions
headings+=HEADS
imgs=[1,6,6,6,6,6,6,8,8,12,2,1,2,2,5,2,3,1,0,0,3,3,3,3,3,3,2,2]
records=[];fonts=set();external=Counter();labels=[];links=0
with file.open('rb')as f:
    digest=hashlib.file_digest(f,'sha256').hexdigest()
with file.open('rb')as f:
    r=PdfReader(f,strict=True)
    assert len(r.pages)==len(r.outline)==28
    targets={p.indirect_reference.idnum:i for i,p in enumerate(r.pages,1)}
    for no,p in enumerate(r.pages,1):
        top=r.outline[no-1]
        assert r.get_destination_page_number(top)==no-1 and headings[no-1]in top.title
        for q in p['/Resources']['/Font'].values():
            s=q.get_object()
            if s['/BaseFont']=='/Helvetica':continue # never used on the plates
            fonts.add(str(s['/BaseFont']))
            assert '/FontFile2' in s['/FontDescriptor'] and '/ToUnicode' in s
        local=[]
        for z in p['/Annots']:
            a=z.get_object()
            assert a['/Subtype']=='/Link'
            x,y,u,v=map(float,a['/Rect'])
            assert 0<=x<u<=420.001*mm and 0<=y<v<=297.001*mm
            if '/Dest' in a:
                k=targets[a['/Dest'][0].idnum]
                local.append(k);links+=1
            else:
                uri=str(a['/A']['/URI'])
                assert uri.startswith(('https://','http://')),uri
                external[uri]+=1
        if no==1:
            labels=[next(i//6+2 for i,q in enumerate(shots)if q['key']==p['still'])for p in places]
            assert local[:48]==labels*2 and len(labels)==24
        else:assert 1 in local
with pymupdf.open(file)as doc:
    for no,p in enumerate(doc,start=1):
        w,h=p.rect.width/mm,p.rect.height/mm
        assert abs(w-420)<.01 and abs(h-297)<.01
        txt=p.get_text()
        assert txt.startswith(headings[no-1]) and not any(v in txt for v in ('\ufffd','\x00','__JSON__','undefined','None'))
        assert txt.rstrip().endswith(f'{no:02d}    -    28')
        assert len(p.get_images())==imgs[no-1]
        if no==1:
            for i,d in enumerate(places):
                assert d['name'] in txt,d
            assert '15 m' in txt
            m=p.get_image_info()[0]
            x0,y0,x1,y1=m['bbox']
            assert abs((x1-x0)/mm-563/1.5)<.01
        if no in (8,9):assert '3840' in txt
        if no==17:
            meta=json.loads((root/'evidence/elevations.json').read_text('utf8'))['plates'][:3]
            for plate,info in zip(meta,p.get_image_info()):
                x0,y0,x1,y1=info['bbox']
                assert abs((x1-x0)/mm-310)<.01 and abs((y1-y0)/mm-(plate['top']-plate['bottom'])/.6)<.01
        if no==18:assert '13.81'in txt and '5.08'in txt
        if no==19:assert '125'in txt and '2.40'in txt
        if 25<=no<=28:
            keys=SPREADS[no-25]
            assert len(keys)==len(p.get_image_info())
            for k,entry in zip(keys,p.get_image_info()):
                a,b=dimensions(k,3840)
                xx,yy,z,t=entry['bbox']
                assert abs((z-xx)/(t-yy)-a/b)<.0001
            if no==27:assert '八道天窗'in txt and '13.2'in txt
        if 21<=no<=24:
            mo=3*(no-21)
            for entry,box in zip(data('editions')['visions'][mo:mo+3],p.get_image_info()):
                frame=data('visions')[entry['id']]['frame']
                assert entry['title'] in txt and f'{frame[0]} × {frame[1]} px' in txt
                x0,y0,x1,y1=box['bbox']
                assert abs((x1-x0)/(y1-y0)-frame[0]/frame[1])<.0001
        if no==15:assert all(q['title']in txt for q in data('panorama'))
        spans=[s for b in p.get_text('dict',flags=0)['blocks']for line in b.get('lines',[])for s in line['spans']if s['text'].strip()]
        for i,s in enumerate(spans):
            x0,y0,x1,y1=s['bbox']
            assert min(x0,y0,p.rect.width-x1,p.rect.height-y1)>1.25*mm,(no,s)
            assert s['font']!='Helvetica'
            for o in spans[i+1:]:
                a,b,c,d=o['bbox']
                if abs(s['origin'][1]-o['origin'][1])<.64*min(s['size'],o['size']):
                    assert min(x1,c)<=max(x0,a)+.1,(no,s['text'],o['text'])
        records.append(dict(no=no,heading=headings[no-1],size_mm=[round(w,3),round(h,3)],characters=len(txt),
                            links=len(p.get_links()),images=len(p.get_images()),text_spans=len(spans)))
output=cache/('review' if trial else 'audit')
cache.mkdir(exist_ok=True,parents=True)
if shutil.which('pdftoppm'):
    subprocess.run(['pdftoppm','-scale-to','1160','-png',file,output],check=True)
    engine='Poppler'
else:
    with pymupdf.open(file)as doc:
        for i,p in enumerate(doc,1):
            scale=1160/p.rect.width
            p.get_pixmap(matrix=pymupdf.Matrix(scale,scale),alpha=False).save(str(output)+f'-{i:02d}.png')
    engine='MuPDF'
from PIL import Image,ImageStat
for n in range(1,29):
    with Image.open(str(output)+f'-{n:02d}.png')as im:
        assert 1159<=im.width<=1162
        stats=ImageStat.Stat(im.convert('L'))
        assert stats.stddev[0]>13 and 43<stats.mean[0]<249
        records[n-1]['raster_stddev']=round(stats.stddev[0],2)
report=dict(file=file.relative_to(root).as_posix(),bytes=file.stat().st_size,sha256=digest,renderer=engine,
           origin='Each map location on page 1 and its index text link to the corresponding plate. Links to public sources require Internet access.',
           pages=records,internal_links=links,external_links=sum(external.values()),urls=dict(external),
           embedded_fonts=sorted(fonts),legends=labels,scale_denominator_at_actual_size=1500,span_conflicts=0)
profile.write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
print('A3',len(records),'pages',sum(imgs),'images',links,'direct links,',sum(external.values()),'web links, rasterized by',engine)

