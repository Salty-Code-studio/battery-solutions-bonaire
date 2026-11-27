# HANDOFF: Battery Solutions Bonaire concept site

Static, multi-page sales mockup. Every page is `noindex, nofollow`, and `robots.txt` disallows all. Relative links only, so it works from `/battery-solutions-bonaire/` on GitHub Pages. Not pushed, no GitHub repo yet.

## Why it exists
`audit/source/bsc-bonaire-home.html` is a blank, noindex page that meta-refreshes to facebook.com/battsolutionsbonaire. Google has no Bonaire site. This mockup shows what a real one looks like.

## Pages (18)
- `index.html` home, with finder entry and Store JSON-LD
- `batteries/index.html` hub, plus `car-and-truck`, `marine`, `deep-cycle-solar`, `motorcycle-scooter`, `chargers-jump-starters`, `household`, `cables` (288 products, filter by type, brand, search)
- `battery-finder.html` three-step picker
- `services.html`, `free-battery-test.html`, `trade-in-recycling.html`, `fleet-commercial.html`
- `brands.html`, `faq.html` (with search and FAQPage JSON-LD), `about.html`, `contact.html` (Store JSON-LD, form opens WhatsApp link or mailto, no backend)

## Where content came from
- Products, specs, images, categories: `Products-5pe2CZ76.js` from bsc-curacao.com, extracted by `tools/extract_catalog.mjs` into `tools/catalog.raw.json`. This is the CURACAO range. Confirm what Bonaire actually stocks.
- FAQ answers: `Faq-RnIqwI2l.js`. Services and offers: `Hero-DtwCuAPN.js` popup. Story, "formerly ZAP Batteries", Green Force, Caribbean dealer for VMF, Duracell and Procell: Curaçao home page meta and press notes.
- Brand logos: VMF, Varta, Duracell, Procell, NOCO from the Curaçao About chunk. Optima, Rolls and LP have no logo in the sources, so they show as text tiles.
- Palette: BSC globe mark (deep teal #095759, olive, yellow #ccc93f from the site CSS), pushed to ink #041f20 plus electric "volt" #d9f23a. Fonts: Barlow Semi Condensed (headings) and Barlow (body). The halftone dots echo the globe mark.
- Bonaire facts (from their Facebook About page, via coordinator): Kaya Rotterdam 22, Kralendijk; +599 701 5759; info@bsc-bonaire.com; Automotive Parts Store; price range $; "92% recommend on Facebook (10 reviews)".

## Data fixes applied to the Curaçao catalogue (tools/lib.py)
- Brand taken from the product name when the source brand field disagreed (for example Optima Blue Top was tagged NOCO or VMF). "Landport" shown as LP, "Rollls" fixed to Rolls.
- Product descriptions dropped when they named a different brand than the product.
- Cable sizes relabelled "Cross-section" where the source said "Length: 35mm". Empty spec rows removed. Em-dashes in source copy replaced.
- 150 photos exist; many products (mostly small deep cycle and motorcycle sizes) have none and show a battery outline.

## Placeholders and open items
Still placeholders (dashed chips on the site):
1. Bonaire opening hours ("Bonaire hours to confirm"). Do NOT reuse Curaçao hours (Mon to Fri 08:00 to 18:00, Sat 08:30 to 17:00).
2. Bonaire recycling partner ("Bonaire recycling partner to confirm"). Green Force is only confirmed for Curaçao.
To confirm with the client:
3. WhatsApp is not confirmed on +599 701 5759. The button reads "Call or WhatsApp" and links to wa.me/5997015759. The form's "Send by WhatsApp link" uses the same number. Edit `CONFIG` in `js/contact.js` if it changes.
4. Payment methods (Visa, Mastercard, PayPal, bank transfer), free test, trade-in and fleet rates come from the Curaçao site. Confirm they apply on Bonaire.
5. Domain. JSON-LD has no `url` or `image`. The commented-out Odoo chat script on the Curaçao page mentions odoo.bsc-bonaire.com, so a bsc-bonaire domain may exist (email uses it).
6. The Facebook review stat is shown on home and contact only as "92% recommend on Facebook (10 reviews)". No quotes.
7. Do not use "BSC Bonaire, Kaya Londres 22". That is an unrelated pool company.
8. Before launch: remove noindex and robots.txt Disallow, add canonical and og tags, and the concept bar.

## Rebuild
```
python3 tools/fetch_assets.py   # needs Pillow; downloads photos and logos into img/ as WebP
python3 tools/build.py          # regenerates every HTML page and img/halftone.svg
python3 -m http.server 8871     # preview
node tools/check.mjs            # links, console, 404, overflow, noindex at 375 and 1440 (needs playwright-core)
```
Edit `tools/build.py`, `tools/lib.py`, `css/site.css`, `js/*.js`. Never edit the generated HTML.
