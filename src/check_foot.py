# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify first-person motion, links, touch and orbit restoration in the small viewer."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse, json, math, os, time
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
HOST='https://loughshinny102.github.io/HZ2-Binjiang/'


def run(args):
    src=args.viewer or ROOT/'preview/HZ2_Explore.html'
    url=HOST if args.live else src.resolve().as_uri()
    folder=ROOT/'work'/('foot-online' if args.live else 'foot-qa')
    folder.mkdir(parents=True,exist_ok=True)
    shots=[]
    headings=[]
    errors=[]
    traffic=[]
    observed=[]
    with sync_playwright() as pw:
        exe=next((s for s in [Path(os.getenv('ProgramFiles(x86)',''))/'Microsoft/Edge/Application/msedge.exe',
                              Path(os.getenv('ProgramFiles',''))/'Google/Chrome/Application/chrome.exe'] if s.is_file()),None)
        browser=pw.chromium.launch(headless=True,executable_path=str(exe) if exe else None,
            args=['--disable-extensions','--disable-background-networking','--use-angle=swiftshader',
                  '--enable-unsafe-swiftshader','--enable-webgl','--ignore-gpu-blocklist',
                  '--renderer-process-limit=1','--num-raster-threads=2'])
        def open_page(link,w,h,touch=False):
            page=browser.new_page(offline=not args.live,reduced_motion='reduce',has_touch=touch,
                                  viewport={'width':w,'height':h},device_scale_factor=1)
            page.on('pageerror',lambda x:errors.append(str(x)[:200]))
            page.on('request',lambda r:traffic.append(r.url[:145]) if r.url.startswith('http') else None)
            page.set_default_timeout(180000)
            page.goto(url+'?verify=1#'+link,wait_until='load')
            page.locator('#world[data-ready]').wait_for(state='attached')
            assert page.locator('#world').get_attribute('data-ready')=='yes',errors
            return page
        def shot(file):
            p.wait_for_timeout(260)
            p.screenshot(path=str(folder/(file+'.jpg')),type='jpeg',quality=91,timeout=120000)
            shots.append(file)
            print('Captured',file,flush=True)
        def grid():
            row=p.locator('#world').get_attribute('data-walk')
            if row is None:raise AssertionError(('expected surface',errors))
            name,*a=row.split()
            x,y,z,h,v,dist,fov,cell=map(float,a)
            assert 0<cell<255 and .8<z<4.4,(name,a)
            return dict(key=name,x=x,y=y,z=z,az=h,el=v,travel=dist,fov=fov)
        def wait_for(attr, test):
            p.wait_for_function("([attr,test])=>document.querySelector('#world').dataset[attr]===test",arg=[attr,test])
        def wait_shift(before):
            p.wait_for_function("v=>+document.querySelector('#world').dataset.walk.split(' ')[6]>v",arg=before['travel'])
            return grid()
        def assert_motion(code):
            before=grid()
            p.keyboard.press(code)
            after=wait_shift(before)
            delta=(after['x']-before['x'],after['y']-before['y'])
            angle=math.radians(before['az']+dict(w=0,s=180,a=-90,d=90)[code])
            dot=(delta[0]*math.sin(angle)+delta[1]*math.cos(angle))/math.hypot(*delta)
            assert dot>.9999 and abs(after['az']-before['az'])<.001,(code,before,after,dot)
            headings.append(dict(key=code,az=before['az'],alignment=round(dot,6)))
            print('Moved',code,'from',before['az'],'degrees:',round(dot,6),flush=True)
        def clear_map():
            return p.locator('#mapExpand').get_attribute('aria-expanded')=='false'
        def visible(id):
            return p.locator('#'+id).is_visible()
        def check_boxes():
            boxes=p.evaluate("""() => {
              const visible=['home','walk','walkExit','mapExpand','joystick','foot','compass','layersBtn','label'];
              const boxes=visible.map(k=>[k,document.getElementById(k)]).filter(([k,e])=>e&&e.getClientRects().length)
              return boxes.map(([k,e])=>{const b=e.getBoundingClientRect(), cx=b.left+b.width/2,cy=b.top+b.height/2;
                return [k, b.left>=-1 && b.top>=-1 && b.right<=innerWidth+1 && b.bottom<=innerHeight+1,
                  e.contains(document.elementFromPoint(cx,cy))]});
            }""")
            assert all(on and touch for name,on,touch in boxes),boxes
        def rig():
            return json.loads(p.locator('#world').get_attribute('data-rig'))
        def picked(key):
            p.locator('#walkSelect').select_option(key)
            p.wait_for_function("s=>document.querySelector('#world').dataset.walk?.split(' ')[0]===s",arg=key)
            if p.locator('#walk').count():assert '#'+key in p.locator('#walk').get_attribute('href')
            observed.append(key)
            return grid()
        p=open_page('site-grandstand',1200,751)
        check_boxes()
        original=rig()
        shot('orbit')
        p.keyboard.press('f')
        wait_for('key','walking')
        assert grid()['key']=='trackside' and visible('walkHUD') and not visible('dock')
        check_boxes()
        assert p.locator('#walkSelect option').count()==25
        shot('track')
        for code in 'wsad':
            assert_motion(code)
        p.wait_for_timeout(220)
        # Deliver both events before the next frame. A short tap should
        # advance by one simulation tick, regardless of idle time.
        for key in ['w','s']:
            before=grid()
            p.evaluate("""k=>{for(const type of ['keydown','keyup'])
              document.body.dispatchEvent(new KeyboardEvent(type,{code:'Key'+k.toUpperCase(),key:k,
                bubbles:true,cancelable:true}))}""",key)
            step=wait_shift(before)['travel']-before['travel']
            assert abs(step-2.72/60)<.0011,step
        a=grid()
        # Turn through half a circle without translating the eye.
        dx=math.pi*751/(1.365*a['fov']*math.pi/180)
        p.mouse.move(160,300)
        p.mouse.down()
        p.mouse.move(160+dx*.5,299,steps=2)
        p.mouse.up()
        p.mouse.move(160,300)
        p.mouse.down()
        p.mouse.move(160+dx*.5,301,steps=2)
        p.mouse.up()
        p.wait_for_function('h=>Math.abs(document.querySelector("#world").dataset.walk.split(" ")[4]-h)>160',arg=a['az'])
        b=grid()
        assert math.dist((a['x'],a['y']),(b['x'],b['y']))<.0002 and abs(abs(a['az']-b['az'])-180)<2,(a,b)
        assert_motion('w')
        assert_motion('s')
        p.locator('#gold').click()
        p.locator('#share').click()
        code=p.locator('#shareCode').input_value()
        assert urlsplit(code).fragment.startswith('f=') and p.locator('#gold').get_attribute('aria-pressed')=='true'
        before=grid()
        p.locator('#shareCode').fill('#f=999999,999999,15,0,62,31')
        p.locator('#go').click()
        assert visible('linkBox') and grid()==before
        p.keyboard.press('Escape')
        p.locator('#mapExpand').click()
        assert not clear_map()
        shot('map')
        p.keyboard.press('Shift')
        p.evaluate("""()=>document.body.dispatchEvent(new KeyboardEvent('keydown',
            {code:'KeyW',key:'w',repeat:true,bubbles:true,cancelable:true}))""")
        assert not clear_map()
        p.keyboard.press('Escape')
        assert clear_map() and visible('walkHUD')
        p.keyboard.press('Escape')
        wait_for('key','site-grandstand')
        assert visible('dock') and not visible('walkHUD')
        p.wait_for_function("v=>Math.abs(JSON.parse(document.querySelector('#world').dataset.rig)[0][0]-v)<.0001",arg=original[0][0])
        restored=rig()
        drift=max(math.dist(original[i],restored[i]) for i in (0,1))
        assert drift<1.e-5,drift
        print('Original camera restored, drift in m',drift,flush=True)
        p.locator('#day').click()
        assert p.locator('#gold').get_attribute('aria-pressed')=='false'
        p.locator('#share').click()
        p.locator('#shareCode').fill(code)
        p.locator('#go').click()
        wait_for('key','walking')
        after=grid()
        assert p.locator('#gold').get_attribute('aria-pressed')=='true'
        if p.locator('#walk').count():assert '-dusk@' in p.locator('#walk').get_attribute('href')
        assert after['key']==before['key'] and max(abs(before[k]-after[k])for k in ('x','y','az','el','fov'))<.02,(before,after)
        p.locator('#day').click()
        names=p.locator('#walkSelect option').evaluate_all("nodes=>nodes.map(n=>n.value)")
        for k in (['hero','westpond','natatorium']if args.smoke else names):
            q=picked(k)
            if k in ('wisteria','natatorium','hero'):shot('ground-'+k)
        p.locator('#walkExit').click()
        assert not visible('walkHUD')
        p.keyboard.press('n')
        wait_for('projection','orthographic')
        p.locator('#foot').click()
        wait_for('projection','perspective')
        assert grid()['key']=='hero'
        p.keyboard.press('f')
        wait_for('projection','orthographic')
        p.evaluate("()=>{location.hash='site-westcourt'}")
        wait_for('key','site-westcourt')
        p.evaluate("()=>{location.hash='v=14,67,16,48,67,16,51,0'}")
        wait_for('key','free')
        p.keyboard.press('f')
        wait_for('key','walking')
        assert grid()['key']=='gum'
        p.context.close()
        p=open_page('walk-trackside',390,844,True)
        assert grid()['key']=='trackside' and visible('joystick')
        check_boxes()
        shot('touch')
        rect=p.locator('#joystick').bounding_box()
        a=grid()
        client=p.context.new_cdp_session(p)
        x=rect['x']+rect['width']/2
        y=rect['y']+rect['height']/2
        def contact(event,points):
            client.send('Input.dispatchTouchEvent',dict(type='touch'+event,touchPoints=points))
        contact('Start',[dict(x=x,y=y)])
        contact('Move',[dict(x=x,y=y-38)])
        b=wait_shift(a)
        contact('End',[])
        assert b['travel']>a['travel'] and b['y']>a['y']
        p.set_viewport_size(dict(width=844,height=390))
        check_boxes()
        shot('landscape')
        p.locator('#walkExit').tap()
        assert visible('foot') and not visible('walkHUD')
        p.set_viewport_size(dict(width=360,height=734))
        check_boxes()
        p.locator('#foot').tap()
        assert visible('walkHUD')
        p.locator('#mapExpand').tap()
        shot('touch-map')
        assert not clear_map()
        p.context.close()
        browser.close()
    assert not errors and (args.live or not traffic) and all(q.startswith(HOST) for q in traffic),(errors,traffic)
    result=dict(keys=headings,shots=shots,stops=observed,share=True,orbit_error_metres=drift,
                touch_walked=True,errors=errors,requests=traffic)
    dst=folder/'check.json' if args.live or args.viewer or args.smoke else ROOT/'evidence/foot-control.json'
    dst.parent.mkdir(exist_ok=True,parents=True)
    dst.write_bytes((json.dumps(result,indent=1)+'\n').encode())
    print('Verified walk, keyboard, reversal, touch, share, ground stations',len(observed),'and return to orbit.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--viewer',type=Path)
    ap.add_argument('--live',action='store_true')
    ap.add_argument('--smoke',action='store_true')
    run(ap.parse_args())