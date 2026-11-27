#!/usr/bin/env python3
"""Download product photos and brand logos from bsc-curacao.com and write small WebP files into img/.
Needs Pillow. Usage: python3 tools/fetch_assets.py"""
import json, os, re, io, sys, urllib.parse, urllib.request, concurrent.futures as cf
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://bsc-curacao.com/assets/'
raw = json.load(open(os.path.join(ROOT, 'tools/catalog.raw.json')))
files = sorted({x['image'] for a in raw.values() for x in a if not x['image'].startswith('No_Image')})

def get(name):
    req = urllib.request.Request(BASE + urllib.parse.quote(name), headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(req, timeout=30).read()

def clean(name):
    stem, ext = os.path.splitext(name)
    stem = re.sub(r'-[A-Za-z0-9_-]{8}$', '', stem)
    return re.sub(r'[^A-Za-z0-9._-]+', '-', stem).lower()

def save(data, out, maxdim, q=80):
    im = Image.open(io.BytesIO(data)).convert('RGBA')
    bbox = im.getchannel('A').getbbox()
    if bbox: im = im.crop(bbox)
    im.thumbnail((maxdim, maxdim), Image.LANCZOS)
    im.save(out, 'WEBP', quality=q, method=6)
    return im.size

os.makedirs(os.path.join(ROOT, 'img/p'), exist_ok=True)
os.makedirs(os.path.join(ROOT, 'img/brands'), exist_ok=True)
names = {}
for f in files:
    n = clean(f)
    assert n not in names.values(), n
    names[f] = n
manifest = {}
def job(f):
    out = names[f] + '.webp'
    w, h = save(get(f), os.path.join(ROOT, 'img/p', out), 560)
    return f, {'file': out, 'w': w, 'h': h}
with cf.ThreadPoolExecutor(8) as ex:
    for f, v in ex.map(job, files): manifest[f] = v
json.dump(manifest, open(os.path.join(ROOT, 'data/images.json'), 'w'), indent=1)

# brand logos (names come from the Curacao About chunk) and the BSC mark
logos = {'duracell': 'duracell-logo-CsBLwmqL.png', 'varta': 'Varta-C0hCJina.png', 'vmf': 'VMF-DPmaspmr.png',
         'noco': 'no.co_brand_logos_lithium-batteries-DxYjAKJe.png'}
for k, f in logos.items():
    save(get(f), os.path.join(ROOT, 'img/brands', k + '.webp'), 520, 85)
open(os.path.join(ROOT, 'img/brands/brand-179240.svg'), 'wb').write(get('179240-DM0nECPm.svg'))
src = open(os.path.join(ROOT, 'audit/source/About-CGnTosrC.js')).read()
import base64
m = re.search(r'data:image/png;base64,([A-Za-z0-9+/=]+)', src)
save(base64.b64decode(m.group(1)), os.path.join(ROOT, 'img/brands/inline.webp'), 520, 85)
mark = get('BSC-50gUF3MO.png')
save(mark, os.path.join(ROOT, 'img/bsc-mark.webp'), 240, 85)
im = Image.open(io.BytesIO(mark)).convert('RGBA'); im.thumbnail((64, 64)); im.save(os.path.join(ROOT, 'img/favicon.png'))
print(len(manifest), 'product images written')
