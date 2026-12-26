"""Build the local project entrance. All artwork derives from the physical scene."""
from pathlib import Path
from PIL import Image
import re,html,sys,json
from webicons import syms,down
R=Path(__file__).resolve().parents[1]
s=R/'src';w=R/'work'
trial='test' in sys.argv
def data(key):return json.loads((R/'assets'/(key+'.json')).read_text('utf8'))
db=data('production')['stills']
bykey={d['key']:d for d in db}
base=R/'试阅.html' if trial else R/'打开校园.html'
def rel(p):return p.relative_to(R).as_posix()
def path(k,dusk=False):
    q=R/'renders'
    if dusk:q=q/'dusk'
    q/=bykey[k]['file']
    if q.exists():return q
    if not trial:raise FileNotFoundError(q)
    pf=w/'proof8'/(k+'.png')
    if not dusk and pf.exists():return pf
    if dusk:
        return path(dict(cover='afterglow',gate='warmgate',hero='gilt',lakepath='reflect',corner='office',market='nightstall')[k])
    return max([p for p in w.glob('*/'+k+'.png') if not p.parent.name.startswith(('test','qa-','sphere','final-evening','final-sph','final-pairs','home-','thumb'))],
            key=lambda p:p.stat().st_mtime)
def thumb(p,width,size=(3840,2160)):
    with Image.open(p) as im:
        if not trial:assert im.size==size,(p,im.size,size)
        return down(im,(width,round(width*im.height/im.width)))
def build():
    scenes=data('panorama')
    places=data('places')
    pairs=data('pairs')
    shots={}
    # Each frame links to the lossless PNG, even when a smaller embedded
    # image is sufficient at this viewport size.
    chosen=['visions-firstlight','hero','lakepath','trackhigh','cover','afterglow']
    for i,d in enumerate(db):
        k=d['key']
        p=path(k)
        shots[k]={**d,'file':rel(p),'num':str(i+1).zfill(2),'image':thumb(p,2256 if k in chosen else 1600 if k=='ortho' else 728)}
    extra=data('editions')
    books={'gallery':list(bykey),'large':[],'seasons':[],'studies':[],'visions':[]}
    for mode in ['seasons','large','studies']:
        for i,e in enumerate(extra[mode]):
            k=e['id'];id=mode+'-'+k
            q=R/'renders'/mode/e.get('file',k+'.png')
            if trial and not q.exists():
                if mode=='large':q=path(k)
                elif mode=='seasons':q=w/'edition-proof'/mode/(k+'.png')
                elif k in ('flightfit','westfit','roofbay','panels','crowns'):q=w/'edition-proof'/mode/(k+'.png')
                else:q=w/'rebuild-test/work/trial83'/k/(e['cam']+'.png')
            if mode=='large':
                shots[id]={**shots[k],'key':id,'file':rel(q),'num':str(i+1).zfill(2),'chapter':'8K 精选'}
                shots[k]['large']=rel(q)
            else:
                dim=(3840,2160) if mode=='seasons' else (4096,round(4096*1280/1880))
                img=thumb(q,1440 if mode=='seasons' and i%4==0 else 896,dim)
                shots[id]={'key':id,'title':e['title'],'image':img,'file':rel(q),'num':str(i+1).zfill(2)}
            books[mode].append(id)
    from site_compare import ORDER,TITLES,dimensions,path as site_path
    books['site']=[]
    for i,k in enumerate(ORDER):
        id='site-'+k
        q=site_path(k,trial)
        wh=dimensions(k,3840)
        shots[id]={'key':id,'title':TITLES[k],'image':thumb(q,800,wh),'file':rel(q),'num':str(i+1).zfill(2)}
        books['site'].append(id)
    lenses=data('visions')
    for i,e in enumerate(extra['visions']):
        k=e['id'];id='visions-'+k
        q=R/'renders/visions'/(k+'.png')
        if trial and not q.exists():q=w/'edition-proof/visions'/(k+'.png')
        sp=lenses[k]
        assert sp['title']==e['title']
        frame=sp['frame']
        assert (frame[0]<frame[1])==(i%3==2)
        shots[id]={'key':id,'title':e['title'],'image':thumb(q,2560 if id in chosen else 1032 if i%3==2 else 1392,tuple(frame)),
                   'file':rel(q),'num':str(i+1).zfill(2),'frame':frame,'part':e['part'],'lens':round(sp['lens'],1),
                   'stop':round(sp['stop'],1) if 'stop'in sp else None}
        books['visions'].append(id)
    for d in pairs:
        k=d['key']
        d['day']=rel(path(k));d['dusk']=rel(path(k,True))
        d['tour']='skywalk' if k=='cover' else k
        assert d['tour'] in [p['key'] for p in scenes]
    for d in places:
        assert d['pano'] in [p['key']for p in scenes]
        assert d['still'] in shots
    obj={'shots':shots,'featured':chosen,'places':places,'pairs':pairs,'tour':{n['key']:n['title'] for n in scenes},'books':books}
    tpl=(s/'home.html').read_text('utf8')
    mark=re.search('<symbol id="mark".+?</symbol>',(s/'preview.html').read_text('utf8')).group()
    tpl=tpl.replace('__DEFS__',mark+syms).replace('__APP__',(s/'home.js').read_text('utf8')).replace('__STYLE__',(s/'home.css').read_text('utf8'))
    tpl=tpl.replace('__JSON__',json.dumps(obj,ensure_ascii=False,separators=(',',':')))
    if trial:
        tpl=tpl.replace('preview/HZ2_Architecture.html','preview/读图试阅.html').replace('preview/HZ2_', 'work/HZ2_').replace('evidence/复原说明.html','evidence/对照试阅.html').replace('output/pdf/滨江校区导览与图册.pdf','work/tmp/pdfs/sample.pdf')
    if trial and 'interim'in sys.argv:
        tpl=tpl.replace('work/HZ2_', 'preview/HZ2_')
    tmp=base.with_suffix('.html.tmp')
    tmp.write_text(tpl,encoding='utf8');tmp.replace(base)
    print(base.name,base.stat().st_size,'bytes')
if __name__=='__main__':build()
