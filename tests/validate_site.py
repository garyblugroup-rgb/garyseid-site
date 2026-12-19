"""Validate a built site directory: python3 tests/validate_site.py <site_dir> [--live]
Checks: internal links resolve, canonical = own URL, one H1, JSON-LD parses and @id refs resolve,
sitemap URLs exist and non-sitemap indexable pages are listed, forms/booking preserved on key pages."""
import json, os, re, sys, html
from html.parser import HTMLParser

root = sys.argv[1]
BASE = 'https://www.garyseid.com'
errs, warn = [], []

class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.links = []; s.ids = set(); s.h1 = 0; s.canon = None; s.ld = []; s._ld = False; s.noindex = False; s.forms = []
    def handle_starttag(s, tag, a):
        a = dict(a)
        if 'id' in a: s.ids.add(a['id'])
        if tag == 'a' and a.get('href'): s.links.append(a['href'])
        if tag == 'h1': s.h1 += 1
        if tag == 'link' and a.get('rel') == 'canonical': s.canon = a.get('href')
        if tag == 'meta' and a.get('name') == 'robots' and 'noindex' in a.get('content', ''): s.noindex = True
        if tag == 'script' and a.get('type') == 'application/ld+json': s._ld = True; s.ld.append('')
        if tag == 'form': s.forms.append(a)
    def handle_endtag(s, tag):
        if tag == 'script': s._ld = False
    def handle_data(s, d):
        if s._ld: s.ld[-1] += d

pages = {}
for dp, _, fn in os.walk(root):
    for f in fn:
        if f.endswith('.html'):
            full = os.path.join(dp, f)
            rel = '/' + os.path.relpath(full, root).replace('index.html', '').replace('\\', '/')
            if rel.endswith('404.html'): rel = '/404.html'
            p = P(); p.feed(open(full, encoding='utf8').read()); pages[rel] = p

redirects = {l.split()[0] for l in open(os.path.join(root, '_redirects')) if l.startswith('/go/')}
def exists(path):
    path = path.split('#')[0].split('?')[0]
    if path in pages: return True
    if path.rstrip('/') in redirects: return True
    return os.path.exists(os.path.join(root, path.lstrip('/')))

for path, p in pages.items():
    for l in p.links:
        if l.startswith('/'):
            if not exists(l): errs.append(f'{path}: broken internal link {l}')
            elif '#' in l and l.split('#')[0] in pages and l.split('#')[1] and l.split('#')[1] not in pages[l.split('#')[0]].ids:
                warn.append(f'{path}: anchor not found {l}')
        elif l.startswith('#') and len(l) > 1 and l[1:] not in p.ids:
            errs.append(f'{path}: broken in-page anchor {l}')
    if p.h1 != 1 and path != '/404.html': errs.append(f'{path}: {p.h1} H1 elements')
    exp = BASE + (path if path != '/404.html' else '/')
    if p.canon != exp: errs.append(f'{path}: canonical {p.canon} != {exp}')
    ids = set(); refs = set()
    for blob in p.ld:
        try: obj = json.loads(blob)
        except Exception as e: errs.append(f'{path}: JSON-LD invalid: {e}'); continue
        def walk(o):
            if isinstance(o, dict):
                if '@id' in o and '@type' in o: ids.add(o['@id'])
                elif list(o.keys()) == ['@id']: refs.add(o['@id'])
                for v in o.values(): walk(v)
            elif isinstance(o, list):
                for v in o: walk(v)
        walk(obj)
    for r in refs:
        # ids defined on this page or the shared entity ids (#org/#agent/#person live on every page)
        if '#' in r and r not in ids and not r.startswith(BASE + '/#'): errs.append(f'{path}: dangling @id {r}')

sm = open(os.path.join(root, 'sitemap.xml')).read()
locs = re.findall(r'<loc>(.*?)</loc>', sm)
for u in locs:
    pth = u.replace(BASE, '')
    if pth not in pages: errs.append(f'sitemap URL has no page: {u}')
    elif pages[pth].noindex: errs.append(f'sitemap lists noindex page: {u}')
listed = {u.replace(BASE, '') for u in locs}
for pth, p in pages.items():
    if not p.noindex and pth not in listed and pth != '/404.html': warn.append(f'indexable page not in sitemap: {pth}')
if len(locs) != len(set(locs)): errs.append('duplicate sitemap URLs')

for need in ('/contact/', '/home-value/'):
    f = pages[need].forms
    if not any(x.get('data-netlify') == 'true' and x.get('data-netlify-recaptcha') == 'true' and x.get('action') == '/thanks/' for x in f):
        errs.append(f'{need}: Netlify form/reCAPTCHA/thanks action not intact')
html_all = lambda p: open(os.path.join(root, p.strip('/'), 'index.html') if p != '/' else os.path.join(root, 'index.html'), encoding='utf8').read()
for pth in pages:
    t = html_all(pth) if pth != '/404.html' else open(os.path.join(root, '404.html'), encoding='utf8').read()
    if 'WT-YYYBBGFE' not in t: errs.append(f'{pth}: Follow Up Boss tracker missing')
print(f'{len(pages)} pages, {len(locs)} sitemap URLs')
for w in warn: print('WARN', w)
for e in errs: print('ERROR', e)
sys.exit(1 if errs else 0)
