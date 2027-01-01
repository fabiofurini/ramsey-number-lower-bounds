"""The parts shared by all the pages: header, navigation, breadcrumb, footer, evidence labels, downloads."""
from html import escape
from pathlib import Path

from site_data import DOCS, EVIDENCE

EVIDENCE_TEXT = {
    'proof by hand': 'The value has a proof that can be read without a computer.',
    'certified': 'A computer excluded every order that must be excluded and wrote a proof of each exclusion. '
                 'A separate program verified the proofs.',
    'reproduced': 'The value was obtained at least twice with different programs, but we do not have a complete set of certificates yet.',
    'not recomputed': 'We only have the published value, from the computation that first gave it.',
    'open': 'Only the lower bound is known to us.',
}


def evidence(kind, page=''):
    """A label that links to its explanation. The mark differs for each kind, so colour is not needed to read it."""
    assert kind in EVIDENCE
    slug = kind.replace(' ', '-')
    return (f'<a class="evidence evidence-{slug}" href="{page}#evidence-{slug}" title="{escape(EVIDENCE_TEXT[kind])}">'
            f'{kind.capitalize()}</a>')


def evidence_list():
    return '<dl class="evidence-list">' + ''.join(
        f'<div id="evidence-{kind.replace(" ", "-")}"><dt><span class="evidence evidence-{kind.replace(" ", "-")}">{kind.capitalize()}</span></dt>'
        f'<dd>{EVIDENCE_TEXT[kind]}</dd></div>' for kind in EVIDENCE) + '</dl>'


def navigation(site, page, section):
    items = []
    for entry in site['navigation']:
        links = []
        for target, label in entry['links']:
            current = ' aria-current="page"' if target == page else ''
            links.append(f'<li><a href="{target}"{current}>{escape(label)}</a></li>')
        here = ' data-current' if entry['id'] == section else ''
        note = '<span class="sr-only"> (current section)</span>' if here else ''
        items.append(f'        <li><details name="site-navigation"{here}><summary>{escape(entry["label"])}{note}</summary>'
                     f'<ul>{"".join(links)}</ul></details></li>')
    return ('<nav id="navigation" class="site-nav" aria-label="Main navigation"><ul class="nav-sections">\n' + '\n'.join(items) +
            f'\n        <li><a class="nav-github" href="{site["repository"]}">GitHub <span aria-hidden="true">↗</span></a></li>\n      </ul></nav>')


def header(site, page, section):
    return f'''  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header"><div class="wrap header-inner">
      <a class="brand" href="index.html" aria-label="Ramsey, home"><img src="assets/favicon.svg" width="29" height="29" alt="">Ramsey</a>
      <button class="menu-toggle" hidden type="button" aria-expanded="false" aria-controls="navigation">Menu <span aria-hidden="true">☰</span></button>
      {navigation(site, page, section)}
  </div></header>'''


def footer(site):
    repository = site['repository']
    return f'''  <footer class="site-footer"><div class="wrap footer-grid">
    <div class="footer-about"><a class="brand" href="index.html">Ramsey</a><p>A research project on Ramsey numbers: combinatorial optimisation, structured graph constructions and verifiable computation.</p></div>
    <nav aria-label="Footer"><ul><li><a href="research.html">Research</a></li><li><a href="resources.html">Resources</a></li><li><a href="resources.html#authors">Authors</a></li><li><a href="{repository}">GitHub <span aria-hidden="true">↗</span></a></li><li><a href="{repository}/issues">Report an error <span aria-hidden="true">↗</span></a></li></ul></nav>
    <p class="footer-licence">Website software: <a href="assets/SOFTWARE-LICENSE.txt">GPL-3.0-or-later</a>.<br>Certificates, data derived from them and research illustrations: <a href="certificates/LICENSE.txt">CC BY-NC-SA 4.0</a>.</p>
    <a class="back-top" href="#">Back to top <span aria-hidden="true">↑</span></a>
  </div></footer>'''


def breadcrumb(site, page, section, crumb):
    entry = next((e for e in site['navigation'] if e['id'] == section), None)
    if entry is None:
        return ''
    label = escape(entry['label'])
    if entry['home'] == page and crumb == entry['label']:
        return f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol><li aria-current="page">{label}</li></ol></nav>'
    first = label if entry['home'] == page else f'<a href="{entry["home"]}">{label}</a>'
    return (f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol><li>{first}</li>'
            f'<li aria-current="page">{escape(crumb)}</li></ol></nav>')


def page_head(site, page, meta):
    """The heading of an internal page. The homepage and the legacy pages write their own."""
    if 'heading' not in meta:
        return ''
    return (f'    <section class="page-head wrap">\n      {breadcrumb(site, page, meta["section"], meta["crumb"])}\n'
            f'      <h1>{meta["heading"]}</h1>\n      <p class="page-lead">{meta["lead"]}</p>\n    </section>\n')


def related(pages, names):
    """Links to other pages, with the title and the summary that those pages declare."""
    links = ''.join(f'<li><a href="{name}"><strong>{escape(pages[name]["crumb"])}</strong><span>{pages[name]["summary"]}</span></a></li>'
                    for name in names)
    return f'<nav class="related wrap" aria-labelledby="related-title"><h2 id="related-title">Related pages</h2><ul>{links}</ul></nav>'


def file_size(path):
    size = len(path) if isinstance(path, bytes) else path.stat().st_size
    return f'{size / 1e6:.1f} MB' if size >= 1e6 else f'{max(1, round(size / 1e3))} kB'


def downloads(rows):
    """rows: title, description, format, provenance, [(href, label)]. External links are not marked as downloads."""
    out = []
    for title, text, kind, source, links in rows:
        actions = ''.join(f'<a href="{href}"{"" if "//" in href else " download"}>{label}</a>' for href, label in links)
        out.append(f'<li><div><strong>{title}</strong><p>{text}</p></div>'
                   f'<dl><div><dt>Format</dt><dd>{kind}</dd></div><div><dt>Provenance</dt><dd>{source}</dd></div></dl>'
                   f'<p class="download-links">{actions}</p></li>')
    return f'<ul class="download-list">{"".join(out)}</ul>'


def author_links(site, names=None):
    chosen = [a for a in site['authors'] if names is None or a['name'] in names]
    return ', '.join(f'<a href="{a["url"]}" rel="noopener">{escape(a["name"])}</a>' for a in chosen)


def document(site, page, meta, body):
    """The complete HTML file."""
    address = site['base_url'] + ('' if page == 'index.html' else page)
    scripts = ['theme.js'] + ['legacy.js'] * ('legacy' in meta)
    deferred = meta.get('scripts', '').split() + ['navigation.js', 'analytics.js']
    attributes = f' {meta["body"]}' if 'body' in meta else ''
    head_scripts = ''.join(f'  <script src="assets/{name}"></script>\n' for name in scripts)
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>{escape(meta["title"])}</title>
  <meta name="description" content="{escape(meta["description"])}">
  <meta name="theme-color" content="#faf8f4">
  <link rel="canonical" href="{address}">
  <meta property="og:title" content="{escape(meta["title"])}">
  <meta property="og:description" content="{escape(meta["description"])}">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{address}">
  <link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
{head_scripts}  <link rel="stylesheet" href="assets/style.css">
{"".join(f'  <script src="assets/{name}" defer></script>' + chr(10) for name in deferred)}</head>
<body{attributes}>
<!-- Generated by website-tools/build_site.py from website-tools/pages/{page}: edit that file, not this one. -->
{header(site, page, meta["section"])}
  <main id="main">
{page_head(site, page, meta)}{body.rstrip()}
  </main>
{footer(site)}
</body>
</html>
'''
