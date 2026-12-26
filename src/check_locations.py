"""Check each home-page place link in the interactive model, including a reduced-motion desktop and portrait phone layout."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,json,time,os
R=Path(__file__).resolve().parents[1]
trial='test' in sys.argv
phone='phone' in sys.argv
dark='dusk' in sys.argv
variants=['phone'if phone else 'desktop','dusk' if dark else 'day']
out=R/'work'/('routes-test' if trial else 'routes')/('-'.join(variants))
out.mkdir(exist_ok=True,parents=True)
file=R/('work/tour.html'if trial else 'preview/HZ2_Binjiang.html')
spots=json.loads((R/'assets/places.json').read_text('utf8'))
skin='-dusk'if dark else ''
def verify():
    start=time.time()
    errors=[];requests=[];seen=[]
    with sync_playwright() as pw:
        path=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
        b=pw.chromium.launch(executable_path=str(path) if path else None,headless=True,args=['--ignore-gpu-blocklist','--enable-webgl','--disable-extensions','--disable-background-networking','--disable-background-timer-throttling'])
        ctx=b.new_context(viewport=({'width':414,'height':846} if phone else {'width':1196,'height':747}),device_scale_factor=1,has_touch=phone,offline=True,reduced_motion='reduce')
        p=ctx.new_page()
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:requests.append(r.url) if r.url.startswith('http') else None)
        p.on('console',lambda e:(print(e.text[:270],flush=True),errors.append(e.text[:270])) if e.type=='error' else None)
        p.set_default_timeout(35000)
        p.goto(file.as_uri()+'#place-1'+skin,timeout=90000)
        p.wait_for_function("document.getElementById('world').dataset.ready==='yes'",timeout=90000)
        def get(k):
            p.evaluate("()=>new Promise(fn=>requestAnimationFrame(()=>requestAnimationFrame(fn)))")
            p.wait_for_timeout(150)
            p.screenshot(path=str(out/(k+'.png')),timeout=40000)
        for d in spots:
            n=d['number']
            if n!=1:p.evaluate('s=>{location.hash=s}',f'#place-{n}'+skin)
            p.wait_for_function("s=>document.getElementById('place').textContent===s",arg=d['name'])
            href=p.locator('#around').get_attribute('href')
            assert href.endswith('#'+d['pano']+skin),href
            assert p.locator('#eve' if dark else '#sun').get_attribute('aria-pressed')=='true'
            get(str(n).zfill(2))
            seen.append([n,d['name'],href])
            print(n,d['name'],href,round(time.time()-start,1),flush=True)
        for i,label in enumerate(['overview','gate','court','studies','garden','sports','living','plan']):
            p.keyboard.press(str(i+1))
            get('view'+str(i+1)+'-'+label)
        assert len(seen)==24
        assert not errors and not requests,(errors,requests)
        b.close()
    body=dict(routes=seen,offline=True,errors=errors,requests=requests,shortcuts=8,transition='reduced motion',variant=variants)
    name='-'.join(['routes',*variants])+'.json'
    (out/name if trial else R/'evidence'/name).write_text(json.dumps(body,ensure_ascii=False,indent=1),'utf8')
    print('OK')
if __name__=='__main__':verify()

