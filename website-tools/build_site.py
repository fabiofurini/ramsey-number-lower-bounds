"""Generate the whole website in docs/ from the datasets and from the page sources in website-tools/pages/.

    python3 website-tools/build_site.py           write the files that have changed
    python3 website-tools/build_site.py --check   only report the files that are not current

The output depends only on the tracked sources, so a second run changes nothing. No package outside Python is needed.
"""
import argparse
import hashlib
import io
import re
import zipfile
from pathlib import Path

import build_data
import build_multicolour
import build_witness_data
import site_components as parts
import site_graphics as graphics
import site_tables as tables
from site_data import DOCS, RESTRICTED, ROOT, Data

PAGES = ROOT / 'website-tools/pages'
OPEN_PAIRS = [(3, 10), (3, 11), (4, 6), (4, 7), (4, 8), (5, 5), (5, 6), (6, 6), (7, 7)]


def read_page(path):
    """A page source: lines `key: value`, a line `---`, then the content of <main>."""
    head, body = path.read_text().split('\n---\n', 1)
    return dict(line.split(': ', 1) for line in head.splitlines()), body


def archive(files):
    """A zip file that depends only on the content of its members."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as stream:
        for name, text in sorted(files.items()):
            member = zipfile.ZipInfo(name, (2027, 1, 1, 0, 0, 0))
            member.compress_type = zipfile.ZIP_DEFLATED
            member.external_attr = 0o644 << 16
            stream.writestr(member, text)
    return out.getvalue()


def members(content):
    with zipfile.ZipFile(io.BytesIO(content)) as stream:
        return {name: stream.read(name) for name in stream.namelist()}


def versioned(path, text):
    """The address of a file with a fingerprint of its content, so that browsers do not use an old copy."""
    return f'{path}?v={hashlib.sha256(text.encode()).hexdigest()[:12]}'


def build():
    data = Data()
    output = build_data.build()
    files, witnesses = build_witness_data.build(output)
    output |= files
    files, multicolour_rows, example = build_multicolour.build()
    output |= files
    output[DOCS / 'certificates/results.csv'] = data.results_csv()
    output[RESTRICTED / 'values.csv'] = data.values_csv()
    output[DOCS / 'data/best-known-lower-bounds.csv'] = (ROOT / 'lower-bounds/best-known-lower-bounds.csv').read_bytes().decode()
    output[DOCS / 'data/paper-circulant-values.csv'] = (ROOT / 'lower-bounds/paper-circulant-values.csv').read_bytes().decode()
    cards, gallery_index, figures, shown = tables.gallery(witnesses, {(g['m'], g['n'], g['order']) for g in data.paper['gallery']}, versioned)
    output |= {DOCS / path: svg for path, svg in figures.items()}

    # Archives: the certificates of each study, with the licence and the table that describes them.
    certificates = DOCS / 'certificates'
    text = lambda path: output[path] if path in output else path.read_bytes().decode()
    licence = {'LICENSE.txt': text(certificates / 'LICENSE.txt')}
    archives = {
        'two-colour-lower-bounds.zip': {r['certificate']: text(certificates / r['certificate']) for r in data.paper['results']}
        | {'results.csv': output[certificates / 'results.csv']},
        'circulant-and-distance-numbers.zip': {Path(w['certificate']).name: text(certificates / w['certificate']) for w in witnesses}
        | {name: text(RESTRICTED / name) for name in ('values.csv', 'check_colourings.py')},
        'three-colour-constructions.zip': {p.name: text(p) for p in sorted((certificates / 'multicolour').iterdir())},
    }
    archives = {name: archive(content | licence) for name, content in archives.items()}
    output |= {DOCS / 'data' / name: content for name, content in archives.items()}

    sources = {path.name: read_page(path) for path in sorted(PAGES.glob('[!_]*.html'))}
    metas = {name: meta for name, (meta, _) in sources.items()}
    pair = {w['family']: w for w in witnesses if (w['m'], w['n']) == (4, 8)}
    circulant_strip, _ = graphics.strip(pair['circulant'])
    distance_strip, odd = graphics.strip(pair['distance'])
    site, c = data.site, data.counts()
    example_48 = next(r for r in data.restricted if (r['m'], r['n']) == ('4', '8'))
    values = c | {
        'repository': site['repository'], 'survey': site['survey_url'],
        'authors': parts.author_links(site), 'evidence_list': parts.evidence_list(),
        'ordinary_exact': tables.ordinary_exact(data), 'ordinary_open': tables.ordinary_open(data, OPEN_PAIRS),
        'ordinary_newer': tables.ordinary_newer(data), 'restricted_rows': tables.restricted(data, witnesses),
        'evidence_rows': tables.evidence_summary(data), 'best_rows': tables.best_known(data),
        'paper_rows': tables.paper_results(data), 'paper_new_rows': tables.paper_new_values(data),
        'highlight_rows': tables.highlights(data, [(3, 13), (3, 18), (4, 8), (4, 10), (4, 11), (6, 6)]),
        'multicolour_rows': multicolour_rows, 'multicolour_example': example,
        'gallery_cards': cards, 'gallery_index': gallery_index, 'gallery_shown': str(shown),
        'hero': graphics.hero(17, set(data.paper['small']['redDistances'])),
        'strip_circulant': circulant_strip, 'strip_distance': distance_strip, 'strip_odd': ' and '.join(map(str, odd)),
        'rc48': example_48['circulant_number'], 'rd48': example_48['distance_number'],
        'vc48': str(pair['circulant']['order']), 'vd48': str(pair['distance']['order']),
        'evidence48': parts.evidence(example_48['distance_evidence'], 'restricted-numbers.html'),
        'papers': papers(site), 'author_list': author_list(site),
        'paper_authors': parts.author_links(site, site['papers'][0]['authors']), 'paper_title': site['papers'][0]['title'],
        'paper_link': site['papers'][0]['link'], 'paper_link_label': site['papers'][0]['link_label'],
        'paper_status': site['papers'][0]['status_detail'],
    }
    values |= {f'downloads_{key}': parts.downloads(rows) for key, rows in download_rows(site, c, output, archives).items()}
    labels = {'certified', 'reproduced', 'open', 'proof by hand', 'not recomputed'}

    def fill(text, extra):
        def replace(match):
            key = match[1]
            if key.startswith('include '):
                return fill((PAGES / f'_{key[8:]}.html').read_text(), extra)
            if key.startswith('related '):
                return parts.related(metas, key[8:].split())
            if key.startswith('evidence '):
                assert key[9:] in labels
                return parts.evidence(key[9:], 'restricted-numbers.html')
            return extra[key] if key in extra else values[key]
        return re.sub(r'\{\{([^{}]+)\}\}', replace, text)

    for name, (meta, body) in sources.items():
        meta = {key: fill(value, {}) for key, value in meta.items()}
        metas[name] = meta
    for name, (_, body) in sources.items():
        meta = metas[name]
        page = parts.document(site, name, meta, fill(body, {k[4:]: v for k, v in meta.items() if k.startswith('var_')}))
        page = re.sub(r'((?:src|href)=")(assets/[^"?]+)(")', lambda m: m[1] + versioned(m[2], text(DOCS / m[2])) + m[3], page)
        output[DOCS / name] = page
    return output, len(sources), shown


def papers(site):
    out = []
    for p in site['papers']:
        results = ', '.join(f'<a href="{href}">{label}</a>' for href, label in p['results'])
        material = ', '.join(f'<a href="{href}">{label}</a>' for href, label in p['material'])
        out.append(f'<article class="paper" id="paper-{p["id"]}"><p class="status-label">{p["status"]} · {p["year"]}</p><h3>{p["title"]}</h3>'
                   f'<p class="paper-authors">{parts.author_links(site, p["authors"])}</p>'
                   f'<p>{p["status_detail"]} <a href="{p["link"]}">{p["link_label"]} ↗</a></p>'
                   f'<dl><div><dt>Results</dt><dd>{results}</dd></div><div><dt>Computational material</dt><dd>{material}</dd></div></dl>'
                   f'<details class="bibtex"><summary>BibTeX entry</summary><pre><code>{parts.escape(p["bibtex"])}</code></pre></details></article>')
    return '\n'.join(out)


def author_list(site):
    return '<ul class="author-list">' + ''.join(f'<li><a href="{a["url"]}" rel="noopener">{a["name"]}</a><span>{a["affiliation"]}</span></li>'
                                                for a in site['authors']) + '</ul>'


def download_rows(site, c, output, archives):
    repository = site['repository']
    size = lambda name: parts.file_size(archives[name])
    paper = '<a href="results.html">The paper on circulant graphs</a>'
    survey = '<a href="certified-values.html">The survey in preparation</a>'
    return {
        'two_colour': [
            ('Graphs for the lower bounds on R(3,n)', f'{c["paper_bounds"]} circulant graphs with up to {c["paper_largest"]} vertices. Each file lists the red edges; the blue graph is the complement.',
             f'DIMACS, zip, {size("two-colour-lower-bounds.zip")}', paper, [('data/two-colour-lower-bounds.zip', 'Download the archive')]),
            ('Table of the lower bounds', 'The bounds of the paper, next to the best known ones.', 'CSV', paper, [('certificates/results.csv', 'Download the table')]),
            ('Best known lower bounds', f'The current bounds for the same {c["paper_bounds"]} numbers, with construction, authors, source and dates.', 'CSV',
             'Public records, listed row by row', [('data/best-known-lower-bounds.csv', 'Download the table')])],
        'restricted': [
            ('Colourings for the circulant and distance numbers', f'{c["colourings"]} colourings, one for each lower bound: {c["circulant_values"]} circulant and {c["different_pairs_word"]} distance ones. {c["paper_circulant"]} are also given as graph files.',
             f'CSV and DIMACS, zip, {size("circulant-and-distance-numbers.zip")}', survey,
             [('data/circulant-and-distance-numbers.zip', 'Download the archive'), ('certificates/circulant-distance/colourings.csv', 'Only the colourings')]),
            ('Values and evidence', 'The circulant and distance numbers, the evidence for each one and the bounds on R(m,n).', 'CSV', survey,
             [('certificates/circulant-distance/values.csv', 'Download the table')]),
            ('Checker for the colourings', 'An exact clique search. It needs Python 3 and no other package.', 'Python', survey,
             [('certificates/circulant-distance/check_colourings.py', 'Download the checker')]),
            ('Circulant values in the paper', f'The {c["paper_circulant"]} values of the circulant study of the paper, and the role that each one has there.', 'CSV', paper,
             [('data/paper-circulant-values.csv', 'Download the table')]),
            ('Ordinary Ramsey numbers', 'The intervals used on this website, with the bounds of the survey and the source of each newer bound.', 'CSV',
             'Radziszowski’s survey and public records', [('data/ordinary-ramsey-numbers.csv', 'Download the table')])],
        'multicolour': [
            ('Three-colour constructions', f'{c["multicolour_Word"]} circulant colourings, the small example on 14 vertices, the table and the verifier.',
             f'Text, CSV and C++, zip, {size("three-colour-constructions.zip")}', '<a href="multicolour.html">The multicolour study</a>, preliminary',
             [('data/three-colour-constructions.zip', 'Download the archive'), ('certificates/multicolour/bounds.csv', 'Only the table'),
              ('certificates/multicolour/verify.cpp', 'Only the verifier')])],
        'programs': [
            ('Independent checker for two colours', 'Decides whether a graph and its complement avoid the two forbidden cliques. It needs neither the solver nor CPLEX.',
             'Executables for Linux and macOS', f'<a href="{repository}/blob/main/checker/README.md">Instructions</a>', [(f'{repository}/tree/main/checker', 'Open in the repository ↗')])],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='report the files that are not current, and write nothing')
    check = parser.parse_args().check
    output, pages, shown = build()
    changed = []
    for path, content in output.items():
        if isinstance(content, bytes):      # the bytes of a zip file may depend on the version of zlib: compare the members
            same = path.exists() and members(path.read_bytes()) == members(content)
        else:
            content = content.encode()
            same = path.exists() and path.read_bytes() == content
        if not same:
            changed.append(path)
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)
    gallery = set((DOCS / 'assets/gallery').glob('*.svg')) - set(output)
    assert not gallery, f'figures without a source: {gallery}'
    if check and changed:
        raise SystemExit('Not current, run website-tools/build_site.py: ' + ', '.join(str(p.relative_to(ROOT)) for p in changed))
    print(f'{"Checked" if check else "Built"} {pages} pages, {shown} gallery pairs and the data files; {len(changed)} files {"differ" if check else "changed"}.')


if __name__ == '__main__':
    main()
