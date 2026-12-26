"""Verify the roof callouts and projected skyline with no network access."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
import sys,json,hashlib
root=Path(__file__).resolve().parents[1]
test='test'in sys.argv
file=root/'evidence'/('对照试阅.html' if test else '复原说明.html')
d=root/'work'/('north-trial' if test else 'north-reviewed')
d.mkdir(parents=True,exist_ok=True)
def run():
    errors=[];net=[];modes=[];marks=0;cases={};pics={}
    with sync_playwright()as pw:
        exe=next((p for p in [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]if p.is_file()),None)
        b=pw.chromium.launch(executable_path=str(exe)if exe else None,headless=True,args=['--disable-background-networking','--disable-extensions','--disable-gpu'])
        cx=b.new_context(viewport={'width':1432,'height':1040},device_scale_factor=1,offline=True,reduced_motion='reduce')
        p=cx.new_page()
        p.on('pageerror',lambda e:(print(e,flush=True),errors.append(str(e))))
        p.on('request',lambda r:net.append(r.url)if r.url.startswith('http')else None)
        p.set_default_timeout(12500)
        p.goto(file.as_uri()+'#northlook',timeout=60000)
        p.wait_for_function("document.querySelector('#northlook').open && document.querySelector('#northFrame').getAttribute('href')")
        def el(s):return p.locator('#'+s)
        def photo(key,grab=True):
            img=el('northFrame').get_attribute('href')
            path=(file.parent/img).resolve()
            assert path.is_file()and path.is_relative_to(root)
            assert img==el('northFull').get_attribute('href')
            with Image.open(path)as im:
                w,h=im.size
                if not test:assert (w,h)==(4096,round(4096*1280/1880))
                assert abs(w/h-1880/1280)<.003,(key,w,h)
            pics[img]=[w,h]
            p.evaluate("""async()=>{const s=document.querySelector('#northFrame').getAttribute('href');const i=new Image();i.src=s;await i.decode()}""")
            if grab:
                el('northlook').evaluate("a=>a.scrollIntoView({block:'start',behavior:'instant'})")
                p.wait_for_timeout(103)
                p.screenshot(path=str(d/(key+'.png')))
            print(key,'OK',flush=True)
        def bbox_check():
            misses=p.evaluate("""()=>{const s=document.getElementById('northScene'),b=s.getBoundingClientRect(),list=[];
            for(let el of s.querySelectorAll('#northLabels circle,#northLabels rect')){
              const q=el.getBoundingClientRect(),x=q.x+q.width/2,y=q.y+q.height/2;
              if(x<b.x-1||x>b.right+1||y<b.y-1||y>b.bottom+1)list.push(el.outerHTML.slice(0,90));
            }return list;}""")
            assert not misses,misses
        for i,n in enumerate((5,3,4)):
            el('northNav button').nth(i).click()
            assert el('northChoices button').count()==el('northLabels [data-pin]').count()==n
            bbox_check()
            for m in range(n):
                el('northChoices button').nth(m).click()
                assert el('northChoices button').nth(m).get_attribute('aria-pressed')=='true'
                assert len(el('northText').inner_text())>18
                el('northLabels [data-pin="'+str((m+1)%n)+'"]').click()
                assert el('northChoices button').nth((m+1)%n).get_attribute('aria-pressed')=='true'
                marks+=1
            photo('detail'+str(i));modes.append(i)
            el('northZoom').click()
            assert el('northScene').get_attribute('viewBox')!='0 0 1880 1280'
            el('northZoom').click()
            el('northShow').uncheck()
            assert el('northLabels [data-pin]').count()==0
            el('northShow').check()
        el('northNav button').last.click()
        for i,n in enumerate((6,1,2)):
            el('northChoices button').nth(i).click()
            assert el('northLabels circle').count()==n
            assert el('northLabels rect').count()==n*3
            bbox_check();photo('height'+str(i))
            assert '8.29' in el('northStats').inner_text()
            el('northOSM').uncheck()
            assert el('northLabels rect').count()==n*2
            el('northZoom').click();bbox_check()
            el('northOSM').check();bbox_check()
            el('northZoom').click();modes.append(3+i)
        assert len(pics)==6
        for w in [320,375,412,640,890,1024,1440,1786]:
            p.set_viewport_size({'width':w,'height':912})
            for i in [3,0,2]:
                el('northNav button').nth(i).click()
                if i==3:el('northChoices button').nth(2).click()
                p.wait_for_timeout(74)
                values=p.evaluate("""()=>{const n=document.querySelector('#northlook'),s=document.querySelector('#northScene'),r=s.getBoundingClientRect();
                return [document.body.scrollWidth,n.scrollWidth-n.clientWidth,r.width,r.height]}""")
                a,c,wi,h=values
                assert a<=w+1 and c<=1 and wi>243 and abs(wi/h-1880/1280)<.005,(w,values)
                cases[str(w)+'-'+str(i)]=values
                bbox_check()
                if w==375:photo('mobile'+str(i))
        assert not errors and not net,(errors,net)
        cx.close();b.close()
    report={'html_sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'images':pics,'views':len(modes),'marks':marks,'projection_points':9,'sizes':cases,'errors':errors,'network':net}
    out=d/'checked.json'if test else root/'evidence/north-story-check.json'
    out.write_bytes((json.dumps(report,indent=1,ensure_ascii=False)+'\n').encode('utf8'))
    print('Roof detail',marks,'callouts,',len(modes),'views,',len(cases),'layouts')
if __name__=='__main__':run()

