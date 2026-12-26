"""Check the additional 3D entrances in the offline viewer. Uses local cameras only."""
from pathlib import Path
import sys,json,math
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat
from site_compare import ORDER,TITLES,ROOT
from site_pose import NEAREST
trial='test'in sys.argv
out=ROOT/'work'/('site-orbit-test'if trial else'site-orbit')
out.mkdir(exist_ok=True,parents=True)
file=ROOT/('work/tour.html'if trial else'preview/HZ2_Binjiang.html')
software='software'in sys.argv
def check():
    errors=[];requests=[];imgs={}
    with sync_playwright()as pw:
        path=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
        args=['--disable-extensions','--enable-webgl','--ignore-gpu-blocklist','--disable-background-networking','--disable-background-timer-throttling']
        if software:args+=['--use-angle=swiftshader','--enable-unsafe-swiftshader']
        browser=pw.chromium.launch(executable_path=str(path)if path else None,headless=True,args=args)
        ctx=browser.new_context(viewport={'width':1040,'height':744},device_scale_factor=1,offline=True,reduced_motion='reduce')
        page=ctx.new_page()
        page.set_default_timeout(130000)
        page.on('pageerror',lambda e:errors.append(str(e)[:185]))
        page.on('request',lambda q:requests.append(q.url)if q.url.startswith('http')else None)
        page.on('console',lambda e:errors.append(e.text[:160])if e.type=='error'else None)
        page.goto(file.as_uri()+'#site-'+ORDER[0],timeout=125000)
        page.wait_for_function("!!document.querySelector('#world').dataset.ready")
        a=page.locator('#world')
        assert a.get_attribute('data-ready')=='yes' and int(a.get_attribute('data-plants'))>192
        def snap(k):
            page.wait_for_timeout(2380)
            f=out/(k+'.png')
            page.screenshot(path=str(f))
            with Image.open(f)as im:
                p=ImageStat.Stat(im.convert('L').crop((120,120,920,598)))
                assert 10<p.mean[0]<244 and p.stddev[0]>12,(k,p.mean,p.stddev)
                imgs[k]=[round(p.mean[0],1),round(p.stddev[0],1)]
            print('Local 3D',k,imgs[k],flush=True)
        for i,k in enumerate(ORDER):
            key='site-'+k
            if i:page.evaluate("k=>location.hash=k",key)
            page.wait_for_function("k=>document.querySelector('#world').dataset.fromFrame===k",arg=key)
            assert page.locator('#place').text_content()==TITLES[k]
            assert page.locator('#around').get_attribute('href').endswith('#'+NEAREST[k])
            snap(k)
            if not i:
                page.mouse.move(570,302);page.mouse.down();page.mouse.move(525,353,steps=4);page.mouse.up()
                page.mouse.wheel(0,-150);snap('turn')
                assert imgs[k]!=imgs['turn']
        page.evaluate("()=>location.hash='place-11'")
        page.wait_for_function("()=>document.querySelector('#world').dataset.fromFrame===undefined")
        page.wait_for_function("()=>document.querySelector('#place').textContent.includes('游泳馆')")
        browser.close()
    assert not errors and not requests,(errors,requests)
    record=out/'report.json'if trial else ROOT/'evidence/site-orbit.json'
    record.write_bytes(json.dumps(dict(views=ORDER,turned=True,errors=errors,requests=requests),indent=1).encode('utf8'))
    print('Verified',len(ORDER),'camera links')
if __name__=='__main__':check()
