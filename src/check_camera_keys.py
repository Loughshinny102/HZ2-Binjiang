# SPDX-License-Identifier: GPL-3.0-or-later
"""Exercise keyboard travel through actual camera transforms in Chromium.

Use --full to test the offline detailed viewer. The default is the
standalone model. No networking unless --live is explicitly requested.
"""
import argparse
import json
import math
import os
from pathlib import Path
import time

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HOST = 'https://loughshinny102.github.io/HZ2-Binjiang/'
def diff(a,b):
    return [x-y for x,y in zip(a,b)]
def unit(v):
    n=math.hypot(*v)
    assert n>1e-8, v
    return [q/n for q in v]
def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def centre_ray(m):
    # The centre pixel lies on the intersection of the two zero clip
    # planes, including any lens shift or UI framing offset.
    a=[m[i] for i in (1,5,9)]
    b=[m[i] for i in (0,4,8)]
    return unit([a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]])


def run(args):
    base='HZ2_Binjiang.html' if args.full else 'HZ2_Explore.html'
    file=args.viewer or ROOT/'preview'/base
    uri=HOST if args.live else file.resolve().as_uri()
    examined=[]
    errors=[]
    network=[]
    start=time.monotonic()
    with sync_playwright() as pw:
        exe=next((p for p in [Path(os.getenv('ProgramFiles(x86)',''))/'Microsoft/Edge/Application/msedge.exe',
                              Path(os.getenv('ProgramFiles',''))/'Google/Chrome/Application/chrome.exe'] if p.is_file()),None)
        browser=pw.chromium.launch(headless=True,executable_path=str(exe) if exe else None,args=[
            '--use-angle=swiftshader','--enable-unsafe-swiftshader','--enable-webgl','--ignore-gpu-blocklist',
            '--disable-extensions','--disable-background-timer-throttling','--disable-background-networking',
            '--renderer-process-limit=1','--num-raster-threads=1'])
        ctx=browser.new_context(offline=not args.live,reduced_motion='reduce',viewport=dict(width=800,height=476))
        p=ctx.new_page()
        p.set_default_timeout(180000)
        p.on('pageerror',lambda e:errors.append(str(e)[:160]))
        p.on('request',lambda q:network.append(q.url) if q.url.startswith('http') else None)
        target='#all' if args.full else '#v=14,67,16,48,67,16,51,0'
        p.goto(uri+'?verify=1'+target,wait_until='load')
        world=p.locator('#world')
        p.locator('#world[data-ready]').wait_for(state='attached')
        assert world.get_attribute('data-ready')=='yes',errors
        p.locator('#world[data-rig]').wait_for(state='attached')
        def read():
            return json.loads(world.get_attribute('data-rig'))
        def changed(old):
            end=time.monotonic()+140
            while time.monotonic()<end:
                data=read()
                if math.dist(old[0],data[0])>1e-5:return data
                p.wait_for_timeout(42)
            raise ValueError(('No movement',old,read(),errors))
        def stopped():
            end=time.monotonic()+120
            while time.monotonic()<end:
                if not read()[2]:break
                p.wait_for_timeout(50)
            a=read()
            assert not a[2],a
            p.wait_for_timeout(170)
            b=read()
            assert not b[2] and math.dist(a[0],b[0])<1.e-5,(a,b)
            return b
        def pose(code):
            old=read()
            p.evaluate('value=>{location.hash=value}',code)
            changed(old)
            return stopped()
        def press(name,key,desired=None):
            before=stopped()
            line=unit(diff(before[1],before[0]))
            right=unit([-line[2],0,line[0]])
            a,d={'w':(1,0),'s':(-1,0),'d':(0,1),'a':(0,-1),'wd':(1,1)}[key]
            front=line if args.full else centre_ray(json.loads(world.get_attribute('data-clip')))
            expected=desired or unit([u*a+v*d for u,v in zip(front,right)])
            if len(key)==1:
                p.keyboard.press(key)
            else:
                p.evaluate("""keys=>{
                  for(const kind of ['keydown','keyup'])for(const key of keys)
                    document.body.dispatchEvent(new KeyboardEvent(kind,{key,code:'Key'+key.toUpperCase(),
                          bubbles:true,cancelable:true}));
                }""",key)
            changed(before)
            after=stopped()
            movement=unit(diff(after[0],before[0]))
            alignment=dot(movement,expected)
            same=dot(line,unit(diff(after[1],after[0])))
            assert alignment>.9999 and same>.999999,(name,key,alignment,same,before,after,expected,movement)
            examined.append({'view':name,'key':key,'cosine':round(alignment,8),'metres':round(math.dist(after[0],before[0]),5)})
            print(name,key,examined[-1],flush=True)
        print('Camera ready',base,flush=True)
        for key in ('w','s','a','d','wd'):press('initial',key)
        p.locator('#layerBtn' if args.full else '#layersBtn').evaluate('e=>e.click()')
        p.locator('#trees').evaluate('e=>{e.click();e.focus()}')
        assert p.evaluate('document.activeElement.id')=='trees'
        press('after-layer-toggle','w')
        if not args.full:
            pose('all')
            press('overview','w')
            pose('site-grandstand')
            press('trackside','w')
            pose('v=14,67,16,14,40,16,51,0')
            press('south','w')
            pose('v=14,67,22,2,82,7,51,0')
            press('downhill','w')
            pose('v=14,67,2,14,81,9,49,0')
            press('uphill','w')
            # Looking almost straight up in a perspective view must follow
            # the ray. Only an actual plan moves across the map instead.
            pose('v=14,67,2,14.00817,67.02671,9.99995,67,0')
            press('zenith','w')
            pose('v=14,67,28,14.00817,67.02671,20.00005,67,0')
            press('nadir','w')
            # Key events in the view-code field must never move the scene.
            prior=read()
            p.locator('#share').evaluate('e=>e.click()')
            p.locator('#shareCode').fill('')
            p.keyboard.type('wasd')
            assert p.locator('#shareCode').input_value()=='wasd' and read()==prior
            p.keyboard.press('Escape')
            p.locator('#linkBox').wait_for(state='hidden')
            if args.plan:
                pose('north')
                press('orthographic','w',[0,0,-1])
                press('orthographic','a',[-1,0,0])
                assert world.get_attribute('data-projection')=='orthographic'
        else:
            assert p.locator('#solarBox').is_hidden()
            p.keyboard.press('l')
            p.locator('#solarBox').wait_for(state='visible')
            p.keyboard.press('Escape')
        # Simulate leaving the tab without receiving the key-up from the OS.
        a=stopped()
        p.keyboard.down('Shift')
        p.keyboard.down('w')
        changed(a)
        p.evaluate("window.dispatchEvent(new Event('blur'))")
        final=stopped()
        p.keyboard.up('w')
        p.keyboard.up('Shift')
        assert not final[2]
        assert not errors and all(u.startswith(HOST) for u in network) and (args.live or not network),(errors,network[:3])
        ctx.close()
        browser.close()
    result={'mode':'full' if args.full else 'quick','live':args.live,'projection_plan':args.plan,
            'travel':examined,'lost_focus_stopped':True,'errors':errors}
    if args.live:
        out=ROOT/'work/keyboard-online.json'
    elif args.viewer:
        out=ROOT/'work'/('keyboard-custom-'+result['mode']+'.json')
    else:
        out=ROOT/'evidence'/('keyboard-'+result['mode']+'.json')
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_bytes((json.dumps(result,indent=1)+'\n').encode())
    print('Verified',len(examined),'camera directions, shortcuts and focus loss in',round(time.monotonic()-start,1),'s')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--full',action='store_true')
    ap.add_argument('--plan',action='store_true')
    ap.add_argument('--viewer',type=Path)
    ap.add_argument('--live',action='store_true')
    args=ap.parse_args()
    if args.full and (args.live or args.plan):ap.error('Plan and live tests use the quick viewer.')
    if args.live and args.viewer:ap.error('Choose either --live or --viewer.')
    run(args)
