"""Exercise the local entrance with Chromium disconnected from the Internet."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys,os,math,json,time
from PIL import Image,ImageStat
root=Path(__file__).resolve().parents[1]
test='test' in sys.argv
w=root/'work'
file=root/('试阅.html' if test else '打开校园.html')
folder=w/('home-draft' if test else 'home-final')
folder.mkdir(exist_ok=True,parents=True)
def verify():
    start=time.time();errors=[];requests=[];screens=[];stats={};images={};links=[];pairTests=[]
    def pr(*args):print(round(time.time()-start,2),*args,flush=True)
    with sync_playwright() as pw:
        path=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
        browser=pw.chromium.launch(executable_path=str(path) if path else None,headless=True,args=['--disable-extensions','--disable-background-networking']+(['--disable-gpu']if 'software'in sys.argv else ['--ignore-gpu-blocklist','--enable-webgl']))
        cx=browser.new_context(viewport={'width':1512,'height':915},device_scale_factor=1,offline=True,reduced_motion='reduce')
        page=cx.new_page()
        page.on('pageerror',lambda e:(errors.append(str(e)),pr('Error',str(e)[:200])))
        page.on('request',lambda q:requests.append(q.url) if q.url.startswith('http') else None)
        page.on('console',lambda a:pr(a.type,a.text[:170])if a.type in ('warning','error')else None)
        page.set_default_timeout(14000)
        page.goto(file.as_uri(),timeout=65000)
        page.wait_for_function("document.body.dataset.ready==='yes'&&document.querySelector('#compare').dataset.pair==='hero'")
        assert page.evaluate("()=>{const tags=[...document.querySelectorAll('[id]')].map(e=>e.id);return tags.length===new Set(tags).size}")
        def go(id):page.locator('#'+id).evaluate("(e)=>e.scrollIntoView({behavior:'instant',block:'start'})")
        def shot(name,delay=240):
            page.wait_for_timeout(delay);page.screenshot(path=str(folder/(name+'.png')),timeout=60000)
            screens.append(name);pr(name)
        def spacing():
            d=page.evaluate("""()=>{
                let a=Array.from(document.querySelectorAll('#plan button'),b=>b.getBoundingClientRect());
                let gap=1e9,toEdge=1e9,q=document.querySelector('#plan').getBoundingClientRect();
                for(let [i,b] of a.entries()){
                    for(let j=0;j<i;j++){
                        gap=Math.min(gap,Math.hypot(b.x-a[j].x,b.y-a[j].y)-.5*(b.width+a[j].width));
                    }
                    toEdge=Math.min(toEdge,b.x-q.x,b.y-q.y,q.right-b.right,q.bottom-b.bottom);
                }
                return {n:a.length,minGap:gap,edge:toEdge,overflow:document.documentElement.scrollWidth-innerWidth,overlap:document.querySelector('.topbar').getBoundingClientRect().bottom-document.querySelector('.cover').getBoundingClientRect().top}
            }""")
            stats[str(page.viewport_size['width'])]=d
        shot('intro');spacing()
        assert '第一道光' in page.locator('#featured-title').inner_text()
        assert page.locator('#parts button').count()==6
        page.locator('#show-feature').click()
        assert page.locator('#photo-title').inner_text()=='第一道光'
        page.locator('#close').click()
        page.locator('#next').click()
        assert '广场' in page.locator('#featured-title').inner_text()
        page.locator('#prev').click()
        go('light');shot('light')
        page.locator('#slide').focus();page.keyboard.press('End')
        assert page.locator('#slide').input_value()=='100'
        page.keyboard.press('Home')
        assert page.locator('#slide').input_value()=='0'
        page.locator('#slide').dblclick(position={'x':321,'y':110})
        pairs=json.loads((root/'assets/pairs.json').read_text('utf8'))
        for i,p in enumerate(pairs):
            page.locator('#pairs button').nth(i).click()
            page.wait_for_function('k=>document.querySelector("#compare").dataset.pair===k',arg=p['key'])
            dims=page.evaluate('()=>["early","late"].map(id=>document.getElementById(id).naturalWidth)')
            pairTests.append([p['key'],*dims])
            if not test:assert dims==[3840,3840]
        go('gallery');shot('gallery',570)
        link=page.locator('#read-model').get_attribute('href')
        assert link.endswith('#hero')and (root/link.split('#')[0]).is_file(),link
        page.locator('#more').click()
        assert page.locator('#cards button').count()==36
        page.locator('#chapters button').nth(3).click()
        assert page.locator('#cards button').count()==6
        page.locator('#cards button').nth(0).click()
        def checkframe():
            page.wait_for_function("document.querySelector('#full').naturalWidth>0")
            v=page.locator('#viewer').evaluate("""el=>{
                const rect=el.querySelector('#full').getBoundingClientRect()
                return [el.scrollLeft,el.scrollWidth-el.clientWidth,Math.abs(rect.left+rect.width*.5-innerWidth*.5),Math.max(rect.height/innerHeight,rect.width/innerWidth)]
            }""")
            assert max(v[:3])<4 and .5<v[3]<=1.05,v
        shot('picture',355)
        assert page.locator('#reading').is_visible()
        k=page.locator('#reading').get_attribute('href').split('#')[1]
        assert page.locator('#openFrame').get_attribute('href').endswith('HZ2_Binjiang.html#lens-'+k)
        assert k in (root/'assets/production.json').read_text('utf8') and page.locator('#source').get_attribute('href').endswith(k+'.png')
        checkframe()
        page.keyboard.press('ArrowRight')
        page.locator('#pixel').click();shot('zoom')
        page.mouse.move(450,297);page.mouse.down();page.mouse.move(716,456,steps=5);page.mouse.up()
        page.keyboard.press('0')
        if not test:
            for i in range(36):
                page.locator('#strip button').nth(i).click()
                page.wait_for_function("document.querySelector('#full').complete")
                info=page.locator('#full').evaluate('el=>[el.getAttribute("src"),el.naturalWidth,el.naturalHeight]')
                assert [3840,2160]==info[1:],(i,info[1:])
                images[i]=info
        page.keyboard.press('Escape');assert page.locator('#viewer').is_hidden()
        books=page.evaluate("JSON.parse(document.querySelector('#inventory').textContent).books")
        editions={}
        def album(name,go_btn,dim):
            go_btn.click()
            n=page.locator('#strip button').count()
            assert n==len(books[name])
            for i in range(n):
                page.locator('#strip button').nth(i).click()
                page.wait_for_function("document.querySelector('#full').complete&&document.querySelector('#full').naturalWidth>0")
                info=page.locator('#full').evaluate('el=>[el.getAttribute("src"),el.naturalWidth,el.naturalHeight]')
                expected=dim[i] if name in ['visions','site'] else dim
                if name=='site':
                    assert page.locator('#siteCompare').get_attribute('href').endswith('#'+books[name][i][5:])
                if not test:assert list(expected)==info[1:],(name,i,expected,info)
                editions[books[name][i]]=info
            page.keyboard.press('Escape')
        from site_compare import ORDER,dimensions as site_dims
        page.locator('#chapters button').nth(-2).click()
        assert page.locator('#cards button').count()==10
        album('site',page.locator('#cards button').first,[site_dims(k,3840) for k in ORDER])
        page.locator('#chapters button').last.click()
        assert page.locator('#cards button').count()==8
        album('large',page.locator('#cards button').first,(7680,4320))
        page.locator('#chapters button').first.click()
        go('seasons')
        for j in range(4):
            page.locator('#quarters button').nth(j).click()
            assert page.locator('#almanac button').count()==4
            shot('season-'+str(j))
        album('seasons',page.locator('#almanac button').nth(2),(3840,2160))
        go('visions')
        specs=json.loads((root/'assets/visions.json').read_text('utf8'))
        assert len(books['visions'])==12
        for j in range(4):
            page.locator('#hours button').nth(j).click()
            assert page.locator('#sequence button').count()==3
            assert page.locator('#sequence button b').all_text_contents()==[specs[k[8:]]['title']for k in books['visions'][3*j:3*j+3]]
            shot('hour-'+str(j))
        album('visions',page.locator('#sequence button').last,[specs[k[8:]]['frame'] for k in books['visions']])
        go('study');shot('study')
        album('studies',page.locator('#hall-shot'),(4096,round(4096*1280/1880)))
        go('map');shot('atlas')
        places=json.loads((root/'assets/places.json').read_text('utf8'))
        for i,p in enumerate(places):
            page.locator('#index button').nth(i).click()
            assert page.locator('#destination').inner_text()==p['name']
            model=page.locator('#found').get_attribute('href')
            pano=page.locator('#near').get_attribute('href')
            assert model.endswith('#place-'+str(i+1))
            assert pano.endswith('#'+p['pano'])
            foot=page.locator('#on-foot').get_attribute('href')
            assert foot.endswith('#walk-'+p['pano'])
            links.append([p['name'],model,pano,foot])
        page.locator('#related').click()
        refs=json.loads((root/'assets/production.json').read_text('utf8'))['stills']
        truth=next(t['title']for t in refs if t['key']==places[-1]['still'])
        assert page.locator('#photo-title').inner_text()==truth
        page.locator('#close').click()
        go('files');shot('files')
        for width,height in [(1920,1080),(1366,768),(1034,760),(844,390),(768,1024),(320,640),(390,844)]:
            page.set_viewport_size({'width':width,'height':height});go('top')
            page.wait_for_timeout(170)
            spacing()
            if width in (1366,844,390):shot('intro'+str(width))
            if width in (1034,768,320,390):
                go('map');shot('atlas'+str(width))
        go('visions');shot('mobileTriptych')
        go('seasons');shot('mobileSeason')
        go('study');shot('mobileStudy')
        go('top');page.locator('#menu').click();page.locator('#nav a').first.click();shot('mobileLight')
        go('gallery');shot('mobileShots')
        page.locator('#cards button').nth(1).click();shot('mobilePicture');checkframe()
        page.locator('#close').click()
        doc={'browser':browser.version,'offline':True,'screens':screens,'layouts':stats,'links':links,'images':images,'extra':editions,'pairs':pairTests,'errors':errors,'external':requests}
        (w/'home-report.json' if test else root/'evidence/home-report.json').write_text(json.dumps(doc,ensure_ascii=False,indent=1),'utf8')
        pr(stats)
        cx.close();browser.close()
    assert not errors and not requests
    assert all(r['n']==24 and r['minGap']>=0 and r['overflow']<=1 and r['edge']>=-2 and r['overlap']<=0 for r in stats.values())
if __name__=='__main__':verify()
