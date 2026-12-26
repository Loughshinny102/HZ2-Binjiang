"""Personal, offline companion to the evidence viewer. No image copies or downloads.

Run python -B src/study_local.py [test] [--check] [--browser].
Build after sources.py. 'test' selects the trial viewer. --check only verifies
an existing companion. --browser also requires Playwright and a local browser.
The companion and its private reference files stay outside the publication.
"""
import argparse
import json
import re
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == 'src' else HERE.parents[1]
EVIDENCE = ROOT / 'evidence'
OUT = (EVIDENCE if HERE.name == 'src' else HERE) / '本机实拍对照.html'
DATA = re.compile(r'<script type="application/json" id="dataset">(.*?)</script>', re.S)
VR = {
    'vrgarden': '46186780_none.jpg', 'vrwest': '46131560_none.jpg',
    'northa': '93050370_1020,5_809,45.jpg', 'northfield': '92896426_none.jpg',
    'northcourt': '92900723_none.jpg', 'heqin': '92896428_none.jpg',
    'swfront': '46373559_none.jpg',
}
GALLERY = {f'sc{n}': f'sc{n}.jpg' for n in '34 33 35 39 12 31 36 32 29 04'.split()}
GALLERY['snowview'] = 'sc42.jpg'
LOCAL = {
    'gate': '../references/gate2025.jpg', 'south': '../references/gateA.jpg',
    'northline': '../references/track3.jpg',
    **{k: '../references/gallery/' + v for k, v in GALLERY.items()},
    **{k: '../work/vr-check/' + v for k, v in VR.items()},
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def records(html):
    (dataset,) = DATA.findall(html)
    photos = json.loads(dataset)['photos']
    require(len(photos) == len(LOCAL) == 21 and {p['key'] for p in photos} == LOCAL.keys(),
            '镜位清单已变化，请核对 21 个本机路径。')
    return photos


def validate_pairs(photos):
    gallery = json.loads((ROOT / 'references/gallery.json').read_text('utf-8-sig'))['photos']
    links = {
        'gate': 'https://commons.wikimedia.org/wiki/File:Hangzhou_No._2_High_School_03.jpg',
        'south': json.loads((ROOT / 'references/sources.json').read_text('utf-8-sig'))['gateA.jpg'],
        'northline': 'https://www.hzhaige.com/index.php?c=show&id=90',
        **{k: gallery[v]['url'] for k, v in GALLERY.items()},
        **{k: 'https://www.720yun.com/t/dfvksyqms2y?scene_id=' + v.split('_')[0] for k, v in VR.items()},
    }
    for q in photos:
        k, (w, h) = q['key'], q['size']
        require(q['source'] == links[k], f'{k} 的来源与本机照片索引不一致')
        for relative in (LOCAL[k], q['src']):
            path = (EVIDENCE / relative).resolve()
            require(path.is_relative_to(ROOT) and path.is_file(), f'{k} 缺少 {relative}')
            with Image.open(path) as im:
                require(abs(im.width * h / (im.height * w) - 1) <= .008, f'{k} 宽高比不符 {relative}')


def companion(source):
    page = source.read_text('utf-8-sig')
    photos = records(page)
    validate_pairs(photos)
    # Leave all embedded data (including credits and public URLs) byte-for-byte intact.
    replacements = [
        ('<title>复原依据与精度 | 杭州二中 · 滨江校区</title>', '<title>本机实拍对照 | 杭州二中 · 滨江校区</title>'),
        ('<h1>复原依据与精度</h1>',
         '<div><h1>本机实拍对照</h1><p style="margin-top:.45em;color:var(--soft);font-size:14px">'
         '本页读取本机的 21 张参考图，仅供个人核查。对外分享请用'
         f'<a style="color:var(--cool);text-decoration:underline" href="{source.name}">《{source.stem}》</a>。'
         '</p></div>'),
        ("return urls.get(d.key)||(d.key==='gate'?'../references/gate2025.jpg':'');",
         'return urls.get(d.key)||localPhotos[d.key];'),
        ('function withRef(){', 'const localPhotos=' + json.dumps(LOCAL, separators=(',', ':')) + ';\nfunction withRef(){'),
        ("$('local').hidden=p.key==='gate';", "$('local').hidden=false;"),
        ('选择本机照片对照', '临时替换照片'),
        ('id="remove" hidden>移除', 'id="remove" hidden>恢复本机原图'),
        ('所选照片仅在本页临时显示。请核对机位及裁切。', '已临时替换。标记和偏差仍按原图计算。'),
    ]
    for old, new in replacements:
        require(page.count(old) == 1, '对照页模板已变化，请核对 ' + old[:48])
        page = page.replace(old, new, 1)
    return page


def build(source, output=OUT):
    require(output.resolve() != source.resolve() and output.name == OUT.name, '仅可写入本机实拍对照页')
    page = companion(source)
    temp = output.with_suffix('.html.tmp')
    temp.write_text(page, encoding='utf-8', newline='\n')
    temp.replace(output)
    return output


def check(source, output=OUT, browser=False):
    page = output.read_text('utf-8')
    require(page == companion(source), '本机对照页与当前原页不一致，请重新生成。')
    photos = records(page)
    require(page.count('data:image/') == source.read_text('utf-8-sig').count('data:image/'), '检测到额外内嵌图像')
    if browser:
        check_browser(output, photos)
    return {'page': output.name, 'source': source.name, 'pairs': len(photos),
            'panoramas': len(VR), 'landmarks': sum(len(p['points']) for p in photos), 'browser': browser}


def check_browser(output, photos):
    from playwright.sync_api import sync_playwright
    errors = []
    executables = [Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'),
                   Path(r'C:\Program Files\Google\Chrome\Application\chrome.exe')]
    with sync_playwright() as pw:
        exe = next((str(e) for e in executables if e.is_file()), None)
        b = pw.chromium.launch(executable_path=exe, headless=True,
                               args=['--disable-gpu', '--disable-background-networking', '--disable-extensions'])
        ctx = b.new_context(offline=True, reduced_motion='reduce', viewport={'width': 1440, 'height': 970})
        p = ctx.new_page()
        p.set_default_timeout(20000)
        p.on('pageerror', lambda e: errors.append(str(e)))
        p.on('request', lambda r: errors.append(r.url) if r.url.startswith(('http:', 'https:')) else None)
        if output.parent == EVIDENCE:
            p.goto(output.as_uri())
        else:
            # Staging only. Keep all files under work and resolve the original relative URLs.
            p.goto((EVIDENCE / '对照试阅.html').as_uri())
            p.set_content(output.read_text('utf-8'))
        p.wait_for_function("document.body.dataset.ready==='yes'")
        for q in photos:
            k = q['key']
            family = p.locator('[data-family="' + str(q['family']) + '"]')
            if family.get_attribute('aria-pressed') != 'true':
                family.click()
            p.locator('#ref-' + k).click()
            p.wait_for_function("""k => document.querySelector('#image').dataset.key === k &&
                document.querySelector('#loading').hidden &&
                ['photo','render'].every(id => document.getElementById(id).naturalWidth > 0)""", arg=k)
            for selector, attr, value in [('photo', 'src', LOCAL[k]), ('render', 'src', q['src']),
                                           ('original', 'href', q['source']), ('full', 'href', q['src'])]:
                require(p.locator('#' + selector).get_attribute(attr) == value, f'{k} {selector}')
            require(p.locator('#mix').is_visible() and p.locator('#photo').is_visible(), k)
            p.locator('#modes button').nth(1).click()
            require(p.locator('#errors g').count() == len(q['points']), k + ' 标记不匹配')
            p.locator('#modes button').first.click()
            if k == 'gate':
                p.locator('#mix').focus()
                for key, value in [('End', '100'), ('Home', '0')]:
                    p.keyboard.press(key)
                    require(p.locator('#mix').input_value() == value, '分界线无法移动')
                p.locator('#mix').evaluate("e=>{e.value=46;e.dispatchEvent(new Event('input'))}")
                p.locator('#glass').click()
                require(p.locator('#loupe').is_visible(), '放大镜无法打开')
                p.keyboard.press('Escape')
                require(not p.locator('#loupe').is_visible(), '放大镜无法关闭')
                p.locator('#add').set_input_files((EVIDENCE / LOCAL['snowview']).resolve())
                p.wait_for_function("document.querySelector('#upload-tip').textContent.includes('比例不符')")
                p.locator('#add').set_input_files((EVIDENCE / LOCAL['south']).resolve())
                p.wait_for_function("document.querySelector('#photo').src.startsWith('blob:') && document.querySelector('#loading').hidden")
                p.locator('#remove').click()
                p.wait_for_function("s=>document.querySelector('#photo').getAttribute('src')===s && document.querySelector('#loading').hidden",
                                    arg=LOCAL[k])
            if k in ('northline','northcourt') and p.locator('#laneCheck').is_visible():
                p.locator('#laneCheck').click()
                require(p.locator('#errors g').count() == (12 if k=='northline' else 10), '场地复核标记不匹配')
                p.locator('#modes button').first.click()
        b.close()
    require(not errors, errors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('test', nargs='?', choices=['test'])
    parser.add_argument('--check', action='store_true', help='Check only, without writing the page')
    parser.add_argument('--browser', action='store_true', help='Exercise all pairs in offline Chromium')
    args = parser.parse_args()
    base = EVIDENCE / ('对照试阅.html' if args.test else '复原说明.html')
    if not args.check:
        build(base)
    print(json.dumps(check(base, browser=args.browser), ensure_ascii=False))
