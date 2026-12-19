"""Run: python3 tests/test_engine.py   (cross-checks the YAML subset parser against PyYAML if installed)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import content_engine as ce

SAMPLE = '''
title: "Downsizing: a guide"
slug: downsizing
list_inline: [a, "b, c", 3]
related:
  - one
  - /two/
faqs:
  - q: What?
    a: Because.
  - q: Next?
    a: Yes.
options:
  - name: Sell first
    detail: Simple
  - name: Buy first
    detail: "Riskier, needs cash"
summary: >
  Folded text
  continues here.
note: |
  Line one
  Line two
flag: true
n: 12
'''
got = ce.parse_yaml(SAMPLE)
assert got['title'] == 'Downsizing: a guide' and got['list_inline'] == ['a', 'b, c', 3]
assert got['faqs'][1] == {'q': 'Next?', 'a': 'Yes.'} and got['options'][1]['detail'] == 'Riskier, needs cash'
assert got['summary'] == 'Folded text continues here.' and got['note'] == 'Line one\nLine two' and got['flag'] is True and got['n'] == 12
try:
    import yaml
    ref = yaml.safe_load(SAMPLE)
    assert ref['summary'].strip() == got['summary'] and ref['note'].strip() == got['note'], 'block scalars differ'
    for k in ('title', 'slug', 'list_inline', 'related', 'faqs', 'options', 'flag', 'n'):
        assert ref[k] == got[k], k
    print('matches PyYAML')
except ImportError:
    print('PyYAML not installed; skipped cross-check')

ctx = ce.RenderCtx()
h = ce.render_markdown('## Heading\n\nText with **bold**, *em*, [link](/x/) and <b>raw</b>.\n\n| A | B |\n|---|---|\n| r | v |\n\n- one\n- two\n\n::: faq\nQ: Why?\nA: Because.\n:::\n', ctx)
assert '&lt;b&gt;' in h and '<th scope="row">r</th>' in h and ctx.faqs == [('Why?', 'Because.')] and ctx.links == ['/x/']
for bad in ('# Top\n', '[x](javascript:alert(1))', '::: nope\n:::\n'):
    try:
        ce.render_markdown(bad, ce.RenderCtx()); raise SystemExit('should have failed: %r' % bad)
    except ce.ContentError:
        pass
print('ok')
