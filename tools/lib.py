"""Shared helpers for build.py: catalogue cleaning, layout pieces."""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

SITE = 'Battery Solutions Bonaire'
FB = 'https://www.facebook.com/battsolutionsbonaire'
ADDRESS = 'Kaya Rotterdam 22, Kralendijk, Bonaire'
MAPS = 'https://www.google.com/maps/search/?api=1&query=' + 'Kaya+Rotterdam+22+Kralendijk'
PHONE = '+599 701 5759'
TEL = 'tel:+5997015759'
WA = 'https://wa.me/5997015759'
EMAIL = 'info@bsc-bonaire.com'
PROOF = '92% recommend on Facebook (10 reviews)'

NAV = [
    ('batteries/index.html', 'Batteries'),
    ('battery-finder.html', 'Battery finder'),
    ('services.html', 'Services'),
    ('brands.html', 'Brands'),
    ('faq.html', 'FAQ'),
    ('about.html', 'About'),
    ('contact.html', 'Contact'),
]

# category key in the Curacao catalogue -> page
CATS = [
    dict(key='automotive', slug='car-and-truck', name='Car and truck', h1='The right car or truck battery for your engine.',
         title='Car and Truck Batteries Bonaire | Start-Stop AGM, EFB, Varta, VMF',
         desc='Car and truck batteries on Bonaire: start-stop AGM and EFB, standard Varta and VMF, and Truckline for commercial vehicles. Tested free.',
         blurb='Standard, start-stop AGM and EFB, and truck batteries. Varta, VMF and Optima.',
         lede='Start-stop AGM and EFB, standard batteries, and heavy duty Truckline for vans and trucks. Not sure which? Use the finder or bring the old one in.',
         hero=['autovarta_a5', 'agm595850', 'efb568730'],
         notes=[('Start-stop cars need AGM or EFB.', 'Start-stop batteries handle frequent charging and discharging. Normal batteries do not.'),
                ('Typical life is 3 to 5 years.', 'AGM batteries may last 5 to 7 years. Climate, driving habits and maintenance all matter.'),
                ('CCA is starting strength.', 'Cold Cranking Amps show how well the battery starts the engine. Match or beat what your car asks for.')]),
    dict(key='marine', slug='marine', name='Boat and marine', h1='Boat batteries that start the engine and run the lights.',
         title='Marine and Boat Batteries Bonaire | Optima, VMF Sportline, Odyssey, Dynac',
         desc='Boat batteries on Bonaire: Optima Blue Top, Odyssey AGM, VMF Sportline and Dynac semi traction. Starting, deep cycle and dual purpose.',
         blurb='Optima Blue Top, Odyssey, VMF Sportline and Dynac for starting and house loads.',
         lede='Starting, deep cycle and dual purpose batteries for boats. Tell us the engine and what runs on board, and we match it.',
         hero=['btdc4.2', 'vmf225m', 'dynac31'],
         notes=[('Starting batteries crank the engine.', 'Deep cycle batteries are built for cyclic deep discharge, like fridges and electronics.'),
                ('Dual purpose does both.', 'Look for Sportline and semi traction models if one battery has to do both jobs.')]),
    dict(key='deepCycle', slug='deep-cycle-solar', name='Deep cycle and solar storage', h1='Deep cycle batteries for solar storage and off-grid power.',
         title='Deep Cycle and Solar Storage Batteries Bonaire | VMF, Ecobat, Optima, Rolls',
         desc='Sealed deep cycle batteries on Bonaire for solar, RV and renewable storage, from 1.3Ah to 280Ah. VMF, Ecobat, Optima, Rolls, Trojan.',
         blurb='Sealed deep cycle batteries from 1.3Ah to 280Ah. VMF, Ecobat, Optima, Rolls, Trojan.',
         lede='Sealed AGM deep cycle batteries for solar, RV and renewable storage, from small 6V units to 280Ah. Pair them with PV cable from the cables page.',
         hero=['dc280-12', 'edc12-110', 'dc104-12'],
         notes=[('Built for deep discharge.', 'VMF deep cycle batteries are made for cyclic deep discharge, with extra robust materials and fleece technology.'),
                ('Size by Ah.', 'Capacity in amp hours tells you how much energy the battery stores. Ask us to size it with you.')]),
    dict(key='motorcycle', slug='motorcycle-scooter', name='Scooter and motorcycle', h1='Scooter and motorcycle batteries, matched by code.',
         title='Motorcycle and Scooter Batteries Bonaire | VMF, Varta, LP, NOCO Lithium',
         desc='Motorcycle and scooter batteries on Bonaire, matched by code (YTX7A-BS and friends). AGM and lithium from VMF, Varta, LP and NOCO.',
         blurb='AGM and lithium batteries by code, like YTX7A-BS. VMF, Varta, LP and NOCO.',
         lede='Find your battery by the code printed on the old one, like YTX7A-BS. AGM batteries resist vibration and need no maintenance.',
         hero=['vmf-ytx9-bs', 'vmf-ytx7a-bs', 'lp-lt7b-4'],
         notes=[('Look for the code.', 'Most scooter and motorcycle batteries carry a code like YTX7A-BS. Bring the old one if it is unreadable.'),
                ('AGM resists vibration.', 'Maintenance-free AGM suits bikes that rattle over rough roads.')]),
    dict(key='chargers', slug='chargers-jump-starters', name='Chargers and jump starters', h1='Chargers and jump starters that keep you moving.',
         title='Battery Chargers and Jump Starters Bonaire | NOCO Boost, Genius, Ecobat',
         desc='NOCO Boost jump starters, Genius and onboard chargers, Ecobat workshop chargers on Bonaire. Keep every battery topped up and ready.',
         blurb='NOCO Boost jump starters, Genius and onboard chargers, Ecobat chargers.',
         lede='Jump starters for the road, onboard chargers for the boat, and chargers that keep spare batteries ready.',
         hero=['gbx155', 'genius2', 'gen5x2'],
         notes=[('Jump starters get you going.', 'NOCO Boost units start a flat 12V battery without a second car.'),
                ('Onboard chargers stay with the boat.', 'Install a NOCO Genius or GEN bank charger and the battery is topped up when you return.')]),
    dict(key='household', slug='household', name='Household AA and AAA', h1='Chargers and power for everything around the house.',
         title='Household Batteries and AA AAA Chargers Bonaire | Duracell, Varta',
         desc='Duracell and Varta AA and AAA chargers and a Duracell power bank, on Bonaire. Rechargeable power for the home.',
         blurb='Duracell and Varta AA and AAA chargers, plus a Duracell power bank.',
         lede='Rechargeable AA and AAA chargers from Duracell and Varta, and a portable power pack for phones and tablets.',
         hero=['cef27', 'vplug', 'cef14'],
         notes=[]),
    dict(key='cables', slug='cables', name='Battery and solar cable', h1='Battery cable and solar cable for the job.',
         title='Battery Cable and PV Solar Cable Bonaire | Tinned 16mm to 120mm',
         desc='Tinned battery cable from 16mm to 70mm, 50 metre battery cable rolls up to 120mm, and PV solar cable in 4mm and 6mm rolls.',
         blurb='Tinned battery cable, 50 metre rolls and 100 metre PV solar cable.',
         lede='Red and black battery cable in tinned lengths and 50 metre rolls, plus 4mm and 6mm PV solar cable on 100 metre rolls.',
         hero=['16mmred', '25mmr', '16mmblack'],
         notes=[]),
]
CAT_BY_KEY = {c['key']: c for c in CATS}

CANON_BRANDS = ['Optima', 'Varta', 'VMF', 'NOCO', 'Duracell', 'Odyssey', 'Dynac', 'Ecobat', 'Zenith', 'Edrive', 'Trojan', 'Cellpower', 'Q-Batteries']


def load_catalog():
    raw = json.load(open(os.path.join(ROOT, 'tools/catalog.raw.json')))
    imgs = json.load(open(os.path.join(ROOT, 'data/images.json')))
    out = {}
    for key, items in raw.items():
        rows = []
        for i, x in enumerate(items):
            name = x['name'].strip()
            code = ''
            m = re.match(r'^\[([^\]]+)\]\s*(.*)$', name)
            if m:
                code, name = m.group(1), m.group(2)
            brand = x.get('brand') or ''
            if brand == 'Rollls':
                brand = 'Rolls'
            low = name.lower()
            for b in CANON_BRANDS:
                if b.lower() in low:
                    brand = b
                    break
            else:
                if 'landport' in low or low.startswith('lp'):
                    brand = 'LP'
            if brand == 'Landport':
                brand = 'LP'
            specs = []
            for s in x['specs']:
                v = (s['value'] or '').strip()
                l = s['label'].strip()
                if not v or v == 'mm':
                    continue
                if key == 'cables':
                    if l in ('AWG', 'Length') and v.endswith('mm') and v[:-2].strip().isdigit():
                        l = 'Cross-section'
                if l == 'Compatible  Models':
                    l = 'Compatible models'
                specs.append((l, v))
            text = (x.get('text') or '').strip()
            # drop descriptions that name another brand than the product (source copy is mixed up in places)
            for b in ['VMF', 'Optima', 'NOCO', 'Varta', 'Duracell']:
                if re.search(r'\b' + b + r'\b', text) and b.lower() not in (name + ' ' + brand).lower():
                    text = ''
            text = re.sub(r'\s*[—–]\s*', ', ', text).replace('--', ', ')
            tech = next((v for l, v in specs if l == 'Technology'), '')
            facets = []
            t = tech.upper()
            if 'AGM' in t:
                facets.append('AGM')
            if 'EFB' in t:
                facets.append('EFB')
            if 'LITHIUM' in t:
                facets.append('Lithium')
            if 'GEL' in t:
                facets.append('Gel')
            if 'SMF' in t or 'CALCIUM' in t:
                facets.append('Maintenance-free')
            if key == 'automotive':
                blob = (name + ' ' + text + ' ' + ' '.join(x.get('keywords', []))).lower()
                if 'start-stop' in blob or 'start stop' in blob:
                    facets.append('Start-stop')
                if 'truckline' in blob or 'shd' in blob or 'commercial' in blob:
                    facets.append('Truck and commercial')
            if key == 'chargers':
                nl = name.lower()
                if re.search(r'boost|jump|^gb\d|^gbx|^ax65', nl):
                    facets.append('Jump starter')
                elif 'case' in nl or 'plug' in nl or 'usb-c' in nl:
                    facets.append('Accessory')
                elif 'onboard' in nl or 'on-board' in nl or nl.startswith('gen'):
                    facets.append('Onboard charger')
                else:
                    facets.append('Charger')
            if key == 'cables':
                nl = name.lower()
                facets.append('Solar cable' if 'solar' in nl else ('50m roll' if 'roll' in nl else 'Tinned length'))
            if key == 'household':
                facets.append('Charger' if 'charger' in name.lower() else 'Power bank')
            img = imgs.get(x['image'])
            rows.append(dict(id=f'{key}-{i}', name=name, code=code, brand=brand, text=text, specs=specs, facets=sorted(set(facets)),
                             img=('img/p/' + img['file']) if img else None, w=img['w'] if img else 0, h=img['h'] if img else 0, cat=key))
        out[key] = rows
    return out


def find(rows, *needles, img=True):
    """first product whose name contains all needles (case-insensitive)"""
    for r in rows:
        n = (r['name'] + ' ' + r['code']).lower()
        if all(k.lower() in n for k in needles) and (r['img'] or not img):
            return r
    return None


def head(depth, title, desc, extra_head=''):
    p = '../' * depth
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#041f20">
<link rel="icon" type="image/png" href="{p}img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@500;600;700&family=Barlow:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{p}css/site.css">
{extra_head}</head>
'''


def header(depth, current):
    p = '../' * depth
    cur = ' aria-current="page"'
    links = ''.join(
        '<a href="%s%s"%s>%s</a>' % (p, href, cur if href == current else '', label) for href, label in NAV)
    mobile = ''.join(f'<a href="{p}{href}">{label}</a>' for href, label in NAV)
    return f'''<body>
<a class="skip" href="#main">Skip to content</a>
<div class="concept"><div class="wrap"><span><strong>Concept preview</strong> by Salty Code Studio. Not the live site.</span><span>Details marked "to confirm" are placeholders.</span></div></div>
<header class="site-header">
<div class="wrap">
<a class="brand" href="{p}index.html" aria-label="{SITE}, home"><img src="{p}img/bsc-mark.webp" width="26" height="40" alt=""><span>Battery Solutions<small>Bonaire</small></span></a>
<nav class="nav" aria-label="Main">{links}</nav>
<a class="btn btn-volt header-cta" href="{p}free-battery-test.html">Free battery test</a>
<button class="menu-btn" type="button" aria-expanded="false" aria-controls="mobile-menu"><i aria-hidden="true"></i><span>Menu</span></button>
</div>
<div class="mobile-menu" id="mobile-menu">{mobile}<a class="btn btn-volt" href="{p}free-battery-test.html" style="justify-content:center">Free battery test</a></div>
</header>
<main id="main">
'''


def addr(map_link=True):
    m = f' <a href="{MAPS}" rel="noopener">Open in Maps</a>' if map_link else ''
    return f'{ADDRESS}.{m}'


def phone(btn=False):
    if btn:
        return f'<a class="btn btn-volt" href="{WA}" rel="noopener">Call or WhatsApp</a>'
    return f'<a href="{TEL}">{PHONE}</a> (<a href="{WA}" rel="noopener">call or WhatsApp</a>)'


def email():
    return f'<a href="mailto:{EMAIL}">{EMAIL}</a>'


def ph(text, btn=False):
    return f'<span class="ph{" is-btn" if btn else ""}">{E(text)}</span>'


def footer(depth):
    p = '../' * depth
    return f'''</main>
<footer class="site-footer halftone">
<div class="wrap">
<div class="foot-grid">
<div class="about">
<a class="brand" href="{p}index.html"><img src="{p}img/bsc-mark.webp" width="26" height="40" alt=""><span>Battery Solutions<small>Bonaire</small></span></a>
<p>The Bonaire branch of Battery Solutions Caribbean, formerly ZAP Batteries.</p>
<p>We accept Visa, Mastercard, PayPal and direct bank transfer.</p>
</div>
<div><h2>Batteries</h2><ul>
<li><a href="{p}batteries/car-and-truck.html">Car and truck</a></li>
<li><a href="{p}batteries/marine.html">Boat and marine</a></li>
<li><a href="{p}batteries/deep-cycle-solar.html">Deep cycle and solar</a></li>
<li><a href="{p}batteries/motorcycle-scooter.html">Scooter and motorcycle</a></li>
<li><a href="{p}batteries/chargers-jump-starters.html">Chargers and jump starters</a></li>
<li><a href="{p}batteries/household.html">Household</a></li>
<li><a href="{p}batteries/cables.html">Cables</a></li></ul></div>
<div><h2>Help</h2><ul>
<li><a href="{p}battery-finder.html">Battery finder</a></li>
<li><a href="{p}free-battery-test.html">Free battery test</a></li>
<li><a href="{p}trade-in-recycling.html">Trade-in and recycling</a></li>
<li><a href="{p}fleet-commercial.html">Fleet and commercial</a></li>
<li><a href="{p}brands.html">Brands</a></li>
<li><a href="{p}faq.html">FAQ</a></li>
<li><a href="{p}about.html">About</a></li></ul></div>
<div><h2>Find us</h2>
<p style="margin-bottom:10px">{ADDRESS}<br><a href="{MAPS}" rel="noopener">Open in Maps</a></p>
<p style="margin-bottom:10px">{phone()}<br>{email()}</p>
<div class="ph-list">{ph('Bonaire hours to confirm')}</div>
<p style="margin-top:14px"><a href="{FB}" rel="noopener">Facebook: Battery Solutions Bonaire</a></p></div>
</div>
<div class="foot-bottom"><span>Concept preview by Salty Code Studio. Not the live website of Battery Solutions Bonaire.</span><span>Product range shown from bsc-curacao.com.</span></div>
</div>
</footer>
'''


def scripts(depth, names):
    p = '../' * depth
    return ''.join(f'<script src="{p}js/{n}" defer></script>\n' for n in names) + '</body>\n</html>\n'


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w').write(content)


def page(path, title, desc, body, current=None, jsonld=None, js=('site.js',), extra_head=''):
    depth = path.count('/')
    ld = ''
    if jsonld:
        ld = '<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False) + '</script>\n'
    html_ = head(depth, title, desc, extra_head + ld) + header(depth, current if current is not None else path) + body + footer(depth) + scripts(depth, js)
    write(path, html_)


def store_ld():
    return {
        '@context': 'https://schema.org', '@type': 'Store',
        'name': 'Battery Solutions Bonaire',
        'description': 'Car, boat, motorcycle, solar and household batteries, chargers and cables on Bonaire. Free battery and alternator testing, trade-in and recycling, fleet rates.',
        'parentOrganization': {'@type': 'Organization', 'name': 'Battery Solutions Caribbean', 'alternateName': 'ZAP Batteries'},
        'areaServed': {'@type': 'AdministrativeArea', 'name': 'Bonaire'},
        'address': {'@type': 'PostalAddress', 'streetAddress': 'Kaya Rotterdam 22', 'addressLocality': 'Kralendijk', 'addressRegion': 'Bonaire', 'addressCountry': 'BQ'},
        'telephone': PHONE, 'email': EMAIL, 'hasMap': MAPS, 'priceRange': '$',
        'paymentAccepted': 'Visa, Mastercard, PayPal, Bank transfer',
        'sameAs': [FB],
    }
