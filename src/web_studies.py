# SPDX-License-Identifier: GPL-3.0-or-later
"""Build the GitHub Pages field viewer from the full-size Cycles renders only.

Run after site_angles.py, cloud_light.py, site_edges.py and site_compare.py.
The offline archive uses the same frames at their original pixel dimensions.
The only page accepted as an input is the public comparison page. No reference
photo, local companion or local photo path is read.
"""
from pathlib import Path
import hashlib,sys,json,shutil,re,os
from PIL import Image,ImageChops,ImageStat
from site_compare import ROOT,ORDER,CLOUDS,dimensions
URL='https://github.com/Loughshinny102/HZ2-Binjiang'
def sha(f):
    with f.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def build():
    site=ROOT/'docs'/'field'
    site.mkdir(parents=True,exist_ok=True)
    folder=ROOT/'work'/'web-studies'
    folder.mkdir(parents=True,exist_ok=True)
    report=folder/'published.json'
    old=json.loads(report.read_bytes()) if report.exists() else {}
    meta={}
    page=(ROOT/'preview'/'HZ2_Site.html').read_text('utf8')
    assert "connect-src 'none'" in page and '../work/' not in page and '../references/' not in page
    block=re.search(r'<script type="application/json" id="angles">(.*?)</script>',page)
    rows=json.loads(block[1])
    assert [d['id'] for d in rows]==ORDER
    for d in rows:
        key=d['id']
        assert set(d)=={'id','title','cloud','file','lines','width','height','image','note','desc','link','to'}
        assert d['lines']==f'../drawings/site/{key}.png'
        assert d['file']==f'../renders/site/{key}.png'
        assert d['cloud']==(f'../renders/overcast/{key}.png' if key in CLOUDS else None)
        for field,section in [('file','site'),('cloud','overcast'),('lines','outline')]:
            if d[field] is None:continue
            src=ROOT/d[field][3:]
            mask=field=='lines'
            target=site/section/(key+('.png' if mask else '.webp'))
            target.parent.mkdir(parents=True,exist_ok=True)
            rel=target.relative_to(site).as_posix()
            d[field]='./'+rel
            digest=sha(src)
            record=old.get(rel,{})
            if (record.get('source')==digest and target.is_file() and record.get('bytes')==target.stat().st_size
                    and record.get('sha256')==sha(target)):
                meta[rel]=record
                continue
            temp=target.with_suffix('.pending')
            with Image.open(src)as im:
                assert im.size==dimensions(key,3840)
                if mask:
                    assert im.mode=='RGBA' or (im.mode=='P' and 'transparency' in im.info)
                    shutil.copyfile(src,temp)
                else:
                    assert im.mode=='RGB' and im.format=='PNG'
                    # Strip all file stamps from the web copy. No resize or colour treatment.
                    im.save(temp,'WEBP',quality=91,method=5,exif=b'',xmp=b'')
                with Image.open(temp)as test:
                    assert test.size==im.size and (mask or test.format=='WEBP')
                    assert 'exif'not in test.info and 'xmp'not in test.info
                    if mask:
                        test.load()
                        err=0.0  # The entire PNG is compared by SHA-256 below.
                    else:
                        diff=ImageChops.difference(im,test)
                        err=max(ImageStat.Stat(diff).mean)
                    assert err<5,(key,err)
                if mask:assert sha(temp)==digest
            temp.replace(target)
            meta[rel]={'source':digest,'bytes':target.stat().st_size,'sha256':sha(target),'mean_absolute_error_max_channel':round(err,4)}
            print(rel,target.stat().st_size,round(err,3),flush=True)
    assert len(meta)==24
    page=page[:block.start(1)]+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+page[block.end(1):]
    for src,sub in [('../打开校园.html#gallery',URL),('../打开校园.html','../index.html'),
        ('</svg>图集</a>','</svg>源码</a>'),('HZ2_Binjiang.html#place-14','../index.html#site-grandstand'),
        ('HZ2_Binjiang.html#site-','../index.html#site-')]:
        assert src in page,src
        page=page.replace(src,sub)
    assert not any(k in page for k in ('../renders/','../drawings/','HZ2_Binjiang.html','打开校园.html','../work/','本机四处'))
    temp=site/'index.pending'
    temp.write_bytes(page.encode())
    temp.replace(site/'index.html')
    report.write_text(json.dumps(meta,indent=1,ensure_ascii=False),'utf8')
    print('Field viewer',len(rows),'locations,',sum(v['bytes']for v in meta.values()),'image bytes')
if __name__=='__main__':build()
