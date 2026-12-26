from research import *
base='http://www.hz2hs.cn/'
s=BeautifulSoup((R/'www.html').read_bytes(),'html.parser')
db={'scenery.html':urljoin(base,'/category/id122857177710506762166.htm?tagId=id124524131560349583065'),'math.pdf':'https://zjh-space.oss-cn-hangzhou.aliyuncs.com/space/content/330683/2024/09/05/66d8f7c9eb189/1725495241_9626_10781.pdf'}
for i,a in enumerate(s.select('img')):
    src=a.get('src','')
    if i in [1,18,19,20,21,22]:db[f'home{i}.'+src.split('.')[-1]]=urljoin(base,src)
for name in ['hangzhou','2025news']:
    p=BeautifulSoup((R/(name+'.html')).read_bytes(),'html.parser')
    for i,a in enumerate(p.select('img')):
        src=a.get('src','')
        if src.startswith('http') and any(k in src for k in ('2025/4/','2023-12/11/','front-upload')):
            db[name+'_%d.jpg'%i]=src
def get():
    pool([(R/k,v,2) for k,v in db.items()],4)
    (R/'school_sources.json').write_text(json.dumps(db,ensure_ascii=False,indent=1),'utf8')
if __name__=='__main__':
    get()
    c=BeautifulSoup((R/'scenery.html').read_bytes(),'html.parser')
    print(c.get_text(' ',strip=True)[:500])
    print([(a.get('href'),a.get('title'),a.get_text(strip=True)[:22]) for a in c.select('a') if 'article' in a.get('href','') or 'content' in a.get('href','') or '校园' in a.get_text()][:30])
    print([a.get('src') for a in c.select('img')][:25])
