# SPDX-License-Identifier: GPL-3.0-or-later
"""Filter school gallery citations offline. Example: python src/gallery.py 球场"""
import sys
from school_refs import index

if __name__=='__main__':
    sources,gallery=index()
    print(gallery['page'])
    terms=sys.argv[1:]
    for key,row in gallery['photos'].items():
        if all(t.casefold() in (key+' '+row['caption']).casefold()for t in terms):
            print(key,row['caption'],row['url'])
