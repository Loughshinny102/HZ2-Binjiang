"""Test full-resolution WebGL crops, save and recall cameras, and send exported poses to Blender."""
from pathlib import Path
import sys,os,math,json,time,subprocess
from PIL import Image,ImageStat
from playwright.sync_api import sync_playwright
from produce import locate,invoke
R=Path(__file__).resolve().parents[1]
trial='test'in sys.argv
file=R/('work/tour.html'if trial else 'preview/HZ2_Binjiang.html')
out=R/'work'/('capture-test'if trial else 'capture-final')
out.mkdir(exist_ok=True,parents=True)
def test():
    screens=[];errors=[];requests=[];cases=[];pngs=[];replay=[]
    with sync_playwright()as p:
        exe=next((f for f in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if f.is_file()),None)
        b=p.chromium.launch(executable_path=str(exe)if exe else None,headless=True,args=['--ignore-gpu-blocklist','--enable-webgl','--disable-extensions','--disable-background-networking','--disable-background-timer-throttling'])
        cx=b.new_context(offline=True,accept_downloads=True,reduced_motion='reduce',viewport={'width':1440,'height':900},device_scale_factor=1)
        page=cx.new_page()
        page.on('pageerror',lambda e:(errors.append(str(e)),print(str(e),flush=True)))
        page.on('request',lambda r:requests.append(r.url)if r.url.startswith('http')else None)
        page.on('console',lambda e:(errors.append(e.text[:300]),print(e.text[:160],flush=True))if e.type=='error'else None)
        page.set_default_timeout(25000)
        page.goto(file.as_uri(),timeout=90000)
        page.wait_for_function("document.querySelector('#world').dataset.ready==='yes'",timeout=105000)
        q=page.locator
        def resize(w,h):
            page.set_viewport_size({'width':w,'height':h});page.wait_for_timeout(140)
        def open_panel(k='b'):
            page.wait_for_timeout(200)
            if k:page.keyboard.press(k)
            else:q('#exportView').click()
            q('#take').wait_for(state='visible',timeout=7000)
        def shot(key):
            page.wait_for_timeout(100);page.screenshot(path=str(out/(key+'.png')))
            screens.append(key);print(key,flush=True)
        def crop(k):q('[data-crop='+k+']').click()
        def choose(k,v):q('#'+k).select_option(v)
        def save(tag):
            path=out/(tag+'.json')
            with page.expect_download(timeout=6500)as d:q('#recordCam').click()
            f=d.value;assert f.suggested_filename.endswith('.hz2.json')
            f.save_as(path)
            assert path.stat().st_size<16384
            data=json.loads(path.read_text('utf8'));assert data['schema']=='hz2.camera/1'
            cases.append(path.name)
            print(tag,data['mode'],data['frame']['width'],data['frame']['height'],data['light'],data['background'],flush=True)
            return data
        def retrieve(tag,a,standby):
            page.keyboard.press(standby);page.wait_for_timeout(240);open_panel()
            q('#chooseCam').set_input_files(str(out/(tag+'.json')))
            q('#take').wait_for(state='hidden',timeout=8000)
            open_panel();c=save(tag+'-recovered')
            for key in ('layers','mode','style','light','background','date','minute'):assert a.get(key)==c.get(key),(key,a,c)
            delta=max([math.dist(a[t],c[t])for t in ('eye','pivot')]+[math.dist(i,j)for i,j in zip(a['basis'],c['basis'])]+[abs(a['frame']['vertical']-c['frame']['vertical'])])
            assert delta<.0001,(delta,a,c)
            replay.append(dict(id=tag,max_delta=delta))
        def png(tag,w,h):
            with page.expect_download(timeout=65000)as d:q('#quickPng').click()
            path=out/(tag+'.png');d.value.save_as(path)
            with Image.open(path)as im:
                assert im.size==(w,h),im.size
                s=ImageStat.Stat(im.convert('L')).stddev[0];assert s>13
                pngs.append([w,h,round(s,3)])
        open_panel('')
        crop('wide');shot('entry')
        a=save('overview');retrieve('overview',a,'4')
        open_panel();crop('cinema');choose('camBack','full');choose('camStyle','ruby')
        shot('long');png('cinema',3840,1600)
        page.keyboard.press('n');open_panel()
        choose('camBack','alpha');crop('wide');save('north')
        page.keyboard.press('5');q('#solarBtn').click()
        q('#solarDate').fill('2026-09-23');q('#solarDate').blur()
        page.eval_on_selector('#solarTime',"(q)=>{q.value=990;q.dispatchEvent(new Event('input',{bubbles:true}))}")
        open_panel()
        crop('square');choose('camStyle','auto');choose('camBack','full')
        shot('sun');a=save('sun-garden');retrieve('sun-garden',a,'2')
        page.evaluate("location.hash='walk-lakepath'")
        page.wait_for_function("document.querySelector('#world').dataset.walk?.startsWith('lakepath ')")
        page.wait_for_function("document.querySelector('#world').dataset.city==='on'")
        page.mouse.move(511,382);page.mouse.down();page.mouse.move(478,381,steps=6);page.mouse.up()
        page.mouse.wheel(0,-128)
        open_panel();crop('wide');shot('walk');a=save('pond');retrieve('pond',a,'r')
        page.keyboard.press('f')
        page.keyboard.press('3');q('#eve').click()
        open_panel();crop('tall');shot('portrait');png('tall',2160,3840)
        open_panel()
        for bad in [b'{"schema":"hz2.camera/1"}',b'null',b'[]',b'a'*18000]:
            q('#chooseCam').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':bad})
            q('#readError').wait_for(state='visible',timeout=2400)
            assert q('#take').is_visible()
        page.keyboard.press('Escape')
        assert not q('#take').is_visible()
        for wi,he in [(1920,1080),(1280,720),(960,640),(768,872),(688,910),(540,710),(430,899),(390,844),(360,720),(320,566),(844,390),(667,375),(568,320)]:
            resize(wi,he);open_panel()
            crop('view'if wi<he else 'wide')
            meta=q('#take').evaluate("""e=>{let q=e.getBoundingClientRect(),clash=[];
              for(const a of e.querySelectorAll('button,select,h2')){const b=a.getBoundingClientRect();if(b.left<q.left||b.right>q.right+1||a.clientWidth<a.scrollWidth-1)clash.push(a.id||a.textContent)}
              return [e.scrollWidth-e.clientWidth,clash,q.left,q.top,innerWidth-q.right,innerHeight-q.bottom]}""")
            assert meta[0]<2 and not meta[1]and min(meta[2:])>=-1,(wi,he,meta)
            shot('screen-%s'%wi)
            if wi in [844,390]:
                if wi==390:
                    choose('camStyle','gilt');choose('camBack','full');crop('tall')
                save('shape'+str(wi))
            else:page.keyboard.press('Escape')
        assert not errors and not requests,(errors,requests)
        report={'screens':screens,'errors':errors,'external':requests,'transfers':cases,'recalled':replay,'png':pngs,'browser':b.version,'rejected':4}
        (out/'web.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
        b.close()
        return report
def run_blender(results):
    raw=out/'native.json'
    invoke(locate(),'expose.py',['--validate',str(raw),*[str(out/f) for f in results['transfers']]],'camera-handoff')
    data=json.loads(raw.read_text('utf8'))
    assert len(data)==len(results['transfers']) and max(x['error_px']for x in data)<.08
    results['blender']=data
    f=out/'verified.json' if trial else R/'evidence/camera-handoff.json'
    f.write_text(json.dumps(results,indent=1,ensure_ascii=False),'utf8')
if __name__=='__main__':
    web=json.loads((out/'web.json').read_text('utf8')) if '--native-only'in sys.argv else test()
    if '--web-only'not in sys.argv:run_blender(web)
    print('Camera handoff OK',len(web['transfers']),'frames',len(web['screens']),'screens',len(web['png']),'PNGs')

