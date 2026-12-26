# SPDX-License-Identifier: GPL-3.0-or-later
"""Test field corrections offline. Use --web for the Pages build.
No real photo, clipboard, storage or server is required.
"""
from pathlib import Path
import base64,io,json,sys
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
WEB='--web' in sys.argv
PAGE=ROOT/('docs/field/index.html' if WEB else 'preview/HZ2_Site.html')

def fixture():
    # Embed a synthetic EXIF sentinel and use a deliberately mismatched aspect ratio.
    data=io.BytesIO()
    exif=Image.Exif()
    exif[270]='TEST_PRIVATE_FRAME'
    Image.new('RGB',(270,130),(81,133,168)).save(data,'JPEG',exif=exif)
    return base64.b64encode(data.getvalue()).decode('ascii')

def check():
    url=PAGE.as_uri()
    errors=[];network=[];layouts=[];projection=[]
    with sync_playwright() as pw:
        path=next((p for p in [Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe'),
             Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')]if p.is_file()),None)
        b=pw.chromium.launch(executable_path=str(path) if path else None,headless=True,
            args=['--disable-gpu','--disable-extensions','--disable-background-networking'])
        def start(mobile=False):
            ctx=b.new_context(viewport=dict(width=390 if mobile else 1400,height=844 if mobile else 900),
                offline=True,is_mobile=mobile,has_touch=mobile,reduced_motion='reduce',device_scale_factor=2 if mobile else 1)
            p=ctx.new_page()
            p.set_default_timeout(12500)
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.on('console',lambda e:errors.append(e.text[:160]) if e.type=='error' else None)
            p.on('request',lambda r:network.append(r.resource_type) if r.url.startswith(('http:','https:'))else None)
            # Never write to the host clipboard, even if the host has permission.
            p.add_init_script("""(()=>{
                window.copies=[];
                Object.defineProperty(navigator,'clipboard',{configurable:true,value:{
                    writeText:async s=>{if(window.denyCopy)throw Error('denied');copies.push(s)}
                }});
            })()""")
            p.goto(url+'#grandstand')
            return p
        p=start()
        def el(k):return p.locator('#'+k)
        def wait(k):
            p.locator(f'body[data-angle="{k}"][data-ready="yes"]').wait_for()
            el('model').evaluate('e=>e.decode()')
            p.evaluate('()=>new Promise(ok=>requestAnimationFrame(()=>requestAnimationFrame(ok)))')
        def layout(tag):
            dims=p.evaluate("""()=>{
                const r=k=>document.getElementById(k).getBoundingClientRect();
                const bar=r('pinDock'),bt=document.querySelectorAll('#pinDock button,#pinReadout');
                return [document.documentElement.scrollWidth-innerWidth,r('paper').width,r('paper').height,
                    [...bt].every(el=>{const b=el.getBoundingClientRect();return b.left>=bar.left&&b.right<=bar.right&&b.bottom<=bar.bottom})];
            }""")
            assert dims[0]<=1 and min(dims[1:3])>127 and dims[3],(tag,dims)
            layouts.append(tag)
        def verify(key,pairs):
            w,h=shots[key]
            stem='#'+key+'~'+','.join(str(n)for pair in pairs for n in pair)
            text=f'{key} · {w}×{h} px · '+' '.join(f'({x},{y})' for x,y in pairs)+' · '+stem if pairs else ''
            assert el('pinText').input_value()==text,(key,pairs,el('pinText').input_value())
            assert el('pinCopy').is_disabled()==(not pairs)
            check=p.evaluate("""pts=>{
                const m=document.getElementById('model'),b=m.getBoundingClientRect();
                const layer=document.querySelectorAll('#pinLayer span'),crop=document.getElementById('paper').getBoundingClientRect();
                if(pts.length!==layer.length)return [false,0];
                const err=pts.map(([x,y],i)=>{
                    const q=layer[i],r=q.getBoundingClientRect();
                    const u=b.x+b.width*(x+.5)/m.naturalWidth,v=b.y+b.height*(y+.5)/m.naturalHeight;
                    if(q.hidden)return u>=crop.left&&u<crop.right&&v>=crop.top&&v<crop.bottom?1:0;
                    return Math.max(Math.abs(r.x+r.width/2-u),Math.abs(r.y+r.height/2-v),Math.abs(r.width-20));
                });
                return [true,Math.max(0,...err)];
            }""",pairs)
            assert check[0] and check[1]<.3,(key,check)
            projection.append(check[1])
            return text,stem
        def drag_mock():
            p.evaluate("""data=>{
                const raw=Uint8Array.from(atob(data),c=>c.charCodeAt(0));
                const transfer=new DataTransfer();
                transfer.items.add(new File([raw],'TEST_PRIVATE_FILENAME.jpg',{type:'image/jpeg'}));
                for(const name of ['dragover','drop'])document.getElementById('paper').dispatchEvent(
                    new DragEvent(name,{dataTransfer:transfer,bubbles:true,cancelable:true}));
            }""",fixture())
            p.locator('#original[src^="blob:"]').evaluate('e=>e.decode()')
            assert el('original').evaluate('e=>e.naturalWidth')==270
            assert el('drop').is_hidden()
        def at(f,g):
            r=el('paper').bounding_box()
            return (r['x']+r['width']*f,r['y']+r['height']*g)
        def click(f,g,touch=False):
            x,y=at(f,g)
            r=el('model').bounding_box()
            w,h=shots[p.locator('body').get_attribute('data-angle')]
            (p.touchscreen.tap if touch else p.mouse.click)(x,y)
            return [int((x-r['x'])*w/r['width']),int((y-r['y'])*h/r['height'])]
        def clean():
            assert p.evaluate('()=>!localStorage.length&&!sessionStorage.length')
            p.context.close()
        wait('grandstand')
        shots=el('angles').evaluate('e=>Object.fromEntries(JSON.parse(e.textContent).map(d=>[d.id,[d.width,d.height]]))')
        assert len(shots)==10 and el('pinDock').is_hidden()
        drag_mock()
        p.keyboard.press('p')
        layout('open')
        click(.233,.38)
        verify('grandstand',[])
        pts=[click(.722,.412)]
        verify('grandstand',pts)
        # Drag the divider and the enlarged model. Neither gesture may insert a pin.
        p.mouse.move(*at(.5,.5));p.mouse.down();p.mouse.move(*at(.19,.5),steps=6);p.mouse.up()
        assert abs(float(el('split').input_value())-19)<.5
        el('plus').click()
        p.mouse.move(*at(.62,.47));p.mouse.down();p.mouse.move(*at(.55,.42),steps=8);p.mouse.up()
        verify('grandstand',pts)
        pts.append(click(.83,.65))
        text,anchor=verify('grandstand',pts)
        assert '~' not in p.url
        p.keyboard.press('w');wait('grandstand')
        assert el('overcast').get_attribute('aria-pressed')=='true'
        p.keyboard.press('l');el('trace').evaluate('e=>e.decode()')
        el('align').click();el('plus').click()
        verify('grandstand',pts)
        # Only model coordinates are serialized, even if display text is tampered with.
        el('pinText').evaluate("e=>e.value='TEST_PRIVATE_MESSAGE '+document.getElementById('original').src")
        el('pinCopy').click()
        assert p.evaluate('copies')==[text]
        p.evaluate('window.denyCopy=true')
        el('pinCopy').click()
        assert el('pinText').evaluate('e=>e.value.slice(e.selectionStart,e.selectionEnd)')==text
        assert p.evaluate('copies')==[text]
        p.keyboard.press('Escape')
        assert el('pinDock').is_hidden()
        el('pinMode').click()
        p.keyboard.press('ArrowRight');wait('canopy')
        verify('canopy',[])
        other=[click(.371,.313)]
        p.keyboard.press('ArrowLeft');wait('grandstand')
        verify('grandstand',pts)
        el('pinUndo').click();verify('grandstand',pts[:1])
        el('pinClear').click();verify('grandstand',[])
        el('next').click();wait('canopy');verify('canopy',other)
        p.reload();wait('canopy')
        assert el('pinDock').is_hidden()
        p.goto(url+anchor);wait('grandstand')
        verify('grandstand',pts)
        assert el('original').get_attribute('src') is None
        assert el('pinLayer').locator('span:visible').count()==2
        for key,(w,h) in shots.items():
            p.goto(url+f'#{key}~0,0,{w-1},{h-1}')
            wait(key);verify(key,[[0,0],[w-1,h-1]]);layout(key)
        w,h=shots['grandstand']
        bad=['','3','2,3,1','1,-1','1,2.4','1,2~3,4','2e2,34','2,%20','<img>,0','00,0',
             f'{w},0',f'0,{h}',','.join(['2','3']*7),'7'*160+',1']
        for tail in bad:
            p.goto(url+'#grandstand~'+tail);wait('grandstand')
            assert el('pinDock').is_hidden() and not el('pinText').input_value(),tail
        p.goto(url+'#unknown~0,0');wait('grandstand')
        assert el('pinDock').is_hidden()
        p.goto(url+'#grandstand~42,51');wait('grandstand')
        el('pinClear').click()
        p.wait_for_function("location.hash==='#grandstand'")
        verify('grandstand',[])
        pts=[click(.18+i*.1,.47)for i in range(6)]
        click(.88,.14)
        verify('grandstand',pts)
        assert p.evaluate('copies')==[]
        clean()
        p=start(True);wait('grandstand')
        drag_mock()
        el('pinMode').tap()
        pts=[click(.734,.397,True)]
        verify('grandstand',pts)
        cdp=p.context.new_cdp_session(p)
        def fingers(kind,coords):
            cdp.send('Input.dispatchTouchEvent',dict(type=kind,touchPoints=[
                dict(x=x,y=y,id=i+1)for i,(x,y)in enumerate(coords)]))
        x,y=at(.68,.55)
        fingers('touchStart',[(x-24,y),(x+24,y)])
        for s in (31,38,44):fingers('touchMove',[(x-s,y),(x+s,y)])
        fingers('touchEnd',[])
        assert int(el('zoom').inner_text()[:-1])>140
        fingers('touchStart',[(x,y)]);fingers('touchMove',[(x-35,y+28)]);fingers('touchEnd',[])
        fingers('touchStart',[(x,y)]);fingers('touchCancel',[])
        verify('grandstand',pts)
        cdp.detach()
        for w,h in [(320,626),(390,844),(844,390),(820,1180),(390,844)]:
            p.set_viewport_size(dict(width=w,height=h));wait('grandstand')
            verify('grandstand',pts);layout(f'{w}x{h}')
        el('fill').tap();verify('grandstand',pts);layout('expanded')
        el('pinCopy').tap();assert p.evaluate('copies')==[verify('grandstand',pts)[0]]
        el('pinClose').tap();assert el('pinDock').is_hidden()
        clean();b.close()
    assert not errors and not network,(errors,network)
    print(json.dumps(dict(web=WEB,cameras=len(shots),layouts=len(layouts),bad_fragments=len(bad)+1,
        checks=len(projection),worst_css_px=round(max(projection),4),touch=True,drop=True,
        clipboard_fallback=True,external_requests=network,errors=errors),indent=2))
if __name__=='__main__':check()

