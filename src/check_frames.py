"""Offline, real WebGL verification of the photographic comparison and orbit handoff."""
from pathlib import Path
import json,sys,time,math,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
trial='test'in sys.argv
source=ROOT/('work/tour.html' if trial else 'preview/HZ2_Binjiang.html')
folder=ROOT/'work/compare-qa'
folder.mkdir(exist_ok=True)
prod=json.loads((ROOT/'assets/production.json').read_bytes())['stills']
clock=time.monotonic()
def note(*s):
    print(round(time.monotonic()-clock,2),*s,flush=True)
def run():
    errors=[];calls=[];tests=[];geometry=[];views=[];steps=[]
    def include(msg):
        if msg.type=='error':
            errors.append(msg.text[:1900]);note('error',msg.text[:1900])
    with sync_playwright() as pw:
        path=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),
            Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')] if p.is_file()),None)
        args=['--disable-extensions','--enable-webgl','--ignore-gpu-blocklist','--disable-background-networking','--disable-background-timer-throttling']
        browser=pw.chromium.launch(executable_path=str(path)if path else None,headless=True,args=args)
        context=browser.new_context(viewport={'width':1496,'height':929},device_scale_factor=1,offline=True)
        page=context.new_page()
        page.on('console',include)
        page.on('pageerror',lambda err:(errors.append(str(err)),note('exception',str(err)[:360])))
        page.on('request',lambda req:calls.append(req.url) if req.url.startswith('http')else None)
        page.set_default_timeout(19000)
        page.goto(source.as_uri()+'#lens-hero',timeout=90000)
        page.wait_for_function("document.getElementById('world').dataset.ready==='yes'",timeout=99000)
        note('ready',browser.version)
        def shot(n):
            page.screenshot(path=folder/(n+'.png'),timeout=30000)
            tests.append(n)
        def await_frame(key):
            page.wait_for_function("""k=>document.getElementById('sameShot').dataset.ready===k&&
              document.getElementById('picture').complete&&document.getElementById('picture').naturalWidth>0""",arg=key,timeout=28000)
            a=page.locator('#sameShot').evaluate("""e=>{
              const c=e.querySelector('canvas'),r=e.getBoundingClientRect(),ctx=c.getContext('2d');
              const save=document.createElement('canvas');save.width=88;save.height=50;
              const x=save.getContext('2d');x.drawImage(c,0,0,88,50);
              const pix=x.getImageData(0,0,88,50).data;
              let t=0,u=0;
              for(let i=0;i<pix.length;i+=4){const y=.2126*pix[i]+.7152*pix[i+1]+.0722*pix[i+2];t+=y;u+=y*y}
              return {paving:c.dataset.paving,w:c.width,h:c.height,error:+e.dataset.error,display:r.width/r.height,
                mean:t/4400,deviation:Math.sqrt(u/4400-(t/4400)**2)}
            }""")
            assert a['w']>=640 and a['w']*9==a['h']*16
            assert abs(a['display']-16/9)<.001 and a['error']<.05 and 8<a['mean']<245 and a['deviation']>6.,(key,a)
            a.update(key=key);return a
        def visit(n):
            key=prod[n-1]['key']
            page.locator('#thumbs button').nth(n-1).evaluate('e=>e.click()')
            return await_frame(key)
        await_frame('hero');shot('reveal')
        box=page.locator('#sameShot').bounding_box()
        point=lambda x:(box['x']+x*box['width'],box['y']+.37*box['height'])
        page.mouse.move(*point(.523));page.mouse.down()
        page.mouse.move(*point(.792),steps=9);page.mouse.up()
        now=int(page.locator('#frameRange').input_value())
        assert 779<=now<=806,now
        page.keyboard.press('ArrowLeft')
        assert int(page.locator('#frameRange').input_value())==now-1
        assert page.locator('#sameShot').get_attribute('data-ready')=='hero'
        page.locator('#onlyPicture').click()
        assert page.locator('#sameShot').is_hidden()
        page.keyboard.press('c');await_frame('hero')
        for n,a in enumerate(prod,1):
            stat=visit(n);geometry.append(stat)
            note(n,stat['key'],round(stat['error'],5),round(stat['mean'],1),round(stat['deviation'],1))
            if n in (1,3,7,10,13,19,23,26,28,29,31,33,34,36):shot('compare-'+a['key'])
            if a['key'] in ('gilt','warm','azure','warmgate','office'):
                assert stat['paving'] in ['spring','court','channel'],stat
                if a['key'] in ('gilt','azure','warm'):
                    import base64
                    png=page.locator('#sameShot canvas').evaluate("c=>c.toDataURL('image/png').split(',')[1]")
                    (folder/('wet-'+a['key']+'.png')).write_bytes(base64.b64decode(png))
            if a['key'] in ('cover','atlas','ortho','trackhigh','sprint','afterglow','mirror','hero','lakepath'):
                import base64
                png=page.locator('#sameShot canvas').evaluate("c=>c.toDataURL('image/png').split(',')[1]")
                (folder/('model-'+a['key']+'.png')).write_bytes(base64.b64decode(png))
            if a['key'] in ('cover','hero','lakepath','reflect','nightstall'):
                assert stat['paving']=='off',stat
        for w,h in ((320,654),(390,844),(740,382),(815,434),(768,1024),(1366,768),(1618,1050)):
            page.set_viewport_size(dict(width=w,height=h))
            page.wait_for_timeout(181)
            values=page.evaluate("""()=>{
              const a={};
              for(const sel of ['#viewer','.head','#frameTools','#stage','#sameShot']){
                const e=document.querySelector(sel==='.head'?'#viewer .head':sel),r=e.getBoundingClientRect();
                a[sel]=[r.x,r.y,r.width,r.height,e.scrollWidth-e.clientWidth];
              }
              return a;
            }""")
            x,y,b,t,extra=values['#sameShot']
            assert b>200 and t>102 and abs(b/t-16/9)<.001 and x>=0 and x+b<w+1 and y>0 and y+t<h,values
            for k,z in values.items():
                assert z[0]>=-.1 and z[0]+z[2]<=w+.1 and z[1]>=-.1 and z[1]+z[3]<=h+.1,(w,h,values)
                if k not in ('#sameShot','#stage'):assert z[4]<2,(w,h,values)
            views.append([w,h,values])
            if w in (320,390,740,768,1366):shot('width'+str(w))
        for n in (3,7,13,19,23,31,36):
            q=visit(n);key=q['key']
            page.locator('#orbitFrame').click()
            page.wait_for_function("k=>document.getElementById('viewer').hidden&&document.getElementById('world').dataset.fromFrame===k",arg=key)
            page.wait_for_timeout(278)
            full=page.locator('#world canvas').first
            pixel=full.screenshot(timeout=29000)
            assert len(pixel)>48000,(key,len(pixel))
            if n in (3,13,19,31):shot('orbit-'+key)
            if key=='gilt':
                def wet(on):
                    page.wait_for_function("on=>{let s=document.querySelector('#world').dataset.pavingReflection;return !!s && (s!=='off')===on}",arg=on)
                wet(True)
                page.locator('#reflect').evaluate('e=>e.click()')
                wet(False)
                assert not page.locator('#reflect').is_checked()
                page.locator('#reflect').evaluate('e=>e.click()')
                wet(True)
            page.mouse.move(802,519);page.mouse.down()
            page.mouse.move(858,489,steps=6);page.mouse.up();page.wait_for_timeout(390)
            after=full.screenshot(timeout=29000);assert pixel!=after
            page.keyboard.press('r')
            page.wait_for_timeout(120)
            assert page.locator('#world').get_attribute('data-from-frame')is None
            page.locator('#photos').click();page.locator('#compareFrame').click()
            await_frame(key);steps.append(key);note('orbit',key)
        page.keyboard.press('Escape')
        page.wait_for_timeout(927)
        assert page.locator('#viewer').is_hidden()
        page.keyboard.press('f');page.wait_for_timeout(336)
        assert page.locator('body').evaluate("e=>e.classList.contains('walking')")
        page.locator('#photos').click();page.locator('#compareFrame').click();await_frame('afterglow')
        page.keyboard.press('Escape')
        assert page.locator('body').evaluate("e=>e.classList.contains('walking')")
        page.keyboard.press('f');page.wait_for_timeout(473)
        assert not page.locator('body').evaluate("e=>e.classList.contains('walking')")
        page.evaluate("location.hash='lens-dorm'");await_frame('dorm')
        page.keyboard.press('o');page.wait_for_timeout(390)
        assert page.locator('#world').get_attribute('data-from-frame')=='dorm'
        assert not errors and not calls,(errors,calls)
        report=dict(method='Evaluated Blender projection vs live WebGL camera, 25 positions per frame, in pixels of a 3840 × 2160 image. Measures camera transfer only. Also checked bitmap contrast, wipe by pointer and keyboard, orbit, return to walkthrough, hash navigation and seven window sizes.',
             shots=len(geometry),ray_count=len(geometry)*25,max_px=max(z['error']for z in geometry),frames=geometry,layouts=views,orbit=steps,
             browser=browser.version,external=calls,errors=errors,checks=tests)
        browser.close()
    out=folder/'checked.json' if trial else ROOT/'evidence/compare-qa.json'
    out.write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    note('OK',report['shots'],report['max_px'],steps,len(views))
if __name__=='__main__':run()
