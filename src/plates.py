"""Build a fully local 4K linework / Cycles comparator. Component ids stored as
lossless two-channel PNG data, no web server required to read a local file.
"""
from pathlib import Path
import sys,re,json,io,base64,hashlib
import numpy as np
from PIL import Image
from webicons import syms,down,b64
root=Path(__file__).resolve().parents[1]
s=root/'src';w=root/'work'
trial='test' in sys.argv
def data(f):return json.loads((root/f).read_text('utf8'))
def rel(f):return '../'+f.relative_to(root).as_posix()
walkpoints=set(x['key']for x in data('assets/panorama.json'))
from stations import target
from plate_plan import polygons,camera
def parts(file):
    raw=file.with_suffix('.pack.png')
    blob=raw.read_bytes()
    param=json.loads(file.with_suffix('.pack.json').read_text('utf8'))
    assert hashlib.sha256(blob).hexdigest()==param['sha256']
    with Image.open(io.BytesIO(blob))as check:
        u=np.array(check,'u2')
        indices=u[:,:,0]+256*(u[:,:,1]&1)
        codes=(u[:,:,1]>>1)+(u[:,:,2]<<7)
        assert np.array_equal(indices>0,codes>0)
        assert np.count_nonzero(codes)==param['pixels']
    return 'data:image/png;base64,'+b64(blob),list(map(int,np.unique(indices))),[param['near'],param['step']]
def build():
    meta=data('work/ink/components.json' if trial else 'evidence/drawings.json')
    cams=data('evidence/camera-projection.json')['cameras']
    catalog=data('assets/production.json')['stills'];items=[]
    assert {q['key']for q in catalog}==target.keys()
    for i,shot in enumerate(catalog):
        k=shot['key'];plate=root/'drawings'/shot['file']
        img=root/'renders'/shot['file']
        if trial and not plate.is_file():continue
        if trial and not img.is_file():img=w/'proof8'/(k+'.png')
        hit=w/'ink'/(k+'.png')
        if trial and not hit.with_suffix('.pack.png').exists():continue
        buffer,unique,depth=parts(hit)
        cam=cams[k]
        station=target[k];assert station in walkpoints
        with Image.open(img)as a:
            if not trial:assert a.size==(3840,2160)
            thumb=down(a,(218,123))
        if not trial:
            assert sorted(map(int,meta['plates'][k]['component_pixels']))==unique
            assert meta['plates'][k]['path']==plate.relative_to(root).as_posix()
        items.append(dict(key=k,num=str(i+1).zfill(2),title=shot['title'],chapter=shot['chapter'],name=rel(img),
            drawing=rel(plate),index=buffer,ids=unique,thumb=thumb,depth=depth,cam=camera(k,cam),
            f=round(cam['lens'],2) if cam['lens']else None,z=round(cam['location'][2],2),up=round(cam['pitch'],1),
            width=cam['ortho'],yaw=None if cam['yaw']is None else round(cam['yaw'],2),shift=round(cam['shift'][1],5),
            link=station+('-dusk'if i>=28 else '')))
    if not trial:assert len(items)==36
    pack=dict(plan=polygons(),groups=meta['groups'],items=items,home=('../试阅.html'if trial else '../打开校园.html'))
    symbol=re.search('<symbol id="mark".+?</symbol>',(s/'preview.html').read_text('utf8')).group()
    html=(s/'plates.html').read_text('utf8').replace('__DEFS__',symbol+syms).replace('__STYLE__',(s/'plates.css').read_text('utf8'))
    html=html.replace('__DATA__',json.dumps(pack,ensure_ascii=False,separators=(',',':'))).replace('__PLAN__',(s/'plan_view.js').read_text('utf8')).replace('__APP__',(s/'plates.js').read_text('utf8'))
    dst=root/'preview'/('读图试阅.html'if trial else 'HZ2_Architecture.html')
    dst.write_text(html,'utf8')
    print(dst.name,len(items),'views',len(meta['groups'])-1,'component groups',dst.stat().st_size,'bytes',flush=True)
if __name__=='__main__':build()
