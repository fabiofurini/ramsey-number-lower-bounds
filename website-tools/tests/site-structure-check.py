"""Check the structure of the generated website: links, fragments, ids, navigation, numbers in the text, old addresses.

The data themselves are checked by website-tools/site_data.py, every time that build_site.py runs.
"""
import csv
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit
import zipfile

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / 'docs'
sys.path.insert(0, str(ROOT / 'website-tools'))
from site_data import Data  # noqa: E402

VOID = {'area', 'base', 'br', 'col', 'hr', 'img', 'input', 'link', 'meta', 'source', 'wbr'}


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path, self.ids, self.links, self.headings, self.open, self.text = path, [], [], [], [], ''
        self.nav, self.footer, self.labels, self.images = [], [], [], []
        self.source = path.read_text()
        self.feed(self.source)
        assert not self.open, (path.name, 'not closed', self.open)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag not in VOID:
            self.open.append((tag, attrs.get('id')))
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        for key in ('href', 'src'):
            if key in attrs:
                self.links.append(attrs[key])
        if tag == 'a' and any(i == 'navigation' for _, i in self.open):
            self.nav.append(attrs['href'])
        if tag == 'a' and any(t == 'footer' for t, _ in self.open):
            self.footer.append(attrs['href'])
        if tag == 'img':
            assert 'alt' in attrs, (self.path.name, attrs)
            self.images.append(attrs['src'])
        if re.fullmatch('h[1-6]', tag):
            self.headings.append(int(tag[1]))
        self.labels += [attrs[k] for k in ('aria-labelledby', 'aria-describedby', 'aria-controls', 'for') if k in attrs]

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.open.pop()

    def handle_endtag(self, tag):
        assert self.open and self.open[-1][0] == tag, (self.path.name, 'unexpected end of', tag, self.open[-3:])
        self.open.pop()

    def handle_data(self, data):
        if not any(t in ('script', 'style') for t, _ in self.open):
            self.text += data


pages = {p.name: Page(p) for p in sorted(DOCS.glob('*.html'))}
failures = []


def check(ok, message):
    if not ok:
        failures.append(message)


# Links, fragments, ids, headings and labels.
count = 0
for name, page in pages.items():
    repeated = {i for i in page.ids if page.ids.count(i) > 1}
    check(not repeated, f'{name}: repeated ids {repeated}')
    for label in page.labels:
        for part in label.split():
            check(part in page.ids, f'{name}: label refers to the missing id {part}')
    for link in page.links:
        url = urlsplit(link)
        if url.scheme or url.netloc:
            check(url.scheme == 'https', f'{name}: {link}')
            continue
        target = unquote(url.path) or name
        check(not target.startswith('/'), f'{name}: {link} is not relative')
        check((DOCS / target).is_file(), f'{name}: {link} does not exist')
        if url.fragment and target in pages:
            check(url.fragment in pages[target].ids, f'{name}: {link} has no target')
        count += 1
    check(page.headings.count(1) == 1 or name == 'witness.html', f'{name}: one main heading')
    visible = [h for h in page.headings]
    check(name == 'witness.html' or all(b <= a + 1 for a, b in zip(visible, visible[1:])), f'{name}: heading levels {visible}')
    check('{{' not in page.source, f'{name}: unfilled placeholder')

# The same navigation and footer everywhere, and every page reachable from them or from its section.
first = pages['index.html']
for name, page in pages.items():
    check(page.nav == first.nav and len(page.nav) == 19, f'{name}: navigation')
    check(page.footer == first.footer, f'{name}: footer')
reachable, queue = {'index.html'}, ['index.html']
while queue:
    for link in pages[queue.pop()].links:
        target = urlsplit(link).path
        if target in pages and target not in reachable:
            reachable.add(target)
            queue.append(target)
check(set(pages) - reachable <= {'known-numbers.html'}, f'unreachable pages {set(pages) - reachable}')

# Old addresses: pages, fragments, short addresses and certificates.
old = {'index.html': ['explore', 'project', 'colouring', 'circulant-builder'],
       'known-numbers.html': ['ordinary', 'open-cases', 'circulant', 'circulant-proof-note', 'computation'],
       'results.html': ['results', 'paper-results', 'update', 'result-explorer'], 'certified-values.html': ['values', 'evidence'],
       'method.html': ['question', 'symmetry', 'formulation', 'separation', 'anchoring', 'verification', 'extensions', 'reproduce'],
       'multicolour.html': ['results', 'new-bounds'], 'distance-colourings.html': ['explore', 'circulant-builder', 'colouring', 'project'],
       'gallery.html': ['graph-gallery'], 'witness.html': []}
for name, fragments in old.items():
    check(name in pages and set(fragments) <= set(pages[name].ids), f'{name}: old fragments')
legacy = (DOCS / 'assets/legacy.js').read_text()
for target in re.findall(r"'([\w-]+\.html)(#[\w-]+)?'", legacy):
    check(target[0] in pages and target[1][1:] in pages[target[0]].ids + [''], f'legacy.js: {target}')
for folder in ['certified-values', 'distance-colourings', 'gallery', 'known-numbers', 'method', 'multicolour', 'results']:
    text = (DOCS / folder / 'index.html').read_text()
    check(re.search(r'''location\.replace\(.\.\./''' + folder + r'\.html', text) is not None and f'href="../{folder}.html"' in text, f'{folder}/: short address')
check((DOCS / '.nojekyll').is_file(), '.nojekyll')

# Numbers in the text come from the data: the placeholders of the page sources are all filled, and no source repeats a total.
data = Data()
counts = data.counts()
for name, totals in {'index.html': ['paper_bounds', 'circulant_values', 'distance_values', 'improved'], 'results.html': ['improved', 'paper_bounds'],
                     'certified-values.html': ['colourings', 'equal_pairs'], 'lower-bounds.html': ['improved']}.items():
    source = (ROOT / 'website-tools/pages' / name).read_text()
    for key in totals:
        check(f'{{{{{key}}}}}' in source and counts[key] in pages[name].text, f'{name}: total {key}')
check(pages['restricted-numbers.html'].source.count('<tr id="r-') == len(data.restricted), 'rows of the restricted numbers')
check(pages['lower-bounds.html'].source.count('<tr id="r-') == len(data.best), 'rows of the best known bounds')

# Archives contain exactly the public files, unchanged, with their licence.
for name, folder in {'two-colour-lower-bounds.zip': 'certificates', 'three-colour-constructions.zip': 'certificates/multicolour'}.items():
    with zipfile.ZipFile(DOCS / 'data' / name) as archive:
        for member in archive.namelist():
            original = DOCS / ('certificates' if member == 'LICENSE.txt' else folder) / member
            check(archive.read(member) == original.read_bytes(), f'{name}: {member}')
with zipfile.ZipFile(DOCS / 'data/circulant-and-distance-numbers.zip') as archive:
    check({'LICENSE.txt', 'colourings.csv', 'values.csv', 'check_colourings.py'} <= set(archive.namelist()), 'archive of the restricted numbers')
    check(sum(n.endswith('.clq') for n in archive.namelist()) == 26, '26 graph files in the archive')
with (DOCS / 'data/best-known-lower-bounds.csv').open() as stream:
    check(len(list(csv.DictReader(stream))) == 25, 'best known bounds')

# Nothing private in the public folder.
for path in DOCS.rglob('*'):
    if path.suffix in {'.html', '.js', '.css', '.csv', '.md', '.txt', '.py', '.cpp', '.json'}:
        found = re.findall(r'/home/\w+|192\.168\.|\b100\.\d+\.\d+\.\d+|[\w.]+@[\w-]+\.\w+', path.read_text())
        check(not found, f'{path.name}: {found[:3]}')

if failures:
    sys.exit('FAIL\n' + '\n'.join(failures))
print(f'PASS {len(pages)} pages: {count} local links and fragments, ids, labels, headings, navigation, footer, old addresses, totals, archives.')
