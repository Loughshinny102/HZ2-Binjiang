# SPDX-License-Identifier: GPL-3.0-or-later
"""Review the published bibliography offline. No page cache or login is needed."""
from pathlib import Path
from urllib.parse import urlsplit
import json
R=Path(__file__).resolve().parents[1]/'references'

def valid(url):
    p=urlsplit(url)
    return p.scheme in ('http','https') and p.hostname and not p.username and not p.password

def index():
    db=json.loads((R/'school_sources.json').read_bytes())
    gallery=json.loads((R/'gallery.json').read_bytes())
    if not db or not valid(gallery['page']) or not all(valid(u)for u in db.values()):
        raise ValueError('Invalid bibliography')
    if not gallery['photos'] or not all(valid(row['url'])for row in gallery['photos'].values()):
        raise ValueError('Invalid gallery')
    return db,gallery

if __name__=='__main__':
    entries,gallery=index()
    print(len(entries),'source links and',len(gallery['photos']),'gallery references. No photos downloaded.')
    for key,url in entries.items():print(key,url)
