# SPDX-License-Identifier: GPL-3.0-or-later
"""Optional public-file helpers. Importing this module makes no requests.

The standard build reads the inputs supplied in the repository and never needs
this module. Existing downloads are reused. The caller supplies public URLs,
local target names and any provider-specific checksums.
"""
import concurrent.futures as cf
import hashlib
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from time import sleep
from urllib.parse import urljoin, urlsplit

from bs4 import BeautifulSoup
import requests

ROOT = Path(__file__).resolve().parents[1]
A, R, W = (ROOT / name for name in ('assets', 'references', 'work'))
__all__ = ['A', 'R', 'W', 'cf', 'hashlib', 'json', 'sys', 'BeautifulSoup',
           'urljoin', 'fetch', 'pool']
AGENT = 'HZ2-Binjiang/1.0 (https://github.com/Loughshinny102/HZ2-Binjiang; campus model)'


def fetch(path, url, tries=3, headers=None, timeout=60):
    """Cache one public file. Do not promote an interrupted transfer."""
    target = Path(path).resolve()
    if not any(target.is_relative_to(folder) for folder in (A, R, W)):
        raise ValueError('Choose a target under assets, references or work.')
    if target.is_file() and target.stat().st_size:
        return target
    src = urlsplit(url)
    if src.scheme not in ('http', 'https') or not src.hostname or src.username is not None:
        raise ValueError('Expected a public HTTP(S) URL without credentials.')
    if tries < 1:
        raise ValueError('tries must be positive')
    target.parent.mkdir(parents=True, exist_ok=True)
    with requests.Session() as session:
        session.trust_env = False  # Do not read stored authentication.
        session.headers.update({'User-Agent': AGENT})
        for i in range(tries):
            temp = None
            try:
                with session.get(url, headers=headers, stream=True, timeout=timeout) as response:
                    response.raise_for_status()
                    if response.status_code != 200:
                        raise ValueError(f'Expected a full response for {target.name}')
                    with NamedTemporaryFile(dir=target.parent, delete=False) as fp:
                        temp = Path(fp.name)
                        for block in response.iter_content(1024 * 256):
                            fp.write(block)
                        if not fp.tell():
                            raise ValueError(f'Empty response for {target.name}')
                temp.replace(target)
                return target
            except requests.RequestException as exc:
                status = exc.response.status_code if exc.response is not None else None
                if i + 1 >= tries or (status and status < 500 and status not in (408, 429)):
                    raise
                sleep(2 ** i)
            finally:
                if temp is not None:
                    temp.unlink(missing_ok=True)


def pool(records, workers=4):
    """Fetch (target, url[, tries]) rows, keeping the caller's order."""
    jobs = list(records)
    if any(urlsplit(job[1]).hostname == 'api.polyhaven.com' for job in jobs):
        print('Powered by Poly Haven — https://polyhaven.com/')
    with cf.ThreadPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(lambda row: fetch(*row), jobs))
