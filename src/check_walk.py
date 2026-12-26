"""Offline walking regression, including mobile joystick, bounds, bridge, and return to orbit."""
from pathlib import Path
import json,sys,math,gzip,time,hashlib
from PIL import Image,ImageStat
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
test='test' in sys.argv
file=R/('work/tour.html' if test else 'preview/HZ2_Binjiang.html')
out=R/'work'/('walk-test' if test else 'walk-final')
out.mkdir(exist_ok=True,parents=True)
errors=[];requests=[];shots=[];records=[];stats={}
meta=json.loads((R/'evidence/walk-grid.json').read_text('utf8'))
grid=gzip.decompress((R/'work/walk.bin.gz').read_bytes())
def cell(x,y):
    i=int((x-meta['x0'])/meta['dx']);j=int((y-meta['y0'])/meta['dx'])
    return grid[i+j*meta['w']]
def shot(n,wait=310):
    p.wait_for_timeout(wait);fn=out/(n+'.png')
    p.screenshot(path=str(fn),timeout=90000)
    with Image.open(fn)as im:
        v=ImageStat.Stat(im.convert('L'));mean=v.mean[0]
        shots.append(dict(name=n,size=im.size,mean=round(mean,2),deviation=round(v.stddev[0],2)))
        assert v.stddev[0]>7.,n
    print(n,round(mean),flush=True)
def read():
    loc=p.locator('#world').get_attribute('data-walk')
    if not loc:raise AssertionError('No walk position')
    k,*v=loc.split(' ');x,y,z,yaw,pitch,d,f,g=map(float,v)
    assert int(g)>0 and cell(x,y)>0,loc
    row=dict(key=k,x=x,y=y,z=z,yaw=yaw,pitch=pitch,d=d,fov=f,ground=g)
    records.append(row);return row
def stop(k):
    p.select_option('#walkSelect',k)
    p.wait_for_function("key=>document.querySelector('#world').dataset.walk?.split(' ')[0]===key",arg=k)
    a=read()
    spot=next(q for q in meta['stops']if q['key']==k)
    assert math.dist(spot['point'],[a['x'],a['y']])<.01,(k,spot['point'],a)
    return a
def ready():
    p.wait_for_function("document.querySelector('#world').dataset.ready==='yes'",timeout=105000)
    p.wait_for_selector('#loader.show',state='detached',timeout=15000)
def walking():
    p.wait_for_function("!!document.querySelector('#world').dataset.walk")
    p.wait_for_function("document.querySelector('#world').dataset.city==='on'",timeout=66000)
def advance(code,ms):
    p.keyboard.down(code);p.wait_for_timeout(ms);p.keyboard.up(code);p.wait_for_timeout(270)
    return read()
def noWalk():
    assert p.locator('#world').get_attribute('data-walk')==None
    assert p.locator('#walkHUD').is_hidden()
    assert p.locator('#dock').is_visible()
def alert(e):
    print('ERROR',str(e)[:550],flush=True);errors.append(str(e))
with sync_playwright()as pw:
    exe=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
    b=pw.chromium.launch(executable_path=str(exe)if exe else None,headless=True,args=['--disable-background-networking','--ignore-gpu-blocklist','--enable-webgl','--disable-extensions','--disable-background-timer-throttling'])
    ctx=b.new_context(offline=True,viewport=dict(width=1440,height=900),has_touch=True,device_scale_factor=1,reduced_motion='reduce')
    p=ctx.new_page();stats['browser']=b.version
    p.on('pageerror',alert);p.on('request',lambda q:requests.append(q.url) if q.url.startswith('http')else None)
    p.on('console',lambda q:alert(q.text)if q.type=='error' else None)
    p.set_default_timeout(35000)
    p.goto(file.as_uri(),timeout=105000)
    ready();shot('00-model')
    p.locator('#dock button').nth(2).click()
    p.wait_for_timeout(300)
    p.keyboard.press('f');walking();a=read();assert a['key']=='hero',a
    shot('01-ground',720)
    stats['detailed_street_plants']=int(p.locator('#world').get_attribute('data-avenue'))
    assert stats['detailed_street_plants']>430,stats
    def leaves():
        row=p.locator('#world').get_attribute('data-foliage')
        n,high,nf=map(int,row.split())
        assert 0<=high<=n<=4219 and 0<=nf<=3970000
        return dict(instances=n,fine=high,triangles=nf)
    assert p.locator('#world').get_attribute('data-foliage-stock')=='4219'
    assert p.locator('#world').get_attribute('data-metal-maps')=='4'
    stats['court_foliage']=leaves()
    assert stats['court_foliage']['instances']>10
    def water(which):
        p.wait_for_function("s=>document.querySelector('#world').dataset.reflection===s",arg=which,timeout=12000)
    def reflected(which,label):
        from PIL import ImageChops
        water(which)
        p.locator('#layerBtn').click();p.locator('#reflect').click();p.locator('#layerBtn').click()
        water('off');shot('water-'+label+'-off')
        p.locator('#layerBtn').click();p.locator('#reflect').click();p.locator('#layerBtn').click()
        water(which);shot('water-'+label+'-on')
        ims=[Image.open(out/('water-'+label+'-'+z+'.png')).convert('RGB') for z in ['on','off']]
        diff=ImageChops.difference(*ims).convert('L')
        changed=sum(diff.histogram()[4:])
        assert changed>1000,(label,changed)
        stats[label+'_water']=dict(pixels_changed=changed,plane=which)
    reflected('spring','court')
    post=advance('w',954)
    assert post['d']>0.06 and post['y']>a['y']
    turned=advance('ArrowLeft',734);assert abs(turned['yaw']-post['yaw'])>1.
    backward=advance('s',510);assert p.locator('#solarBox').is_hidden()
    p.mouse.move(590,483);p.mouse.down();p.mouse.move(784,531,steps=8);p.mouse.up()
    p.wait_for_timeout(240);drag=read();assert drag['pitch']>backward['pitch']+.5
    p.mouse.wheel(0,-190);p.wait_for_timeout(170);assert read()['fov']<a['fov']
    shot('02-drag')
    p.locator('#mapExpand').click();shot('03-map')
    p.locator('[data-location="wisteria"]').click()
    p.wait_for_timeout(440);assert read()['key']=='wisteria'
    shot('04-bridge')
    reflected('lake','garden')
    stats['lake_foliage']=leaves()
    assert stats['lake_foliage']['instances']>30
    from PIL import ImageChops
    def detailToggle():
        p.locator('#layerBtn').click();p.locator('#leafDetail').click();p.locator('#layerBtn').click()
        p.wait_for_timeout(330)
    detailToggle();shot('leaves-off')
    assert leaves()['instances']==0
    detailToggle();shot('leaves-on')
    assert leaves()['instances']>30
    pair=[Image.open(out/('leaves-'+q+'.png')).convert('RGB')for q in ['off','on']]
    difference=ImageChops.difference(*pair).convert('L')
    difference=sum(difference.histogram()[4:])
    stats['leaf_pixels_changed']=difference
    assert difference>20000,difference
    print('DETAIL',stats['court_foliage'],stats['lake_foliage'],difference,flush=True)
    p.locator('#eve').click();shot('05-eve')
    p.locator('#solarBtn').click()
    p.eval_on_selector('#solarTime',"(el)=>{el.value=1190;el.dispatchEvent(new Event('input'))}")
    p.locator('[data-close="solarBox"]').click();shot('06-night')
    p.locator('#sun').click()
    for i,q in enumerate(meta['stops']):
        key=q['key'];stop(key)
        if 'short'not in sys.argv or key in ['gate','volleyball','layup','trackside','eastdorm','leaf','corner','gum','hero']:
            shot('stop-%02d-%s'%(i+1,key),300)
        if key=='leaf':
            p.locator('#eve').click();shot('drop-dusk')
            p.locator('#sun').click()
    p.locator('#walkMap').click()
    mp=p.locator('#walkMap').bounding_box()
    p.mouse.click(mp['x']+mp['width']*(168.72+138)/422,mp['y']+mp['height']*(240-102.48)/256)
    p.wait_for_timeout(350)
    a=read();assert abs(a['x']-168.72)<2 and abs(a['y']-102.48)<2,a
    shot('07-field')
    p.locator('#layerBtn').click();p.locator('#city').click()
    p.wait_for_timeout(120);assert p.locator('#world').get_attribute('data-city')=='off'
    p.locator('#city').click();p.locator('#layerBtn').click()
    p.keyboard.press('Escape');noWalk()
    assert p.locator('#place').text_content()=='涌泉广场'
    shot('08-back')
    p.locator('#layerBtn').click();p.locator('#city').click();p.locator('#layerBtn').click()
    p.locator('#dock button').first.click();shot('09-context')
    p.locator('#eve').click();shot('10-context-dusk')
    p.locator('#sun').click();p.keyboard.press('n')
    p.locator('#walk').click();walking()
    stop('gate')
    p.keyboard.down('Shift')
    a=advance('w',3120);p.keyboard.up('Shift');assert a['y']<6,a
    stats['wall_stop']=a
    print('Wall',a,flush=True)
    # At the closed gate use the model minimap to start the hall stair test.
    p.locator('#walkMap').click()
    mp=p.locator('#walkMap').bounding_box()
    p.mouse.click(mp['x']+mp['width']*(-41+138)/422,mp['y']+mp['height']*(240-27.4)/256)
    p.wait_for_timeout(550)
    low=read()
    assert abs(low['x']+41)<1.2 and abs(low['y']-27.4)<1.2,low
    shot('11-hall-lower')
    def climb(y):
        p.keyboard.down('w')
        try:
            p.wait_for_function("y=>+(document.querySelector('#world').dataset.walk||'').split(' ')[2]>=y",arg=y,timeout=13500)
        finally:p.keyboard.up('w')
        p.wait_for_timeout(720)
        return read()
    mid=climb(32);shot('12-hall-mid')
    high=climb(39);shot('13-hall-upper')
    assert .40<mid['z']-low['z']<.55 and .4<high['z']-mid['z']<.55,(low,mid,high)
    stats['terrace_rises_m']=[round(mid['z']-low['z'],3),round(high['z']-mid['z'],3)]
    p.keyboard.press('r');noWalk()
    p.goto(file.as_uri()+'#reading',timeout=75000);ready();walking()
    p.wait_for_function("()=>document.querySelector('#world').dataset.walk?.includes('175.81')")
    a=read();assert a['key']=='dorm' and abs(a['x']+8.0625)<.01 and a['fov']==54,a
    shot('14-reading',510)
    advance('w',1265)
    borrow=read();assert borrow['y']>a['y']+.4 and borrow['y']<181.55,(a,borrow)
    stats['reading_stop']=[a,borrow]
    shot('15-borrow',410)
    p.set_viewport_size({'width':390,'height':844})
    p.goto(file.as_uri()+'#walk-trackside-dusk',timeout=75000);ready();walking()
    p.wait_for_function("document.querySelector('#world').dataset.walk?.startsWith('trackside ')")
    a=read();shot('phone-1')
    rect=p.locator('#joystick').bounding_box()
    x=rect['x']+rect['width']/2;y=rect['y']+rect['height']/2
    p.mouse.move(x,y);p.mouse.down();p.mouse.move(x,y-39,steps=5);p.wait_for_timeout(935);p.mouse.up();p.wait_for_timeout(440)
    z=read();assert z['d']>a['d']+.12,z
    p.locator('#mapExpand').tap();shot('phone-2')
    p.locator('#mapExpand').tap()
    for i,(w,h)in enumerate([(360,780),(320,568),(375,667),(430,932),(844,390),(740,360),(568,320),(1024,768)]):
        p.set_viewport_size(dict(width=w,height=h));shot('phone-%02d'%(3+i),230)
    p.set_viewport_size(dict(width=390,height=844))
    stop('wisteria');shot('phone-bridge',530)
    stats['mobile_foliage']=leaves()
    assert stats['mobile_foliage']['instances']>15 and stats['mobile_foliage']['triangles']<=1740000
    p.locator('#walkExit').tap();noWalk()
    assert not errors,errors
    assert not requests,requests
    b.close()
stats.update(starts=len(meta['stops']),ground_area_m2=round(meta['active']*meta['dx']**2,2),
   method='Headless offline browser. All model-derived starts and sampled final positions checked against the walk grid. No physical access inference.',records=records,shots=shots,errors=errors,external_requests=requests)
(out/'result.json'if test else R/'evidence/walk-check.json').write_text(json.dumps(stats,indent=1,ensure_ascii=False),'utf8')
print('OK',len(records),'observations',len(shots),'screenshots')
