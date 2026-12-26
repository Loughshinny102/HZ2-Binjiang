"""Exercise the comparison desk offline with generated images exclusively."""
from pathlib import Path
import json,sys
from playwright.sync_api import sync_playwright
from site_compare import ORDER,TITLES,ROOT,dimensions,CLOUDS
trial='test'in sys.argv
web='--web'in sys.argv
assert not(web and trial)
url=(ROOT/'preview'/('场地试阅.html'if trial else'HZ2_Site.html')).as_uri()
d=ROOT/'work'/('site-trial'if trial else'site-final')
if web:
    url=(ROOT/'docs/field/index.html').as_uri()
    d=ROOT/'work/site-web-check'
d.mkdir(exist_ok=True,parents=True)
errors=[];requests=[];screens={};seen={}
def exercise():
    with sync_playwright()as pw:
        path=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
        b=pw.chromium.launch(executable_path=str(path)if path else None,headless=True,
             args=['--disable-extensions','--disable-background-networking','--disable-gpu'])
        ctx=b.new_context(viewport=dict(width=1440,height=900),offline=True,device_scale_factor=1,reduced_motion='reduce')
        page=ctx.new_page()
        page.set_default_timeout(12500)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url)if r.url.startswith(('http:','https:'))else None)
        page.on('console',lambda a:errors.append(a.text[:120])if a.type=='error'else None)
        def wait(k,cloud=False):
            page.locator(f'body[data-ready="yes"][data-angle="{k}"]').wait_for()
            assert page.locator('h1').inner_text()==TITLES[k].split(' · ')[0]
            assert page.locator('#roll button[aria-current=true]').count()==1
            w,h,img,link=page.evaluate("""()=>{const m=document.querySelector('#model');return [m.naturalWidth,m.naturalHeight,m.getAttribute('src'),document.querySelector('#full').getAttribute('href')]}""")
            assert img==link and link.endswith('/'+k+('.webp' if web else '.png'))
            assert ('/overcast/' in link)==cloud
            assert page.locator('#weather').is_visible()==(k in available)
            assert page.locator('#sunny').get_attribute('aria-pressed')==str(not cloud).lower()
            assert page.locator('#overcast').get_attribute('aria-pressed')==str(cloud).lower()
            assert page.locator('#orbit').get_attribute('href')==('../index.html#site-' if web else 'HZ2_Binjiang.html#site-')+k
            if not trial:assert (w,h)==dimensions(k,3840)
            seen[k]=[w,h]
        def layout(tag,snap=True):
            page.evaluate("()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))")
            q=page.evaluate("""()=>{const w=document.documentElement.clientWidth,r=s=>document.querySelector(s).getBoundingClientRect(),
             a=r('#paper'),b=r('#imageBox'),t=r('#roll [aria-current=true]'),g=r('#roll');
             return [document.documentElement.scrollWidth-w,a.width,a.height,b.width-a.width,b.height-a.height,t.left-g.left,g.right-t.right]}""")
            assert q[0]<=1 and min(q[1:3])>168 and min(q[3:])>=-2,(tag,q)
            assert page.locator('.controls').evaluate("""box=>{
              const r=box.getBoundingClientRect();
              return [...box.querySelectorAll('a,button')].every(el=>{
                 const e=el.getBoundingClientRect();
                 return !e.width||e.left>=r.left-1&&e.right<=r.right+1&&e.top>=r.top-1&&e.bottom<=r.bottom+1
              });
            }"""),tag
            if snap:page.screenshot(path=str(d/(tag+'.png')),full_page=not page.locator('body').evaluate("e=>e.classList.contains('big')"))
            screens[tag]=list(map(round,q))
        def slide(f):
            seam=page.locator('#seam').bounding_box();r=page.locator('#paper').bounding_box()
            y=seam['y']+seam['height']/2
            page.mouse.move(seam['x']+1,y);page.mouse.down()
            page.mouse.move(r['x']+r['width']*f,y,steps=6);page.mouse.up()
            assert abs(float(page.locator('#split').input_value())-100*f)<.55,page.locator('#split').input_value()
        def registration():
            return page.evaluate("""()=>{
                const el=id=>document.getElementById(id);
                return [el('world').style.transform,el('sheet').style.transform,el('strokes').style.transform,
                    el('original').getAttribute('src'),el('trace').getAttribute('src'),el('split').value,
                    el('strength').value,document.body.dataset.tool];
            }""")
        page.goto(url+'#grandstand')
        available=page.locator('#angles').evaluate("e=>JSON.parse(e.textContent).filter(d=>d.cloud).map(d=>d.id)")
        if not trial:assert set(available)==set(CLOUDS) and len(available)==4
        assert 'OpenFreeMap · © OpenMapTiles · © OpenStreetMap contributors (ODbL)' in page.locator('#credits').inner_text()
        wait('grandstand');layout('start')
        assert page.locator('#roll button').count()==10
        page.locator('#outline').click()
        assert page.locator('#outline').get_attribute('aria-pressed')=='true'
        page.locator('#trace').evaluate('e=>e.decode()')
        layout('edges')
        page.keyboard.press('l')
        assert page.locator('#strokes').is_hidden()
        assert page.locator('#original').get_attribute('src')is None
        # Generate an independent test "photo" using another rendered view. Never read a private image.
        mock=ROOT/('docs/field/site/canopy.webp'if web else 'renders/site/canopy.png')
        if trial and not mock.is_file():mock=ROOT/'work/site-preview/canopy.png'
        page.locator('#file').set_input_files(str(mock))
        page.locator('#original[src^="blob:"]').evaluate("e=>e.decode()")
        assert page.locator('#original').get_attribute('src').startswith('blob:')
        slide(.28);layout('wipe')
        page.locator('#outline').click();page.locator('#plus').click()
        assert page.locator('#strokes').evaluate("e=>e.style.transform===document.querySelector('#world').style.transform")
        if 'grandstand'in available:
            held=registration()
            page.keyboard.press('w');wait('grandstand',True)
            assert held==registration()
            page.locator('#sunny').click();wait('grandstand')
            assert held==registration()
        layout('mix-lines');page.locator('#zoom').click()
        page.locator('#outline').click()
        page.locator('#mix').click()
        assert page.locator('#reveal').evaluate("e=>getComputedStyle(e).opacity")=='0.5'
        page.locator('#align').click();page.locator('#plus').click()
        assert page.locator('#zoom').inner_text()=='133%'
        initial=page.locator('#sheet').get_attribute('style')
        r=page.locator('#paper').bounding_box()
        x=r['x']+r['width']/2;y=r['y']+r['height']/2
        page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+52,y+23,steps=4);page.mouse.up()
        assert initial!=page.locator('#sheet').get_attribute('style')
        if 'grandstand'in available:
            held=registration()
            page.locator('#overcast').click();wait('grandstand',True)
            assert held==registration()
            page.keyboard.press('w');wait('grandstand')
            assert held==registration()
        page.locator('#straight').click();assert page.locator('#zoom').inner_text()=='100%'
        page.locator('#wipe').click()
        page.locator('#fill').click();layout('big',False)
        page.keyboard.press('Escape')
        page.keyboard.press('ArrowRight');wait('canopy')
        assert page.locator('#original').get_attribute('src')is None
        page.keyboard.press('ArrowLeft');wait('grandstand')
        assert page.locator('#original').get_attribute('src').startswith('blob:')
        page.locator('#clear').click()
        assert page.locator('#original').get_attribute('src')is None
        page.evaluate("""async()=>{
           const c=document.createElement('canvas');c.width=512;c.height=288;
           const g=c.getContext('2d');g.fillStyle='#355581';g.fillRect(0,0,512,288);
           const file=await new Promise(ok=>c.toBlob(b=>ok(new File([b],'comparison.png',{type:'image/png'}))));
           const d=new DataTransfer();d.items.add(file);
           window.dispatchEvent(new DragEvent('drop',{dataTransfer:d,bubbles:true,cancelable:true}));
        }""")
        page.locator('#original[src^="blob:"]').evaluate("e=>e.decode()")
        assert page.locator('#original').evaluate("e=>e.naturalWidth") == 512
        assert page.locator('#msg').inner_text()
        page.reload();wait('grandstand')
        assert page.locator('#original').get_attribute('src')is None
        page.locator('#outline').click()
        for n,k in enumerate(ORDER):
            page.locator('#roll button').nth(n).click()
            wait(k);layout(k,k=='westcourt')
            trace=page.locator('#trace')
            trace.evaluate("e=>e.decode()")
            assert trace.get_attribute('src')==('./outline/'if web else'../drawings/site/')+k+'.png'
            if not trial:assert trace.evaluate("e=>[e.naturalWidth,e.naturalHeight]")==seen[k]
            page.keyboard.press('w')
            if k in available:
                wait(k,True);layout(k+'-overcast',k=='grandstand')
                page.keyboard.press('w')
            wait(k)
        page.locator('#outline').click()
        for width,height in [(1024,768),(938,740),(830,675),(820,1180),(606,970),(390,844),(320,626)]:
            page.set_viewport_size(dict(width=width,height=height))
            layout(str(width)+'-steps',width in [1024,390])
            page.locator('#next').click();wait('grandstand')
            layout(str(width)+'-stand',width in [830,390,320])
            if width==390 and 'grandstand'in available:
                page.locator('#overcast').click();wait('grandstand',True)
                layout('390-overcast')
                page.locator('#sunny').click();wait('grandstand')
            page.locator('#prev').click();wait('westcourt')
        page.goto(url+'#poolvault');wait('poolvault')
        assert page.locator('#orbit').get_attribute('href').endswith('#site-poolvault')
        ctx.close()
        # Use actual Chromium touch events, including two independent contacts.
        ctx=b.new_context(viewport=dict(width=390,height=844),offline=True,device_scale_factor=2,
                          has_touch=True,is_mobile=True,reduced_motion='reduce')
        page=ctx.new_page();page.set_default_timeout(12500)
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.on('request',lambda r:requests.append(r.url)if r.url.startswith(('http:','https:'))else None)
        page.on('console',lambda a:errors.append(a.text[:120])if a.type=='error'else None)
        page.goto(url+'#grandstand');wait('grandstand')
        page.locator('#file').set_input_files(str(mock))
        page.locator('#original[src^="blob:"]').evaluate('e=>e.decode()')
        cdp=ctx.new_cdp_session(page)
        def motion(kind,pts):
            cdp.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=[
                dict(x=x,y=y,id=i+1)for i,(x,y)in enumerate(pts)]))
        r=page.locator('#paper').bounding_box()
        x,y=r['x']+r['width']/2,r['y']+r['height']/2
        motion('touchStart',[(x,y)])
        motion('touchMove',[(x+60,y)]);motion('touchEnd',[])
        assert abs(float(page.locator('#split').input_value())-50-6000/r['width'])<1
        motion('touchStart',[(x-26,y),(x+26,y)])
        for a in [34,42,48]:motion('touchMove',[(x-a,y),(x+a,y)])
        motion('touchEnd',[])
        assert float(page.locator('#zoom').inner_text()[:-1])>150
        page.locator('#outline').tap();page.locator('#trace').evaluate('e=>e.decode()')
        if 'grandstand'in available:
            held=registration()
            page.locator('#overcast').tap();wait('grandstand',True)
            assert held==registration()
        layout('phone-touch',False)
        page.locator('#fill').tap();layout('phone-expanded',False)
        page.set_viewport_size(dict(width=844,height=390))
        # The thumbnail strip is invisible when enlarged. Validate its centering after exit.
        page.locator('#fill').tap();layout('phone-landscape',False)
        cdp.detach()
        ctx.close();b.close()
    assert len(seen)==10 and not errors and not requests,(errors,requests)
    report=dict(views=seen,layouts=len(screens),overcast=available,touch=True,wipe=True,local_drop=True,edges=True,reset_on_reload=True,requests=requests,errors=errors)
    out=d/'report.json'if trial or web else ROOT/'evidence/site-report.json'
    out.write_bytes(json.dumps(report,indent=1,ensure_ascii=False).encode('utf8'))
    print('Site desk checks',len(seen),'cameras',len(screens),'layouts, offline',flush=True)
if __name__=='__main__':exercise()
