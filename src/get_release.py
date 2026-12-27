# SPDX-License-Identifier: GPL-3.0-or-later
"""Download a release or check it offline. Python 3.11+, standard library.

python -B src/get_release.py --list
python -B src/get_release.py viewer glb --to ~/HZ2
python -B src/get_release.py field --to ~/HZ2 --unpack
python -B src/get_release.py field --to ~/HZ2 --offline

Only explicit, named selections are downloaded. Where available, a full set is five ZIPs
whose members have a shared SHA-256 inventory. No code is launched. Pass
--offline only with a trusted local copy of SHA256SUMS.txt.
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime
import hashlib
import http.client
import io
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

REPO = 'https://github.com/Loughshinny102/HZ2-Binjiang'
DEFAULT = 'v1.0.0'
FILES = {
    'viewer': 'HZ2_Explore.html', 'guide': 'HZ2_Guide.pdf',
    'blend': 'HZ2_Binjiang.blend', 'glb': 'HZ2_Binjiang.glb',
    'open-blend': 'HZ2_Binjiang_OFL.blend', 'open-glb': 'HZ2_Binjiang_OFL.glb',
    'field': 'HZ2_Field_4K.zip', 'report': 'HZ2_Verification.json',
    'tour': 'HZ2_01_Tour.zip', 'campus': 'HZ2_02_Campus.zip',
    'studies': 'HZ2_03_Studies.zip', 'panoramas': 'HZ2_04_Panoramas.zip',
    'project': 'HZ2_05_Project.zip',
}
FULL = ('tour', 'campus', 'studies', 'panoramas', 'project')
LIMIT = 2**31 - 1
MB = 1024 * 1024
HOSTS = {'github.com', 'release-assets.githubusercontent.com', 'objects.githubusercontent.com',
         'github-production-release-asset-2e65be.s3.amazonaws.com'}
SUMS = 'SHA256SUMS.txt'


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    with path.open('rb') as fp:
        return hashlib.file_digest(fp, 'sha256').hexdigest()


def trusted(url):
    u = urllib.parse.urlsplit(url)
    return u.scheme == 'https' and u.netloc in HOSTS


class GitHubRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        require(trusted(newurl), 'Unexpected release host')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def receive(tag, name, output, cap):
    require(re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+', tag), 'Expected vN.N.N')
    require(name == SUMS or name in FILES.values(), 'Unknown asset')
    url = f'{REPO}/releases/download/{tag}/{name}'
    op = urllib.request.build_opener(GitHubRedirects())
    # Retry transient failures within this run. Request the original GitHub
    # URL on every attempt so redirect URLs can expire during a long transfer.
    size = 0
    for attempt in range(5):
        start = output.tell()
        headers = {'User-Agent': 'HZ2-Binjiang-Reader/1', 'Accept-Encoding': 'identity'}
        if start:
            headers['Range'] = f'bytes={start}-'
        try:
            with op.open(urllib.request.Request(url, headers=headers), timeout=150) as stream:
                require(trusted(stream.url) and stream.status in (200, 206), 'Unexpected download response')
                require(stream.headers.get('Content-Encoding', 'identity') == 'identity', 'Encoded response')
                length = int(stream.headers.get('Content-Length', 0))
                require(0 <= length <= cap, 'Asset exceeds download limit')
                if stream.status == 206:
                    m = re.fullmatch(r'bytes ([0-9]+)-([0-9]+)/([0-9]+)', stream.headers.get('Content-Range',''))
                    require(start and m, 'Missing or unexpected range')
                    first, last, whole = map(int, m.groups())
                    require(first == start <= last < whole <= cap and (not size or whole == size)
                            and (not length or last - first + 1 == length), 'Inconsistent partial response')
                    size, end = whole, last + 1
                else:
                    # Some proxies ignore Range. A 200 contains a new complete
                    # file and must never be appended to previously received data.
                    if start:
                        output.seek(0)
                        output.truncate()
                    size = end = length
                while data := stream.read(MB):
                    total = output.tell() + len(data)
                    require(total <= (end or cap), 'Unexpected download size')
                    output.write(data)
                    if total // (128 * MB) != (total - len(data)) // (128 * MB):
                        print(f'  {name}  {total / MB:.0f} MiB', flush=True)
                if output.tell() and (not size or output.tell() == size):
                    return
        except urllib.error.HTTPError as err:
            err.close()
            if err.code not in (408, 429, 500, 502, 503, 504) or attempt == 4:
                raise
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, ConnectionError):
            if attempt == 4:
                raise ValueError('Interrupted download ' + name) from None
        if attempt < 4:
            print(f'Retrying {name} at {output.tell() / MB:.1f} MiB', flush=True)
            time.sleep(2 ** attempt)
    raise ValueError('Incomplete file ' + name)


def safe(name):
    # Accept only portable, relative archive paths. No links, streams,
    # control characters, drive-relative paths or Windows device names.
    parts = name.split('/')
    invalid = re.compile(r'[:<>*?|"\x00-\x1f\\]')
    reserved = re.compile(r'(?i)^(?:con|prn|aux|nul|clock\$|com[0-9¹²³]|lpt[0-9¹²³])(?:\..*)?$')
    require(all(p and len(p) <= 255 and p[-1] not in '. ' and not invalid.search(p)
                and not reserved.fullmatch(p) for p in parts), 'Invalid member path')
    return name


def parse_sums(raw):
    rows = {}
    for line in raw.decode('utf-8-sig').splitlines():
        match = re.fullmatch(r'([a-f0-9]{64})  (.+)', line)
        require(match, 'Invalid SHA-256 list')
        h, name = match.groups()
        require(safe(name) not in rows, 'Duplicate checksum')
        rows[name] = (None, h)
    require(rows, 'Empty checksum list')
    return rows


def check_path(path):
    require(not path.is_symlink() and (not path.exists() or path.is_file()), 'Expected ordinary file ' + str(path))


def get_sums(folder, tag, offline, keep):
    dst = folder / SUMS
    check_path(dst)
    if offline:
        require(dst.is_file() and dst.stat().st_size <= MB, 'Missing or invalid ' + SUMS)
        data = dst.read_bytes()
    else:
        fp = io.BytesIO()
        receive(tag, SUMS, fp, MB)
        data = fp.getvalue()
    found = parse_sums(data)
    require(all(n in FILES.values() for n in found), 'This reader does not know every file in the release')
    if keep and not offline:
        if dst.exists():
            require(dst.stat().st_size <= MB and dst.read_bytes() == data, 'Use a separate directory for each version')
        else:
            with dst.open('xb') as fp:
                fp.write(data)
    return found


def get_asset(folder, tag, name, expected, offline):
    dst = folder / name
    check_path(dst)
    if dst.exists():
        require(dst.stat().st_size <= LIMIT and digest(dst) == expected, 'Existing file differs, left untouched ' + name)
        print('Checked', name, flush=True)
        return
    require(not offline, 'Missing file ' + name)
    print('Downloading', name, flush=True)
    with tempfile.TemporaryDirectory(dir=folder, prefix='.hz2-') as td:
        tmp = Path(td) / name
        with tmp.open('xb') as fp:
            receive(tag, name, fp, LIMIT)
        require(digest(tmp) == expected, 'SHA-256 mismatch ' + name)
        # Publish exclusively. If hard links are unavailable copy to an
        # exclusively created file and verify the destination again.
        try:
            os.link(tmp, dst)
        except FileExistsError:
            raise
        except OSError:
            with tmp.open('rb') as fp, dst.open('xb') as out:
                shutil.copyfileobj(fp, out, MB)
            require(digest(dst) == expected, 'Write failed ' + name)
    print('Verified', name, flush=True)


def inventory(raw):
    rows = {}
    source = csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''))
    require(next(source, None) == ['任务', '相对路径', '字节数', 'SHA-256'], 'Invalid inventory header')
    for _, name, size, h in source:
        require(safe(name) not in rows and 0 < int(size) <= LIMIT
                and re.fullmatch(r'[a-f0-9]{64}', h), 'Invalid inventory record')
        rows[name] = (int(size), h)
    require(rows, 'Empty inventory')
    return rows


def unpack(folder, field=False):
    top, index = ('HZ2_Field_4K', SUMS) if field else ('HZ2_Binjiang', '文件清单.csv')
    zips = [folder / FILES[k] for k in (('field',) if field else FULL)]
    dest = folder / top
    require(not dest.exists() and not dest.is_symlink(), 'Existing folder left untouched ' + str(dest))
    names, total, raw = set(), 0, None
    # Validate the entire member set before writing anything.
    for part in zips:
        with zipfile.ZipFile(part) as z:
            for q in z.infolist():
                kind = stat.S_IFMT(q.external_attr >> 16)
                require(not q.is_dir() and not q.flag_bits & 1 and kind in (0, stat.S_IFREG), 'Expected ordinary ZIP file')
                key = q.orig_filename
                require(key == q.filename and safe(key).startswith(top + '/'), 'Unexpected ZIP prefix')
                rel = key[len(top)+1:]
                require(rel not in names and 0 < q.file_size <= LIMIT, 'Duplicate or invalid ZIP member')
                names.add(rel)
                total += q.file_size
                require(len(names) <= 10_000 and total <= 16 * 1024**3, 'Unexpected archive size')
                if rel == index:
                    require(q.file_size <= 4 * MB, 'Oversize inventory')
                    raw = z.read(q)
    require(raw is not None and len(names) == len({f.casefold() for f in names}), 'Missing inventory or ambiguous paths')
    rows = parse_sums(raw) if field else inventory(raw)
    require(index not in rows and set(rows) == names - {index}, 'The ZIPs do not match the inventory')
    rows[index] = (len(raw), hashlib.sha256(raw).hexdigest())
    require(shutil.disk_usage(folder).free >= total + 256 * MB, f'Need {total / MB:.0f} MiB plus 256 MiB')
    with tempfile.TemporaryDirectory(dir=folder, prefix='.hz2-unpack-') as td:
        root = Path(td) / top
        for part in zips:
            with zipfile.ZipFile(part) as z:
                for q in z.infolist():
                    rel = q.filename[len(top)+1:]
                    size, h = rows[rel]
                    require(size is None or size == q.file_size, 'Wrong entry size ' + rel)
                    out = root / rel
                    require(out.resolve().is_relative_to(root), 'Invalid destination')
                    out.parent.mkdir(exist_ok=True, parents=True)
                    with z.open(q) as src, out.open('xb') as dst:
                        shutil.copyfileobj(src, dst, MB)
                    require(out.stat().st_size == q.file_size and digest(out) == h, 'Corrupt file ' + rel)
                    # The release stores one time for the checked master and its renders.
                    # Extracting the model last must not invalidate every still image.
                    if not field:
                        stamp = datetime(*q.date_time).timestamp()
                        os.utime(out, (stamp, stamp))
            print('Verified archive members', part.name, flush=True)
        require(not dest.exists() and not dest.is_symlink(), 'Destination exists')
        root.rename(dest)
    print(f'Checked {len(names)} files in {dest}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('names', nargs='*', metavar='SELECTION', help='full, ' + ', '.join(FILES))
    ap.add_argument('--list', action='store_true', help='Show available assets without downloading them')
    ap.add_argument('--version', default=DEFAULT, help='Release tag, for example v1.0.0')
    ap.add_argument('--to', type=Path, help='Folder for one release, defaults to HZ2-<tag>')
    ap.add_argument('--offline', action='store_true', help='Use local ZIPs and the trusted local SHA256SUMS.txt')
    ap.add_argument('--unpack', action='store_true', help='Verify and unpack full and/or field into a new folder')
    args = ap.parse_args()
    if not args.list and not args.names:
        ap.print_help()
        return
    if not re.fullmatch(r'v[0-9]+\.[0-9]+\.[0-9]+', args.version):
        ap.error('Expected --version vN.N.N')
    if args.list and args.names:
        ap.error('Use --list separately from selections')
    ids = list(dict.fromkeys(item for key in args.names for item in (FULL if key == 'full' else (key,))))
    if set(ids) - FILES.keys():
        ap.error('Unknown selection. Run with --help to see all names.')
    full = set(FULL) <= set(ids)
    if args.unpack and not (full or 'field' in ids):
        ap.error('--unpack needs full or field')
    folder = (args.to or Path('HZ2-' + args.version)).expanduser().resolve()
    if not args.list and not args.offline:
        folder.mkdir(exist_ok=True, parents=True)
    sums = get_sums(folder, args.version, args.offline, bool(ids))
    if args.list:
        for k, filename in FILES.items():
            if filename in sums:
                print(f'{k:13} {filename}')
        if all(FILES[k] in sums for k in FULL):
            print('full          ' + ' + '.join(FULL))
        return
    for key in ids:
        require(FILES[key] in sums, 'Selection not available in this release ' + key)
    for key in ids:
        name = FILES[key]
        get_asset(folder, args.version, name, sums[name][1], args.offline)
    if args.unpack and full:
        unpack(folder)
    if args.unpack and 'field' in ids:
        unpack(folder, field=True)


if __name__ == '__main__':
    try:
        main()
    except urllib.error.HTTPError as e:
        sys.exit('GitHub returned HTTP ' + str(e.code))
    except urllib.error.URLError as e:
        sys.exit('Network issue ' + str(e.reason))
    except (OSError, ValueError, csv.Error, zipfile.BadZipFile) as e:
        sys.exit(str(e))
