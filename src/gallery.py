from school_refs import *
from urllib.parse import urlparse
page=R/'gallery.html'
photourl=db['scenery.html'].replace('?','?pageNo=1&pageSize=70&')
fetch(page,photourl)
sc=BeautifulSoup(page.read_bytes(),'html.parser')
photos={}
for i,a in enumerate(sc.select('a.article_img_a')):
    u=urljoin(base,a.get('href',''))
    ext=urlparse(u).path.split('.')[-1].lower()
    if ext not in ['png','jpeg','jpg','webp']:continue
    k=f'sc{i+1:02d}.'+ext
    photos[k]={'caption':a.get('data-caption',''),'url':u}
print('Gallery',len(photos),[x['caption'] for x in photos.values()])
(R/'gallery.json').write_text(json.dumps({'page':photourl,'photos':photos},ensure_ascii=False,indent=1),'utf8')
if 'download' in sys.argv:pool([(R/'gallery'/k,f['url'],2,None,28) for k,f in photos.items() if '东河' not in f['caption']],3)

