# SPDX-License-Identifier: GPL-3.0-or-later
"""Build or verify five independently readable ZIPs from a reviewed inventory.

Python 3.11+, no packages, no uploading. Use in a clean public build.
First prepare 文件清单.csv with python -B src/package.py --inventory.
Then run python -B src/release_parts.py --to ../exports to make the archives.
All ZIPs use the same top directory, with no duplicate members. Extract into
the same parent to restore the full publication. The GitHub Pages files are
for serving over HTTP. The offline bundle is opened via 打开校园.html.
"""
from pathlib import Path
from collections import defaultdict
import argparse
import hashlib
import json
import re
import shutil
import tempfile
import zipfile

from get_release import FULL, FILES, LIMIT, MB, safe

ROOT = Path(__file__).resolve().parents[1]
CREDIT = (
    'HZ2-Binjiang contributors. Independent exterior study, Hangzhou No. 2 High School. '
    'Original model and images: CC BY 4.0. Code: GPL-3.0-or-later except check_pdf.py '
    '(AGPL-3.0-or-later). OpenFreeMap, OpenMapTiles, OpenStreetMap contributors & '
    'Overture Maps Foundation: ODbL 1.0. Poly Haven and gate photograph by Huandy618: CC0. '
    'Separate rights in signs, artworks and calligraphy. See all credits and terms at '
    'https://github.com/Loughshinny102/HZ2-Binjiang/blob/main/LICENSES.md . '
    'Extract all five ZIP files to the same parent for offline navigation.'
).encode('ascii')
# Fixed publication epoch for reproducible archives, independent of local file times.
ZIP_EPOCH = (2026, 12, 26, 12, 0, 0)
STORED = {'.jpg', '.png', '.webp', '.blend', '.exr', '.npz', '.pdf'}


def check(value, message):
    if not value:
        raise ValueError(str(message))


def hosted_files(directory):
    """Enumerate only expected published assets, never arbitrary files from docs/."""
    paths = []
    if (directory / 'docs/album/index.html').is_file():
        from shotbook import catalog
        views = [row['section'] + '-' + row['key'] for path, row in catalog().items() if path.startswith('renders/')]
        check(len(set(views)) == 120 and all(re.fullmatch('[a-z0-9_-]+', v) for v in views), 'Album keys')
        paths.append('docs/album/index.html')
        paths.extend(f'docs/album/{part}/{v}.webp' for part in ('thumb', 'full') for v in views)
    if (directory / 'docs/walk/index.html').is_file():
        shots = json.loads((directory / 'assets/panorama.json').read_bytes())
        keys = [s['key'] for s in shots]
        check(len(set(keys)) == 26 and all(re.fullmatch('[a-z0-9_]+', k) for k in keys), 'Station keys')
        paths += ['docs/walk/index.html', 'docs/walk/map.webp']
        paths.extend(f'docs/walk/{part}/{time}-{s}.webp'
                     for part in ('thumb', 'base', 'full') for time in ('day', 'dusk') for s in keys)
    return paths


def category(name):
    path = safe(name)
    top = path.split('/')[0]
    if top == 'renders':
        if path.startswith(('renders/overcast/', 'renders/site/')):
            return 'tour'
        if path.startswith(('renders/large/', 'renders/seasons/', 'renders/studies/', 'renders/visions/')):
            return 'studies'
        return 'campus'
    if top == 'panoramas':
        return 'panoramas'
    if path in ('evidence/open-model.json', 'evidence/august-sightline.json'):
        return 'project'
    if top in ('drawings', 'preview', 'output', 'evidence') or path in ('打开校园.html', '文件清单.csv'):
        return 'tour'
    return 'project'


def subdivision(sums):
    batches = defaultdict(dict)
    for name, item in sorted(sums.items()):
        batches[category(name)][name] = item
    check(set(batches) == set(FULL), 'Missing groups')
    check(len(batches['campus']) == 63 and len(batches['studies']) == 43, 'Image counts')
    check(sum(p.startswith('renders/') for p in batches['tour']) == 14, 'Field count')
    check(len(batches['panoramas']) == 52, 'Panorama count')
    return batches


def write_archive(target, top, files):
    with zipfile.ZipFile(target, 'x', allowZip64=False) as z:
        z.comment = CREDIT
        for name, (size, expected) in files.items():
            src = ROOT / name
            check(src.is_file() and not src.is_symlink() and src.resolve().is_relative_to(ROOT), name)
            check(src.stat().st_size == size, name)
            item = zipfile.ZipInfo(top + '/' + name, date_time=ZIP_EPOCH)
            item.external_attr = 0o100644 << 16
            item.create_system = 3
            item.file_size = size
            item.compress_type = zipfile.ZIP_STORED if src.suffix.lower() in STORED else zipfile.ZIP_DEFLATED
            h = hashlib.sha256()
            with src.open('rb') as fp, z.open(item, 'w') as out:
                while part := fp.read(MB):
                    out.write(part)
                    h.update(part)
            check(h.hexdigest() == expected, 'Source differs from inventory ' + name)


def verify_archive(target, top, files):
    check(not target.is_symlink() and 0 < target.stat().st_size <= LIMIT, target)
    with zipfile.ZipFile(target) as z:
        check(z.comment == CREDIT, 'Credit notice')
        check(z.namelist() == [top + '/' + n for n in files], 'Different entries in ' + target.name)
        for name, (size, expected) in files.items():
            item = z.getinfo(top + '/' + name)
            check(item.file_size == size and not item.flag_bits & 1, name)
            with z.open(item) as fp:
                check(hashlib.file_digest(fp, 'sha256').hexdigest() == expected, 'ZIP checksum ' + name)


def process(folder, verify=False, replace=False):
    import package
    check(ROOT == package.ROOT, 'Ambiguous package.py location')
    manifest = ROOT / package.MANIFEST
    entries = package.read_manifest(manifest.read_bytes())
    check(set(entries) == set(package.listing()), 'Regenerate the inventory for this copy')
    entries[package.MANIFEST] = (manifest.stat().st_size, package.digest(manifest))
    batches = subdivision(entries)
    folder.mkdir(parents=True, exist_ok=True)
    for k in FULL:
        target = folder / FILES[k]
        check(not target.is_symlink() and (not target.exists() or target.is_file()), target.name)
        check(verify or replace or not target.exists(), 'Existing archive ' + target.name)
    if not verify:
        check(shutil.disk_usage(folder).free > sum(v[0] for v in entries.values()) + 256 * MB, 'Insufficient free space')
    result = {}
    # Verify every member of the complete set before updating existing files.
    with tempfile.TemporaryDirectory(dir=folder, prefix='.hz2-parts-') as td:
        for k in FULL:
            path = (folder if verify else Path(td)) / FILES[k]
            group = batches[k]
            if not verify:
                write_archive(path, package.TOP, group)
            verify_archive(path, package.TOP, group)
            result[path.name] = dict(files=len(group), bytes=path.stat().st_size, sha256=package.digest(path))
            print('Checked', path.name, result[path.name], flush=True)
        if not verify:
            for k in FULL:
                (Path(td) / FILES[k]).replace(folder / FILES[k])
    print('Verified', len(entries), 'members in', len(FULL), 'non-overlapping archives.')
    return result


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--to', type=Path, required=True)
    choice = p.add_mutually_exclusive_group()
    choice.add_argument('--verify', action='store_true')
    choice.add_argument('--replace', action='store_true')
    opt = p.parse_args()
    process(opt.to.expanduser().resolve(), verify=opt.verify, replace=opt.replace)
