"""Offline WebGL surface picking, tape and PNG export; projected hits are checked independently."""
from pathlib import Path
import math,sys,json,hashlib
from playwright.sync_api import sync_playwright
from PIL import Image,ImageStat
R=Path(__file__).resolve().parents[1]
test='test'in sys.argv
file=R/('work/tour.html' if test else 'preview/HZ2_Binjiang.html')
out=R/'work'/('ruler-test' if test else 'ruler-final')
out.mkdir(exist_ok=True)
errors=[];calls=[];shots=[];positions=[];sizes=[]
receipt=json.loads((R/'evidence/part-index.json').read_text('utf8'))
W,H=1440,900
def shot(n,t=250):
    p.wait_for_timeout(t);p.screenshot(path=str(out/(n+'.png')),timeout=60000)
    shots.append(n);print(n,flush=True)
def hits():return json.loads(p.locator('#ruler').get_attribute('data-hits'))
def check_pair():
    a,b=hits()
    d=math.hypot(a['east']-b['east'],a['north']-b['north'])
    z=b['up']-a['up']
    values=[float(p.locator('#m'+n).inner_text())for n in ['Flat','Rise','Dist']]
    assert all(abs(v-q)<.00501 for v,q in zip(values,[d,z,math.hypot(d,z)])),(values,d,z)
    return dict(a=a,b=b,measured=values)
def where(x,y):
    p.mouse.click(x,y);p.wait_for_timeout(175)
    data=hits();assert data
    q=data[-1]
    phi=math.radians(.03);s,c=math.sin(phi),math.cos(phi)
    F=H/2/math.tan(math.radians(18))
    depth=F*max(589/W,310/H)
    a=q['east']-24.7;b=q['north']-117;z=q['up']-1.8
    u=F/(depth+b*s-z*c)
    X=W/2+a*u;Y=H/2-(b*c+z*s)*u
    miss=math.hypot(x-X,y-Y)
    print('Picked',q['part'],q['group'],round(q['up'],2),'pixels',round(miss,6),flush=True)
    assert miss<.1,(x,y,X,Y)
    positions.append(miss)
def click(k):p.locator('#'+k).click(timeout=3500)
def sizesafe(w,h,n):
    p.set_viewport_size({'width':w,'height':h});p.wait_for_timeout(310)
    r=p.evaluate("""()=>{const keys=['#ruler','#switches','#dock','#brand','header','#help','#walk'];
    const boxes=keys.map(k=>[k,document.querySelector(k).getBoundingClientRect()]),issues=[];
    for(let i=0;i<boxes.length;i++){const [k,b]=boxes[i];if(!b.width)continue;
      if(b.left<-.6||b.right>innerWidth+.6||b.bottom>innerHeight+.6||b.top<-.6)issues.push([k,Math.floor(b.left),Math.floor(b.top),'outside'])
      for(let j=0;j<i;j++){const [c,d]=boxes[j];const x=Math.min(d.right,b.right)-Math.max(d.left,b.left),y=Math.min(d.bottom,b.bottom)-Math.max(d.top,b.top);
       if(x>2.5&&y>2.5)issues.push([k,c,Math.ceil(x),Math.ceil(y)])
      }}
      return issues}""")
    sizes.append([w,h,r])
    if r or n:shot(n or f'layout-{w}-{h}',140)
    if r:print('LAYOUT',w,h,r,flush=True)
with sync_playwright() as pw:
    file0=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')] if p.is_file()),None)
    browser=pw.chromium.launch(executable_path=str(file0)if file0 else None,headless=True,args=['--disable-extensions','--enable-webgl','--ignore-gpu-blocklist','--disable-background-networking','--disable-background-timer-throttling'])
    c=browser.new_context(offline=True,viewport={'width':W,'height':H},device_scale_factor=1,accept_downloads=True)
    p=c.new_page()
    p.on('pageerror',lambda err:errors.append(str(err)))
    p.on('request',lambda r:calls.append(r.url)if r.url.startswith('http')else None)
    p.on('console',lambda m:print('WEB',m.type,m.text[:365],flush=True)if m.type=='error' else None)
    p.goto(file.as_uri()+'#measure',wait_until='load',timeout=60000)
    p.wait_for_function("!!document.getElementById('world').dataset.ready",timeout=90000)
    shot('measure-plan',600)
    assert p.locator('#ruler').is_visible(),errors
    assert int(p.locator('#ruler').get_attribute('data-faces'))==receipt['faces']
    assert int(p.locator('#ruler').get_attribute('data-groups'))==receipt['components']
    assert not p.locator('#trees').is_checked()
    where(520,508);assert len(hits())==1;shot('point')
    where(1026,402)
    xy=check_pair();shot('dimensions')
    click('mMin');assert p.locator('#mTotals').is_hidden();click('mMin');assert p.locator('#mTotals').is_visible()
    with p.expect_download(timeout=55000) as ev:click('mShot')
    save=out/'annotated.png';ev.value.save_as(str(save))
    assert '模型量距'in ev.value.suggested_filename
    with Image.open(save) as im:
        assert im.size==(3840,2400) and ImageStat.Stat(im.convert('L')).stddev[0]>12
    click('mUndo');assert len(hits())==1
    where(865,667);check_pair();click('mReset');assert not hits()
    where(200,596);where(310,489);west=check_pair();shot('west')
    p.mouse.move(650,451);p.mouse.down();p.mouse.move(815,391,steps=6);p.mouse.up()
    shot('dragged',1030);assert check_pair()==west
    click('layerBtn');click('west');click('layerBtn');p.wait_for_timeout(360)
    assert not hits()
    p.keyboard.press('Escape');assert p.locator('#ruler').is_hidden()and p.locator('#trees').is_checked()
    click('meter');p.keyboard.press('3');p.wait_for_timeout(1310)
    p.mouse.click(661,463);p.mouse.click(883,529);court=check_pair();shot('fountain')
    p.keyboard.press('Backspace');assert len(hits())==1
    p.mouse.click(871,420);check_pair();p.keyboard.press('2');p.wait_for_timeout(1150)
    click('mReset');p.mouse.click(801,391);p.mouse.click(881,615);other=check_pair();shot('gate')
    for w,h,n in [(1536,864,''),(1280,720,''),(1050,656,''),(970,730,''),(800,600,''),(768,1024,''),(680,443,''),(844,390,'wide'),(568,320,'small-wide'),(430,932,''),(390,844,'phone'),(360,640,''),(320,568,'narrow')]:
        sizesafe(w,h,n)
    click('mClose');assert p.locator('#ruler').is_hidden()
    p.keyboard.press('m');assert p.locator('#ruler').is_visible()
    p.keyboard.press('f');p.wait_for_timeout(620);assert p.locator('#ruler').is_hidden()
    p.keyboard.press('Escape');p.wait_for_timeout(450)
    c.close();browser.close()
assert not errors and not calls,(errors,calls)
assert not any(r for w,h,r in sizes),[s for s in sizes if s[-1]]
log=dict(file=file.name,offline=True,externalRequests=calls,errors=errors,screenshots=shots,
         faces=receipt['faces'],parts=receipt['components'],pixel_offsets=positions,max_px=max(positions),
         plan=xy,west=west,plaza=court,gate=other,windows=sizes,annotated=[3840,2400])
(R/('work/ruler-check.json' if test else 'evidence/ruler-check.json')).write_text(json.dumps(log,ensure_ascii=False,indent=1),'utf8')
print('RULER OK',len(shots),'screens, projection',max(positions),flush=True)
