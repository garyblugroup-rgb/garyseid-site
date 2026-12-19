"""
content_engine.py - content collection for garyseid.com (standard library only).

Reads Markdown files with YAML front matter from /content, validates them, and
renders them into the site's existing page shell. build_netlify.py calls
load_content() and render_all(); everything else (layout, SEO tags, canonical
URLs, breadcrumbs, structured data, sitemap entries, Resource Center listings,
related links, calls to action) is derived from the front matter.

See CONTENT-GUIDE.md for the field reference. Nothing here fabricates content:
only items with `status: published` are built; `draft` and `example` items are
skipped unless the build is run with --preview-drafts.
"""
import datetime
import html
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT_DIR = os.path.join(ROOT, 'content')
BASE = 'https://www.garyseid.com'
BOOKING_SHORT = '/go/downsizing'          # redirect set in build_netlify.py SHORTLINKS
PHONE_HREF = 'tel:+13144946038'
ID_PERSON = BASE + '/#person'
ID_AGENT = BASE + '/#agent'
ID_ORG = BASE + '/#org'

INVENTORY_KEYS = ('market', 'decision', 'property', 'proof', 'next_question')
ADDRESS_RE = re.compile(r'\b\d{2,5}\s+(?:[NSEW]\.?\s+)?[A-Z][A-Za-z]+(?:\s[A-Z][A-Za-z]+)?\s(?:St|Street|Ave|Avenue|Rd|Road|Dr|Drive|Ln|Lane|Ct|Court|Blvd|Way|Pl|Place|Ter|Terrace)\b')
TYPES = ('guide', 'article', 'case-study', 'webinar', 'video', 'market-guide')
STATUSES = ('published', 'draft', 'example')
CTA_KINDS = ('downsize', 'buyer', 'seller', 'move', 'buysell')
RESERVED_SLUGS = {'webinars', 'videos', 'index'}
WEBINAR_HOST = 'https://webinar.garyseid.com/'


class ContentError(Exception):
    pass


# --------------------------------------------------------------------------
# YAML subset parser: maps, lists, lists of maps, inline lists, quoted and
# plain scalars, | and > block scalars, # comments. No anchors/tags/flow maps.
# --------------------------------------------------------------------------
def _split_inline(s):
    out, cur, q = [], '', None
    for ch in s:
        if q:
            cur += ch
            if ch == q:
                q = None
        elif ch in '"\'':
            q = ch
            cur += ch
        elif ch == ',':
            out.append(cur)
            cur = ''
        else:
            cur += ch
    if cur.strip():
        out.append(cur)
    return out


def _scalar(s):
    s = s.strip()
    if s == '' or s == '~' or s == 'null':
        return None if s in ('~', 'null') else ''
    if s[0] == '"' and s[-1] == '"' and len(s) >= 2:
        return json.loads(s)
    if s[0] == "'" and s[-1] == "'" and len(s) >= 2:
        return s[1:-1].replace("''", "'")
    if s[0] == '[' and s[-1] == ']':
        return [_scalar(p) for p in _split_inline(s[1:-1])]
    if s in ('true', 'True'):
        return True
    if s in ('false', 'False'):
        return False
    if re.fullmatch(r'-?\d+', s):
        return int(s)
    return s


def _strip_comment(s):
    q = None
    for i, ch in enumerate(s):
        if q:
            if ch == q:
                q = None
        elif ch in '"\'':
            q = ch
        elif ch == '#' and (i == 0 or s[i - 1] == ' '):
            return s[:i].rstrip()
    return s


_KEY = re.compile(r'^([A-Za-z_][A-Za-z0-9_\-]*):(?:\s+(.*)|)$')


class _Y:
    def __init__(self, text):
        self.lines = text.split('\n')
        self.i = 0

    def _skip(self):
        while self.i < len(self.lines):
            t = self.lines[self.i]
            if t.strip() == '' or t.lstrip().startswith('#'):
                self.i += 1
            else:
                break

    def _indent(self, t):
        return len(t) - len(t.lstrip(' '))

    def parse(self):
        self._skip()
        if self.i >= len(self.lines):
            return {}
        return self._node(self._indent(self.lines[self.i]))

    def _node(self, indent):
        self._skip()
        t = self.lines[self.i]
        if t.lstrip().startswith('- ') or t.strip() == '-':
            return self._list(indent)
        return self._map(indent)

    def _block_scalar(self, indent, style):
        buf = []
        while self.i < len(self.lines):
            t = self.lines[self.i]
            if t.strip() == '':
                buf.append('')
                self.i += 1
                continue
            if self._indent(t) <= indent:
                break
            buf.append(t)
            self.i += 1
        while buf and buf[-1] == '':
            buf.pop()
        if not buf:
            return ''
        ind = min(self._indent(b) for b in buf if b.strip())
        buf = [b[ind:] if b.strip() else '' for b in buf]
        if style.startswith('|'):
            return '\n'.join(buf)
        paras, cur = [], []
        for b in buf:
            if b == '':
                if cur:
                    paras.append(' '.join(cur))
                    cur = []
            else:
                cur.append(b)
        if cur:
            paras.append(' '.join(cur))
        return '\n\n'.join(paras)

    def _map(self, indent):
        out = {}
        while True:
            self._skip()
            if self.i >= len(self.lines):
                break
            t = self.lines[self.i]
            if self._indent(t) != indent or t.lstrip().startswith('- '):
                break
            m = _KEY.match(_strip_comment(t.strip()))
            if not m:
                raise ContentError('Front matter line is not "key: value": %r' % t.strip())
            key, val = m.group(1), (m.group(2) or '').strip()
            self.i += 1
            if val in ('|', '>', '|-', '>-'):
                out[key] = self._block_scalar(indent, val)
            elif val == '':
                self._skip()
                if self.i < len(self.lines):
                    nt = self.lines[self.i]
                    ni = self._indent(nt)
                    if ni > indent or (ni == indent and nt.lstrip().startswith('- ')):
                        out[key] = self._node(ni)
                        continue
                out[key] = None
            else:
                out[key] = _scalar(val)
        return out

    def _list(self, indent):
        out = []
        while True:
            self._skip()
            if self.i >= len(self.lines):
                break
            t = self.lines[self.i]
            if self._indent(t) != indent or not (t.lstrip().startswith('- ') or t.strip() == '-'):
                break
            rest = _strip_comment(t.strip()[1:].strip())
            if rest == '':
                self.i += 1
                self._skip()
                out.append(self._node(self._indent(self.lines[self.i])))
                continue
            if _KEY.match(rest) and not (rest[0] in '"\''):
                # map item: rewrite the line as a map line at indent+2
                self.lines[self.i] = ' ' * (indent + 2) + rest
                out.append(self._map(indent + 2))
                continue
            self.i += 1
            out.append(_scalar(rest))
        return out


def parse_yaml(text):
    return _Y(text).parse()


def split_front_matter(raw, path):
    if not raw.startswith('---\n'):
        raise ContentError('%s: file must start with "---" front matter' % path)
    end = raw.find('\n---', 4)
    if end < 0:
        raise ContentError('%s: front matter is not closed with "---"' % path)
    fm = raw[4:end]
    body = raw[end + 4:].lstrip('\n')
    return parse_yaml(fm), body


# --------------------------------------------------------------------------
# Markdown subset -> HTML. Raw HTML is escaped, never passed through.
# --------------------------------------------------------------------------
def slugify(s):
    s = re.sub(r'<[^>]+>', '', s)
    s = re.sub(r'[^a-zA-Z0-9]+', '-', html.unescape(s).lower()).strip('-')
    return s or 'section'


class RenderCtx:
    def __init__(self, item=None, items=None):
        self.item = item
        self.items = items or {}
        self.links = []
        self.faqs = []
        self.h2 = []


def _link(m, ctx):
    text, url = m.group(1), html.unescape(m.group(2))
    if url.startswith('/') or url.startswith('#'):
        ctx.links.append(url)
        return '<a href="%s">%s</a>' % (html.escape(url, quote=True), text)
    if url.startswith(('https://', 'http://')):
        return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (html.escape(url, quote=True), text)
    if url.startswith(('mailto:', 'tel:')):
        return '<a href="%s">%s</a>' % (html.escape(url, quote=True), text)
    raise ContentError('Unsupported link target %r (use /path, https:// or mailto:/tel:)' % url)


def inline(s, ctx):
    s = html.escape(s, quote=False)
    codes = []

    def keep(m):
        codes.append('<code>%s</code>' % m.group(1))
        return '\x00%d\x00' % (len(codes) - 1)
    s = re.sub(r'`([^`]+)`', keep, s)
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: _link(m, ctx), s)
    s = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])', r'<em>\1</em>', s)
    return re.sub(r'\x00(\d+)\x00', lambda m: codes[int(m.group(1))], s)


def _table(lines, ctx):
    rows = []
    for ln in lines:
        cells = [c.strip() for c in ln.strip().strip('|').split('|')]
        rows.append(cells)
    if len(rows) < 2 or not all(re.fullmatch(r':?-{2,}:?', c) for c in rows[1]):
        raise ContentError('Table needs a header row and a --- separator row')
    head, body = rows[0], rows[2:]
    h = '<div class="tbl"><table class="compare"><thead><tr>'
    h += ''.join('<th scope="col">%s</th>' % inline(c, ctx) for c in head)
    h += '</tr></thead><tbody>'
    for r in body:
        h += '<tr>'
        for j, c in enumerate(r):
            h += ('<th scope="row">%s</th>' if j == 0 else '<td>%s</td>') % inline(c, ctx)
        h += '</tr>'
    return h + '</tbody></table></div>'


EXPECT_HTML = ('<ul class="expect">'
    '<li><strong>Your current housing situation.</strong> How you live in the home now, what is working, what is not, and what keeping it costs you in money, time and effort.</li>'
    '<li><strong>Your goals and priorities.</strong> What matters most in the next home, such as location, one-floor living, monthly cost or cash from your equity, and what you are willing to trade for it.</li>'
    '<li><strong>Buying and selling strategies.</strong> The realistic ways to sequence the sale and the purchase for your situation, with the tradeoffs of each.</li>'
    '<li><strong>Timing and coordination.</strong> How closing dates and possession could fit together, and what could throw them off.</li>'
    '<li><strong>Possible next steps.</strong> What you could do this month, this season or next year, including the option of doing nothing yet.</li>'
    '</ul>'
    '<p>It is an educational, no-obligation conversation. You do not have to list your home, sign anything or commit to working with me, and you are welcome to bring questions about the numbers.</p>')


def _directive(name, arg, lines, ctx):
    if name == 'faq':
        pairs, q, a = [], None, []
        for ln in lines:
            if ln.startswith('Q:'):
                if q is not None:
                    pairs.append((q, ' '.join(a).strip()))
                q, a = ln[2:].strip(), []
            elif ln.startswith('A:'):
                a = [ln[2:].strip()]
            elif ln.strip():
                a.append(ln.strip())
        if q is not None:
            pairs.append((q, ' '.join(a).strip()))
        if not pairs or any(not q or not a for q, a in pairs):
            raise ContentError('::: faq needs Q:/A: pairs, each with text')
        ctx.faqs.extend(pairs)
        h = '<div class="faq">'
        for q, a in pairs:
            h += '<details><summary>%s</summary><p>%s</p></details>' % (inline(q, ctx), inline(a, ctx))
        return h + '</div>'
    if name == 'callout':
        return '<div class="callout">%s</div>' % ''.join('<p>%s</p>' % inline(p, ctx) for p in '\n'.join(lines).split('\n\n') if p.strip())
    if name == 'steps':
        h = '<ol class="steps">'
        for ln in lines:
            m = re.match(r'^\d+\.\s+\*\*(.+?)\*\*\s*(.*)$', ln.strip())
            if m:
                title = m.group(1).rstrip('.')
                h += '<li><div><h3>%s</h3><p>%s</p></div></li>' % (inline(title, ctx), inline(m.group(2), ctx))
            elif ln.strip():
                raise ContentError('::: steps lines must look like "1. **Title.** text"')
        return h + '</ol>'
    if name == 'cta':
        btns = []
        for ln in lines:
            if not ln.strip():
                continue
            if '|' not in ln:
                raise ContentError('::: cta lines must look like "Label | /path"')
            label, url = [x.strip() for x in ln.split('|', 1)]
            cls = 'btn dark' if not btns else 'btn ghost'
            if url.startswith('/'):
                ctx.links.append(url)
                btns.append('<a class="%s" href="%s">%s</a>' % (cls, html.escape(url), html.escape(label)))
            else:
                btns.append('<a class="%s" href="%s" target="_blank" rel="noopener">%s</a>' % (cls, html.escape(url), html.escape(label)))
        return '<div class="row">%s</div>' % ''.join(btns)
    if name == 'expect':
        return EXPECT_HTML
    if name == 'case':
        return '{{case:%s}}' % arg.strip()
    raise ContentError('Unknown directive ":::%s"' % name)


def render_markdown(text, ctx):
    lines = text.replace('\r\n', '\n').split('\n')
    out, i = [], 0
    section_open = False

    def open_section():
        nonlocal section_open
        if not section_open:
            out.append('<div class="stack" style="gap:10px">')
            section_open = True

    def close_section():
        nonlocal section_open
        if section_open:
            out.append('</div>')
            section_open = False

    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        m = re.match(r'^(#{1,4})\s+(.*)$', ln)
        if m:
            lvl, title = len(m.group(1)), m.group(2).strip()
            if lvl == 1:
                raise ContentError('Do not use "# " in the body; the page title comes from front matter. Use "## ".')
            if lvl == 2:
                close_section()
                open_section()
                sid = slugify(title)
                ctx.h2.append((sid, re.sub(r'<[^>]+>', '', html.escape(title, quote=False))))
                out.append('<h2 id="%s">%s</h2>' % (sid, inline(title, ctx)))
            else:
                open_section()
                out.append('<h%d>%s</h%d>' % (lvl, inline(title, ctx), lvl))
            i += 1
            continue
        open_section()
        m = re.match(r'^:::\s*([a-z]+)\s*(.*)$', ln)
        if m:
            name, arg = m.group(1), m.group(2)
            j, buf = i + 1, []
            while j < len(lines) and lines[j].strip() != ':::':
                buf.append(lines[j])
                j += 1
            if j >= len(lines):
                raise ContentError('Directive ":::%s" is not closed with ":::"' % name)
            out.append(_directive(name, arg, buf, ctx))
            i = j + 1
            continue
        if ln.lstrip().startswith('|'):
            j = i
            while j < len(lines) and lines[j].lstrip().startswith('|'):
                j += 1
            out.append(_table(lines[i:j], ctx))
            i = j
            continue
        if re.match(r'^\s*[-*]\s+', ln):
            j, items = i, []
            while j < len(lines) and re.match(r'^\s*[-*]\s+', lines[j]):
                items.append(re.sub(r'^\s*[-*]\s+', '', lines[j]))
                j += 1
            out.append('<ul>%s</ul>' % ''.join('<li>%s</li>' % inline(x, ctx) for x in items))
            i = j
            continue
        if re.match(r'^\s*\d+\.\s+', ln):
            j, items = i, []
            while j < len(lines) and re.match(r'^\s*\d+\.\s+', lines[j]):
                items.append(re.sub(r'^\s*\d+\.\s+', '', lines[j]))
                j += 1
            out.append('<ol class="plain">%s</ol>' % ''.join('<li>%s</li>' % inline(x, ctx) for x in items))
            i = j
            continue
        if ln.startswith('>'):
            j, buf = i, []
            while j < len(lines) and lines[j].startswith('>'):
                buf.append(lines[j].lstrip('>').strip())
                j += 1
            out.append('<blockquote>%s</blockquote>' % inline(' '.join(buf), ctx))
            i = j
            continue
        j, buf = i, []
        while j < len(lines) and lines[j].strip() and not re.match(r'^(#{1,4}\s|:::|\||\s*[-*]\s|\s*\d+\.\s|>)', lines[j]):
            buf.append(lines[j].strip())
            j += 1
        if not buf:
            raise ContentError('Could not parse line: %r' % ln)
        out.append('<p>%s</p>' % inline(' '.join(buf), ctx))
        i = j
    close_section()
    return '\n'.join(out)


# --------------------------------------------------------------------------
# Loading and validation
# --------------------------------------------------------------------------
class Item:
    pass


def _git_date(path):
    try:
        r = subprocess.run(['git', '-C', ROOT, 'log', '-1', '--format=%cs', '--', path],
                           capture_output=True, text=True, timeout=10)
        d = r.stdout.strip()
        if re.fullmatch(r'\d{4}-\d{2}-\d{2}', d):
            return d
    except Exception:
        pass
    return datetime.date.fromtimestamp(os.path.getmtime(path)).isoformat()


def _is_date(v):
    return isinstance(v, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', v) is not None


def url_for(type_, slug):
    return {
        'guide': '/%s/' % slug,
        'article': '/resources/%s/' % slug,
        'case-study': '/stories/%s/' % slug,
        'webinar': '/resources/webinars/%s/' % slug,
        'video': '/resources/videos/%s/' % slug,
        'market-guide': '/market/%s/' % slug,
    }[type_]


def load_config():
    cats = parse_yaml(open(os.path.join(CONTENT_DIR, 'categories.yml'), encoding='utf8').read())
    existing = parse_yaml(open(os.path.join(CONTENT_DIR, 'existing.yml'), encoding='utf8').read())
    return cats, existing


def _require(errs, fm, keys, where):
    for k in keys:
        v = fm.get(k)
        if v in (None, '', []):
            errs.append('%s: missing required field "%s"' % (where, k))


def validate_item(it, cats):
    fm, errs, w = it.fm, [], it.relpath
    _require(errs, fm, ['title', 'slug', 'type', 'status', 'description', 'summary', 'lede', 'category', 'cta', 'published'], w)
    if fm.get('type') not in TYPES:
        errs.append('%s: type must be one of %s' % (w, ', '.join(TYPES)))
        return errs
    if fm.get('status') not in STATUSES:
        errs.append('%s: status must be one of %s' % (w, ', '.join(STATUSES)))
    slug = str(fm.get('slug', ''))
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', slug) or slug in RESERVED_SLUGS:
        errs.append('%s: slug %r must be lowercase-hyphenated and not reserved' % (w, slug))
    if fm.get('cta') not in CTA_KINDS:
        errs.append('%s: cta must be one of %s' % (w, ', '.join(CTA_KINDS)))
    if fm.get('category') not in cats['topics']:
        errs.append('%s: category %r is not defined in content/categories.yml' % (w, fm.get('category')))
    desc = str(fm.get('description', ''))
    if len(desc) > 160:
        errs.append('%s: description is %d characters (limit 160)' % (w, len(desc)))
    if len(str(fm.get('title', ''))) > 70:
        errs.append('%s: title is over 70 characters' % w)
    for k in ('published', 'updated', 'reviewed'):
        if fm.get(k) not in (None, '') and fm.get(k) != 'auto' and not _is_date(fm.get(k)):
            errs.append('%s: %s must be YYYY-MM-DD' % (w, k))
    t = fm['type']
    if fm.get('status') == 'published':
        if t in ('guide', 'article', 'market-guide'):
            if not it.body.strip() or len(it.body.split()) < 250:
                errs.append('%s: published %s needs a substantive body (250+ words)' % (w, t))
            _require(errs, fm, ['reviewed'], w)
        if t == 'guide' and len(it.body.split()) < 600:
            errs.append('%s: a published guide needs 600+ words' % w)
        if t == 'case-study':
            _require(errs, fm, ['client', 'question', 'parent', 'facts', 'objective', 'challenge', 'options', 'factors',
                                'decision', 'role', 'outcome', 'lessons', 'permissions', 'verified', 'reviewed', 'inventory'], w)
            inv = fm.get('inventory') or {}
            for k in INVENTORY_KEYS:
                if not inv.get(k):
                    errs.append('%s: inventory needs %s (private; used for the case study inventory, never shown)' % (w, k))
            # confidentiality: no prices or street addresses unless approved
            if (fm.get('permissions') or {}).get('identifying_info_approved') is not True:
                blob = ' '.join(str(fm.get(k, '')) for k in ('title', 'description', 'lede', 'summary', 'client', 'question', 'objective',
                                'challenge', 'factors', 'decision', 'role', 'outcome', 'check_first', 'other_option_fits')) + ' ' + it.body
                blob += ' ' + ' '.join(str(o) for o in (fm.get('options') or [])) + ' ' + ' '.join(str(x) for x in (fm.get('facts') or []))
                if ADDRESS_RE.search(blob):
                    errs.append('%s: looks like it contains a street address, but identifying_info_approved is not true' % w)
                if not (fm.get('permissions') or {}).get('price_approved') and re.search(r'\$\s?\d{2,3},\d{3}', blob):
                    errs.append('%s: contains a dollar price; remove it or set permissions.price_approved: true after written approval' % w)
            p = fm.get('permissions') or {}
            if not (p.get('client_approved') is True and p.get('identifying_info_approved') is not None and _is_date(p.get('approved_on'))):
                errs.append('%s: case study needs permissions: client_approved: true, identifying_info_approved, approved_on' % w)
            v = fm.get('verified') or {}
            if not (v.get('source') and _is_date(v.get('checked_on'))):
                errs.append('%s: case study needs verified: source and checked_on (YYYY-MM-DD)' % w)
            tm = fm.get('testimonial')
            if tm and not (tm.get('quote') and tm.get('attribution') and tm.get('source')):
                errs.append('%s: a testimonial needs quote, attribution and source (the real review it came from)' % w)
        if t == 'webinar':
            ru = fm.get('registration_url') or ''
            rp = fm.get('replay_url') or ''
            if not (str(ru).startswith(WEBINAR_HOST) or str(rp).startswith(WEBINAR_HOST)):
                errs.append('%s: a published webinar resource needs a registration_url or replay_url on %s' % (w, WEBINAR_HOST))
            if ru and not fm.get('starts_at'):
                errs.append('%s: registration_url requires starts_at (ISO date-time, real date only)' % w)
        if t == 'video':
            _require(errs, fm, ['video_url'], w)
        if t == 'market-guide':
            _require(errs, fm, ['area', 'data_as_of', 'data_source', 'local_difference'], w)
    wb = fm.get('webinar')
    if wb:
        for k in ('title', 'when', 'url'):
            if not wb.get(k):
                errs.append('%s: webinar block needs title, when and url' % w)
        if wb.get('url') and not str(wb['url']).startswith(WEBINAR_HOST):
            errs.append('%s: webinar url must be on %s' % (w, WEBINAR_HOST))
    return errs


def load_content(include_unpublished=False):
    cats, existing = load_config()
    items, errors = {}, []
    for dp, dn, fn in os.walk(CONTENT_DIR):
        dn.sort()
        for f in sorted(fn):
            if not f.endswith('.md'):
                continue
            full = os.path.join(dp, f)
            rel = os.path.relpath(full, ROOT)
            try:
                raw = open(full, encoding='utf8').read()
                fm, body = split_front_matter(raw, rel)
            except ContentError as e:
                errors.append(str(e))
                continue
            it = Item()
            it.fm, it.body, it.relpath, it.fullpath = fm, body, rel, full
            errs = validate_item(it, cats)
            status = fm.get('status')
            if status != 'published' and not include_unpublished:
                if errs and status == 'draft':
                    pass  # drafts may be incomplete
                continue
            if errs:
                errors.extend(errs)
                continue
            it.type = fm['type']
            it.slug = fm['slug']
            it.path = url_for(it.type, it.slug)
            if it.path in items:
                errors.append('%s: duplicate URL %s' % (rel, it.path))
                continue
            u = fm.get('updated')
            it.updated = _git_date(full) if u in (None, '', 'auto') else u
            it.published = fm['published']
            it.preview_only = status != 'published'
            items[it.path] = it
    site = {'items': items, 'cats': cats, 'existing': existing}
    errors.extend(cross_validate(site))
    if errors:
        raise ContentError('\n'.join(errors))
    return site


# --------------------------------------------------------------------------
# Registry helpers
# --------------------------------------------------------------------------
def all_entries(site):
    """Every listable page: engine items + existing hand-built pages."""
    rows = []
    for p, it in site['items'].items():
        fm = it.fm
        if fm.get('standalone') is False:
            continue
        rows.append(dict(path=p, title=fm['title'], description=fm['description'], category=fm['category'],
                         type=fm['type'], order=fm.get('order', 100), start=bool(fm.get('start_here')),
                         updated=it.updated, preview=it.preview_only))
    for e in site['existing']:
        rows.append(dict(path=e['path'], title=e['title'], description=e['description'], category=e['category'],
                         type=e.get('type', 'guide'), order=e.get('order', 100), start=bool(e.get('start_here')),
                         updated=e.get('updated', '2026-10-20'), preview=False))
    return rows


def title_for(site, path):
    for r in all_entries(site):
        if r['path'] == path:
            return r['title']
    return None


def resolve_ref(site, ref):
    """Related refs may be a path (/downsizing/) or a slug of an engine item."""
    ref = str(ref).strip()
    if ref.startswith('/'):
        return ref if ref.endswith('/') else ref + '/'
    for p, it in site['items'].items():
        if it.slug == ref:
            return p
    raise ContentError('related reference %r does not match any content slug or path' % ref)


# --------------------------------------------------------------------------
# Page rendering
# --------------------------------------------------------------------------
TYPE_LABEL = {'guide': 'Guide', 'article': 'Article', 'case-study': 'Client story', 'webinar': 'Webinar',
              'video': 'Video', 'market-guide': 'Local market guide'}


def e(s):
    return html.escape(str(s), quote=True)


def fmt_date(d):
    y, m, dd = map(int, d.split('-'))
    return datetime.date(y, m, dd).strftime('%B %-d, %Y')


def breadcrumbs(site, it):
    fm = it.fm
    trail = [('Home', '/')]
    if it.type == 'guide':
        pass
    elif it.type == 'case-study':
        trail.append(('Success Stories', '/stories/'))
    else:
        trail.append(('Resources', '/resources/'))
        trail.append((site['cats']['topics'][fm['category']]['title'], '/resources/#%s' % fm['category']))
    trail.append((fm['title'], it.path))
    return trail


def crumbs_html(trail):
    parts = []
    for n, (name, url) in enumerate(trail):
        if n == len(trail) - 1:
            parts.append('<span aria-current="page">%s</span>' % e(name))
        else:
            parts.append('<a href="%s">%s</a>' % (e(url), e(name)))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ' <span aria-hidden="true">/</span> '.join(parts)


def cta_href(kind):
    return {'downsize': BOOKING_SHORT, 'buysell': BOOKING_SHORT}.get(kind)


CASE_FIELDS = [('objective', 'Client objective'), ('challenge', 'Primary challenge'), ('options', 'Options we weighed'),
               ('factors', 'What shaped my recommendation'), ('decision', 'The client\'s decision'),
               ('role', 'My role'), ('outcome', 'Verified outcome'), ('check_first', 'What to check first'),
               ('other_option_fits', 'When another option might fit'), ('lessons', 'Lessons for other homeowners')]


def case_sections(fm, ctx):
    h = ''
    for key, label in CASE_FIELDS:
        if key not in fm:
            continue  # optional fields: check_first, other_option_fits
        v = fm[key]
        h += '<div class="stack" style="gap:10px"><h2 id="%s">%s</h2>' % (slugify(label), e(label))
        if key == 'options':
            h += '<ul>%s</ul>' % ''.join('<li><strong>%s</strong>%s</li>' % (inline(o['name'], ctx), (' \u2014 ' + inline(o['detail'], ctx)) if o.get('detail') else '') for o in v)
        elif isinstance(v, list):
            h += '<ul>%s</ul>' % ''.join('<li>%s</li>' % inline(x, ctx) for x in v)
        else:
            h += ''.join('<p>%s</p>' % inline(p, ctx) for p in str(v).split('\n\n'))
        h += '</div>'
    return h


def highlight(text, phrases):
    """Escape a headline and wrap the chosen phrase(s) in the gold .hl span (see COLOR-GUIDE.md)."""
    out = e(text)
    if isinstance(phrases, str):
        phrases = [phrases]
    for ph in phrases or []:
        out = out.replace(e(ph), '<span class="hl">%s</span>' % e(ph), 1)
    return out


def render_item(site, it, backlinks):
    fm, ctx = it.fm, RenderCtx(it, site['items'])
    body_html = render_markdown(it.body, ctx)
    trail = breadcrumbs(site, it)
    fm_list = lambda k: fm.get(k) or []

    head = '<div class="band guide-head"><div class="wrap stack" style="gap:16px">'
    head += crumbs_html(trail)
    head += '<span class="eyebrow">%s \u00b7 %s</span>' % (e(TYPE_LABEL[it.type]), e(site['cats']['topics'][fm['category']]['title']))
    head += '<h1 style="font-size:clamp(2.1rem,5vw,3.6rem);max-width:24ch">%s</h1>' % highlight(fm.get('h1') or fm['title'], fm.get('h1_highlight'))
    head += '<p class="lede-dark">%s</p>' % inline(fm['lede'], ctx)
    meta = 'By Gary Seid'
    if fm.get('reviewed'):
        meta += ' \u00b7 Reviewed %s' % fmt_date(fm['reviewed'])
    head += '<p class="meta">%s</p>' % e(meta)
    head += '</div></div>'

    main = '<div class="band"><div class="wrap stack prose" style="gap:26px">'
    if it.preview_only:
        main += '<div class="callout"><p><strong>Preview only.</strong> This %s has status "%s" and is not published.</p></div>' % (e(it.type), e(fm['status']))
    if fm.get('facts'):
        main += '<div class="creds" aria-label="Facts">%s</div>' % ''.join('<span>%s</span>' % e(x) for x in fm['facts'])
    main += '<div class="short-answer"><strong>The short answer</strong><p>%s</p></div>' % inline(fm['summary'], ctx)
    if it.type == 'guide' and len(ctx.h2) >= 5:
        main += '<nav class="onpage" aria-label="On this page"><strong>On this page</strong><ol>%s</ol></nav>' % ''.join(
            '<li><a href="#%s">%s</a></li>' % (sid, t) for sid, t in ctx.h2)
    if it.type == 'case-study':
        main += '<div class="callout"><strong>The question this answers</strong><p>%s</p></div>' % inline(fm['question'], ctx)
        main += case_sections(fm, ctx)
        if fm.get('testimonial'):
            t = fm['testimonial']
            main += ('<figure class="review" style="max-width:72ch"><blockquote>%s</blockquote><figcaption>%s \u00b7 %s</figcaption></figure>'
                     % (e(t['quote']), e(t['attribution']), e(t['source'])))
    if it.type == 'video' and fm.get('video_url'):
        main += '<p><a class="btn dark" href="%s" target="_blank" rel="noopener">Watch the video \u2197</a></p>' % e(fm['video_url'])
    if it.type == 'webinar':
        for k, label in (('registration_url', 'Register for the live webinar'), ('replay_url', 'Watch the replay')):
            if fm.get(k):
                main += '<p><a class="btn dark" href="%s" target="_blank" rel="noopener">%s \u2197</a></p>' % (e(fm[k]), label)
    if it.type == 'market-guide':
        main += '<p class="note">Data as of %s. Source: %s.</p>' % (e(fmt_date(fm['data_as_of'])), e(fm['data_source']))
    main += body_html
    wb = fm.get('webinar')
    if wb:
        main += ('<div class="callout webinar"><strong>%s</strong><p>%s</p><p><a class="btn dark" href="%s" target="_blank" rel="noopener">Register \u2197</a></p></div>'
                 % (e(wb['title']), e(wb['when']), e(wb['url'])))
    srcs = fm_list('sources')
    if srcs:
        main += '<div class="stack" style="gap:8px"><h2 id="sources">Sources</h2><ul class="sources">%s</ul>' % ''.join(
            '<li><a href="%s" target="_blank" rel="noopener">%s</a></li>' % (e(s['url']), e(s['title'])) for s in srcs)
        main += '<p class="note">General information, not legal, tax or financial advice. Confirm specifics with a licensed professional.</p></div>'
    if it.type != 'case-study':
        ex = [c for c in site['items'].values() if c.type == 'case-study' and not c.preview_only
              and it.path in [resolve_ref(site, r) for r in (c.fm.get('related') or [])]]
        if ex:
            main += '<div class="stack" style="gap:12px"><h2 id="client-examples">Client examples</h2>%s</div>' % ''.join(
                '<div class="callout"><strong>%s</strong><p><b>Goal:</b> %s</p><p><b>Result:</b> %s</p><p><a href="%s">Read the full story</a></p></div>' % (
                    e(c.fm['client']), e(c.fm['objective']).replace('\n', ' '), e(c.fm['outcome']).replace('\n', ' '), e(c.path))
                for c in ex if c.fm.get('standalone', True) is not False)
    # related (explicit) + backlinks (the reverse of someone else's explicit link)
    rel = []
    for r in fm_list('related'):
        p = resolve_ref(site, r)
        t = title_for(site, p)
        if t is None:
            raise ContentError('%s: related %r is not a published page' % (it.relpath, r))
        rel.append((p, t))
    for p in backlinks.get(it.path, []):
        t = title_for(site, p)
        if t and (p, t) not in rel:
            rel.append((p, t))
    if rel:
        main += '<div class="stack" style="gap:8px"><h2 id="related">Related</h2><ul class="related">%s</ul></div>' % ''.join(
            '<li><a href="%s">%s</a></li>' % (e(p), e(t)) for p, t in rel)
        ctx.links.extend(p for p, _ in rel)
    main += '</div></div>'
    return '<section>%s%s</section>' % (head, main), ctx, trail


def build_backlinks(site):
    back = {}
    for p, it in site['items'].items():
        for r in it.fm.get('related') or []:
            tgt = resolve_ref(site, r)
            back.setdefault(tgt, [])
            if p not in back[tgt]:
                back[tgt].append(p)
    return back


# --------------------------------------------------------------------------
# Structured data
# --------------------------------------------------------------------------
def page_graph(site, it, ctx, trail):
    fm = it.fm
    url = BASE + it.path
    g = []
    art = {
        '@type': 'Article', '@id': url + '#article', 'headline': fm['title'], 'description': fm['description'],
        'url': url, 'mainEntityOfPage': {'@id': url},
        'datePublished': fm['published'], 'dateModified': it.updated,
        'author': {'@id': ID_PERSON}, 'publisher': {'@id': ID_ORG},
        'articleSection': site['cats']['topics'][fm['category']]['title'],
        'inLanguage': 'en-US',
    }
    if fm.get('about'):
        art['about'] = [{'@type': 'Thing', 'name': a} for a in fm['about']]
    if fm.get('area') or fm['type'] == 'market-guide':
        areas = fm.get('area') or []
        art['spatialCoverage'] = [{'@type': 'Place', 'name': a} for a in areas]
    g.append(art)
    g.append({'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
        {'@type': 'ListItem', 'position': n + 1, 'name': name, 'item': BASE + u} for n, (name, u) in enumerate(trail)]})
    if fm.get('service'):
        s = fm['service']
        g.append({'@type': 'Service', '@id': url + '#service', 'name': s['name'], 'description': s['description'],
                  'provider': {'@id': ID_AGENT}, 'areaServed': ['St. Louis, MO', 'Metro East, IL'],
                  'serviceType': s.get('type', 'Real estate consultation'),
                  'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'USD', 'description': 'Free consultation'}})
    if it.type == 'webinar' and fm.get('registration_url') and fm.get('starts_at'):
        g.append({'@type': 'Event', '@id': url + '#event', 'name': fm['title'], 'startDate': fm['starts_at'],
                  'eventAttendanceMode': 'https://schema.org/OnlineEventAttendanceMode',
                  'eventStatus': 'https://schema.org/EventScheduled', 'description': fm['description'],
                  'organizer': {'@id': ID_AGENT}, 'url': fm['registration_url'],
                  'location': {'@type': 'VirtualLocation', 'url': fm['registration_url']}})
    if it.type == 'video' and fm.get('thumbnail_url') and fm.get('upload_date'):
        g.append({'@type': 'VideoObject', '@id': url + '#video', 'name': fm['title'], 'description': fm['description'],
                  'thumbnailUrl': fm['thumbnail_url'], 'uploadDate': fm['upload_date'], 'contentUrl': fm['video_url']})
    if ctx.faqs:
        g.append({'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'\*\*|\*|`|\[([^\]]+)\]\([^)]*\)', lambda m: m.group(1) or '', a)}}
            for q, a in ctx.faqs]})
    return {'@context': 'https://schema.org', '@graph': g}


def site_entities(agent_ld_text):
    """Split the legacy single RealEstateAgent block into linked Person / RealEstateAgent /
    Organization entities. Every original value is preserved (credentials unchanged)."""
    old = json.loads(re.search(r'\{.*\}', agent_ld_text, re.S).group(0))
    org_name = old['worksFor']['name']
    person = {'@type': 'Person', '@id': ID_PERSON, 'name': old['name'], 'jobTitle': old['jobTitle'],
              'url': old['url'], 'worksFor': {'@id': ID_ORG}, 'knowsAbout': old['knowsAbout'], 'alumniOf': old['alumniOf']}
    agent = {'@type': 'RealEstateAgent', '@id': ID_AGENT, 'name': old['name'], 'url': old['url'],
             'telephone': old['telephone'], 'email': old['email'], 'address': old['address'],
             'areaServed': old['areaServed'], 'sameAs': old['sameAs'],
             'parentOrganization': {'@id': ID_ORG}, 'employee': {'@id': ID_PERSON}}
    org = {'@type': 'Organization', '@id': ID_ORG, 'name': org_name, 'address': old['address']}
    return {'@context': 'https://schema.org', '@graph': [org, agent, person]}


def ld_script(obj):
    return '<script type="application/ld+json">\n%s\n</script>' % json.dumps(obj, indent=1, ensure_ascii=False)


# --------------------------------------------------------------------------
# Resource Center, home pathways, CTAs, CSS
# --------------------------------------------------------------------------
def group_entries(site, include_preview=False):
    rows = [r for r in all_entries(site) if include_preview or not r['preview']]
    groups = []
    topics = site['cats']['topics']
    for key, meta in topics.items():
        g = [r for r in rows if r['category'] == key and r['type'] not in ('case-study', 'webinar', 'video')]
        if g:
            groups.append((key, meta['title'], meta.get('blurb', ''), g))
    for key, meta, types in (('case-studies', site['cats']['groups']['case-studies'], ('case-study',)),
                             ('webinars-videos', site['cats']['groups']['webinars-videos'], ('webinar', 'video'))):
        g = [r for r in rows if r['type'] in types]
        if g:
            groups.append((key, meta['title'], meta.get('blurb', ''), g))
    return groups


def resource_center(site, include_preview=False):
    groups = group_entries(site, include_preview)
    h = '<section><div class="band guide-head"><div class="wrap stack" style="gap:16px">'
    h += crumbs_html([('Home', '/'), ('Resources', '/resources/')])
    h += '<span class="eyebrow">Resources</span><h1 style="font-size:clamp(2.1rem,5vw,3.6rem);max-width:22ch">Clear answers for <span class="hl">St. Louis and Metro East</span> homeowners</h1>'
    h += '<p class="lede-dark">Guides, articles and real client stories organized by what you are trying to solve, with Missouri and Illinois differences explained where they matter.</p>'
    h += '</div></div><div class="band"><div class="wrap stack" style="gap:36px">'
    paths = pathways(site)
    if paths:
        h += '<div class="stack" style="gap:12px"><h2>Start with your situation</h2>%s</div>' % paths
    for key, title, blurb, rows in groups:
        rows.sort(key=lambda r: (not r['start'], r['order'], r['title']))
        h += '<div class="stack rc-group" style="gap:12px" id="%s"><h2>%s</h2>' % (e(key), e(title))
        if blurb:
            h += '<p class="note" style="font-size:1.02rem">%s</p>' % e(blurb)
        h += '<div class="rc-grid">'
        for r in rows:
            cls = 'rc-card start' if r['start'] else 'rc-card'
            label = ('Start here \u00b7 ' if r['start'] else '') + TYPE_LABEL.get(r['type'], 'Guide')
            h += '<a class="%s" href="%s"><span class="eyebrow">%s</span><b>%s</b><span>%s</span></a>' % (
                cls, e(r['path']), e(label), e(r['title']), e(r['description']))
        h += '</div></div>'
    h += '</div></div></section>'
    return h, groups


PATHWAYS = [
    ('/buyer-guide/', 'Buying Your First Home', 'The steps, costs and down-payment help, for Missouri and Illinois.'),
    ('/seller-guide/', 'Selling Your Home', 'Pricing, preparation, costs and a free home value analysis.'),
    ('/downsizing/', 'Ready to Downsize?', 'Move to a smaller, easier-to-maintain home without the scramble.'),
    ('/buy-and-sell-at-the-same-time/', 'Buying and Selling at the Same Time', 'Time two closings so you do not carry two homes or move twice.'),
]


def pathways(site):
    live = {r['path'] for r in all_entries(site) if not r['preview']}
    cards = [(p, t, d) for p, t, d in PATHWAYS if p in live]
    if len(cards) < 2:
        return ''
    return '<div class="paths">%s</div>' % ''.join(
        '<a class="path%s" href="%s"><b>%s</b><span>%s</span><em>Learn more \u2192</em></a>' % (
            ' lead' if p == '/downsizing/' else '', p, t, d) for p, t, d in cards)


def story_cards(site):
    cs = [c for c in site['items'].values() if c.type == 'case-study' and not c.preview_only and c.fm.get('standalone', True) is not False]
    if not cs:
        return ''
    cs.sort(key=lambda c: c.published, reverse=True)
    cards = ''.join('<div class="door"><span class="eyebrow">%s</span><h2 style="font-size:1.3rem">%s</h2><p>%s</p><div class="row"><a class="btn dark" href="%s">Read the story</a></div></div>'
                    % (e(c.fm['client']), e(c.fm['title']), e(c.fm['description']), e(c.path)) for c in cs)
    return '<h2 style="font-size:1.6rem">More client stories</h2><div class="doors">%s</div>' % cards


def home_pathways_band(site):
    p = pathways(site)
    if not p:
        return ''
    return ('<div class="band paths-band"><div class="wrap stack" style="gap:14px"><span class="eyebrow">Where would you like to start?</span>'
            '<h2 style="font-size:clamp(1.5rem,2.6vw,2rem)">Choose the path that fits your plans</h2>%s</div></div>' % p)


EXPECT_LINKS = {'downsize': '/downsizing/#what-to-expect-in-a-free-downsizing-consultation',
                'buysell': '/buy-and-sell-at-the-same-time/#what-to-expect-in-a-free-timing-consultation'}


def cta_band(kind, dedicated_href):
    if kind == 'downsize':
        return ('<div class="cta band"><div class="wrap"><div><h2>Ready to talk about downsizing?</h2>'
                '<p>A free, no-obligation conversation about your timeline, your equity and the home you want next. '
                '<a href="%s" style="color:inherit">See what to expect</a>.</p></div>'
                '<div class="row"><a class="btn primary" href="%s" target="_blank" rel="noopener">Schedule Your Free Downsizing Consultation \u2197</a>'
                '<a class="btn ghost" href="%s">Call or text 314-494-6038</a></div></div></div>' % (EXPECT_LINKS['downsize'], dedicated_href, PHONE_HREF))
    if kind == 'buysell':
        return ('<div class="cta band"><div class="wrap"><div><h2>Selling and buying on one timeline?</h2>'
                '<p>A free, no-obligation call to map the order and dates before you list. '
                '<a href="%s" style="color:inherit">See what to expect</a>.</p></div>'
                '<div class="row"><a class="btn primary" href="%s" target="_blank" rel="noopener">Book a free timing-plan call \u2197</a>'
                '<a class="btn ghost" href="%s">Call or text 314-494-6038</a></div></div></div>' % (EXPECT_LINKS['buysell'], dedicated_href, PHONE_HREF))
    return None  # buyer / seller / move reuse the existing bands in build_netlify.py


EXTRA_CSS = """
.crumbs{font-size:.88rem;color:var(--on-navy-muted)}
.crumbs a{color:inherit}
.guide-head .meta{font-size:.9rem;color:var(--on-navy-muted)}
.short-answer{border-left:4px solid var(--sky);background:var(--surface);border-radius:0 var(--r) var(--r) 0;padding:16px 20px}
.short-answer strong{font:700 .78rem/1 var(--body);letter-spacing:.12em;text-transform:uppercase;color:var(--sky-ink)}
.short-answer p{margin-top:8px;font-size:1.06rem}
.callout{border:1px solid var(--line);background:var(--surface);border-radius:var(--r);padding:16px 20px;display:grid;gap:8px}
.onpage{border:1px solid var(--line);background:var(--surface);border-radius:var(--r);padding:16px 20px}
.onpage ol{margin:8px 0 0;padding-left:20px;display:grid;gap:4px}
.tbl{overflow-x:auto}
ol.plain{margin:0;padding-left:22px;display:grid;gap:6px}
.prose ul{margin:0;padding-left:20px;display:grid;gap:6px}
.prose blockquote{margin:0;border-left:3px solid var(--line);padding-left:16px;color:var(--muted)}
.related,.sources{margin:0;padding-left:20px;display:grid;gap:6px}
.expect{margin:0;padding-left:20px;display:grid;gap:8px}
.rc-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}
.rc-card{display:flex;flex-direction:column;gap:8px;border:1px solid var(--line);background:var(--surface);border-radius:14px;padding:20px;text-decoration:none;color:inherit}
.rc-card:hover{border-color:var(--sky-ink)}
.rc-card b{font:700 1.12rem/1.3 var(--display)}
.rc-card span:last-child{color:var(--muted);font-size:.95rem}
.rc-card.start{border-color:var(--sky-ink)}
.paths{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}
.path{display:flex;flex-direction:column;gap:8px;border:1px solid var(--line);background:var(--surface);border-radius:14px;padding:22px;text-decoration:none;color:inherit}
.path b{font:700 1.15rem/1.25 var(--display)}
.path span{color:var(--muted);font-size:.95rem}
.path em{font-style:normal;font-weight:600;color:var(--sky-ink);margin-top:auto;padding-top:6px}
.path.lead{background:var(--navy);border-color:var(--navy);color:var(--on-navy)}
.path.lead span{color:var(--on-navy-muted)}
.path.lead em{color:var(--sky)}
.path:hover{border-color:var(--sky-ink)}
.paths-band{padding-block:clamp(36px,5vw,56px) 0}
@media (max-width:860px){.paths{grid-template-columns:1fr 1fr}}
@media (max-width:520px){.paths{grid-template-columns:1fr}}
"""


# --------------------------------------------------------------------------
# Tokens usable inside any page body: {{case:slug}} embeds a short case example
# --------------------------------------------------------------------------
def expand_tokens(body, site):
    def rep(m):
        slug = m.group(1)
        for p, it in site['items'].items():
            if it.type == 'case-study' and it.slug == slug:
                fm = it.fm
                link = ('<p><a href="%s">Read the full story</a></p>' % e(p)) if fm.get('standalone', True) is not False else ''
                return ('<div class="callout"><strong>Client example \u00b7 %s</strong><p><b>Goal:</b> %s</p><p><b>Result:</b> %s</p>%s</div>'
                        % (e(fm['client']), e(fm['objective']).replace('\n', ' '), e(fm['outcome']).replace('\n', ' '), link))
        raise ContentError('{{case:%s}} does not match a published case study' % slug)
    return re.sub(r'(?:<p>)?\{\{case:([a-z0-9\-]+)\}\}(?:</p>)?', rep, body)


def cross_validate(site):
    """Checks that need the whole site: case-study parents, and near-duplicate local guides."""
    errs = []
    for p, it in site['items'].items():
        if it.preview_only:
            continue
        fm = it.fm
        hp = fm.get('h1_highlight')
        for ph in ([hp] if isinstance(hp, str) else (hp or [])):
            if ph not in (fm.get('h1') or fm['title']):
                errs.append('%s: h1_highlight %r is not in the headline' % (p, ph))
        if it.type == 'case-study':
            try:
                par = resolve_ref(site, fm.get('parent'))
            except Exception:
                par = None
            target = site['items'].get(par) if par else None
            if not par or (target is not None and target.type == 'case-study'):
                errs.append('%s: parent %r must be a published guide, article or existing page (choose the parent page first)' % (it.relpath, fm.get('parent')))
            else:
                rel = [resolve_ref(site, r) for r in (fm.get('related') or [])]
                if par not in rel:
                    errs.append('%s: related must include the parent page %s' % (it.relpath, fm.get('parent')))
    mgs = [it for it in site['items'].values() if it.type == 'market-guide' and not it.preview_only]
    import difflib
    for i in range(len(mgs)):
        for j in range(i + 1, len(mgs)):
            a, b = mgs[i], mgs[j]
            if difflib.SequenceMatcher(None, a.body, b.body).quick_ratio() > 0.8 and difflib.SequenceMatcher(None, a.body, b.body).ratio() > 0.6:
                errs.append('%s and %s are near-duplicates. Local guides must differ in substance, not only the place name.' % (a.relpath, b.relpath))
    return errs
