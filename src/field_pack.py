# SPDX-License-Identifier: GPL-3.0-or-later
"""Assemble the standalone 10-view study with lossless full-size PNGs and site cameras.

Run after quickview.py, web_studies.py and check_site.py --web in a built copy.
It is safe to have the local image comparator in the same directory. This
script reads only explicit filenames and never enumerates photos or work data.
"""
import argparse,hashlib,json,re,zipfile
from pathlib import Path
from site_compare import ORDER,ROOT,CLOUDS,dimensions
from PIL import Image
def sha(p):
    with p.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def build(dst):
    top='HZ2_Field_4K/'
    src=ROOT/'docs'/'field'/'index.html'
    html=src.read_text('utf8')
    assert "connect-src 'none'" in html
    assert all(bad not in html for bad in ('../work/','../references/','file:///','/Users/','本机四处'))
    data=re.search(r'<script type="application/json" id="angles">(.*?)</script>',html)
    rows=json.loads(data[1])
    assert [d['id'] for d in rows]==ORDER
    files={'index.html':ROOT/'preview/HZ2_Explore.html'}
    for d in rows:
        k=d['id']
        assert d['lines']=='./outline/'+k+'.png'
        assert bool(d['cloud'])==(k in CLOUDS)
        for t,sub in [('file','site'),('cloud','overcast'),('lines','outline')]:
            if not d[t]:continue
            assert d[t]=='./'+sub+'/'+k+('.png'if t=='lines'else'.webp')
            path=ROOT/('drawings/site'if t=='lines'else 'renders/'+sub)/(k+'.png')
            with Image.open(path)as im:
                assert im.size==dimensions(k,3840) and im.format=='PNG'
                if t!='lines':assert im.text.get('File')=='model/HZ2_Binjiang.blend'
                im.verify() if t=='lines'else im.load()
            files['field/'+sub+'/'+k+'.png']=path
            d[t]='./'+sub+'/'+k+'.png'
    assert len(files)==25
    html=html[:data.start(1)]+json.dumps(rows,ensure_ascii=False,separators=(',',':'))+html[data.end(1):]
    for n in ('LICENSE','LICENSES.md','THREE-LICENSE.txt','requirements.txt',
              'LICENSES/CC-BY-4.0.txt','LICENSES/CC0-1.0.txt','LICENSES/ODbL-1.0.txt','LICENSES/AGPL-3.0-or-later.txt'):
        files[n]=ROOT/n
    for n in ('quickview.py','quickview.js','quickview.html','quickview.css','web_studies.py','field_pack.py','site_compare.py',
              'site.html','site.js','site.css','site_angles.py','site_pose.py','site_edges.py','webicons.py','webdev/package.json','webdev/package-lock.json'):
        files['src/'+n]=ROOT/'src'/n
    short='''# 杭州二中 · 近景对照

- 打开 index.html 旋转浏览校园。打开 field/index.html 看 10 个近景，均可在离线状态下使用。
- 在主看台、看台北端、鹤琴书院和西区石阶按 W 对比晴天和阴天，按 L 显示建筑线条。
- 在对照页拖入自己拍的照片，移动分界线或调节透明度。照片只在浏览器内存中使用，刷新后清除。
- 点击旋转模型可以从当前方向进入三维视图。浏览器会按窗口比例调整视场和地平线。
- 这里的 PNG 全部由模型渲染，未附校内私人原照。各建筑年代不一，局部高度、植物和材质有估算。
- 文件夹附主要页面的源文件。依赖、建模输入与完整复建程序见 https://github.com/Loughshinny102/HZ2-Binjiang 。许可见 LICENSES.md。
'''
    generated={'field/index.html':html.encode(),'README.md':short.encode()}
    dst.parent.mkdir(exist_ok=True,parents=True)
    tmp=dst.with_suffix('.partial')
    sums={}
    with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5)as writer:
        for name,p in files.items():
            assert not p.is_symlink()and p.is_file()and p.resolve().is_relative_to(ROOT)
            sums[name]=sha(p)
            writer.write(p,top+name,compress_type=zipfile.ZIP_STORED if p.suffix=='.png'else zipfile.ZIP_DEFLATED)
        for n,raw in generated.items():
            sums[n]=hashlib.sha256(raw).hexdigest()
            writer.writestr(top+n,raw)
        writer.writestr(top+'SHA256SUMS.txt',''.join(h+'  '+n+'\n'for n,h in sorted(sums.items())).encode())
    with zipfile.ZipFile(tmp)as check:
        assert len(check.namelist())==len(sums)+1
        for n,h in sums.items():
            with check.open(top+n)as fp:assert hashlib.file_digest(fp,'sha256').hexdigest()==h,n
    tmp.replace(dst)
    print('Verified offline study pack',dst.name,len(sums),dst.stat().st_size,sha(dst))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',type=Path,default=ROOT/'work/HZ2_Field_4K.zip')
    p.add_argument('--replace',action='store_true')
    opt=p.parse_args()
    if opt.out.exists()and not opt.replace:p.error('Use --replace to replace the earlier archive.')
    if opt.out.suffix.lower()!='.zip':p.error('Choose a .zip filename.')
    build(opt.out)
