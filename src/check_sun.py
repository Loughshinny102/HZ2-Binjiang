"""Exercise local-time controls, horizon clamping, mobile layout and orbit export."""
import sys,time,math,json
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat
from solar import sun_position
R=Path(__file__).resolve().parents[1]
trial='test' in sys.argv
file=R/('work/tour.html' if trial else 'preview/HZ2_Binjiang.html')
out=R/'work'/('sun-test' if trial else 'sun-final')
out.mkdir(exist_ok=True,parents=True)
photos=[];errors=[];requests=[];samples=[];exports=[];screens=[]
def check():
    with sync_playwright() as pw:
        exe=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
        b=pw.chromium.launch(executable_path=str(exe)if exe else None,headless=True,args=['--ignore-gpu-blocklist','--enable-webgl','--disable-background-networking','--disable-extensions','--disable-background-timer-throttling'])
        cx=b.new_context(offline=True,accept_downloads=True,reduced_motion='reduce',viewport={'width':1440,'height':900},device_scale_factor=1)
        p=cx.new_page()
        p.on('pageerror',lambda e:(errors.append(str(e)),print(str(e),flush=True)))
        p.on('request',lambda q:requests.append(q.url) if q.url.startswith('http') else None)
        p.on('console',lambda e:(errors.append(e.text[:400]),print(e.text[:380])) if e.type=='error' else None)
        p.set_default_timeout(25000)
        p.goto(file.as_uri(),timeout=90000)
        p.wait_for_function("document.getElementById('world').dataset.ready==='yes'",timeout=90000)
        def screen(n):
            p.wait_for_timeout(180);p.screenshot(path=str(out/(n+'.png')),timeout=60000);photos.append(n);print(n,flush=True)
        def one(n):
            hh,mm=divmod(n,60);clock=f'{hh:02d}:{mm:02d}'
            p.eval_on_selector('#solarTime',"(el,t)=>{el.value=t;el.dispatchEvent(new Event('input',{bubbles:true}))}",n)
            line=p.locator('#world').get_attribute('data-daylight')
            d,t,az,el,e=line.split()
            assert d==p.locator('#solarDate').input_value() and clock==t,(d,t,line)
            truth=sun_position(d+' '+t+':00')
            err=max(abs(float(az)-truth['azimuth_north_clockwise']),abs(float(el)-truth['elevation']))
            samples.append(dict(date=d,time=clock,azimuth_deg=float(az),altitude_deg=float(el),intensity=float(e),diff_deg=round(err,7)))
            assert err<.0001,err
            assert float(e)==0.0 if float(el)<0 else float(e)>=.0
        def export(tag):
            with p.expect_download(timeout=90000)as d:
                p.locator('#exportView').click()
                p.locator('#quickPng').click()
            f=d.value
            name=out/(tag+'.png');f.save_as(name)
            with Image.open(name) as im:
                assert max(im.size)==3840 and min(im.size)>1000
                assert abs(im.width/im.height-p.viewport_size['width']/p.viewport_size['height'])<.001
                im.load()
                grey=im.convert('L')
                std=ImageStat.Stat(grey).stddev[0]
                assert std>9
                exports.append({'name':f.suggested_filename,'size':list(im.size),'luminance_std':round(std,3)})
        def has_overlap():
            return p.evaluate("""()=>{
              const boxes=['#brand','header','#switches','#dock','#help','#credits'].map(sel=>[sel,document.querySelector(sel).getBoundingClientRect()]);
              const collisions=[];
              for(let i=0;i<boxes.length;i++){
                const [key,r]=boxes[i];
                if(r.width===0||r.height===0)continue;
                if(r.left<-.1||r.top<-.1||r.right>innerWidth+.1||r.bottom>innerHeight+.1)collisions.push(key+' out');
                for(let j=0;j<i;j++){
                  let [k,q]=boxes[j];
                  if(Math.min(r.right,q.right)-Math.max(r.left,q.left)>2&&Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top)>2)collisions.push([key,k]);
                }
              }
              return collisions;
            }""")
        screen('base')
        p.locator('#solarBtn').click()
        assert p.locator('#solarBox').is_visible()
        for i in range(4):
            p.locator('[data-date]').nth(i).click()
            for n in (240,355,425,550,720,903-3,1015,1120,1200):one(n)
        for i,n in [(0,570),(1,720),(3,720),(3,985),(0,1200)]:
            p.locator('[data-date]').nth(i).click()
            one(n);screen('preset'+str(i)+'_'+str(n))
        p.locator('#solarDate').fill('2024-02-29')
        p.locator('#solarDate').blur()
        one(775);one(1075)
        p.locator('button[data-close=solarBox]').click()
        assert p.locator('#solarBtn').get_attribute('aria-pressed')=='true'
        p.keyboard.press('2');screen('gate-evening')
        p.keyboard.press('3');screen('entry-evening')
        p.keyboard.press('l');one(1170);p.keyboard.press('Escape')
        p.keyboard.press('4');screen('studies-night')
        export('model-capture')
        p.locator('#sun').click()
        assert p.locator('#world').get_attribute('data-daylight')=='clear'
        p.keyboard.press('r')
        for w,h in [(1920,1080),(1536,864),(1280,720),(1040,630),(981,651),(890,620),(768,888),(730,640),(611,660),(551,848),(490,842),(390,844),(360,740),(320,610),(844,390),(667,375),(568,320)]:
            p.set_viewport_size({'width':w,'height':h})
            p.wait_for_timeout(200)
            collisions=has_overlap()
            screens.append([w,h,collisions])
            if collisions:print('OVERLAP',w,h,collisions,flush=True)
            if w in [390,320,768,844,568,981]or collisions:
                screen(f'layout{w}')
            if w in [390,844,320]:
                p.locator('#solarBtn').click()
                p.locator('[data-date]').nth(3).click();one(585)
                screen(f'date{w}')
                p.locator('button[data-close=solarBox]').click()
                if w==390:export('phone-capture')
                p.locator('#sun').click()
        assert not errors and not requests,(errors,requests)
        b.close()
    summary={'checks':len(samples),'reference':'src/solar.py in Python and src/daylight.js in the offline app use the same NOAA formulas. This verifies consistency only.','samples':samples,'offline':True,'errors':errors,'requests':requests,'layouts':screens,'photos':photos,'exports':exports}
    (out/'solar.json'if trial else R/'evidence/sun-check.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')
    print('Solar OK',len(samples),len(photos),len(exports))
    if not trial:assert not any(t[-1]for t in screens)
if __name__=='__main__':check()

