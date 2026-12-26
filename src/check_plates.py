"""Test the 4K viewer, its optical registration, hit detection and distance tool offline."""
from pathlib import Path
import math,json,sys,time,hashlib
from PIL import Image,ImageStat
from playwright.sync_api import sync_playwright
import numpy as np
root=Path(__file__).resolve().parents[1]
trial='test'in sys.argv
file=root/'preview'/('读图试阅.html'if trial else 'HZ2_Architecture.html')
out=root/'work'/('plates-test'if trial else 'plates-final')
out.mkdir(exist_ok=True,parents=True)
def read(path):return json.loads((root/path).read_text('utf8'))
cams=read('evidence/camera-projection.json')['cameras']
source=read('assets/production.json')['stills']
pano={d['key']for d in read('assets/panorama.json')}
depths=read('evidence/plate-depth.json')
def project(key,point):
    t,id,x,y,z=point
    u,v=t%1920,t//1920
    P=np.array(cams[key]['clip_from_world'])@np.array([x,y,z,1.])
    dx,dy=(P[:2]/P[3])*[960,-540]+[960-.625-u,540-.625-v]
    err=float(np.hypot(dx,dy))
    assert P[3]>0 and err<.16,(key,point,err)
    return err
def verify():
    records=[];screens=[];requests=[];errors=[];layouts=[]
    with sync_playwright()as pw:
        exe=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
        browser=pw.chromium.launch(executable_path=str(exe)if exe else None,headless=True,args=['--disable-gpu','--disable-extensions','--disable-background-networking'])
        cx=browser.new_context(viewport={'width':1496,'height':936},device_scale_factor=1,offline=True,reduced_motion='reduce',has_touch=True)
        page=cx.new_page();page.set_default_timeout(15000)
        page.on('request',lambda e:requests.append(e.url)if e.url.startswith('http')else None)
        page.on('pageerror',lambda e:(errors.append(str(e)),print('Error',str(e)[:130],flush=True)))
        page.on('console',lambda e:errors.append(e.text[:140])if e.type=='error'else None)
        page.goto(file.as_uri()+'#hero',timeout=60000)
        q=page.locator
        def click(id):q('#'+id).click()
        def shot(name):
            page.wait_for_timeout(160);p=out/(name+'.png')
            page.screenshot(path=str(p),timeout=30000)
            with Image.open(p)as r:assert ImageStat.Stat(r.convert('L')).stddev[0]>12
            screens.append(name)
        board=q('#board')
        def state():return board.evaluate('v=>({...v.dataset})')
        def wait(key):
            page.wait_for_function("k=>document.getElementById('board').dataset.key===k && document.getElementById('board').dataset.ready==='yes'",arg=key,timeout=25000)
            page.wait_for_timeout(48)
        def choose(key):
            page.select_option('#select',label=next(e['file'][:2]+'　'+e['title']for e in source if e['key']==key))
            wait(key)
        def hit(x,y,touch=False):
            r=board.bounding_box();a,b=r['x']+r['width']*x,r['y']+r['height']*y
            (page.touchscreen.tap if touch else page.mouse.click)(a,b)
        wait('hero');shot('01-start')
        assert q('#thumbs button').count()==q('#select option').count()==len(source)==36
        a=q('#rule').bounding_box();x=a['x']+a['width']/2;y=a['y']+a['height']/2
        page.mouse.move(x,y);page.mouse.down();page.mouse.move(x-168,y,steps=7);page.mouse.up()
        assert 24<int(q('#rule').get_attribute('aria-valuenow'))<42
        q('#rule').focus();page.keyboard.press('ArrowRight')
        click('raw');hit(.337,.453)
        assert int(state()['pin'])>0 and len(json.loads(state()['points']))==1
        click('mapSwitch');shot('02-identify')
        assert q('#locator').is_visible()and q('#targets circle').count()==1
        click('unlock');assert state()['pin']=='0'
        click('closeMap')
        click('tape')
        for d in source:
            k=d['key'];choose(k)
            assert q('#photo').evaluate("v=>v.complete && v.naturalWidth>0")
            assert q('#drawing').evaluate("v=>v.complete && v.naturalWidth===3840 && v.naturalHeight===2160")
            if not trial:assert q('#photo').evaluate("v=>v.naturalWidth===3840 && v.naturalHeight===2160")
            assert q('#pano').get_attribute('href').split('#')[1].removesuffix('-dusk')in pano
            for id in ('openDrawing','openPhoto','home','model','pano'):
                f=q('#'+id).get_attribute('href').split('#')[0]
                assert (file.parent/f).resolve().is_file(),(k,id,f)
            assert q('#sector').get_attribute('points')and q('#agent circle').count()==1
            # Select two physical points well away from overlays.
            for xs in ([.30,.24,.18,.39,.43],[.72,.79,.63,.87,.57]):
                old=len(json.loads(state()['points']))
                for xx in xs:
                    for yy in [.624,.55,.475,.391,.704,.773,.34,.299]:
                        hit(xx,yy)
                        if len(json.loads(state()['points']))>old:break
                    if len(json.loads(state()['points']))>old:break
                assert len(json.loads(state()['points']))==old+1,k
            s=state();samples=json.loads(s['points']);err=max(project(k,t)for t in samples)
            a,b=[v[-3:]for v in samples]
            dist=[math.dist(a,b),math.dist(a[:2],b[:2]),abs(a[-1]-b[-1])]
            encoded=list(map(float,s['measure'].split()))
            assert len(encoded)==3 and max(abs(u-v)for u,v in zip(dist,encoded))<.00003,(dist,encoded)
            assert q('#measureLine line').count()==2 and q('#targets circle').count()==2
            assert q('#measureLine').is_visible()and q('#measureLine text').first.is_visible()
            srect=q('#measureLine').bounding_box();vrect=board.bounding_box()
            assert abs(srect['width']-vrect['width'])<1 and abs(srect['height']-vrect['height'])<1
            assert q('#measureLine text').all_text_contents()==['A','B']
            if k in ('ortho','lakepath','market'):
                click('mapSwitch');shot('measure-'+k);click('closeMap')
            print(k,s['groups'],round(err,5),round(dist[0],2),flush=True)
            records.append({'key':k,'groups_with_background':int(s['groups']),'projection_error':err,'points':samples,'measure_m':encoded})
        click('plus');assert q('#ratio').inner_text()=='138%'
        click('ratio');assert q('#ratio').inner_text()=='100%'
        click('clean');assert not state()['measure']
        click('tape');click('split')
        click('help');shot('03-help');page.keyboard.press('Escape')
        assert not q('#tips').is_visible()
        choose('gate');page.keyboard.press('ArrowRight');wait('hero')
        page.keyboard.press('3');assert q('#rule').is_hidden()
        page.keyboard.press('2');assert q('#rule').is_visible()
        page.keyboard.press('1');assert q('#raw').get_attribute('aria-pressed')=='true'
        page.keyboard.press('2')
        choose('lakepath')
        for width,height in [(1920,1080),(1366,768),(1024,768),(844,390),(820,1050),(768,1024),(640,860),(414,896),(390,844),(375,667),(320,650),(320,568)]:
            page.set_viewport_size({'width':width,'height':height});page.wait_for_timeout(135)
            rect=board.bounding_box()
            stat=page.evaluate("""()=>{let bar=id=>document.getElementById(id).getBoundingClientRect(),line=bar('toolbar'),foot=bar('foot'),board=bar('board');
                let rows=['toolbar','visual','foot','notes'].map(k=>{const el=document.getElementById(k);return el.scrollWidth-el.clientWidth});
                let parts=[...document.querySelectorAll('#toolbar>div')].map(e=>e.getBoundingClientRect());
                return {page:document.body.scrollWidth-innerWidth,rows,inner:innerWidth,top:board.y-line.bottom,bottom:foot.top-board.bottom,
                    axis:Math.abs(board.width/board.height-16/9),clash:parts.some((r,i)=>parts.some((t,j)=>i!=j && r.left<t.right-2 && t.left<r.right-2 && r.top<t.bottom-2 && t.top<r.bottom-2))}}""")
            stat.update({'width':width,'height':height})
            print('Screen',width,height,stat['clash'],stat['rows'],flush=True)
            assert stat['page']<2 and stat['axis']<.02 and not stat['clash'] and min(stat['top'],stat['bottom'])>-.5,stat
            assert max(stat['rows'])<3,stat
            assert rect['width']>230 and rect['height']>123,rect
            if width in (1366,844,390,320):shot('grid-'+str(width)+'-'+str(height))
            if width==390:
                q('#tape').tap()
                hit(.31,.555,True);hit(.75,.684,True)
                assert state()['measure']and q('#locator').is_visible() and q('#measureLine').is_visible()
                shot('measure-phone');q('#tape').tap();q('#split').tap()
            layouts.append(stat)
        browser.close()
    assert not errors and not requests,(errors,requests)
    result={'n':len(records),'tests':records,'max_projection_error':max(r['projection_error']for r in records),
            'units':'Model metres. Pixel residuals refer to the 1920 × 1080 sample grid only.',
            'errors':errors,'network':requests,'pictures':screens,'layouts':layouts}
    report=out/'test.json'if trial else root/'evidence/architecture-report.json'
    report.write_text(json.dumps(result,ensure_ascii=False,indent=1),'utf8')
    print('Plate checks OK',len(records),'render pairs',len(layouts),'screens',result['max_projection_error'])
if __name__=='__main__':verify()
