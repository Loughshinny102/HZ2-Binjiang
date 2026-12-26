# SPDX-License-Identifier: GPL-3.0-or-later
"""Build a single offline campus explorer from the public GLB.

Run python -B src/rebuild.py webdeps once for Three.js and esbuild, place
the release GLB in model/, and call python -B src/quickview.py.
No Cycles images, Blender installation, browser cache or source photos required.
Use --check for optional Chromium software-rendering and offline interaction tests.
"""
from pathlib import Path
import argparse, base64, gzip, hashlib, json, os, re, shutil, struct, subprocess, sys, zlib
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
                info['batches'].append([i, prim['material'], specs])
                info['triangles'] += len(indices)//3
                info['rendered'] += copies*len(indices)//3
                info['vertices'] += len(blocks[0])
            print('Mesh', i+1, '/', len(instances), 'MiB', round(file.tell()/2**20, 2), flush=True)
        file.write(b'<script id="spec" type="application/json">')
        file.write(compact(info).encode())
        file.write(b'</script>\n')
    return info
