"""Offline WebGL regression of the architectural glazing shader and facade reflections."""
from pathlib import Path
import json,sys,hashlib,time
from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
test='test' in sys.argv
file=R/('work/tour.html' if test else 'preview/HZ2_Binjiang.html')
out=R/'work'/('glass-test' if test else 'glass-final')
out.mkdir(exist_ok=True,parents=True)
windows=json.loads((R/'evidence/window-field.json').read_text('utf8'))
errors=[];requests=[];shots={};diffs={};warnings=[]
def alert(e):
    print('ERROR',str(e)[:2500],flush=True)
    errors.append(str(e)[:6000])
def console(q):
    if q.type=='error' or 'INVALID_'in q.text or 'GL_INVALID'in q.text:alert(q.text)
    elif q.type=='warning':warnings.append(q.text[:225])
def check(k):
    p.wait_for_timeout(546)
    assert not errors
    plane=p.locator('#world').get_attribute('data-facade')
    file=out/(k+'.png')
    p.screenshot(path=str(file),timeout=90000)
    shots[k]={'plane':plane,'viewport':p.viewport_size}
    print(k,plane,flush=True)
    if k.endswith('-base')or k.endswith('-depth'):assert plane=='off'
    return plane
def diff(a,b):
    with Image.open(out/(a+'.png'))as ia,Image.open(out/(b+'.png'))as ib:
        v=ImageChops.difference(ia.convert('RGB'),ib.convert('RGB'))
        w,h=ia.size
        # Ignore the surrounding buttons, compass and mini-map.
        focus=v.crop((115,134,w-121,h-180)).convert('L')
        n=sum(focus.histogram()[3:]);diffs[a+'|'+b]=n;return n
def stop(k):
    p.select_option('#walkSelect',k)
    p.wait_for_function("key=>document.querySelector('#world').dataset.walk?.split(' ')[0]===key",arg=k)
def switch(k):
    p.locator('#layerBtn').click();p.locator('#'+k).click();p.locator('#layerBtn').click()
def capture(name):
    plane=check(name+'-mirror')
    switch('reflect')
    check(name+'-depth')
    switch('windowDetail')
    check(name+'-base')
    switch('windowDetail');switch('reflect')
    p.wait_for_timeout(210)
    i=diff(name+'-depth',name+'-base');f=diff(name+'-mirror',name+'-depth')
    print('Interior',i,'mirror',f,flush=True)
    return i,f
with sync_playwright()as pw:
    exe=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
    b=pw.chromium.launch(executable_path=str(exe)if exe else None,headless=True,args=['--disable-background-networking','--ignore-gpu-blocklist','--enable-webgl','--disable-extensions','--disable-background-timer-throttling'])
    ctx=b.new_context(offline=True,viewport=dict(width=1440,height=900),has_touch=True,device_scale_factor=1,reduced_motion='reduce')
    p=ctx.new_page()
    p.on('pageerror',alert);p.on('request',lambda q:requests.append(q.url)if q.url.startswith('http')else None)
    p.on('console',console)
    p.set_default_timeout(20000)
    p.goto(file.as_uri(),timeout=60000)
    p.wait_for_function("document.querySelector('#world').dataset.ready==='yes'",timeout=78000)
    p.wait_for_selector('#loader.show',state='detached',timeout=18000)
    assert int(p.locator('#world').get_attribute('data-apertures'))==windows['triangles']==42602
    assert check('overview')=='off'
    p.locator('#dock button').nth(2).click()
    p.wait_for_timeout(480)
    p.keyboard.press('f')
    p.wait_for_function("document.querySelector('#world').dataset.city==='on'",timeout=65000)
    p.wait_for_timeout(2400)
    check('plaza')
    numbers=[]
    for k in ['tower','bell','xiwen','corner','natatorium','eastdorm','lunch','lakepath']:
        stop(k)
        if k in ('tower','xiwen','corner','lunch'):numbers.append(capture(k))
        else:check(k)
    p.locator('#solarBtn').click()
    p.eval_on_selector('#solarTime',"(el)=>{el.value=1190;el.dispatchEvent(new Event('input'))}")
    p.locator('[data-close="solarBox"]').click()
    stop('tower')
    numbers.append(capture('night'))
    for k in ['wisteria','corner','lunch','dorm']:
        stop(k);check(k+'-night')
    p.set_viewport_size(dict(width=390,height=844))
    p.locator('#sun').click();stop('xiwen');check('phone')
    p.locator('#layerBtn').click()
    p.locator('#windowDetail').scroll_into_view_if_needed();check('settings')
    p.locator('#windowDetail').click()
    p.locator('#layerBtn').click()
    assert check('phone-base')=='off'
    p.locator('#walkExit').click()
    b.close()
    assert not errors and not requests
    print('Counts',numbers,flush=True)
    assert sum(i>1000 for i,r in numbers)>=2 and max(i for i,r in numbers)>3000
    assert sum(r>320 for i,r in numbers)>=2
result=dict(browser=b.version,openings=windows['openings'],planes=windows['planes'],
    method='Offline browser. Toggle local projections and reflection independently. Count pixels above 2 luminance levels within a central crop for each daylight view and after sunset. No outside requests.',
    shots=shots,pixels=diffs,errors=errors,network=requests,warnings=sorted(set(warnings))[:6])
(out/'result.json' if test else R/'evidence/window-qa.json').write_text(json.dumps(result,indent=1,ensure_ascii=False),'utf8')
print('OK',len(shots),'screenshots')

