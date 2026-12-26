"""Offline, throwaway browser profile. Visit every view, exercise navigation in both directions."""
from pathlib import Path
import sys,os,time,json
from PIL import Image, ImageStat
import math,re
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
test='test' in sys.argv
folder=root/('work' if test else 'preview')
out=root/('work/qa-360-draft' if test else 'work/qa-360')
out.mkdir(exist_ok=True)
def main():
    errors=[];http=[];shots=[];views={}
    s=time.time()
    def log(*a):print(round(time.time()-s,2),*a,flush=True)
    with sync_playwright() as pw:
        path=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
        b=pw.chromium.launch(executable_path=str(path) if path else None,headless=True,args=['--enable-webgl','--disable-background-networking','--disable-extensions','--ignore-gpu-blocklist'])
        c=b.new_context(viewport={'width':1490,'height':884},device_scale_factor=1,offline=True)
        page=c.new_page()
        page.on('pageerror',lambda e:(errors.append(str(e)[:300]),log('error',str(e)[:230])))
        page.on('request',lambda r:http.append(r.url) if r.url.startswith('http') else None)
        page.on('console',lambda m:log(m.type,m.text[:268]) if m.type in ['warning','error'] else None)
        page.set_default_timeout(30000)
        page.goto((folder/'HZ2_Panorama.html').as_uri(),timeout=90000)
        page.wait_for_function("document.querySelector('#pan').dataset.ready")
        assert page.locator('#pan').get_attribute('data-ready')=='yes'
        def shot(name,delay=395):
            page.wait_for_timeout(delay);page.screenshot(path=str(out/(name+'.png')))
            log(name);shots.append(name)
        def scene(key,mode='day'):
            page.wait_for_function("""([k,m])=>{
                const d=document.querySelector('#pan').dataset;
                return d.scene===k&&d.light===m&&d.ready==='yes'
            }""",arg=[key,mode])
            size=int(page.locator('#pan').get_attribute('data-width'))
            views[mode+'-'+key]=size
            if not test: assert size==8192
        route=json.loads((root/'assets/panorama.json').read_text('utf8'))
        scene(route[0]['key']);shot('entrance')
        page.mouse.move(716,421);page.mouse.down();page.mouse.move(373,567,steps=9);page.mouse.up();page.mouse.wheel(0,-117)
        shot('drag',780)
        page.wait_for_timeout(1750)
        bearing=lambda:float(re.search(r'rotate\(([^d]+)',page.locator('#north').get_attribute('style'))[1])
        initial=bearing()
        page.locator('#time').click()
        scene('hero','dusk');shot('matched-dusk',1020)
        samepose=abs(initial-bearing())
        assert samepose<.09,samepose
        assert page.locator('#model').get_attribute('href').endswith('-dusk')
        with page.expect_download() as q:page.locator('#capture').click()
        q.value.save_as(str(out/'export.png'))
        with Image.open(out/'export.png') as im:
            export=im.size
            assert max(export)==3840 and min(ImageStat.Stat(im).stddev[:3])>5
        page.keyboard.press('a');scene('skywalk','dusk');shot('aerial-dusk')
        page.keyboard.press('a');scene('hero','dusk')
        assert abs(initial-bearing())<.09,(initial,bearing())
        page.keyboard.press('t');scene('hero')
        page.locator('#reset').click();page.locator('#map').click();shot('plan')
        page.locator('#close').click()
        page.locator('#waypoints').click()
        shot('waypoints')
        page.locator('#waypoints').click()
        for d in route[1:]:
            page.locator('#next').click()
            scene(d['key']);shot(d['key'])
        page.locator('#time').click();scene(route[-1]['key'],'dusk')
        shot('dusk-'+route[-1]['key'],907)
        for d in route[-2::-1]:
            page.locator('#prev').click()
            scene(d['key'],'dusk');shot('dusk-'+d['key'])
        page.locator('#time').click()
        scene(route[0]['key'])
        page.locator('#orbit').click()
        shot('orbit',710);page.locator('#orbit').click()
        page.keyboard.press('h');shot('clean')
        page.keyboard.press('h')
        page.set_viewport_size({'width':390,'height':844})
        page.locator('#reset').click();shot('phone')
        page.locator('#map').click();shot('phoneplan')
        pinstats=page.evaluate("""()=>{
            let a=[...document.querySelectorAll('#plan button')].map(b=>b.getBoundingClientRect()),gap=999;
            for(let i=0;i<a.length;i++)for(let j=0;j<i;j++){
                let d=Math.hypot(a[i].x-a[j].x,a[i].y-a[j].y);
                gap=Math.min(gap,d-.5*(a[i].width+a[j].width))
            }
            return {n:a.length,minGap:gap};
        }""")
        assert pinstats['minGap']>=-1.5 and pinstats['n']==len(route),pinstats
        page.locator('#maplist button').nth(4).click()
        scene(route[4]['key']);shot('phonegarden')
        page.locator('#sky').click();scene('skywalk');shot('phone-aerial')
        page.locator('#sky').click();scene(route[4]['key'])
        page.set_viewport_size({'width':844,'height':390});shot('wide')
        page.set_viewport_size({'width':1412,'height':847})
        page.locator('#model').click()
        page.wait_for_function("document.querySelector('#world')?.dataset.ready==='yes'",timeout=90000)
        shot('model',820)
        page.locator('#around').click()
        page.wait_for_function("document.querySelector('#pan')?.dataset.ready==='yes'",timeout=90000)
        shot('return')
        q=c.new_page()
        q.on('pageerror',lambda e:errors.append(str(e)[:300]))
        q.on('request',lambda r:http.append(r.url) if r.url.startswith('http') else None)
        q.route('**/detail/*.js',lambda r:r.abort())
        q.goto((folder/'HZ2_Panorama.html').as_uri()+'#book-dusk',timeout=90000)
        q.wait_for_function("document.querySelector('#pan').dataset.ready==='yes'",timeout=90000)
        fallback=q.locator('#pan').evaluate('(e)=>({...e.dataset})')
        assert fallback['scene']=='book' and fallback['light']=='dusk'
        if not test:assert int(fallback['width'])==4096
        q.close()
        report={'engine':'Chromium '+b.version,'offline':True,'visited':views,'export':export,'bearingShift':samepose,'mobilePins':pinstats,'noFolderFallback':fallback,'shots':shots,'errors':errors,'external':http}
        (root/('work/360-test.json' if test else 'evidence/panorama-report.json')).write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
        c.close();b.close()
    assert not errors and not http
if __name__=='__main__':main()
