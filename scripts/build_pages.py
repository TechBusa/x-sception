"""Build one static page per product (p/<id>/index.html), sitemap.xml and robots.txt
from the PRODUCTS list in index.html, so Google can index each piece.
Run from the repo root after changing PRODUCTS:  python scripts/build_pages.py
"""
import html, json, os, re, shutil
from datetime import date

SITE = 'https://x-seption.co.za/'
WA = '27722756933'
GROUP = {'tees': 'Tees', 'shirts': 'Shirts', 'knitwear': 'Knitwear', 'sets': 'Sets', 'tops': 'Tops', 'jackets': 'Jackets',
         'jeans': 'Jeans', 'pants': 'Pants', 'shoes': 'Shoes', 'boots': 'Boots', 'sneakers': 'Sneakers',
         'underwear': 'Underwear & swim', 'socks': 'Socks'}

src = open('index.html', encoding='utf-8').read()
items = [json.loads(m) for m in re.findall(r'^    (\{"id": .*\}),?$', src, flags=re.M)]
assert items, 'no PRODUCTS found'


def rand(n):
    return 'R' + format(int(n), ',').replace(',', ' ')


def clean_first(it):
    # the clean photo leads; campaign pictures (NAME-0.webp) are skipped where possible
    for im in it['imgs']:
        if not im.endswith('-0.webp'):
            return im
    return it['imgs'][0]


e = html.escape
shutil.rmtree('p', ignore_errors=True)
urls = [SITE]
for it in items:
    pid, name, brand = it['id'], it['name'], it.get('brand', '')
    group = GROUP.get(it['group'], it['group'].title())
    full = (brand + ' ' if brand else '') + name
    img = clean_first(it)
    price, was, sale = it.get('price'), it.get('was'), it.get('sale', '')
    where = 'Nelson Mandela Square (Sandton) and Eastgate (Bedfordview)'
    if price:
        price_html = f'<p class="price">{rand(price)}' + (f' <s>{rand(was)}</s>' if was else '') + '</p>'
        desc = f'{full} at X-SEPTION, {rand(price)}' + (f' ({sale}, was {rand(was)})' if was else '') + f'. {group}. In store at {where}.'
    else:
        price_html = f'<p class="price">{e(sale)} · up to 70% off · ask for price</p>' if sale else '<p class="price">Ask for price</p>'
        desc = f'{full} at X-SEPTION. {group}' + (f', {sale}: up to 70% off' if sale else '') + f'. In store at {where}.'
    ld = {'@context': 'https://schema.org', '@type': 'Product', 'name': full, 'image': [SITE + i for i in it['imgs'] if not i.endswith('-0.webp')] or [SITE + img],
          'description': desc, 'sku': pid, 'category': group, 'url': f'{SITE}p/{pid}/'}
    if brand:
        ld['brand'] = {'@type': 'Brand', 'name': brand}
    if price:
        ld['offers'] = {'@type': 'Offer', 'price': str(price), 'priceCurrency': 'ZAR', 'availability': 'https://schema.org/InStock',
                        'url': f'{SITE}p/{pid}/', 'seller': {'@type': 'Organization', 'name': 'X-SEPTION'}}
    msg = f'Hello X-SEPTION, I would like to check availability of this piece.\nPiece: {full}\nLink: {SITE}p/{pid}/'
    wa = f'https://wa.me/{WA}?text=' + re.sub(r'[^A-Za-z0-9._~-]', lambda m: ''.join('%%%02X' % b for b in m.group(0).encode()), msg)
    thumbs = ''.join(f'<img src="../../{e(i)}" alt="" loading="lazy">' for i in it['imgs'] if i != img)
    page = f'''<!doctype html>
<html lang="en-ZA"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)} | X-SEPTION Sandton &amp; Eastgate</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}p/{pid}/">
<meta property="og:type" content="product"><meta property="og:title" content="{e(full)} | X-SEPTION">
<meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{SITE}{e(img)}"><meta property="og:url" content="{SITE}p/{pid}/">
<link rel="icon" href="../../assets/icons/icon-192.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<style>body{{margin:0;background:#F4F1EB;color:#0F0F0F;font-family:Georgia,serif}}a{{color:inherit}}
.w{{max-width:1100px;margin:auto;padding:16px}}header{{display:flex;justify-content:space-between;align-items:center;padding:8px 0 16px;letter-spacing:.08em}}
header a{{text-decoration:none}}.g{{display:grid;gap:28px}}@media(min-width:800px){{.g{{grid-template-columns:1.1fr 1fr}}}}
.main{{width:100%;border-radius:14px;background:#fff;aspect-ratio:4/5;object-fit:cover}}.t{{display:flex;gap:8px;margin-top:8px;overflow:auto}}
.t img{{width:72px;height:90px;object-fit:cover;border-radius:8px}}.b{{font-size:.75rem;letter-spacing:.2em;text-transform:uppercase;color:#7E6224}}
h1{{font-weight:400;font-size:2.2rem;line-height:1.05;margin:.3rem 0}}.price{{font-size:1.2rem;font-weight:600;color:#B4271E}}.price s{{color:#5E5D59;font-weight:400}}
.btn{{display:inline-block;margin:6px 6px 0 0;padding:13px 20px;border-radius:999px;background:#C9A961;text-decoration:none;font:600 .75rem sans-serif;letter-spacing:.14em;text-transform:uppercase}}
.btn.o{{background:none;border:1px solid #0F0F0F}}p{{line-height:1.55}}</style></head>
<body><div class="w"><header><a href="../../"><strong>X-SEPTION</strong></a><a href="../../#catalogue">Catalogue</a></header>
<div class="g"><div><img class="main" src="../../{e(img)}" alt="{e(full)}"><div class="t">{thumbs}</div></div>
<div><p class="b">{e(brand or 'X-SEPTION')}</p><h1>{e(name)}</h1>{price_html}
<p>{e(group)} · {'Formal &amp; casual' if it.get('line') == 'any' else e(it.get('line', '').title())}</p>
<p>In store at Nelson Mandela Square, Shop 39 (010 226 9475) and Eastgate, Shop U123 (011 622 3511). Stock and sizes change quickly, so check on WhatsApp before you visit.</p>
<a class="btn" href="{wa}">Check availability on WhatsApp</a><a class="btn o" href="../../?piece={pid}">View in catalogue</a></div></div></div></body></html>
'''
    os.makedirs(f'p/{pid}', exist_ok=True)
    open(f'p/{pid}/index.html', 'w', encoding='utf-8', newline='\n').write(page)
    urls.append(f'{SITE}p/{pid}/')

today = date.today().isoformat()
open('sitemap.xml', 'w', encoding='utf-8', newline='\n').write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + ''.join(f'  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n' for u in urls) + '</urlset>\n')
open('robots.txt', 'w', encoding='utf-8', newline='\n').write(f'User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n')
print(len(items), 'product pages,', len(urls), 'sitemap URLs')
