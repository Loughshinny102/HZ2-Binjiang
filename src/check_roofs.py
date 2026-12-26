"""Offline test of every CNBH screen, keyboard inspection, scaling and map links."""
from pathlib import Path
import json,sys,hashlib,statistics
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
trial='test' in sys.argv
out=R/'work'/('roof-test' if trial else 'roof-final')
pagefile=R/'evidence'/('对照试阅.html' if trial else '复原说明.html')
def check():
    out.mkdir(exist_ok=True,parents=True)
    errors=[];network=[];shots=[];sizes={};seen=set()
    grid=json.loads((R/'evidence/roof-grid.json').read_text('utf8'))
    assert grid['source_sha256']==hashlib.sha256((R/'assets/cnbh.json').read_bytes()).hexdigest()
    assert len(grid['cells'])==1517 and grid['rays']==606800
    assert len(grid['summary'])==93
    def belongs(k,x):
        if k=='main':return 0<=x['id']<=9
        if k=='west':return 17<=x['id']<=31
        return x['id']==k
    with sync_playwright()as pw:
        exe=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
        b=pw.chromium.launch(executable_path=str(exe)if exe else None,headless=True,args=['--disable-background-networking','--disable-extensions','--disable-gpu'])
        v=b.new_context(viewport={'width':1512,'height':984},device_scale_factor=1,offline=True,reduced_motion='reduce')
        p=v.new_page()
        p.on('pageerror',lambda e:(print('error',e,flush=True),errors.append(str(e))))
        p.on('request',lambda q:network.append(q.url)if q.url.startswith('http')else None)
        p.set_default_timeout(12000)
        p.goto(pagefile.as_uri()+'#heights',timeout=60000)
        p.wait_for_function("document.querySelector('#heights').open")
        def snap(n):
            p.locator('#heights').evaluate('x=>x.scrollIntoView({block:"start",behavior:"instant"})')
            p.wait_for_timeout(120)
            p.screenshot(path=str(out/(n+'.png')),timeout=30000)
            print(n,flush=True);shots.append(n)
        main=p.locator('#roofMain')
        view=p.locator('#roofView')
        area=p.locator('#roofArea')
        choose=p.locator('#roofZoom')
        cutoffs=p.locator('#roofLimit button')
        assert main.get_attribute('data-pairs')=='125'
        assert p.locator('#roofCells polygon').count()==1517
        assert p.locator('#roofCells .selectedGroup').count()==139
        assert p.locator('#roofCells .selectedGroup[fill*="nullGrid"]').count()==14
        assert p.locator('#roofArea option').count()==31
        snap('main')
        whole=view.get_attribute('viewBox')
        area.select_option('9')
        assert '13 格' in p.locator('#roofMeasures').inner_text() and '缺测' in p.locator('#roofComment').inner_text()
        choose.click()
        assert whole!=view.get_attribute('viewBox') and choose.get_attribute('aria-pressed')=='true'
        snap('complex')
        c=p.locator('#roofCells .selectedGroup').nth(3)
        c.click()
        assert '卫星缺测' in p.locator('#cellReport').inner_text()
        def current():return grid['cells'][int(p.locator('#cellReport').get_attribute('data-cell'))]
        x=current()
        p.keyboard.press('ArrowRight')
        assert x['col']+1==current()['col']
        p.keyboard.press('ArrowLeft')
        assert x==current()
        p.locator('#roofMode [data-m="model"]').click()
        assert p.locator('#roofCells .selectedGroup[fill*="nullGrid"]').count()==0
        snap('model')
        area.select_option('west')
        assert view.get_attribute('viewBox')==whole and choose.is_disabled()
        p.locator('#roofMode [data-m="value"]').click()
        snap('west')
        p.locator('#roofMode [data-m="delta"]').click()
        for idx,cutoff in enumerate([.5,.75,.9]):
            cutoffs.nth(idx).click()
            for s in grid['summary']:
                if s['threshold']!=cutoff:continue
                group=s['group'];area.select_option(str(group))
                a=[d for d in grid['cells'] if d['area']>=cutoff and belongs(group,d)]
                val=[abs(d['value']-d['model'])for d in a if d['value']is not None]
                assert len(a)==s['screened']==p.locator('#roofCells .selectedGroup').count()
                assert len(val)==s['pairs']==int(main.get_attribute('data-pairs'))
                if val:assert abs(statistics.median(val)-s['median_abs_delta_m'])<.00051
                seen.add((group,cutoff))
        assert len(seen)==93
        cutoffs.nth(1).click()
        p.locator('#area').select_option('1')
        p.locator('#roofCurrent').click()
        assert area.input_value()=='1'and view.get_attribute('viewBox')!=whole
        snap('library')
        for w,h in [(1680,1050),(1440,900),(1240,930),(1030,848),(914,480),(800,1000),(521,840),(412,914),(390,844),(360,800),(320,650)]:
            p.set_viewport_size({'width':w,'height':h})
            area.select_option('main')
            sizes[str(w)]=p.evaluate("""()=>{const Q=id=>document.getElementById(id);return [document.body.scrollWidth,Q('heights').scrollWidth-Q('heights').clientWidth,Q('roofChart').scrollWidth-Q('roofChart').clientWidth,Q('roofView').getBoundingClientRect().width]}""")
            e,f,g,a=sizes[str(w)]
            if w in (1240,1030,800,390,320):snap('main'+str(w))
            assert e<=w+1 and max(f,g)<=1 and a>=255,(w,sizes[str(w)])
            area.select_option('0');choose.click()
            if w in (390,320):
                snap('zoom'+str(w))
                p.locator('#roofChart').evaluate('x=>x.scrollIntoView({block:"start",behavior:"instant"})')
                p.screenshot(path=str(out/('stats'+str(w)+'.png')));shots.append('stats'+str(w))
        p.set_viewport_size({'width':1512,'height':952})
        tested=0
        assert p.locator('#lodStudy').count()==0
        b.close()
        assert not errors and not network,(errors,network)
    report=dict(cells=len(grid['cells']),views=len(seen),atlas_views=tested,keyboard=True,network=network,errors=errors,screenshots=shots,sizes=sizes)
    (out/'report.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
    if not trial:(R/'evidence/roof-qa.json').write_text(json.dumps(report,indent=1,ensure_ascii=False),'utf8')
    print('CNBH',len(seen),'screens',len(sizes),'sizes OK',flush=True)
if __name__=='__main__':check()

