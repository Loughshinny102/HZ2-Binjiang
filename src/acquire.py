# SPDX-License-Identifier: GPL-3.0-or-later
"""Verify the supplied Poly Haven CC0 assets without a network connection.

--restore-missing is optional. Fetch only absent assets from the fixed public
asset URLs already in the manifest. Never replace a different local file.
The live Poly Haven metadata API is not needed.
"""
from pathlib import Path
import argparse,hashlib,json
from urllib.parse import urlsplit
import tempfile
from research import A,W,fetch

def valid(path,meta):
    if not path.is_file()or path.stat().st_size!=meta['size']:return False
    with path.open('rb')as f:return hashlib.file_digest(f,'md5').hexdigest()==meta['md5']

def verify(restore=False):
    meta=json.loads((A/'polyhaven.json').read_bytes())
    paths={}
    for name,record in meta.items():
        dest=(A/name).resolve()
        u=urlsplit(record['url'])
        if (not dest.is_relative_to(A)or dest in paths or u.scheme!='https' or u.hostname!='dl.polyhaven.org'
            or not u.path.startswith('/file/ph-assets/')or u.username or u.password):
            raise ValueError('Unexpected manifest entry: '+name)
        paths[dest]=record
    for dest,record in paths.items():
        if not dest.exists()and restore:
            W.mkdir(exist_ok=True,parents=True)
            with tempfile.TemporaryDirectory(prefix='cc0-',dir=W)as td:
                data=fetch(Path(td)/dest.name,record['url'],tries=3,timeout=160)
                if not valid(data,record):raise IOError('Digest mismatch: '+dest.name)
                dest.parent.mkdir(exist_ok=True,parents=True)
                if not dest.exists():data.replace(dest)
        if not valid(dest,record):
            raise IOError('Missing or changed asset: '+dest.name)
    print('Checked',len(paths),'Poly Haven assets by size and upstream digest.')
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--restore-missing',action='store_true')
    verify(parser.parse_args().restore_missing)
