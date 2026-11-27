#!/usr/bin/env python3
"""Generates every HTML page of the concept site. Edit this file, never the generated HTML.
Usage: python3 tools/build.py   (run tools/fetch_assets.py once first)"""
import json, math, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

CAT = load_catalog()
PIMG = {}
for r in os.listdir(os.path.join(ROOT, 'img/p')):
    PIMG[r[:-5]] = r
IMGW = {}
manifest = json.load(open(os.path.join(ROOT, 'data/images.json')))
for v in manifest.values():
    IMGW[v['file'][:-5]] = (v['w'], v['h'])


def pimg(stem, p='', cls='', alt='', lazy=True, extra=''):
    w, h = IMGW[stem]
    lz = ' loading="lazy"' if lazy else ''
    cl = ' class="%s"' % cls if cls else ''
    return f'<img src="{p}img/p/{stem}.webp" width="{w}" height="{h}" alt="{E(alt)}"{lz}{cl}{extra}>'


# ---------------------------------------------------------------- halftone motif (echoes the BSC globe mark)
def halftone():
    size, step = 900, 30
    dots = []
    for gy in range(0, size + step, step):
        for gx in range(0, size + step, step):
            d = math.hypot(size - gx, size - gy) / (size * 1.05)
            if d >= 1:
                continue
            r = 11.5 * (1 - d) ** 1.35
            if r < 0.9:
                continue
            off = step / 2 if (gy // step) % 2 else 0
            col = '#0f6f69' if d < .45 else ('#2d7a62' if d < .7 else '#5f8a5a')
            dots.append(f'<circle cx="{gx + off:.1f}" cy="{gy}" r="{r:.2f}" fill="{col}" fill-opacity=".62"/>')
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">' + ''.join(dots) + '</svg>'
    write('img/halftone.svg', svg)


halftone()

SYMBOL = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><symbol id="batt" viewBox="0 0 40 28"><rect x="1.5" y="6" width="37" height="20" rx="3" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="7" y="2" width="6" height="4" fill="currentColor"/><rect x="27" y="2" width="6" height="4" fill="currentColor"/></symbol></svg>'

# ---------------------------------------------------------------- product rows
KEYORDER = ['Voltage', 'Capacity', 'CCA', 'Starting Current', 'Charge Current', 'Cross-section', 'Length', 'Compatible models', 'Dimensions']


def prod_row(r, p):
    key = {l: v for l, v in r['specs']}
    shown = []
    for l in KEYORDER:
        if l in key and len(shown) < 3:
            shown.append((l, key[l]))
    if not shown:
        shown = r['specs'][:3]
    keyhtml = ' '.join(f'<span>{E(l)} <b>{E(v)}</b></span>' for l, v in shown)
    title = r['name'] if (not r['brand'] or r['brand'].lower() in r['name'].lower() or r['brand'] == 'LP') else f"{r['brand']} {r['name']}"
    code = f' <span class="code">{E(r["code"])}</span>' if r['code'] else ''
    if r['img']:
        thumb = f'<div class="thumb"><img src="{p}{r["img"]}" width="{r["w"]}" height="{r["h"]}" alt="{E(title)}" loading="lazy" decoding="async"></div>'
    else:
        thumb = '<div class="thumb none"><svg width="40" height="28" aria-hidden="true"><use href="#batt"/></svg></div>'
    spec_rows = ''.join(f'<tr><th scope="row">{E(l)}</th><td>{E(v)}</td></tr>' for l, v in r['specs'])
    desc = f'<p class="desc">{E(r["text"])}</p>' if r['text'] else ''
    more = ''
    if spec_rows or desc:
        more = f'<div class="more"><details><summary>Full specs</summary>{desc}<table class="spec"><tbody>{spec_rows}</tbody></table></details></div>'
    q = urllib.parse.quote(title)
    hay = ' '.join([title, r['code'], r['brand']] + [v for _, v in r['specs']] + r['facets']).lower()
    return (f'<article class="prod" id="{r["id"]}" data-brand="{E(r["brand"])}" data-facets="{E("|".join(r["facets"]))}" data-q="{E(hay)}">{thumb}'
            f'<div><h3>{E(title)}{code}</h3><p class="key">{keyhtml}</p><a class="ask" href="{p}contact.html?product={q}#form">Ask about this one</a></div>{more}</article>')


def cat_page(c):
    rows = CAT[c['key']]
    p = '../'
    brands = sorted({r['brand'] for r in rows if r['brand']})
    facet_count = {}
    for r in rows:
        for f in r['facets']:
            facet_count[f] = facet_count.get(f, 0) + 1
    facets = [f for f, _ in sorted(facet_count.items(), key=lambda kv: -kv[1])]
    chips_f = ''
    if facets:
        chips_f = '<div class="chips" role="group" aria-label="Filter by type"><span class="count" style="align-self:center;margin-right:4px">Type</span><button class="chip" type="button" data-facet="" aria-pressed="true">All</button>' + ''.join(
            f'<button class="chip" type="button" data-facet="{E(f)}" aria-pressed="false">{E(f)}</button>' for f in facets) + '</div>'
    chips_b = ''
    if len(brands) > 1:
        chips_b = '<div class="chips" role="group" aria-label="Filter by brand"><span class="count" style="align-self:center;margin-right:4px">Brand</span><button class="chip" type="button" data-brand="" aria-pressed="true">All</button>' + ''.join(
            f'<button class="chip" type="button" data-brand="{E(b)}" aria-pressed="false">{E(b)}</button>' for b in brands) + '</div>'
    plist = ''.join(prod_row(r, p) for r in rows)
    pos = [('left:0;top:30px;max-height:210px', 1), ('left:34%;top:0;max-height:240px', 2), ('right:0;top:46px;max-height:200px', 3)]
    photos = ''
    for stem, (style, z) in zip(c['hero'], pos):
        w, h = IMGW[stem]
        photos += f'<img src="{p}img/p/{stem}.webp" width="{w}" height="{h}" alt="" style="{style};z-index:{z}">'
    notes = ''
    if c['notes']:
        items = ''.join(f'<li><strong>{E(a)}</strong><span>{E(b)}</span></li>' for a, b in c['notes'])
        notes = f'<section class="section tight"><div class="wrap"><ul class="big-list light" style="max-width:860px">{items}</ul></div></section>'
    body = f'''{SYMBOL}
<section class="page-head dark halftone"><div class="wrap">
<div><nav class="crumbs" aria-label="Breadcrumb"><a href="index.html">Batteries</a> / {E(c["name"])}</nav>
<h1>{E(c["h1"])}</h1><p class="lede">{E(c["lede"])}</p>
<div class="btn-row"><a class="btn btn-volt" href="../battery-finder.html">Find my battery</a><a class="btn btn-line" href="../free-battery-test.html">Free battery test</a></div></div>
<div class="photos" aria-hidden="true">{photos}</div>
</div></section>
{notes}
<section class="section tight"><div class="wrap">
<h2 style="font-size:clamp(1.8rem,3.6vw,2.6rem)">The range</h2>
<div class="filters" data-catalog>
<label class="sr-only" for="q">Search this range</label>
<input class="field" id="q" type="search" placeholder="Search by name, code or size, like 70Ah or YTX7A" autocomplete="off" style="max-width:560px">
{chips_f}{chips_b}
<p class="count" aria-live="polite" id="count"></p>
</div>
<div class="plist" id="plist">{plist}</div>
<p class="no-results" id="none" hidden>Nothing matches. Clear a filter, or ask us. We can order products that are not listed.</p>
<p class="note-box">This is the range from our Caribbean catalogue. Ask us what is on the shelf in Bonaire, and we can order what is not listed. <a href="../contact.html#form">Ask us</a></p>
</div></section>
<section class="section dark halftone"><div class="wrap split wide-left">
<div><h2>Not sure which one fits?</h2><p class="lede">Answer two quick questions. Or bring the old battery in and we test it free.</p></div>
<div class="btn-row" style="align-self:center"><a class="btn btn-volt" href="../battery-finder.html">Open the battery finder</a><a class="btn btn-line" href="../free-battery-test.html">Free battery test</a></div>
</div></section>'''
    page(f'batteries/{c["slug"]}.html', c['title'], c['desc'], body, current='batteries/index.html', js=('site.js', 'catalog.js'))


for c in CATS:
    cat_page(c)

# ---------------------------------------------------------------- batteries hub
CAT_IMG = {'automotive': 'autovarta_a5', 'marine': 'btdc4.2', 'deepCycle': 'dc280-12', 'motorcycle': 'vmf-ytx9-bs', 'chargers': 'gbx155', 'household': 'cef27', 'cables': '25mmr'}


def cat_rows(p):
    out = ''
    for c in CATS:
        out += f'<a class="row" href="{p}batteries/{c["slug"]}.html"><div><h3>{E(c["name"])}</h3><p>{E(c["blurb"])}</p></div>{pimg(CAT_IMG[c["key"]], p, alt="")}</a>'
    return out


body = f'''<section class="page-head dark halftone"><div class="wrap">
<div><h1>Every battery you need, from the car to the AA.</h1>
<p class="lede">Pick what it powers. Each range lists real models with sizes, voltage and CCA. Or let the finder choose for you.</p>
<div class="btn-row"><a class="btn btn-volt" href="../battery-finder.html">Find my battery</a><a class="btn btn-line" href="../free-battery-test.html">Free battery test</a></div></div>
<div class="photos" aria-hidden="true">{pimg('autovarta_a5', '../', alt='', lazy=False, extra=' style="left:0;top:40px;max-height:200px"')}{pimg('gbx155', '../', alt='', lazy=False, extra=' style="left:42%;top:0;max-height:240px"')}{pimg('btdc4.2', '../', alt='', lazy=False, extra=' style="right:0;top:60px;max-height:190px"')}</div>
</div></section>
<section class="section"><div class="wrap"><div class="rows">{cat_rows('../')}</div></div></section>'''
page('batteries/index.html', 'Batteries on Bonaire | Car, Boat, Solar, Scooter, Chargers | Battery Solutions Bonaire',
     'Browse car, boat, deep cycle and solar, scooter, charger, household and cable ranges from VMF, Varta, Duracell, NOCO, Optima and more on Bonaire.', body)

# ---------------------------------------------------------------- FAQ data
FAQ = [
    ('General', 'Where are you located?', 'Find us at ' + addr() + ' Our Curaçao showroom is at Orionweg 5, Kaya A, Zeelandia.', 'location address map place city find', 'You can find us at Kaya Rotterdam 22, Kralendijk, Bonaire.'),
    ('General', 'What are your opening hours?', 'Our Bonaire opening hours are to be confirmed. ' + ph('Bonaire hours to confirm'), 'hours time closing weekends saturdays sundays open', None),
    ('General', 'How can I get in touch with you?', 'Use the <a href="contact.html#form">contact form</a>, send us an email at ' + email() + ', or call or WhatsApp us on ' + phone() + ' You can also reach us on <a href="' + FB + '">Facebook</a>.', 'mail telephone phone email whatsapp get in touch contact', 'Use the contact form, send us an email at info@bsc-bonaire.com, or call +599 701 5759.'),
    ('Sales and billing', 'Do you offer bulk discounts?', 'Yes. We offer special rates for bulk orders, fleet operators and commercial clients. Please contact our sales team for more information.',
     'wholesale volume cheap deal discount offer bulk fleet', 'Yes. We offer special rates for bulk orders, fleet operators and commercial clients. Please contact our sales team for more information.'),
    ('Sales and billing', 'What payment methods do you accept?', ph('Payment methods to confirm'), 'credit card paypal wire transfer payment money visa mastercard', None),
    ('Sales and billing', 'Can I order a product that is not listed on the site?', 'Yes. Get in touch through email, our contact form or by phone. We will get back to you as soon as possible.', 'order listed special order not listed', 'Yes. Get in touch through email, our contact form or by phone. We will get back to you as soon as possible.'),
    ('Sales and billing', 'Do you test batteries for free?', 'Yes. We test your vehicle battery and alternator for free. <a href="free-battery-test.html">How the free test works</a>.', 'free test alternator check tester', 'Yes. We test your vehicle battery and alternator for free.'),
    ('Sales and billing', 'Do you take my old battery?', 'Yes. Our trade-in offer pays you for your old battery, and it is recycled responsibly. <a href="trade-in-recycling.html">Trade-in and recycling</a>.', 'trade in trade-in recycle recycling old battery dispose', 'Yes. Our trade-in offer pays you for your old battery, and it is recycled responsibly.'),
    ('Product support', 'What is an AGM battery?', 'An AGM (Absorbent Glass Mat) battery is a type of advanced lead-acid battery that uses a special fiberglass mat to absorb and immobilize the electrolyte, instead of having it in a freely flowing liquid. This makes AGM batteries spill-proof, vibration-resistant and maintenance-free. They are often used in vehicles with start-stop systems because of their high power delivery and their ability to withstand frequent charging and discharging.',
     'agm start-stop lead acid spill-proof fiberglass', None),
    ('Product support', 'What is a SLA-EFB battery?', 'An SLA-EFB battery is a Sealed Lead-Acid (SLA) battery with Enhanced Flooded Battery (EFB) technology. It is a more durable and higher performance version of a traditional wet cell battery. It is designed for vehicles with start-stop systems, which need a battery that can withstand frequent and deep charge cycles. The EFB part refers to the enhanced features, and SLA means it is sealed and needs no maintenance.',
     'sla efb sla-efb sealed', None),
    ('Product support', 'What is a start-stop battery?', 'Start-stop batteries are designed to handle the frequent charging and discharging of vehicles with an automatic engine start-stop system. Normal batteries are not. Start-stop batteries have higher durability and faster charging, and come as Enhanced Flooded Batteries (EFB) or Absorbent Glass Mat (AGM) batteries.',
     'start stop start-stop', None),
    ('Product support', 'What is the lifespan of a car battery?', 'A car battery typically lasts 3 to 5 years. AGM batteries may last longer, 5 to 7 years. It depends on factors like climate, driving habits and maintenance.', 'years lifespan life long last', None),
    ('Product support', 'What is CCA?', 'CCA stands for Cold Cranking Amps. It is the battery\'s ability to start the engine in cold temperatures.', 'cca cold cranking cold-cranking amps', None),
    ('Product support', 'What batteries fit a car with a start-stop system?', 'The recommended battery types for start-stop systems are Absorbent Glass Mat (AGM) or Enhanced Flooded Battery (EFB). Browse them on the <a href="batteries/car-and-truck.html">car and truck page</a>.', 'start-stop start stop fit agm efb', 'The recommended battery types for start-stop systems are Absorbent Glass Mat (AGM) or Enhanced Flooded Battery (EFB).'),
    ('Product support', 'How do I know I need to replace my battery?', '<ul><li><strong>Slow engine crank:</strong> the engine turns over slowly or hesitates when starting.</li><li><strong>Dimming lights:</strong> headlights and interior lights may be dimmer than usual.</li><li><strong>Electrical issues:</strong> other electrical parts, like the radio, wipers or power locks, may work slowly.</li><li><strong>Warning lights:</strong> the battery warning light may come on in your dashboard.</li><li><strong>Physical signs:</strong> look for corrosion or swelling on the battery terminals.</li></ul><p style="margin-top:12px">Not sure? <a href="free-battery-test.html">Bring it in for a free test</a>.</p>', 'failing signs replace replacing slow crank dim corrosion swelling', 'Signs include a slow engine crank, dimming lights, slow electrical parts like the radio, wipers or power locks, a battery warning light on the dashboard, and corrosion or swelling on the battery terminals.'),
]
for q in FAQ:
    assert '--' not in q[2] and '—' not in q[2]


def faq_groups(p=''):
    out = ''
    groups = []
    for g, q, a, kw, sch in FAQ:
        if g not in groups:
            groups.append(g)
    for g in groups:
        items = ''
        for gg, q, a, kw, sch in FAQ:
            if gg != g:
                continue
            items += f'<details class="qa" data-search="{E((q + " " + kw).lower())}"><summary>{E(q)}</summary><div class="ans">{a}</div></details>'
        out += f'<div class="faq-group" data-group><h2>{E(g)}</h2>{items}</div>'
    return out


faq_ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': []}
import re as _re
for g, q, a, kw, sch in FAQ:
    txt = sch or _re.sub(r'<[^>]+>', ' ', a)
    txt = _re.sub(r'\s+', ' ', txt).strip()
    if 'to confirm' in txt or 'to be confirmed' in txt:
        continue
    faq_ld['mainEntity'].append({'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': txt}})

body = f'''<section class="page-head dark halftone"><div class="wrap"><div><h1>Answers about batteries, before you drive in.</h1>
<p class="lede">Start-stop, AGM, CCA, lifespan, payment and fleet rates. Type a word to search.</p></div></div></section>
<section class="section"><div class="wrap">
<form class="faq-search" role="search" onsubmit="return false"><label class="sr-only" for="faq-q">Search the questions</label><input class="field" id="faq-q" type="search" placeholder="Search, like start-stop, hours or payment" autocomplete="off"></form>
<div id="faq-list" style="max-width:900px">{faq_groups()}<p class="no-results" id="faq-none" hidden>No answer found. <a href="contact.html#form">Ask us directly</a> and we will reply.</p></div>
</div></section>
<section class="section dark halftone"><div class="wrap split wide-left"><div><h2>Still unsure?</h2><p class="lede">Use the finder, or send us your car, boat or scooter details.</p></div>
<div class="btn-row" style="align-self:center"><a class="btn btn-volt" href="battery-finder.html">Battery finder</a><a class="btn btn-line" href="contact.html#form">Ask us</a></div></div></section>'''
page('faq.html', 'FAQ | Start-Stop, AGM, CCA, Battery Life | Battery Solutions Bonaire',
     'Answers about AGM and EFB start-stop batteries, CCA, battery lifespan, bulk discounts, payment and free testing from Battery Solutions on Bonaire.', body, jsonld=faq_ld, js=('site.js', 'faq.js'))

# ---------------------------------------------------------------- home
def hp(stem, cls, alt=''):
    w, h = IMGW[stem]
    return f'<img class="{cls}" src="img/p/{stem}.webp" width="{w}" height="{h}" alt="{E(alt)}" fetchpriority="high">'


teaser = ''
for g, q, a, kw, sch in FAQ:
    if q in ('What is a start-stop battery?', 'What is the lifespan of a car battery?', 'What is an AGM battery?'):
        teaser += f'<details class="qa"><summary>{E(q)}</summary><div class="ans">{a}</div></details>'

signs = ''.join(f'<li><strong>{a}</strong><span>{b}</span></li>' for a, b in [
    ('Slow engine crank', 'The engine turns over slowly or hesitates.'),
    ('Dimming lights', 'Headlights and interior lights look weaker.'),
    ('Electrical oddities', 'Radio, wipers or power locks act slowly.'),
    ('Warning light', 'The battery light comes on in the dash.'),
    ('Corrosion or swelling', 'Look at the battery terminals and case.')])

logos = f'''<div class="logo-row six">
<a class="logo-tile" href="brands.html#vmf" aria-label="VMF"><img src="img/brands/vmf.webp" width="520" height="136" alt="VMF Perfect Power" loading="lazy"></a>
<a class="logo-tile" href="brands.html#varta" aria-label="Varta"><img src="img/brands/varta.webp" width="520" height="86" alt="Varta" loading="lazy"></a>
<a class="logo-tile on-ink" href="brands.html#duracell" aria-label="Duracell"><img src="img/brands/duracell.webp" width="520" height="173" alt="Duracell" loading="lazy"></a>
<a class="logo-tile" href="brands.html#procell" aria-label="Duracell Procell"><img src="img/brands/brand-179240.svg" width="306" height="189" alt="Duracell Procell" loading="lazy"></a>
<a class="logo-tile on-ink" href="brands.html#noco" aria-label="NOCO"><img src="img/brands/inline.webp" width="520" height="213" alt="NOCO Genius" loading="lazy"></a>
<a class="logo-tile word" href="brands.html#optima">Optima</a>
</div>'''

ihome = f'''<section class="hero dark halftone"><div class="wrap">
<div class="hero-copy">
<h1>The right battery, tested free, on Bonaire.</h1>
<p class="lede">Car, boat, scooter, solar storage and tools. VMF, Varta, Duracell, NOCO, Optima and more. Tell us what you power and we point you to the one that fits.</p>
<div class="btn-row"><a class="btn btn-volt arrow" href="battery-finder.html">Find my battery</a><a class="btn btn-line" href="free-battery-test.html">Free battery test</a></div>
<div class="hero-pick"><p id="pick-label">What are you powering?</p>
<div class="pick-row" role="group" aria-labelledby="pick-label">
<a class="pick" href="battery-finder.html?for=car">Car or truck</a><a class="pick" href="battery-finder.html?for=boat">Boat</a><a class="pick" href="battery-finder.html?for=solar">Solar or home</a><a class="pick" href="battery-finder.html?for=scooter">Scooter</a><a class="pick" href="battery-finder.html?for=tools">Tools and household</a></div></div>
</div>
<div class="stage" role="img" aria-label="Varta AGM car battery, Optima Blue Top, NOCO Boost jump starter and a VMF motorcycle battery">
<div class="plate"></div>{hp('autovarta_a5', 's1')}{hp('btdc4.2', 's2')}{hp('gbx155', 's3')}{hp('vmf-ytx7a-bs', 's4')}</div>
</div></section>

<section class="section"><div class="wrap">
<div class="section-head"><h2>Start with what it powers.</h2><p class="lede">Every range lists real models with full specs.</p></div>
<div class="rows">{cat_rows('')}</div>
</div></section>

<section class="section dark halftone"><div class="wrap split">
<div><h2>Not sure it is the battery? We test it free.</h2>
<p class="lede">Battery Solutions Caribbean tests your battery and alternator at no charge. If the battery is done, we help you pick the right one.</p>
<div class="btn-row"><a class="btn btn-volt" href="free-battery-test.html">Plan a free test</a></div>
<div class="ph-list" style="margin-top:22px">{ph('Bonaire terms to confirm')}{ph('Bonaire hours to confirm')}</div></div>
<div><p class="side-title">Signs it is time to test</p><ul class="big-list">{signs}</ul></div>
</div></section>

<section class="section"><div class="wrap split">
<div><p class="statement">We pay for your old battery.</p><p class="lede" style="margin-top:18px">Trade it in and we recycle it responsibly. No battery left in the garage.</p><a class="btn btn-ink arrow" href="trade-in-recycling.html">How trade-in works</a></div>
<div><p class="statement">Fleet and business rates.</p><p class="lede" style="margin-top:18px">Special rates for bulk orders, car-rental fleets and commercial clients.</p><a class="btn btn-ink arrow" href="fleet-commercial.html">Fleet and commercial</a></div>
<div>{ph('Bonaire terms to confirm')}</div>
</div></section>

<section class="section tone"><div class="wrap">
<div class="section-head"><h2>Brands you already know.</h2><p class="lede">Official Caribbean dealer for VMF, Duracell and Procell, with Varta, NOCO, Optima, Rolls and LP on the range.</p></div>
{logos}<p style="margin-top:22px"><a href="brands.html" class="btn btn-line arrow">All brands</a></p>
</div></section>

<section class="section"><div class="wrap split wide-left">
<div><h2>Quick answers.</h2><p class="lede">The three questions we hear most about car batteries.</p><a class="btn btn-line arrow" href="faq.html">All FAQs</a></div>
<div>{teaser}</div></div></section>

<section class="section dark halftone"><div class="wrap">
<div class="section-head" style="margin-bottom:28px"><h2>Visit us in Kralendijk.</h2></div>
<p style="margin-bottom:14px">{addr()}</p><p style="margin-bottom:18px">Phone: {phone()}</p>
<div class="ph-list" style="margin-bottom:26px">{phone(True)}{ph('WhatsApp to confirm')}{ph('Bonaire hours to confirm')}</div>
<p style="margin-bottom:22px;font-weight:600">{PROOF}</p>
<div class="btn-row"><a class="btn btn-volt" href="contact.html#form">Send us a message</a><a class="btn btn-line" href="{FB}" rel="noopener">Facebook page</a></div>
</div></section>'''
page('index.html', 'Battery Solutions Bonaire | Car, Boat, Solar Batteries and Free Battery Test',
     'Car, boat, scooter, solar and household batteries on Bonaire. VMF, Varta, Duracell, NOCO, Optima. Free battery and alternator test, trade-in and fleet rates.',
     ihome, jsonld=store_ld(), js=('site.js',))

# ---------------------------------------------------------------- services
def svc_page(path, title, desc, h1, lede, content, imgs):
    photos = ''
    pos = ['left:0;top:30px;max-height:200px', 'left:38%;top:0;max-height:240px', 'right:0;top:60px;max-height:190px']
    for stem, st in zip(imgs, pos):
        photos += pimg(stem, '', alt='', lazy=False, extra=f' style="{st}"')
    body = f'''<section class="page-head dark halftone"><div class="wrap">
<div><nav class="crumbs" aria-label="Breadcrumb"><a href="services.html">Services</a></nav><h1>{h1}</h1><p class="lede">{lede}</p><p>{ph('Bonaire terms to confirm')}</p>
<div class="btn-row"><a class="btn btn-volt" href="contact.html#form">Contact us</a><a class="btn btn-line" href="battery-finder.html">Battery finder</a></div></div>
<div class="photos" aria-hidden="true">{photos}</div></div></section>
{content}
<section class="section dark halftone"><div class="wrap split wide-left"><div><h2>Ready when you are.</h2><p class="lede">Tell us what you drive, sail or run. We reply as soon as possible.</p></div>
<div class="btn-row" style="align-self:center"><a class="btn btn-volt" href="contact.html#form">Send us a message</a><a class="btn btn-line" href="faq.html">Read the FAQ</a></div></div></section>'''
    page(path, title, desc, body, current='services.html')


svc_page('free-battery-test.html', 'Free Battery and Alternator Test Bonaire | Battery Solutions Bonaire',
         'Free vehicle battery and alternator testing on Bonaire. Find out if it is the battery before you buy. Battery Solutions Bonaire.',
         'Find out if it is the battery. Free.',
         'Battery Solutions Caribbean offers free vehicle battery and alternator testing. You know what is wrong before you spend a cent.',
         f'''<section class="section"><div class="wrap split">
<div><h2>What we test.</h2><ul class="tick"><li>Your vehicle battery.</li><li>Your alternator.</li></ul>
<p>If the battery is fine, you drive away with an answer. If it is done, we help you choose the right one, including AGM or EFB for start-stop cars.</p>
<div class="ph-list" style="margin-top:18px">{addr()}{ph('Bonaire hours to confirm')}</div></div>
<div><h2>Signs to watch for.</h2><ul class="big-list light">{signs}</ul></div></div></section>
<section class="section tone"><div class="wrap split">
<div><h2>How long does a battery last?</h2><p class="lede">A car battery typically lasts 3 to 5 years. AGM batteries may last 5 to 7 years. Climate, driving habits and maintenance all play a part.</p></div>
<div><p class="statement">Test first. Replace only if you must.</p></div></div></section>''',
         ['autovarta_a5', 'gbx155', 'agm595850'])

svc_page('trade-in-recycling.html', 'Battery Trade-In and Recycling Bonaire | Battery Solutions Bonaire',
         'Trade in your old battery on Bonaire. We pay for it and recycle it responsibly. Battery Solutions Bonaire.',
         'Get paid for your old battery.',
         'Battery Solutions Caribbean pays for your old battery and recycles it responsibly.',
         f'''<section class="section"><div class="wrap split">
<div><h2>How it works.</h2><ul class="tick"><li>Bring the old battery when you buy a new one.</li><li>We pay you for it.</li><li>We recycle it responsibly.</li></ul>
<p>Ask us about the trade-in value for your battery type.</p></div>
<div><h2>Recycling partner.</h2><p>On Curaçao, Battery Solutions Caribbean works with Green Force on battery recycling.</p><p>{ph('Bonaire recycling partner to confirm')}</p></div></div></section>''',
         ['dc280-12', 'btdc4.2', 'agm595850'])

svc_page('fleet-commercial.html', 'Fleet and Commercial Battery Rates Bonaire | Battery Solutions Bonaire',
         'Special rates on batteries for bulk orders, car-rental fleets and commercial clients on Bonaire. Truckline heavy duty batteries.',
         'Fleet and bulk rates for Bonaire businesses.',
         'Battery Solutions Caribbean offers special rates for bulk orders, car-rental fleets and commercial clients. Talk to our sales team.',
         f'''<section class="section"><div class="wrap split">
<div><h2>Who it is for.</h2><ul class="tick"><li>Car-rental fleets.</li><li>Commercial clients.</li></ul>
<p>Contact our sales team for more information and a quote.</p></div>
<div><h2>Heavy duty on the range.</h2><p>Truckline batteries are made for commercial vehicles with standard energy needs, such as distribution vehicles and agricultural vehicles.</p>
<p><a class="btn btn-line arrow" href="batteries/car-and-truck.html">See car and truck batteries</a></p></div></div></section>''',
         ['autovmf_truckline', 'agm595850', 'gb150'])

body = f'''<section class="page-head dark halftone"><div class="wrap"><div><h1>Testing, trade-in and fleet rates, all under one roof.</h1>
<p class="lede">Batteries are only half of it. Here is what we do around them.</p></div></div></section>
<section class="section"><div class="wrap"><div class="rows">
<a class="row" href="free-battery-test.html"><div><h3>Free battery and alternator test</h3><p>Find out if it is the battery before you buy.</p></div>{pimg('autovarta_a5', '', alt='')}</a>
<a class="row" href="trade-in-recycling.html"><div><h3>Trade-in and recycling</h3><p>We pay for your old battery and recycle it responsibly.</p></div>{pimg('dc280-12', '', alt='')}</a>
<a class="row" href="fleet-commercial.html"><div><h3>Fleet and commercial</h3><p>Special rates for bulk orders, rental fleets and commercial clients.</p></div>{pimg('autovmf_truckline', '', alt='')}</a>
<a class="row" href="contact.html#form"><div><h3>Order what is not listed</h3><p>Tell us what you need. We get back to you as soon as possible.</p></div>{pimg('gb150', '', alt='')}</a>
</div></div></section>'''
page('services.html', 'Services | Free Battery Test, Trade-In, Fleet Rates | Battery Solutions Bonaire',
     'Free battery and alternator testing, trade-in and recycling, fleet and commercial rates, and special orders from Battery Solutions on Bonaire.', body)

# ---------------------------------------------------------------- brands
def cats_of(brand):
    s = []
    for c in CATS:
        if any(r['brand'] == brand for r in CAT[c['key']]):
            s.append(c)
    return s


BR = [
    ('vmf', 'VMF', '<img src="img/brands/vmf.webp" width="520" height="136" alt="VMF Perfect Power" loading="lazy">', '', 'VMF'),
    ('varta', 'Varta', '<img src="img/brands/varta.webp" width="520" height="86" alt="Varta" loading="lazy">', '', 'Varta'),
    ('duracell', 'Duracell', '<img src="img/brands/duracell.webp" width="520" height="173" alt="Duracell" loading="lazy">', ' on-ink', 'Duracell'),
    ('procell', 'Procell', '<img src="img/brands/brand-179240.svg" width="306" height="189" alt="Duracell Procell" loading="lazy">', '', 'Procell'),
    ('noco', 'NOCO', '<img src="img/brands/inline.webp" width="520" height="213" alt="NOCO Genius" loading="lazy">', ' on-ink', 'NOCO'),
    ('optima', 'Optima', 'Optima', ' word', 'Optima'),
    ('rolls', 'Rolls', 'Rolls', ' word', 'Rolls'),
    ('lp', 'LP', 'LP', ' word', 'LP'),
]
brand_sections = ''
for slug, name, logo, cls, key in BR:
    cs = cats_of(key)
    if cs:
        links = ''.join(f'<li><a href="batteries/{c["slug"]}.html">{E(c["name"])}</a></li>' for c in cs)
        txt = f'<p>Find {E(name)} in:</p><ul class="tick">{links}</ul>'
    else:
        txt = f'<p>Ask us about {E(name)}. We can order products that are not listed.</p><p><a class="btn btn-line arrow" href="contact.html?product={E(name)}#form">Ask about {E(name)}</a></p>'
    inner = logo if '<img' in logo else logo
    brand_sections += f'<div class="split brand-block" id="{slug}"><div class="logo-tile{cls}" style="height:120px">{inner}</div><div>{txt}</div></div>'
body = f'''<section class="page-head dark halftone"><div class="wrap"><div><h1>VMF, Varta, Duracell, NOCO, Optima and more, under one roof on Bonaire.</h1>
<p class="lede">Official Caribbean dealer for VMF, Duracell and Procell. The rest of the range comes from the brands below.</p></div></div></section>
<section class="section"><div class="wrap">{brand_sections}<p style="margin-top:28px">Also in the range: Ecobat, Trojan, Dynac, Odyssey, Cellpower, Q-Batteries.</p></div></section>'''
page('brands.html', 'Brands | VMF, Varta, Duracell, NOCO, Optima, Rolls, LP | Battery Solutions Bonaire',
     'Battery brands on Bonaire: VMF, Duracell, Procell, Varta, NOCO, Optima, Rolls and LP. Find the range for your car, boat, scooter or solar system.', body)

# ---------------------------------------------------------------- about
body = f'''<section class="page-head dark halftone"><div class="wrap"><div><h1>A Caribbean battery specialist, now on Bonaire.</h1>
<p class="lede">Battery Solutions Caribbean, formerly ZAP Batteries, brings its range, testing and service to Bonaire.</p></div></div></section>
<section class="section"><div class="wrap split">
<div><p class="statement">All battery types.<br>All applications.<br>Superior service.</p></div>
<div class="prose"><p>Battery Solutions Caribbean was formerly known as ZAP Batteries. We provide battery solutions across Curaçao and the Caribbean: automotive, marine, deep cycle and more.</p>
<p>We are the official Caribbean dealer for VMF, Duracell and Procell, and the range also covers Varta, NOCO, Optima, Rolls and LP.</p>
<p>The Bonaire branch brings that range closer to home.</p></div></div></section>
<section class="section tone"><div class="wrap"><h2>At a glance.</h2><dl class="facts">
<div><dt>Company</dt><dd>Battery Solutions Caribbean, formerly ZAP Batteries.</dd></div>
<div><dt>Headquarters</dt><dd>Curaçao showroom, Orionweg 5, Kaya A, Zeelandia.</dd></div>
<div><dt>Bonaire branch</dt><dd>{addr()} <a href="{FB}" rel="noopener">Facebook page</a>. {PROOF}.</dd></div>
<div><dt>Brands</dt><dd>VMF, Duracell, Procell, Varta, NOCO, Optima, Rolls, LP.</dd></div>
<div><dt>Offers</dt><dd>Battery Solutions Caribbean offers free vehicle battery and alternator testing, trade-in and fleet rates. {ph('Bonaire terms to confirm')}</dd></div>
<div><dt>Payment</dt><dd>{ph('Payment methods to confirm')}</dd></div>
</dl></div></section>
<section class="section dark halftone"><div class="wrap split wide-left"><div><h2>Come and see us.</h2><p class="lede">Bring the old battery. We test it, free.</p></div>
<div class="btn-row" style="align-self:center"><a class="btn btn-volt" href="free-battery-test.html">Free battery test</a><a class="btn btn-line" href="contact.html#form">Contact us</a></div></div></section>'''
page('about.html', 'About Battery Solutions Bonaire | Formerly ZAP Batteries, Battery Solutions Caribbean',
     'Battery Solutions Caribbean, formerly ZAP Batteries, brings VMF, Duracell, Procell, Varta, NOCO and Optima batteries and free testing to Bonaire.', body)

# ---------------------------------------------------------------- contact
body = f'''<section class="page-head dark halftone"><div class="wrap"><div><h1>Get the right battery sorted on Bonaire.</h1>
<p class="lede">Tell us what you drive, sail or run. We come back with the battery that fits.</p></div></div></section>
<section class="section"><div class="wrap split">
<div id="form" style="scroll-margin-top:96px"><h2 style="font-size:clamp(1.7rem,3.4vw,2.4rem)">Send us a message.</h2>
<form class="form" id="contact-form" novalidate>
<div class="two-col"><div><label for="f-name">Your name</label><input class="field" id="f-name" name="name" autocomplete="name" required></div>
<div><label for="f-contact">Phone or email</label><input class="field" id="f-contact" name="contact" autocomplete="email" required></div></div>
<div><label for="f-need">What is it for?</label><select class="field" id="f-need" name="need"><option>Car or truck</option><option>Boat</option><option>Solar or home storage</option><option>Scooter or motorcycle</option><option>Tools, charger or household</option><option>Fleet or business</option><option>Something else</option></select></div>
<div><label for="f-msg">Details</label><textarea class="field" id="f-msg" name="message" placeholder="Make and year, boat engine, battery code or size. Anything helps."></textarea></div>
<div class="btn-row"><button class="btn btn-volt" type="submit">Send by email</button></div>
</form>
<div class="form-out" id="form-out" hidden role="status"></div></div>
<div><h2 style="font-size:clamp(1.7rem,3.4vw,2.4rem)">Find us.</h2>
<dl class="facts" style="margin-bottom:28px">
<div><dt>Address</dt><dd>{addr()}</dd></div>
<div><dt>Phone</dt><dd>{phone(True)}<p style="margin:10px 0 0">{ph('WhatsApp to confirm')}</p></dd></div>
<div><dt>Email</dt><dd>{email()}</dd></div>
<div><dt>Opening hours</dt><dd>{ph('Bonaire hours to confirm')}</dd></div>
<div><dt>Facebook</dt><dd><a href="{FB}" rel="noopener">Battery Solutions Bonaire</a>, automotive parts store. {PROOF}.</dd></div>
<div><dt>Payment</dt><dd>{ph('Payment methods to confirm')}</dd></div>
</dl>
<p class="note-box" style="margin-top:0">Our head office on Curaçao: Orionweg 5, Kaya A, Zeelandia. info@bsc-curacao.com</p></div>
</div></section>'''
page('contact.html', 'Contact and Find Us | Battery Solutions Bonaire',
     'Contact Battery Solutions Bonaire for car, boat, solar and scooter batteries. Send an email, call us, or find us on Bonaire.', body, jsonld=store_ld(), js=('site.js', 'contact.js'))

# ---------------------------------------------------------------- finder
def ex(cat, pred, n=4):
    out = []
    for r in CAT[cat]:
        if r['img'] and pred(r):
            t = r['name'] if (not r['brand'] or r['brand'].lower() in r['name'].lower() or r['brand'] == 'LP') else f"{r['brand']} {r['name']}"
            out.append({'n': t, 'img': r['img'], 'w': r['w'], 'h': r['h'], 'href': f'batteries/{CAT_BY_KEY[cat]["slug"]}.html#{r["id"]}'})
        if len(out) >= n:
            break
    return out


def nm(*subs):
    return lambda r: all(s.lower() in (r['name'] + ' ' + r['code']).lower() for s in subs)


def anyof(*preds):
    return lambda r: any(p(r) for p in preds)


F = lambda f: (lambda r: f in r['facets'])
RES = {
    'car.startstop': dict(title='An AGM or EFB start-stop battery.', lead='Your engine switches off and restarts at every stop. That needs a battery built for it.',
        why=['Start-stop batteries handle frequent charging and discharging. Normal batteries do not.', 'AGM is spill-proof, vibration-resistant and maintenance-free, with high power delivery.', 'EFB is a sealed, tougher wet-cell battery, also made for start-stop.'],
        look=['Choose AGM or EFB, never a plain battery.', 'Match the CCA your car asks for.', 'AGM may last 5 to 7 years. A standard battery lasts 3 to 5.'],
        cat='car-and-truck', facet='Start-stop', examples=ex('automotive', anyof(nm('AGM start-stop'), nm('EFB'), nm('Varta Silver Dynamic AGM')), 4)),
    'car.standard': dict(title='A standard car battery.', lead='Without start-stop, a conventional battery does the job.',
        why=['Cars without start-stop run on a conventional battery, like the Varta Silver Dynamic or VMF ranges.', 'A car battery typically lasts 3 to 5 years, depending on climate, driving habits and maintenance.', 'An AGM battery is an upgrade that may last 5 to 7 years.'],
        look=['Match the size and terminal layout of your current battery.', 'Check the CCA, the starting strength.'],
        cat='car-and-truck', facet='', examples=ex('automotive', lambda r: r['code'] in ('54464', 'D15', 'E39', '54587'), 4)),
    'car.truck': dict(title='A Truckline heavy duty battery.', lead='Built for vans, distribution vehicles and farm vehicles.',
        why=['Truckline batteries are made for commercial vehicles with standard energy needs, such as distribution vehicles and agricultural vehicles.', 'Fleet and commercial clients get special rates.'],
        look=['Ask about bulk and fleet rates.', 'Bring one for a free test.'],
        cat='car-and-truck', facet='Truck and commercial', examples=ex('automotive', F('Truck and commercial'), 4)),
    'car.unsure': dict(title='Bring it in. We test it free.', lead='We check the battery and the alternator, and tell you what fits.',
        why=['Start-stop cars need AGM or EFB. Normal batteries are not built for them.', 'A car battery typically lasts 3 to 5 years. AGM may last 5 to 7.', 'The free test tells you if it is even the battery.'],
        look=['Bring the car and, if you can, the old battery.', 'We recommend AGM or EFB if the car has start-stop.'],
        cat='car-and-truck', facet='', examples=ex('automotive', anyof(nm('AGM start-stop'), nm('Varta Silver Dynamic AGM'), F('Maintenance-free')), 4)),
    'boat.start': dict(title='A starting battery with strong CCA.', lead='Short, strong bursts to crank the engine.',
        why=['Starting batteries are rated by CCA, how hard they can crank the engine.', 'Sealed AGM and maintenance-free batteries need no topping up.'],
        look=['Check the CCA against your engine.', 'Choose sealed, maintenance-free types.'],
        cat='marine', facet='', examples=ex('marine', anyof(nm('Optima'), nm('Odyssey')), 4)),
    'boat.house': dict(title='A deep cycle battery.', lead='Lights, fridge and electronics need steady power, not a burst.',
        why=['Deep cycle batteries are built for cyclic deep discharge.', 'VMF deep cycle batteries use extra robust materials and fleece technology.'],
        look=['Size it by Ah, the amp hours.', 'Keep it on an onboard charger between trips.'],
        cat='deep-cycle-solar', facet='AGM', examples=ex('deepCycle', lambda r: r['img'] and r['brand'] in ('VMF', 'Ecobat') and 'AGM' in r['facets'] and 'dc' in r['name'].lower() or r['name'].lower().startswith('ecobat edc'), 4)),
    'boat.both': dict(title='A dual purpose marine battery.', lead='One battery that starts the engine and runs the house loads.',
        why=['Dual purpose and semi traction batteries are made to do both jobs.', 'Optima Blue Top is listed for starting and deep cycle use.'],
        look=['Check both CCA and capacity.', 'Ask us to size it for your boat.'],
        cat='marine', facet='', examples=ex('marine', anyof(nm('Dynac'), nm('Sportline'), nm('Blue Top')), 4)),
    'solar.small': dict(title='A small sealed deep cycle battery.', lead='6V and 12V units from 0.8Ah to 20Ah.',
        why=['Sealed AGM batteries are maintenance-free.', 'They suit RV, renewable and small power uses.'],
        look=['Match the voltage, 6V or 12V.', 'Check the terminal type and size.'],
        cat='deep-cycle-solar', facet='', examples=ex('deepCycle', lambda r: r['img'] and any(k in r['name'] for k in ('SLA', 'ELC', '12LS')), 4)),
    'solar.big': dict(title='A large 12V deep cycle battery.', lead='For solar storage, pick capacity in Ah and plan for the load.',
        why=['Deep cycle batteries are built for cyclic deep discharge.', 'Large units on our range go up to 280Ah.'],
        look=['Size the bank by Ah and by how long you need to run.', 'Use PV cable for the panel side.'],
        cat='deep-cycle-solar', facet='', examples=ex('deepCycle', lambda r: r['img'] and any(k in r['name'] for k in ('DC140', 'DC210', 'DC280', 'EDC12-110', 'DC125', 'DC104')), 4)),
    'solar.unsure': dict(title='Let us size it with you.', lead='Send the panels, the load and the hours you need.',
        why=['Capacity in Ah tells you how much energy the battery stores.', 'We can order sizes that are not listed.'],
        look=['Bring a list of what must run.', 'Ask about PV solar cable too.'],
        cat='deep-cycle-solar', facet='', examples=ex('deepCycle', lambda r: r['img'] and r['brand'] in ('VMF', 'Ecobat'), 4)),
    'scooter.code': dict(title='Match it by code.', lead='Bike batteries are sold by code, like YTX7A-BS.',
        why=['The code is printed on your current battery.', 'AGM batteries are maintenance-free and vibration-resistant.'],
        look=['Read the code on the old battery.', 'Search the range by that code.'],
        cat='motorcycle-scooter', facet='', examples=ex('motorcycle', lambda r: True, 4)),
    'scooter.nocode': dict(title='Bring the old battery.', lead='We read the code and match it.',
        why=['Most bike batteries carry a code like YTX7A-BS.', 'We test the old one for free first.'],
        look=['Bring the old battery or the bike.', 'We read the code and match it.'],
        cat='motorcycle-scooter', facet='', examples=ex('motorcycle', lambda r: True, 4)),
    'scooter.lithium': dict(title='A lithium battery.', lead='NOCO lithium batteries are on the range.',
        why=['Lithium Iron Phosphate is a different chemistry from AGM.', 'Check that the size and terminals fit your bike.'],
        look=['Ask us before you swap.', 'Match the code, like YTX7A-BS.'],
        cat='motorcycle-scooter', facet='Lithium', examples=ex('motorcycle', F('Lithium'), 4)),
    'tools.jump': dict(title='A NOCO Boost jump starter.', lead='From 500A for a small engine to 4250A for the big ones.',
        why=['A jump starter starts a flat 12V battery without a second car.', 'The Boost range covers sport, plus, X, HD and Pro sizes.'],
        look=['Pick the amps for your engine size.', 'Add a protection case.'],
        cat='chargers-jump-starters', facet='Jump starter', examples=ex('chargers', F('Jump starter'), 4)),
    'tools.charge': dict(title='A battery charger or maintainer.', lead='Keep the battery topped up when it sits.',
        why=['NOCO Genius chargers suit one battery.', 'Onboard GEN chargers stay on the boat. Ecobat chargers serve workshops.'],
        look=['Match the voltage, 6V, 12V or 24V.', 'Pick the amps for the battery size.'],
        cat='chargers-jump-starters', facet='', examples=ex('chargers', anyof(nm('GENIUS'), nm('EBC'), nm('GEN5X2')), 4)),
    'tools.household': dict(title='A Duracell or Varta AA and AAA charger.', lead='Rechargeable power for the house.',
        why=['Chargers from Duracell and Varta take AA and AAA batteries.', 'Some kits include batteries.'],
        look=['Check charge time.', 'Check whether batteries are included.'],
        cat='household', facet='', examples=ex('household', lambda r: True, 4)),
}
STEPS = {
    'car': dict(q='Does the engine switch off at red lights?', opts=[('startstop', 'Yes, it has start-stop', 'The engine stops and restarts by itself.'), ('standard', 'No, it runs all the time', 'A regular car.'), ('truck', 'It is a truck, van or commercial vehicle', 'Distribution or agricultural vehicles.'), ('unsure', 'I am not sure', 'We will help you find out.')]),
    'boat': dict(q='What should the battery do?', opts=[('start', 'Start the engine', 'Short, strong bursts.'), ('house', 'Run the lights and electronics', 'Fridge, lights, radio.'), ('both', 'Both', 'One battery for everything.')]),
    'solar': dict(q='How big is the job?', opts=[('small', 'Small system', '6V and 12V, 0.8 to 20Ah.'), ('big', 'Big storage', '12V deep cycle, up to 280Ah.'), ('unsure', 'I am not sure', 'We size it with you.')]),
    'scooter': dict(q='Do you know the battery code?', opts=[('code', 'Yes, I know the code', 'Like YTX7A-BS.'), ('nocode', 'No, I do not', 'We read it from the old battery.'), ('lithium', 'I want lithium', 'NOCO lithium batteries.')]),
    'tools': dict(q='What do you need?', opts=[('jump', 'A jump starter', 'For a flat battery on the road.'), ('charge', 'A charger or maintainer', 'Keep batteries topped up.'), ('household', 'AA and AAA for the house', 'Rechargeable power.')]),
}
FIRST = [('car', 'Car, SUV or truck', 'Daily driver, van or pickup'), ('boat', 'Boat', 'Starting and house batteries'), ('solar', 'Solar or home storage', 'Panels, RV and renewable power'),
         ('scooter', 'Scooter or motorcycle', 'Matched by code'), ('tools', 'Tools, chargers or household', 'Jump starters, chargers, AA and AAA')]
FD = dict(first=FIRST, steps=STEPS, results=RES)
body = f'''<section class="page-head dark halftone"><div class="wrap"><div><h1>Find the right battery in two quick questions.</h1>
<p class="lede">Tell us what it powers. We point you to the battery type that fits, and to real models on our range.</p></div></div></section>
<section class="section"><div class="wrap"><div class="finder" id="finder" aria-live="polite">
<noscript><p>The finder needs JavaScript. Browse the <a href="batteries/index.html">batteries</a> instead, or <a href="contact.html#form">ask us</a>.</p></noscript></div></div></section>
<script type="application/json" id="finder-data">{json.dumps(FD, ensure_ascii=False)}</script>'''
page('battery-finder.html', 'Battery Finder | Find the Right Car, Boat, Solar or Scooter Battery | Battery Solutions Bonaire',
     'Answer two quick questions and get the right battery type for your car, boat, solar system, scooter or tools, with real models and a free test.', body, js=('site.js', 'finder.js'))

print('built', len([f for f in os.listdir(ROOT) if f.endswith('.html')]) + len(os.listdir(os.path.join(ROOT, 'batteries'))), 'pages')
