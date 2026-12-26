"""Offline browser QA of the evidence mirror, projections and local file overlay."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image,ImageStat
import sys,os,time,json,re,io
R=Path(__file__).resolve().parents[1]
trial='test' in sys.argv
out=R/'work'/('evidence-test' if trial else 'evidence-final')
out.mkdir(exist_ok=True,parents=True)
pagefile=R/'evidence'/('对照试阅.html' if trial else '复原说明.html')
data=json.loads(re.search(r'<script type="application/json" id="dataset">(.*?)</script>',pagefile.read_text('utf8')).group(1))
def check():
    errors=[];network=[];shots=[];visited=[];widths={};found=0
    with sync_playwright() as pw:
        exe=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
        b=pw.chromium.launch(executable_path=str(exe) if exe else None,headless=True,args=['--disable-background-networking','--disable-extensions','--disable-gpu'])
        v=b.new_context(viewport={'width':1512,'height':920},device_scale_factor=1,offline=True,reduced_motion='reduce')
        p=v.new_page()
        p.on('pageerror',lambda e:(print('error',e,flush=True),errors.append(str(e))))
        p.on('request',lambda q:network.append(q.url) if q.url.startswith('http') else None)
        p.on('requestfailed',lambda q:errors.append(str(q.failure))if not 'ABORTED' in str(q.failure)else None)
        p.set_default_timeout(16000)
        p.goto(pagefile.as_uri(),timeout=60000)
        p.wait_for_function("document.body.dataset.ready==='yes'")
        def go(i):
            p.locator('#'+i).evaluate('x=>x.scrollIntoView({block:"start",behavior:"instant"})')
        def snap(n):
            p.wait_for_timeout(100);p.screenshot(path=str(out/(n+'.png')),timeout=30000)
            print(n,flush=True);shots.append(n)
        snap('intro')
        for i,q in enumerate(data['photos']):
            k=q['key']
            family=p.locator('[data-family="'+str(q['family'])+'"]')
            if family.get_attribute('aria-pressed')!='true':family.click()
            assert p.locator('#choices button:visible').count()==(9 if q['family']==0 else 6)
            p.locator('#ref-'+k).click()
            p.wait_for_function("(v)=>document.getElementById('image').dataset.key===v",arg=k)
            visited.append(k)
            assert p.locator('#original').get_attribute('href')==q['source']
            for mode in [1,2]:
                p.locator('#modes button').nth(mode).click()
                assert p.locator('#point option').count()==len(q['points'])+1
                assert p.locator('#errors g').count()==len(q['points'])
                for j in range(len(q['points'])):
                    p.locator('#point').select_option(value=str(j))
                    assert p.locator('#errors g').count()==1 and 'px'in p.locator('#measure').inner_text()
                    if mode==1:found+=1
                p.locator('#point').select_option(value='-1')
            assert p.locator('#laneCheck').is_visible()==(k in ('northline','northcourt'))
            if k in ('northline','northcourt'):
                n=12 if k=='northline' else 10
                assert str(n) in p.locator('#laneCheck').inner_text()
                p.locator('#laneCheck').click()
                assert p.locator('#point option').count()==n+1 and p.locator('#errors g').count()==n
                assert '未参与拟合' in p.locator('#measure').inner_text()
                for j in range(n):
                    p.locator('#point').select_option(value=str(j))
                    assert p.locator('#errors g').count()==1 and 'px' in p.locator('#measure').inner_text()
                p.locator('#point').select_option(value='-1')
                p.screenshot(path=R/'work'/('straight-review.png' if k=='northline' else 'court-review.png'))
            p.locator('#modes button').first.click()
            if k=='gate':
                p.locator('#mix').focus()
                p.keyboard.press('End')
                assert p.locator('#mix').input_value()=='100'
                p.keyboard.press('Home')
                assert p.locator('#mix').input_value()=='0'
                p.eval_on_selector('#mix',"(e)=>{e.value=46;e.dispatchEvent(new Event('input'))}")
                p.locator('#glass').click()
                assert p.locator('#loupe').is_visible()
                p.locator('#image').hover()
                assert p.locator('#glass').get_attribute('aria-pressed')=='true'
                assert p.locator('#loupe').bounding_box()['width']>160
                snap('loupe')
                p.keyboard.press('Escape')
                assert not p.locator('#loupe').is_visible()
            elif k=='sc34':
                # Synthetic test input, never uploaded or written to disk.
                def feed(wh):
                    buf=io.BytesIO()
                    Image.new('RGB',wh,(12,25,31)).save(buf,format='PNG')
                    p.locator('#add').set_input_files({'name':'local.png','mimeType':'image/png','buffer':buf.getvalue()})
                feed((200,200))
                p.wait_for_function("document.getElementById('upload-tip').innerText.includes('比例不符')")
                feed((600,400))
                p.wait_for_function("document.getElementById('upload-tip').innerText.includes('临时显示')")
                assert p.locator('#photo').get_attribute('src').startswith('blob:')
                p.locator('#remove').click()
                assert not p.locator('#photo').is_visible()
            print('checked',k,flush=True)
        p.locator('[data-family="0"]').click()
        p.locator('#stepBack').click()
        p.wait_for_function("document.getElementById('image').dataset.key==='"+[q['key'] for q in data['photos'] if q['family']==2][-1]+"'")
        p.locator('#stepNext').click()
        p.wait_for_function("document.getElementById('image').dataset.key==='gate'")
        p.locator('#modes button').nth(1).click()
        go('photos');snap('marks')
        p.locator('#modes button').first.click()
        p.locator('#stones summary').click()
        for side,q in enumerate(data['profiles']):
            p.locator('#stoneHeads button').nth(side).click()
            assert p.locator('#pictureRim circle').count()==len(q['outline_px'])
            assert abs(float(p.locator('#outlineStats dd').nth(1).inner_text().split()[0])-q['detailed']['radial'][0])<.01
        p.locator('#stoneHeads button').nth(1).click()
        go('stones');snap('stones')
        p.locator('#landings summary').click()
        go('landings');snap('landings')
        p.locator('#flight summary').click();go('flight');snap('flight')
        def confirm_flight():
            rect=p.locator('#flightView').bounding_box()
            assert rect['width']>230 and abs(rect['width']/rect['height']-1880/1280)<.02,rect
            with Image.open(io.BytesIO(p.locator('#flightView').screenshot()))as raster:
                # Also check image content under the overlay. A count alone misses
                # a loaded SVG collapsed by an icon rule or an absent background.
                pv=raster.convert('L')
                assert ImageStat.Stat(pv).stddev[0]>18 and len(set(pv.resize((100,70)).tobytes()))>60
        confirm_flight()
        assert p.locator('#flightMarks [data-marker]').count()==64
        for choose in ['all','fit','reserve']+[r['key']for r in data['flight']['groups']]:
            p.select_option('#flightGroup',choose)
            num={'all':64,'fit':22,'reserve':42}.get(choose)
            if not num:num=next(q['n']for q in data['flight']['groups']if q['key']==choose)
            assert p.locator('#flightMarks [data-marker]').count()==num,(choose,num)
        p.locator('#flightOut').click();p.locator('#northCase').click()
        assert p.locator('#flightOSM').is_visible()
        assert '26.44' in p.locator('#flightStats').inner_text()
        p.locator('#fOsm').uncheck();assert p.locator('#flightOSM').count()==0
        p.locator('#fOsm').check()
        go('flight');snap('flight-north');confirm_flight()
        p.locator('#west summary').click();go('west');snap('west')
        assert p.locator('#westMarks [data-west]').count()==51
        assert p.locator('#westGroup option').count()==12
        assert p.locator('#fullWest').get_attribute('href').endswith('/westfit.png')
        def confirm_west():
            rect=p.locator('#westView').bounding_box()
            assert rect['width']>230 and abs(rect['width']/rect['height']-1880/1280)<.02,rect
            with Image.open(io.BytesIO(p.locator('#westView').screenshot()))as raster:
                assert min(ImageStat.Stat(raster.convert('RGB')).stddev)>13
        confirm_west()
        p.locator('#westOut').click()
        assert p.locator('#westView').get_attribute('viewBox')=='0 0 1880 1280'
        p.locator('#westOut').click()
        choices={'total':51,'fit':25,'test':26,**{str(g['k']):g['n']for g in data['west']['groups']}}
        for key,n in choices.items():
            p.select_option('#westGroup',key)
            assert p.locator('#westMarks [data-west]').count()==n
            assert p.locator('#westPick option').count()==n+1
            p.locator('#westPick').select_option(index=n)
            assert 'px' in p.locator('#westPoint span').inner_text()
            assert p.locator('#westMarks rect').count()==n
        p.locator('#wBase').check()
        p.locator('[data-openwest="66"]').click()
        assert p.locator('#westMarks [data-west]').count()==7
        p.locator('#wNew').uncheck()
        assert p.locator('#westMarks rect').count()==0
        p.locator('#wNew').check()
        go('west');snap('west-tower');confirm_west()
        p.locator('[data-openwest="54"]').click()
        p.locator('#westMarks [data-west]').first.click()
        assert 'px' in p.locator('#westPoint span').inner_text()
        p.locator('#westOut').click();p.locator('#wBase').uncheck()
        for a,layer in [('showFixed','pictureRim'),('showOld','firstRim'),('showCarved','finalRim'),('stepMarks','stepSaved'),('stepModel','stepStrokes')]:
            p.locator('#'+a).uncheck()
            assert not p.locator('#'+layer).is_visible()
            p.locator('#'+a).check()
            assert p.locator('#'+layer).is_visible()
        assert p.locator('#stepSaved circle').count()==12
        p.locator('#visitStone').click()
        p.wait_for_function("document.getElementById('image').dataset.key==='sc39'")
        assert p.url.endswith('#ref-sc39')
        p.locator('#ref-gate').click()
        p.wait_for_function("document.getElementById('image').dataset.key==='gate'")
        go('geometry');snap('geometry')
        for j,d in enumerate(data['parts']):
            p.locator('#area').select_option(value=str(j))
            assert p.locator('#plan').get_attribute('data-area')==str(j)
            assert p.locator('#ways a').count()==len(d['ids'])
            assert abs(float(p.locator('#iou').inner_text().split('%')[0])-d['stats'][3])<.01
        p.locator('#area').select_option(value='2')
        p.locator('[value=trees]').check()
        assert p.locator('#trees circle').count()==199 and p.locator('#trees .adjusted').count()==2
        p.locator('#zoom').click()
        go('geometry');snap('trees')
        p.locator('#zoom').click()
        p.locator('[value=panos]').check()
        hrefs=p.locator('#panos a').evaluate_all("els=>els.map(e=>e.getAttribute('href'))")
        assert len(set(hrefs))==len(json.loads((R/'assets/panorama.json').read_text('utf8')))
        p.locator('[value=panos]').uncheck()
        p.locator('[value=trees]').uncheck()
        p.locator('#area').select_option(value='7')
        p.locator('#layers input[value=mesh]').uncheck()
        p.locator('#layers input[value=mesh]').check()
        assert p.locator('#oval circle').count()==105
        go('track');snap('track')
        go('court');snap('court')
        for toggle,dots,n in [('fieldPts','courtFieldDots',44),('trackPts','courtTrackDots',62)]:
            sel=p.locator('#'+dots+' circle')
            assert sel.count()==n,(dots,sel.count())
            assert sel.first.is_visible()
            p.locator('#'+toggle).uncheck()
            assert not sel.first.is_visible()
            p.locator('#'+toggle).check()
            assert sel.first.is_visible()
        go('recent')
        refs=p.locator('#recent .rcard')
        assert refs.count()==3
        for i,k in enumerate(('grandstand','forecourt','heqin')):
            assert refs.nth(i).get_attribute('href')=='../preview/HZ2_Site.html#'+k
            refs.nth(i).locator('img').evaluate('im=>im.decode()')
        assert '6.78 像素'in p.locator('#recent').inner_text()
        snap('recent')
        go('pool-arch')
        vault=json.loads((R/'evidence/pool-curve.json').read_bytes())['views']
        assert len(vault)==5
        for i,v in enumerate(vault):
            p.locator('#pa-photo').select_option(str(i))
            assert p.locator('#pa-ref').get_attribute('href')=='#ref-'+v['key']
            assert p.locator('#pa-web').get_attribute('href')==v['source']
            assert p.locator('#pa-plot circle').count()==v['compared']
            assert p.locator('#pa-count').inner_text()==f"{v['compared']} / {v['samples']}"
            for j in (1,2):
                p.locator('#pa-variant').select_option(str(j))
                assert p.locator('#pa-alt').inner_text()==f"{v['median_abs_y'][j]:.2f} px"
                assert p.locator('#pa-err').inner_text()==f"{v['median_abs_y'][0]:.2f} px"
        p.locator('#pa-photo').select_option('1')
        p.locator('#pa-variant').select_option('1')
        snap('pool-arch')
        go('archive');snap('archive')
        for w,h in [(1920,1080),(1366,768),(1024,768),(880,880),(768,1024),(432,855),(390,844),(320,680)]:
            p.set_viewport_size({'width':w,'height':h})
            p.wait_for_timeout(55)
            widths[str(w)]=p.evaluate('Math.max(0,document.documentElement.scrollWidth-innerWidth)')
            assert widths[str(w)]<=1,(w,widths)
            if w in (1366,390,320):
                go('top');snap('top'+str(w))
                go('geometry');snap('geo'+str(w))
                if w==390:
                    go('recent');snap('recent'+str(w))
                    go('pool-arch');snap('pool-arch'+str(w))
                    go('court');snap('court'+str(w))
                    go('stones');snap('stones'+str(w))
                    go('landings');snap('landings'+str(w))
                    go('flight');snap('flight'+str(w));confirm_flight()
                    go('west');snap('west'+str(w));confirm_west()
                    p.locator('[data-family="1"]').click()
                    p.wait_for_function("document.getElementById('loading').hidden")
                    go('photos');snap('photos'+str(w))
        assert found==594 and len(visited)==21
        assert not errors and not network,(errors,network)
        b.close()
    report=dict(offline=True,images=visited,controls=found,states_per_point=2,extra_checks=dict(northline=12,northcourt=10,pool_rim=dict(read=66,compared=62,views=5)),plan_groups=len(data['parts']),panorama_links=len(set(hrefs)),trees=199,track_points=105,basketball_volleyball=44,curve=62,profiles=4,terrace_corners=12,aerial_fit=22,aerial_checked=42,west_fit=25,west_checked=26,screens=shots,errors=errors,network=network,horizontal_overflow=widths)
    (out/'checks.json' if trial else R/'evidence/comparison-qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
    print('Comparison OK',len(visited),found,len(shots))
if __name__=='__main__':check()
