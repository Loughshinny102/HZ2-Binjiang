# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a single offline campus explorer from the public GLB.

Run python -B src/rebuild.py webdeps once for Three.js and esbuild, place
the release GLB in model/, and call python -B src/quickview.py.
The included arrival JPEG avoids needing a local Cycles image set, Blender or photos.
Use --check for optional Chromium software-rendering and offline interaction tests.
"""
from pathlib import Path
import argparse, base64, gzip, hashlib, json, os, re, struct, subprocess, sys, zlib
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'src'
MODEL = ROOT / 'model/HZ2_Binjiang.glb'
PAGE = ROOT / 'preview/HZ2_Explore.html'
TMP = ROOT / 'work/quickview'
MODULES = ROOT / 'work/webdev/node_modules'
TYPE = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
SIZE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'), allow_nan=False).replace('<', '\\u003c')


def section(f, heading, content):
    f.write(('<script type="application/octet-stream" ' + heading + '>').encode())
    f.write(base64.b64encode(content))
    f.write(b'</script>\n')


def prediction(a, method):
    """Column-major byte planes following an optional reversible predictor."""
    if method == 0:
        return a.tobytes()
    if method == 1:
        return a.view('u1').T.tobytes()
    b = a.view('u1') if method == 2 else a.view('<u' + str(a.dtype.itemsize))
    u = np.empty_like(b)
    u[0] = b[0]
    np.subtract(b[1:], b[:-1], out=u[1:])
    return u.view('u1').T.tobytes()


def pack_attribute(a):
    """Pick the byte layout on a sample, then confirm an exact round trip."""
    a = np.ascontiguousarray(a)
    sample = a[:min(len(a), 10000)]
    options = [0, 1, 2, 3] if a.dtype.itemsize != 1 else [0, 1, 2]
    method = min(options, key=lambda i: len(zlib.compress(prediction(sample, i), 3)))
    out = prediction(a, method)
    n, k = a.shape
    item = a.dtype.itemsize
    if method:
        decoded = np.frombuffer(out, 'u1').reshape(k*item, n).T.copy()
        if method > 1:
            u = decoded if method == 2 else decoded.view('<u' + str(item))
            np.add.accumulate(u, axis=0, dtype=u.dtype, out=u)
        assert np.array_equal(decoded, a.view('u1'))
    else:
        assert a.tobytes() == out
    return [method, item, n, k], out


def weld(parts, faces):
    """Coalesce only byte-identical corners. Keep triangle order."""
    a = np.concatenate([part.view('u1') for part in parts], axis=1)
    rows = a.view('V' + str(a.shape[1])).ravel()
    unique, at, rev = np.unique(rows, return_index=True, return_inverse=True)
    order = np.argsort(at)
    indices = at[order]
    back = np.empty(len(order), '<u4')
    back[order] = np.arange(len(order), dtype='<u4')
    new_faces = back[rev.ravel()[faces.ravel()]]
    assert np.array_equal(rows[faces.ravel()], rows[indices][new_faces])
    return [p[indices] for p in parts] + [new_faces.astype('<u2' if len(order) < 65535 else '<u4')[:, None]]


def make_data(packed, digest):
    # Support the local export format. Reject external URIs and unexpected transforms.
    raw = np.memmap(MODEL, mode='r', dtype='u1')
    magic, version, size, n, kind = struct.unpack_from('<4s4I', raw)
    assert magic == b'glTF' and version == 2 and size == len(raw) and kind == 0x4E4F534A
    d = json.loads(bytes(raw[20:20+n]))
    length, magic = struct.unpack_from('<I4s', raw, n+20)
    assert magic == b'BIN\0' and length == len(raw)-28-n
    assert d['buffers'] == [{'byteLength': length}] and not d.get('extensionsRequired')
    buf = memoryview(raw)[28+n:]

    def view(rec):
        v = d['bufferViews'][rec['bufferView']]
        assert not v.get('byteStride') and not rec.get('byteOffset') and not v['buffer']
        start = v.get('byteOffset', 0)
        return buf[start:start+v['byteLength']]

    def attr(i):
        rec = d['accessors'][i]
        return np.frombuffer(view(rec), TYPE[rec['componentType']]).reshape(rec['count'], SIZE[rec['type']])

    info = dict(sha256=digest, zones=0, trees=0, triangles=0, rendered=0, vertices=0,
                materials=[], batches=[], textures=[], meshes=[])
    nodes = d['nodes']
    scene = d['scenes'][d['scene']]
    instances = {}
    for i in scene['nodes']:
        node = nodes[i]
        assert node['extras']['kind'] == 'architecture'
        assert not any(k in node for k in ('matrix', 'translation', 'rotation', 'scale'))
        mesh = node['mesh']
        instances[mesh] = [[node['extras']['zone'], 1, None]]
        info['zones'] += 1
        for idx in node.get('children', []):
            group = nodes[idx]
            assert group['extras']['kind'] == 'plant'
            obj = [nodes[x] for x in group['children']]
            assert len(obj) == group['extras']['number'] and len({a['mesh'] for a in obj}) == 1
            tr = np.asarray([x['translation']+x['rotation']+x['scale'] for x in obj], '<f4')
            assert np.isfinite(tr).all()
            instances.setdefault(obj[0]['mesh'], []).append([node['extras']['zone'], len(obj), tr.tobytes()])
            info['trees'] += len(obj)
    assert len(instances) == len(d['meshes'])
    assert all('uri' not in q for q in d['images'])
    with packed.open('wb') as file:
        for image in d['images']:
            assert image['mimeType'] in ('image/jpeg', 'image/png')
            section(file, 'class="map"', view(image))
            info['textures'].append(image['mimeType'])
        for m in d['materials']:
            pbr = m['pbrMetallicRoughness']
            tex = pbr.get('baseColorTexture')
            tex = d['textures'][tex['index']]['source'] if tex else None
            info['materials'].append(dict(
                name=m['name'], base=pbr['baseColorFactor'], texture=tex,
                metalness=pbr['metallicFactor'], roughness=pbr['roughnessFactor'],
                both=m.get('doubleSided', False), alpha=m.get('alphaMode', 'OPAQUE'),
                cutoff=m.get('alphaCutoff', .5), emissive=m.get('emissiveFactor', [0, 0, 0])))
        for i, mesh in enumerate(d['meshes']):
            copies = 0
            groups = []
            for zone, count, binary in instances[i]:
                copies += count
                groups.append([zone, count, binary is not None])
                if binary is not None:
                    section(file, 'class="xs"', binary)
            info['meshes'].append(groups)
            for prim in mesh['primitives']:
                a = prim['attributes']
                arrays = [attr(a[k]) for k in ('POSITION', 'NORMAL', 'COLOR_0', 'TEXCOORD_0') if k in a]
                indices = attr(prim['indices'])
                assert prim.get('mode', 4) == 4 and len(indices)%3 == 0
                assert len(arrays) == len(a) and (arrays[2][:, 3] == 255).all()
                blocks = weld(arrays, indices)
                # Opaque vertex alpha in this export. Opacity belongs to the material.
                blocks[2] = np.ascontiguousarray(blocks[2][:, :3])
                specs, data = zip(*(pack_attribute(b) for b in blocks))
                payload = b''.join(data)
                compressed = gzip.compress(payload, 7, mtime=0)
                section(file, 'class="shape"', compressed)
                checksum = hashlib.sha256(b''.join(block.tobytes() for block in blocks)).hexdigest()
                info['batches'].append([i, prim['material'], specs, checksum])
                info['triangles'] += len(indices)//3
                info['rendered'] += copies*len(indices)//3
                info['vertices'] += len(blocks[0])
            print('Mesh', i+1, '/', len(instances), 'MiB', round(file.tell()/2**20, 2), flush=True)
        file.write(b'<script id="spec" type="application/json">')
        file.write(compact(info).encode())
        file.write(b'</script>\n')
    return info

def landmarks():
    """Combine existing calibrated site rays with elevated orbit frames, in ENU metres."""
    from site_angles import VIEWS, TITLES
    from site_pose import pose, lens_rotation
    from osmdata import campus, ways
    framing = json.loads((ROOT / 'assets/framing.json').read_bytes())
    labels = json.loads((ROOT / 'assets/places.json').read_bytes())

    def frame(key):
        return framing[next(i for i, item in enumerate(labels) if item['name'] == key)]

    def close(key):
        (w, h), _, _, args = VIEWS[key]
        data = pose(key)
        rotation = lens_rotation(np.array(data['view'])[:3,:3].T, data['centre_ray'])
        return dict(eye=args[:3], aim=data['aim'], film=data['film'], vertical=w/data['film']/args[6],
                    lens_rotation=rotation)

    def shape(area):
        return [[round(x, 5), round(y, 5)] for x, y in area.exterior.coords[:-1]]

    # A pose has an exact calibrated eye and a centre-ray pivot, or a target
    # and angular framing. Screen-space framing adapts to the browser window.
    stops = [
        ['all', '全校', '滨江校区', '西侧保留改造前的原校舍', [24, 107, 6.4, 13, 47, 644, 396],
         'north', '正射总图', '上北下南 · 拖动旋转，保持平行投影', None],
        ['gate', '南门', '南门校名石', '从东信大道向北看仲云楼', frame('南门'),
         'plaza', '涌泉广场', '从校名石沿中轴走向涌泉池', [-6.5, 43, 6, 19, 41, 112, 86]],
        ['lake', '碎心湖', '碎心湖', '沿湖岸看淳佑桥和竺可桢长廊', [-59.77, 106, 2.5, -25, 47, 65, 53],
         'bridge', '湖畔', '透过树梢看淳佑桥', frame('碎心湖')],
        ['gym', '体育馆', '君复体育馆', '西门的水平窗带与入口台阶', close('gym'),
         'gym-roof', '君复体育馆', '从西南角看屋顶和侧立面', frame('君复体育馆')],
        ['grandstand', '主看台', '田径场主看台', '北弯道望向悬挑檐口和红砖柱列', close('grandstand'),
         'track', '田径场', '看台与风雨球场并列在直道以西', [155, 104, 5, 56, 48, 278, 218]],
        ['courts', '风雨球场', '风雨球场', '显示或收起膜顶，查看拱架与篮架', frame('风雨球场'),
         'basket', '风雨球场', '站在篮架下，面向球场南端', close('courts')],
        ['pool', '游泳馆', '游泳馆', '筒拱屋面、八道天窗与相邻的教师公寓', [81.9, 193, 7.8, 28, 44, 95, 82],
         'forecourt', '游泳馆东南角', '旧照片中的临时棚已撤去', close('forecourt')],
        ['heqin', '鹤琴书院', '教学综合楼 · 鹤琴书院', '中间八层红砖，南立面有五组双联窗', close('heqin'),
         'heqin-roof', '教学综合楼', '从田径场北弯道上空看楼顶板阵', [148.41, 209, 23.7, 21, 31, 118, 104]],
    ]
    # Every site hash preserves its own eye and centre ray, including those
    # sharing a navigation label. Pair it with the nearest aerial or ground view.
    mapping = dict(heqin=(7, False), westcourt=(0, False), grandstand=(4, False),
                   canopy=(4, False), courts=(5, True), forecourt=(6, True),
                   poolvault=(6, False), timing=(4, False), gym=(3, False), redbrick=(4, False))
    assert set(mapping) == set(TITLES) == set(VIEWS)
    fields = {k: dict(title=TITLES[k], nav=mapping[k], view=close(k)) for k in VIEWS}
    # Use the scene being observed for the presets. A free orbit instead
    # compares the current eye position against the actual panorama cameras.
    walk = dict(all='skywalk', north='skywalk', gate='gate', plaza='hero', lake='lakepath',
                bridge='wisteria', gym='gum', grandstand='trackside', track='trackside',
                courts='layup', basket='layup', pool='natatorium', forecourt='faculty', heqin='northstar')
    walk.update({'gym-roof': 'gum', 'heqin-roof': 'northstar'})
    sites = dict(heqin='northstar', westcourt='skywalk', grandstand='trackside',
                 canopy='trackside', courts='layup', forecourt='faculty', poolvault='natatorium',
                 timing='trackside', gym='gum', redbrick='trackside')
    walk.update({'site-'+key: station for key, station in sites.items()})
    shots = json.loads((ROOT/'assets/panorama.json').read_bytes())
    cameras = json.loads((ROOT/'assets/cameras.json').read_bytes())['cameras']
    ortho = next(c for c in cameras if c['key']=='ortho')
    assert ortho['pos'][:2]==ortho['look'][:2] and ortho['shift']==0 and ortho['ortho']>0
    x,y,z = ortho['look']
    width = ortho['ortho']
    stops[0][8] = [x,y,z,0,90,width,width*9/16]
    eyes = {c['key']: c['pos'] for c in cameras}
    stations = {s['key']: [s['title'], *eyes[s['key']]] for s in shots}
    assert set(sites) == set(fields) and {r[j] for r in stops for j in (0, 5)} <= set(walk)
    assert len(stations) == len(shots) == 26 and set(walk.values()) <= set(stations)
    return dict(stops=stops, fields=fields, walk=walk, stations=stations, planEye=ortho['pos'],
                bases=[shape(campus), shape(ways[392184894][0])])


def bundle():
    lock = json.loads((SRC/'webdev/package-lock.json').read_bytes())['packages']
    for pkg in ('three', 'esbuild'):
        meta = MODULES / pkg / 'package.json'
        if not meta.is_file() or json.loads(meta.read_bytes())['version'] != lock['node_modules/'+pkg]['version']:
            raise RuntimeError('Install locked web tools with python -B src/rebuild.py webdeps')
    exe = next((MODULES/'@esbuild').glob('*/esbuild.exe'), None) or MODULES/'.bin/esbuild'
    app = TMP / 'app.js'
    subprocess.run([str(exe), 'quickview.js', '--bundle', '--target=es2021', '--minify',
                    '--charset=utf8', '--legal-comments=inline', '--outfile=' + str(app)], cwd=SRC,
                   env={**os.environ, 'NODE_PATH': str(MODULES)}, check=True)
    code = app.read_text('utf8')
    source = (SRC/'daylight.js').read_text('utf8')
    for tag, name in [('STRIPES', 'lanes'), ('RIPPLES', 'ripples')]:
        snippet = re.search(r'const '+name+r'=`([^`]+)`;', source).group(1)
        code = code.replace('__HZ2_' + tag + '__', compact(snippet))
    notice = (MODULES/'three/LICENSE').read_text('utf8')
    assert 'MIT License' in notice and 'three.js authors' in notice and '</script' not in code.lower()
    return '/*! Three.js\n' + notice + '*/\n' + code


def refresh_cover():
    """Regenerate the loading screen from the project's first Cycles render."""
    from PIL import Image
    source = ROOT / 'renders/01_cover.png'
    with Image.open(source) as im:
        assert im.size == (3840,2160) and im.text.get('Camera')=='CAM_cover'
        rgb = im.convert('RGB').resize((1680,945), Image.Resampling.LANCZOS)
    rgb.info.clear()
    dest = ROOT / 'assets/arrival.jpg'
    temp = dest.with_suffix('.part')
    rgb.save(temp, 'JPEG', quality=87, optimize=True, progressive=True)
    with Image.open(temp) as check:
        assert not check.getexif() and check.size == (1680,945)
        check.verify()
    temp.replace(dest)
    print(dest.name, dest.stat().st_size, sha(dest))


# The full offline publication and the field-only ZIP share the same viewer.
# Use a single routing table to preserve the embedded mesh and tiny preview.
VIEW_LINKS = (
    ('data-walk-local=""', 'data-walk-local="HZ2_Panorama.html"'),
    ('href="./field/"', 'href="HZ2_Site.html"'),
    ('href="https://loughshinny102.github.io/HZ2-Binjiang/walk/#skywalk"', 'href="HZ2_Panorama.html#skywalk"'),
    ('href="https://loughshinny102.github.io/HZ2-Binjiang/album/"', 'href="../打开校园.html#gallery"'),
)


def field_links(html):
    """The public site hosts the 3D model and field studies. Full releases also have local tours."""
    html = re.sub(r'<a id="walk" .*?</a>', '', html, flags=re.S)
    html = re.sub(r'<p id="walkNote">.*?</p>', '', html)
    html = re.sub(r'<a id="(?:albumMore|arrivalAlbum)" .*?</a>', '', html)
    html = re.sub(r'<a href="https://loughshinny102.github.io/HZ2-Binjiang/walk/#skywalk".*?</a>', '', html)
    html = re.sub(r'(?m)^ +$', '', html)
    return html.replace('也可直接查看图册，或从 GitHub 下载 GLB。', '也可以从 GitHub 下载 GLB 模型。')


def standalone_explorer(data):
    if VIEW_LINKS[0][1].encode() in data:
        for single, local in VIEW_LINKS:
            if local.encode() not in data:
                raise ValueError('Incomplete offline viewer route ' + local)
            data = data.replace(local.encode(), single.encode())
        data = field_links(data.decode()).encode()
    return data


# This compact input is shared with the offline collision model. It is an
# approximation for navigating the rendering, not a route survey.
SURFACE = ROOT / 'assets/walk-surface.json'


def refresh_ground():
    """Regenerate the portable walking input after geometry and orthographic renders."""
    from PIL import Image
    from webicons import b64, down
    grid = (ROOT/'work/walk.bin.gz').read_bytes()
    meta = json.loads((ROOT/'evidence/walk-grid.json').read_bytes())
    if hashlib.sha256(grid).hexdigest() != meta['sha256']:
        raise ValueError('Regenerate the ground using src/walk_grid.py first.')
    data = {k: meta[k] for k in ['x0','y0','w','h','dx','stops','sha256']}
    data['grid'] = b64(grid)
    with Image.open(ROOT/'renders/03_ortho.png') as im:
        assert im.size == (3840,2160) and im.text.get('Camera') == 'CAM_ortho'
        x = lambda e: round(im.width*(.5+(e-27.1)/563))
        y = lambda n: round(im.height*.5+im.width*(117-n)/563)
        pic = im.crop((x(-138),y(240),x(284),y(-16))).convert('RGB')
        pic.info.clear()
        data['overview'] = down(pic,(1270,771))
    temp = SURFACE.with_suffix('.pending')
    temp.write_bytes((compact(data)+'\n').encode())
    ground_data(temp)
    temp.replace(SURFACE)


def ground_data(path=SURFACE):
    data = json.loads(path.read_bytes())
    packed = base64.b64decode(data.pop('grid'),validate=True)
    overview = data.pop('overview')
    assert overview.startswith('data:image/webp;base64,UklGR')
    assert hashlib.sha256(packed).hexdigest() == data['sha256']
    grid = gzip.decompress(packed)
    assert len(grid) == data['w']*data['h'] and len(data['stops'])==25
    for row in data['stops']:
        x,y = row['point']
        i = int((x-data['x0'])/data['dx'])
        j = int((y-data['y0'])/data['dx'])
        h = grid[j*data['w']+i]
        assert h and abs(h*.01-.25-row['ground']) < 1e-6
    return data, packed, overview


def walking_ui(template, native):
    from webicons import icons, b64
    data, packed, overview = ground_data()
    a = native.index('<button class="card" id="walk"')
    b = native.index('<div id="legend">',a)
    hud = native[a:b].replace('id="walk"', 'id="foot"').replace('card', 'glass')
    # The 360° shortcut already uses the ID "walk" in this viewer.
    css = re.sub(r'#walk\b','#foot',(SRC/'stroll.css').read_text('utf8'))
    syms = ''.join('<symbol id="i-'+k+'" viewBox="0 0 24 24">'+icons[k]+'</symbol>'
                   for k in ('expand','orbit'))
    return (template.replace('__STROLL__', css)
            .replace('__FOOT_SYMBOLS__', syms)
            .replace('__FOOT_HUD__', hud.replace('__OVERVIEW__',overview))
            .replace('__GROUND_DATA__', compact(data))
            .replace('__GROUND_GRID__', b64(packed)))


def build(beside=False):
    if not MODEL.is_file():
        raise FileNotFoundError('Download the public standard GLB to model/HZ2_Binjiang.glb or rebuild it first.')
    TMP.mkdir(exist_ok=True, parents=True)
    PAGE.parent.mkdir(exist_ok=True, parents=True)
    code = bundle()
    digest = sha(MODEL)
    packed = TMP/'stream.html'
    cache = TMP/'pack.json'
    key = sha(Path(__file__)) + ':' + digest
    status = json.loads(cache.read_bytes()) if cache.exists() else {}
    if not (packed.exists() and status.get('key') == key and status['data'] == sha(packed)):
        tmp = TMP/'stream.tmp'
        info = make_data(tmp, digest)
        assert digest == sha(MODEL)
        tmp.replace(packed)
        cache.write_bytes(compact(dict(key=key, data=sha(packed), nodes=info['trees'])).encode())
    icon = re.search('<symbol id="mark".+?</symbol>', (SRC/'preview.html').read_text('utf8')).group()
    from html import escape
    template = (SRC/'quickview.html').read_text('utf8').replace(
        '__NOTICE__', escape((MODULES/'three/LICENSE').read_text('utf8')))
    template = walking_ui(template, (SRC/'preview.html').read_text('utf8'))
    cover = (ROOT / 'assets/arrival.jpg').read_bytes()
    template = template.replace('__ARRIVAL__', base64.b64encode(cover).decode())
    if beside:
        for name in ('HZ2_Panorama.html','HZ2_Site.html'):
            if not (PAGE.parent/name).is_file():raise FileNotFoundError('Generate '+name+' before using --beside')
        for single, local in VIEW_LINKS:
            if single not in template:raise ValueError('Missing link ' + single)
            template = template.replace(single, local)
    else:
        template = field_links(template)
    approx = packed.stat().st_size + len(code.encode()) + len(template.encode()) + sum((ROOT/'assets/sky'/f'{k}.jpg').stat().st_size*4/3
                                                           for k in ('sky', 'gold'))
    template = template.replace('__SIZE__', str(round(approx / 1e6)))
    head, tail = template.replace('__STYLE__', (SRC/'quickview.css').read_text('utf8')).replace(
        '__MARK__', icon).replace('__LOCATIONS__', compact(landmarks())).replace('__CODE__', code).split('__BINARY__')
    temporary = PAGE.with_suffix('.html.tmp')
    with temporary.open('wb') as out:
        out.write(head.encode('utf8'))
        for k in ('sky', 'gold'):
            section(out, 'class="sky"', (ROOT/'assets/sky'/f'{k}.jpg').read_bytes())
        with packed.open('rb') as data:
            # Browser parsers can signal receipt before the final module executes.
            # Each chunk is a complete, self-delimiting inert script element.
            total, previous, received = packed.stat().st_size, 0, 0
            for row in data:
                out.write(row)
                received += len(row)
                portion = 48 * received // total
                if portion >= previous + 2:
                    assert row.rstrip().endswith(b'</script>')
                    message = f'<script>document.getElementById("progress").value={portion}</script>\n'
                    out.write(message.encode())
                    previous = portion
            assert received == total
        out.write(tail.encode('utf8'))
    assert temporary.stat().st_size < 95 * 2**20
    temporary.replace(PAGE)
    print(PAGE.name, PAGE.stat().st_size, sha(PAGE))


def verify(beside=False):
    """Optional end-to-end verification through a real offline browser and SwiftShader."""
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageStat
    errors, network = [], []
    screenshots = {}

    def record(message):
        if message.type == 'error':
            errors.append(message.text[:260])

    with sync_playwright() as pw:
        browsers = [Path(os.environ.get(var, '')) / filename for var, filename in (
            ('ProgramFiles(x86)', 'Microsoft/Edge/Application/msedge.exe'),
            ('ProgramFiles', 'Google/Chrome/Application/chrome.exe'))]
        binary = next((str(p) for p in browsers if p.is_file()), None)
        browser = pw.chromium.launch(executable_path=binary, headless=True, args=[
            '--disable-extensions', '--disable-background-networking', '--enable-webgl',
            '--renderer-process-limit=1', '--num-raster-threads=1',
            '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        ctx = browser.new_context(offline=True, viewport={'width': 1240, 'height': 776},
                                  device_scale_factor=1, reduced_motion='reduce', has_touch=True)
        p = ctx.new_page()
        p.set_default_timeout(150000)
        p.on('request', lambda req: network.append(req.url) if req.url.startswith('http') else None)
        p.on('pageerror', lambda e: errors.append(str(e)[:240]))
        p.on('console', record)
        routes = landmarks()['walk']
        def check_walk(key, dusk=False):
            link = p.locator('#walk')
            if not beside:
                assert not link.count() and not p.locator('#albumMore').count()
                return
            target = routes[key] + ('-dusk' if dusk else '')
            assert link.is_visible() and link.get_attribute('href') == (
                ('HZ2_Panorama.html#' if beside else 'https://loughshinny102.github.io/HZ2-Binjiang/walk/#') + target), key
            assert '360°' in link.get_attribute('aria-label')
        p.goto(PAGE.as_uri()+'?verify=1#site-grandstand', wait_until='load')
        p.locator('#world[data-ready]').wait_for(state='attached')
        world = p.locator('#world')
        state = world.evaluate('node=>({...node.dataset})')
        assert state.get('ready') == 'yes', errors
        assert int(state['plants']) > 0 and int(state['rendered']) >= int(state['triangles'])
        assert int(state['verified']) == p.locator('#spec').evaluate('node=>JSON.parse(node.textContent).batches.length')
        assert len(p.locator('#stops button').all()) == 8 and not p.locator('#loadScreen').is_visible()
        print('Model blocks checked independently in browser', state, flush=True)

        def snap(key, prefix=''):
            p.locator('#world[data-key="'+key+'"]').wait_for(state='attached')
            p.locator('#stops button').first.wait_for()
            bad = p.locator('#stops button,.actions,.brand,#rail,#dock').evaluate_all(
                'els=>els.filter(e=>{const r=e.getBoundingClientRect();return r.left<-.1||r.right>innerWidth+.1||r.top<0||r.bottom>innerHeight}).map(e=>e.id||e.className)')
            assert not bad, (key, p.viewport_size, bad)
            check_walk(key)
            target = TMP / (prefix+key+'.jpg')
            p.screenshot(path=str(target), type='jpeg', quality=92)
            with Image.open(target) as im:
                w, h = im.size
                stats = ImageStat.Stat(im.crop((w//5, h//5, 4*w//5, 4*h//5)).convert('L'))
                assert stats.stddev[0] > 12
                screenshots[target.name] = (w, h, round(stats.stddev[0], 2))
            print('Checked', target.name, flush=True)

        plans = []
        def check_plan(prefix=''):
            p.locator('#compass').click()
            p.wait_for_function("""()=>{const d=document.getElementById('world').dataset;
                if(d.key!=='north'||!d.north||d.projection!=='orthographic')return false;
                const info=JSON.parse(d.north);
                return info.screen[0]===innerWidth&&info.screen[1]===innerHeight}""")
            data = json.loads(world.get_attribute('data-north'))
            w,h = data['screen']
            frame = landmarks()
            sw,sh = frame['stops'][0][8][-2:]
            assert data['error']<.0001 and np.linalg.norm(np.asarray(data['eye'])-frame['planEye'])<1.e-5, data
            assert np.linalg.norm(np.asarray(data['span'])-[max(sw,sh*w/h),max(sw*h/w,sh)])<1.e-5,data
            plans.append(data)
            snap('north', prefix)
            print('Verified north plan centre and 18 projected points', data['error'], flush=True)

        from site_pose import VIEWS, pose
        from math import atan, degrees
        poses = {}
        reprojections = {}
        for name in ['grandstand', *[k for k in VIEWS if k != 'grandstand']]:
            key = 'site-' + name
            if name != 'grandstand':
                p.evaluate('key=>location.hash=key', key)
            p.locator('#world[data-key="'+key+'"]').wait_for(state='attached')
            p.wait_for_function("k=>document.getElementById('world').dataset.clipKey===k",arg=key)
            values = world.evaluate('node=>({...node.dataset})')
            expected = pose(name)
            (width, height), _, _, params = VIEWS[name]
            error = max(float(np.max(np.abs(np.array(json.loads(values[k])) - target))) for k, target in
                        [('eye', params[:3]), ('aim', expected['aim']), ('ray', expected['centre_ray'])])
            scale = max(1., min(1.45, expected['film']/(1240/776)))
            fov = degrees(2*atan(.5*width/expected['film']/params[6]*scale))
            assert error < 1e-6 and abs(float(values['fov']) - fov) < 1e-6, (name, error, values)
            assert p.locator('#field').get_attribute('href') == ('HZ2_Site.html#' if beside else 'https://loughshinny102.github.io/HZ2-Binjiang/field/#')+name
            check_walk(key)
            poses[name] = error
            # Test 49 rays including off-centre points. The rendered projection
            # must reproduce the calibrated camera across the whole film gate.
            enu = np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]],float)
            clip = np.asarray(json.loads(values['clip'])).reshape(4,4).T @ enu
            inv = np.linalg.inv(expected['clip_from_world'])
            frame = np.array([expected['film']/(1240/776),1])/scale
            deltas = []
            for i in np.linspace(-.95,.95,7):
                for j in np.linspace(-.95,.95,7):
                    projected = clip @ inv @ np.array([i,j,.996,1.])
                    deltas.append(float(np.linalg.norm((projected[:2]/projected[3]-[i,j]*frame)*[620,388])))
            reprojections[name] = max(deltas)
            assert reprojections[name]<.0001,(name,reprojections[name])
            if name in ('grandstand', 'poolvault', 'canopy', 'timing', 'westcourt', 'redbrick', 'courts'):
                snap(key)
            if name=='courts':
                # A principal point well above the middle of this frame
                # makes it an effective test of the copy-and-reopen path.
                p.locator('#share').click()
                shared = p.locator('#shareCode')
                code = shared.input_value()
                assert code.startswith('#v=') and len(code.split(','))==11
                shared.fill(code.rsplit(',',3)[0]+',1,0,0')
                p.locator('#go').click()
                assert p.locator('#hint').inner_text()=='请检查视角码'
                shared.fill(code)
                p.locator('#go').click()
                p.wait_for_function("()=>document.getElementById('world').dataset.clipKey==='free'")
                again = np.asarray(json.loads(world.get_attribute('data-clip'))).reshape(4,4).T @ enu
                assert np.max(np.abs(again-clip))<.0001
        print('Checked site angles', len(poses), 'maximum delta', max(poses.values()), 'reprojection_px', max(reprojections.values()), flush=True)
        p.locator('#p-pool').click()
        snap('pool')
        p.locator('#share').click()
        share = p.locator('#shareCode')
        code = share.input_value()
        assert code.startswith('#v=') and '/' not in code
        share.fill('#v=NaN')
        p.locator('#go').click()
        assert p.locator('#hint').inner_text() == '请检查视角码'
        share.fill(code)
        p.locator('#go').click()
        assert world.get_attribute('data-key') == 'free' and not p.locator('#linkBox').is_visible()
        p.locator('#layersBtn').click()
        p.locator('#roof').uncheck()
        p.keyboard.press('Escape')
        assert not p.locator('#options').is_visible() and not p.locator('#roof').is_checked()
        p.locator('#layersBtn').click()
        p.locator('#roof').check()
        p.keyboard.press('r')
        snap('all')
        check_plan()
        p.locator('#more').click()
        p.locator('#share').click()
        plan_code = share.input_value()
        assert plan_code.startswith('#o=') and '/' not in plan_code
        p.locator('#go').click()
        assert world.get_attribute('data-key')=='free' and not p.locator('#linkBox').is_visible()
        assert world.get_attribute('data-projection')=='orthographic'
        p.keyboard.press('r')
        p.locator('#world[data-projection="perspective"]').wait_for(state='attached')
        p.locator('#gold').click()
        assert p.locator('#gold').get_attribute('aria-pressed') == 'true'
        check_walk('all', True)
        p.locator('#day').click()
        p.mouse.move(600, 345)
        p.mouse.down()
        p.mouse.move(672, 354)
        p.mouse.up()
        assert world.get_attribute('data-key') == 'free'
        p.set_viewport_size({'width': 390, 'height': 844})
        p.locator('#p-all').tap()
        snap('all', 'mobile-')
        check_plan('mobile-')
        p.locator('#p-grandstand').tap()
        snap('grandstand', 'mobile-')
        p.locator('#help').tap()
        assert p.locator('#about').is_visible()
        assert 'OpenStreetMap' in p.locator('#about').inner_text()
        p.keyboard.press('Escape')
        p.set_viewport_size({'width': 844, 'height': 390})
        p.locator('#p-pool').tap()
        snap('pool', 'landscape-')
        ctx.close()
        browser.close()
    assert not network and not errors, (network, errors)
    report = dict(page_sha256=sha(PAGE), model_sha256=sha(MODEL), browser=state, screenshots=screenshots, site_poses=poses,
                  errors=errors, http=network, north=plans, site_reprojection_px=reprojections)
    (TMP/'checked.json').write_text(json.dumps(report, ensure_ascii=False, indent=1), 'utf8')
    print('Verified', PAGE.name, len(screenshots), 'views, no external requests')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--beside', action='store_true', help='Link to offline HZ2_Site and HZ2_Panorama beside this file.')
    parser.add_argument('--refresh-cover', action='store_true', help='Regenerate assets/arrival.jpg from renders/01_cover.png.')
    parser.add_argument('--refresh-ground', action='store_true', help='Regenerate the ground grid and north-up walking map from a source build.')
    args = parser.parse_args()
    if args.refresh_ground:
        refresh_ground()
    if args.refresh_cover:
        refresh_cover()
    build(args.beside)
    if args.check:
        verify(args.beside)
