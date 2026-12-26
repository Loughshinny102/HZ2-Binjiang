"""Offline integration tests of our own local file in an isolated headless browser."""
import sys,os,time,json
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
test='test' in sys.argv
file=ROOT/('work/tour.html' if test else 'preview/HZ2_Binjiang.html')
folder=ROOT/('work/test' if test else 'work/qa-final')
folder.mkdir(exist_ok=True)
def appcheck():
    now=time.time();log=[];errors=[];calls=[]
    def note(*s):
        print(round(time.time()-now,2),*s,flush=True)
    with sync_playwright() as pw:
        path=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')] if p.is_file()),None)
        browser=pw.chromium.launch(executable_path=str(path) if path else None,headless=True,args=['--disable-extensions','--enable-webgl','--ignore-gpu-blocklist','--disable-background-networking','--disable-background-timer-throttling'])
        context=browser.new_context(viewport={'width':1512,'height':918},device_scale_factor=1,offline=True)
        page=context.new_page()
        page.on("console",lambda msg:note('console',msg.type,msg.text[:512]) if msg.type not in ('debug','log') else None)
        page.on("pageerror",lambda err:(errors.append(str(err)),note('ERROR',str(err)[:400])))
        page.on("request",lambda req:calls.append(req.url) if req.url.startswith('http') else None)
        page.goto(file.as_uri(),wait_until='load',timeout=60000)
        page.wait_for_function("!!document.querySelector('#world').dataset.ready",timeout=90000)
        ready=page.locator('#world').get_attribute('data-ready')
        plants=page.locator('#world').get_attribute('data-plants')
        note('Tour',ready,plants,browser.version)
        def shot(n,t=350):
            page.wait_for_timeout(t)
            page.screenshot(path=str(folder/(n+'.png')),timeout=90000)
            log.append(n);note(n)
        shot('overview',600)
        assert ready=='yes'
        assert int(plants)>192
        page.locator('#marks').click();page.keyboard.press('n')
        shot('plan',1200)
        note('Tags',page.locator('#labels button:visible').count())
        page.locator('#marks').click()
        page.locator('#dock button').nth(1).click()
        shot('gate',1250)
        page.keyboard.press('9');shot('west',1320)
        assert page.locator('#place').inner_text()=='西区旧貌'
        assert page.locator('#west').is_checked() and page.locator('#dock button').count()==9
        page.locator('#dock button').nth(1).click()
        page.locator('#eve').click();page.locator('#dock button').nth(2).click()
        shot('court',1240)
        page.locator('#layerBtn').click();page.locator('#trees').click();page.locator('#west').click();page.locator('#roof').click()
        page.locator('#dock button').nth(5).click()
        shot('sport',1200)
        page.locator('#trees').click();page.locator('#west').click();page.locator('#roof').click()
        page.locator('#layerBtn').click();page.locator('#sun').click()
        page.mouse.move(741,448);page.mouse.down();page.mouse.move(543,562,steps=7);page.mouse.up();page.mouse.wheel(0,-220)
        shot('drag',660)
        page.locator('#home').click()
        page.locator('#photos').click();page.locator('#nextPic').click()
        shot('gallery',410)
        pics=page.locator('#thumbs button').count()
        assert pics==36
        route=page.locator('#picDraw').get_attribute('href')
        assert route.endswith('#atlas') and (file.parent/route.split('#')[0]).is_file(),route
        page.keyboard.press('Escape')
        assert page.locator('#viewer').is_hidden()
        page.set_viewport_size({'width':390,'height':844})
        page.keyboard.press('r');shot('phone',1290)
        page.locator('#photos').click();shot('phoneAlbum',240)
        assert page.locator('#viewer .head').evaluate('e=>e.scrollWidth-e.clientWidth')<2
        page.keyboard.press('Escape')
        page.locator('#layerBtn').click();shot('phoneLayers')
        page.locator('#layerBtn').click()
        page.set_viewport_size({'width':844,'height':390});shot('landscape',680)
        page.set_viewport_size({'width':1280,'height':720});page.locator('#dock button').nth(4).click();shot('garden',1250)
        context.close()
        done={'file':file.name,'runtime':'Edge / Chromium '+browser.version,'offline':True,'plantInstances':int(plants),'pictures':pics,'tests':log,'errors':errors,'externalRequests':calls}
        (ROOT/('work/tourcheck.json' if test else 'evidence/viewer-report.json')).write_text(json.dumps(done,ensure_ascii=False,indent=1),'utf8')
        browser.close()
    assert not errors and not calls
if __name__=='__main__':appcheck()

