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

# ---- extended checks ----
args = sys.argv[2:]
base = args[args.index('--baseline') + 1] if '--baseline' in args else None
rd = open(os.path.join(root, '_redirects')).read()
for need in ('/go/book ', '/go/review ', '/go/search ', '/go/downsizing '):
    if need not in rd: errs.append(f'_redirects missing rule {need.strip()}')
if re.search(r'/go/downsizing (\S+) 302', rd) is None: errs.append('/go/downsizing is not a 302 redirect')
for d in re.findall(r'<lastmod>(.*?)</lastmod>', sm):
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', d): errs.append(f'bad lastmod {d}')
new_pages = set(pages)
if base:
    bp = set()
    for dp, _, fn in os.walk(base):
        for f in fn:
            if f.endswith('.html'):
                rel = '/' + os.path.relpath(os.path.join(dp, f), base).replace('index.html', '').replace('\\', '/')
                bp.add('/404.html' if rel.endswith('404.html') else rel)
    for u in sorted(bp - set(pages)): errs.append(f'existing URL missing from build: {u}')
    new_pages = set(pages) - bp
    print(f'{len(bp)} baseline pages preserved; {len(new_pages)} new pages: ' + ', '.join(sorted(new_pages)))
BAD = ('Placeholder', 'EXAMPLE ONLY', 'TEST CLIENT', 'TODO:', 'lorem', 'Lorem', 'example-guide', 'example-article', 'example-case')
for pth in sorted(new_pages):
    t = open(os.path.join(root, pth.strip('/'), 'index.html'), encoding='utf8').read()
    main = re.search(r'<main>(.*)</main>', t, re.S).group(1)
    for b in BAD:
        if b in main: errs.append(f'{pth}: contains {b!r}')
    for w in ('webinar.garyseid.com', 'Register', 'webinar-slot'):
        if w in main: errs.append(f'{pth}: unfinished webinar content ({w})')
    if 'noindex' in t: errs.append(f'{pth}: new page is noindex')
    levels = [int(x) for x in re.findall(r'<h([1-6])[ >]', main)]
    for a, b in zip(levels, levels[1:]):
        if b > a + 1: errs.append(f'{pth}: heading level jumps h{a} to h{b}')
    if re.search(r'<img(?![^>]*\balt=)', main): errs.append(f'{pth}: image without alt')
    if re.search(r'<a[^>]*>\s*</a>', main): errs.append(f'{pth}: empty link')
    if re.search(r'<th>', main): errs.append(f'{pth}: table header without scope')
    if '<html lang="en">' not in t: errs.append(f'{pth}: missing html lang')
    ids2 = re.findall(r' id="([^"]+)"', main)
    if len(ids2) != len(set(ids2)): errs.append(f'{pth}: duplicate element ids')
rc = open(os.path.join(root, 'resources', 'index.html'), encoding='utf8').read()
for grp in re.findall(r'<div class="stack rc-group"[^>]*>(.*?)</div></div>', rc, re.S):
    if 'class="rc-card' not in grp: errs.append('empty category on /resources/')
print(f'{len(pages)} pages, {len(locs)} sitemap URLs')
for w in warn: print('WARN', w)
for e in errs: print('ERROR', e)
sys.exit(1 if errs else 0)
