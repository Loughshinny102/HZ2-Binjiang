# SPDX-License-Identifier: GPL-3.0-or-later
"""Walk through both entrances on the final offline page with real W key events."""
from pathlib import Path
import math,os,json,time,sys
from playwright.sync_api import sync_playwright

ENTRY=["#f=107.832283,52.003283,0.45,-3,71,7","#f=108.688358,160.999921,-179.55,-3,71,7"]


def sweep_grid():
    """The paving is 3.20 m wide. Leave 40 cm on either side for the walker footprint."""
    import base64, gzip, hashlib
    import numpy as np
    site=Path(__file__).resolve().parents[1]
    info=json.loads((site/'assets/walk-surface.json').read_bytes())
    packed=base64.b64decode(info['grid'],validate=True)
    assert hashlib.sha256(packed).hexdigest()==info['sha256']
    heights=np.frombuffer(gzip.decompress(packed),dtype=np.uint8).reshape(info['h'],info['w'])
    a=np.deg2rad(89.55)
    c,s=np.cos(a),np.sin(a)
    along=np.linspace(-54.5,54.5,4361)[None,:]
    across=np.linspace(9.19,11.59,25)[:,None]
    east=118.65+along*c-across*s
    north=106.42+along*s+across*c
    row=((north-info['y0'])/info['dx']).astype(int)
    col=((east-info['x0'])/info['dx']).astype(int)
    z=heights[row,col].astype(int)
    assert (z>0).all() and np.abs(np.diff(z)).max()<=3
    print('GRID',json.dumps(dict(sha256=info['sha256'],lanes=z.shape[0],
          tests=z.size,buffer_m=.4,max_step_cm=int(np.abs(np.diff(z)).max()))),flush=True)


def test(page):
    errors=[]
    net=[]
    with sync_playwright() as pw:
        browsers=[Path(os.environ.get(h,''))/p for h,p in [
            ('ProgramFiles(x86)','Microsoft/Edge/Application/msedge.exe'),
            ('ProgramFiles','Google/Chrome/Application/chrome.exe')]]
        browser=pw.chromium.launch(executable_path=next((str(p) for p in browsers if p.is_file()),None),
            headless=True,args=['--disable-extensions','--disable-background-networking',
            '--enable-webgl','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        c=browser.new_context(offline=True,viewport={'width':624,'height':404},
                              reduced_motion='reduce',device_scale_factor=1)
        p=c.new_page()
        p.on('pageerror',lambda e:errors.append(str(e)[:145]))
        p.on('request',lambda r:net.append(r.url) if r.url.startswith('http') else None)
        p.set_default_timeout(160000)
        reports=[]
        for ix,link in enumerate(ENTRY):
            side=1-2*ix
            x,y=map(float,link[3:].split(',')[:2])
            p.goto(page.as_uri()+link,wait_until='load')
            p.wait_for_function("""y=>{const w=document.getElementById('world')?.dataset.walk;
                return w && Math.abs(+w.split(' ')[2]-y)<0.002}""",arg=y)
            probe="() => document.getElementById('world').dataset.walk"
            def position():
                return list(map(float,p.evaluate(probe).split(' ')[1:]))
            initial=position()
            print('START',link,initial,flush=True)
            assert math.hypot(initial[0]-x,initial[1]-y)<.002
            start=time.monotonic()
            last=y
            high=0
            # Start at walking speed, then hold Shift. The speed modifier and W use the same collisions.
            p.keyboard.down('w')
            try:
                p.wait_for_function("""y=>Math.abs(+document.getElementById('world').dataset.walk.split(' ')[2]-y)>1""",arg=y,timeout=30000)
                p.keyboard.down('Shift')
                while True:
                    px,py,z,az,el,travel,lens,g=position()
                    high=max(high,abs(px-x-(py-y)*math.tan(math.radians(.45))))
                    assert (py-last)*side>-.005 and g>0 and high<.03,(px,py,high)
                    if (py-y)*side>108.4:break
                    if time.monotonic()-start>350:raise RuntimeError(('Stuck',px,py,travel))
                    if abs(py-y)//25>abs(last-y)//25:print("Progress",round(abs(py-y),1),flush=True)
                    last=py
                    p.wait_for_timeout(140)
            finally:
                p.keyboard.up('w')
                p.keyboard.up('Shift')
            distance=travel-initial[5]
            assert 108.39<=distance<112,(distance,px,py)
            reports.append(dict(start=link,metres=round(distance,3),max_drift_m=round(high,5),ground=g))
            print('PASS',reports[-1],flush=True)
        assert not errors and not net,(errors,net[:1])
        browser.close()
        print('WALKED',json.dumps(reports),flush=True)

if __name__=='__main__':
    sweep_grid()
    test(Path(sys.argv[1]).resolve() if len(sys.argv)>1 else
         Path(__file__).resolve().parents[1]/'preview/HZ2_Explore.html')
