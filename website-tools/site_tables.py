"""Tables of the website, written from the datasets of site_data.py."""
from html import escape

from site_components import evidence
from site_data import EVIDENCE, long_date
from site_graphics import svg_file

RESTRICTED = 'certificates/circulant-distance'


def cell(label, content, kind=''):
    return f'<td data-label="{label}"{f" class={chr(34)}{kind}{chr(34)}" if kind else ""}>{content}</td>'


def interval(low, high):
    return low if low == high else f'{low}–{high}'


def witness_url(m, n, family='circulant'):
    return f'witness.html?m={m}&amp;n={n}' + ('&amp;family=distance' if family == 'distance' else '')


def ordinary_exact(data):
    rows = []
    for r in data.ordinary:
        if r['lower_bound'] == r['upper_bound']:
            featured = ' class="reference-featured"' if (r['m'], r['n']) == ('4', '4') else ''
            rows.append(f'<tr{featured}><th scope="row">R({r["m"]},{r["n"]})</th><td>{r["lower_bound"]}</td></tr>')
    return '\n'.join(rows)


def ordinary_open(data, pairs):
    rows = {(int(r['m']), int(r['n'])): r for r in data.ordinary}
    return ''.join(f'<p>{rows[p]["lower_bound"]} ≤ R({p[0]},{p[1]}) ≤ {rows[p]["upper_bound"]}</p>' for p in pairs)


def ordinary_newer(data):
    """The bounds that changed after the survey: both values, with the source of the new one."""
    rows = []
    for r in data.ordinary:
        if r['lower_bound'] != r['survey_lower_bound']:
            rows.append(f'<tr><th scope="row">R({r["m"]},{r["n"]})</th>'
                        + cell('Survey, April 2026', interval(r['survey_lower_bound'], r['survey_upper_bound']), 'num')
                        + cell('Current', f'<strong>{interval(r["lower_bound"], r["upper_bound"])}</strong>', 'num')
                        + cell('Source of the new lower bound', f'<a href="{r["lower_url"]}">{escape(r["lower_source"])}</a><small>{r["lower_source_type"]}</small>')
                        + cell('Last checked', long_date(r['last_checked'])) + '</tr>')
    return '\n'.join(rows)


def restricted(data, witnesses):
    ordinary = {(r['m'], r['n']): r for r in data.ordinary}
    in_paper = {(r['m'], r['n']): r['status_in_paper'] for r in data.paper_circulant}
    viewable = {(w['m'], w['n'], w['family']): w for w in witnesses}
    role = {'new': 'new in our paper', 'reproduced': 'recomputed in our paper', 'baseline': 'baseline in our paper'}
    rows = []
    for r in data.restricted:
        m, n = r['m'], r['n']
        circulant, distance = r['circulant_number'], r['distance_number'].removeprefix('>=')
        is_open = r['distance_evidence'] == 'open'
        differ = circulant != distance
        bounds = ordinary[m, n]
        links = []
        for family in ('circulant', 'distance'):
            w = viewable.get((int(m), int(n), family))
            if w:
                links.append(f'<a class="view-witness" href="{witness_url(m, n, family)}" aria-label="View the {family} colouring on {w["order"]} '
                             f'vertices for ({m},{n})">{family.capitalize()}, {w["order"]} vertices</a>')
                if w['certificate'].endswith('.clq'):
                    links[-1] += f' <a class="witness-source-link" href="certificates/{w["certificate"]}" download>file <span aria-hidden="true">↓</span></a>'
        status = in_paper.get((m, n))
        source = escape(r['circulant_first_source']) + (f'<small>{role[status]}</small>' if status else '')
        rows.append(
            f'<tr id="r-{m}-{n}" data-m="{m}" data-n="{n}" data-value="{circulant}" data-circulant="{r["circulant_evidence"]}" '
            f'data-distance="{r["distance_evidence"]}"{" data-differ" if differ else ""}{f" data-status={chr(34)}{status}{chr(34)}" if status else ""}>'
            f'<th scope="row"><a href="#r-{m}-{n}" aria-label="Link to the row of ({m},{n})">({m},{n})</a></th>'
            + cell('Circulant number', f'<strong>{circulant}</strong>{evidence(r["circulant_evidence"])}', 'num')
            + cell('Distance number', f'<strong>{"≥ " if is_open else ""}{distance}</strong>{evidence(r["distance_evidence"])}', 'num')
            + f'<td data-label="Ramsey number" class="num ordinary-comparison" data-lower="{bounds["lower_bound"]}" data-upper="{bounds["upper_bound"]}">'
              f'{interval(bounds["lower_bound"], bounds["upper_bound"])}</td>'
            + cell('Colourings', '<br>'.join(links), 'links') + cell('First source', source) + '</tr>')
    return '\n'.join(rows)


def evidence_summary(data):
    """How many values of each family have each kind of evidence."""
    rows = []
    for kind in EVIDENCE:
        counts = [sum(r[f'{family}_evidence'] == kind for r in data.restricted) for family in ('circulant', 'distance')]
        rows.append(f'<tr><th scope="row">{evidence(kind, "restricted-numbers.html")}</th>'
                    + cell('Circulant numbers', str(counts[0]), 'num') + cell('Distance numbers', str(counts[1]), 'num') + '</tr>')
    return '\n'.join(rows)


def highlights(data, pairs):
    """Selected rows of the table of the circulant and distance numbers, for the pages that discuss them."""
    ordinary = {(r['m'], r['n']): r for r in data.ordinary}
    rows = []
    for r in data.restricted:
        m, n = r['m'], r['n']
        if (int(m), int(n)) in pairs:
            value = r['distance_number'].replace('>=', '≥ ')
            rows.append(f'<tr><th scope="row"><a href="restricted-numbers.html#r-{m}-{n}">({m},{n})</a></th>'
                        + cell('Circulant number', f'<strong>{r["circulant_number"]}</strong>{evidence(r["circulant_evidence"], "restricted-numbers.html")}', 'num')
                        + cell('Distance number', f'<strong>{value}</strong>{evidence(r["distance_evidence"], "restricted-numbers.html")}', 'num')
                        + cell('Ramsey number', interval(ordinary[m, n]['lower_bound'], ordinary[m, n]['upper_bound']), 'num') + '</tr>')
    assert len(rows) == len(pairs)
    return '\n'.join(rows)


def best_known(data):
    paper = {r['n']: r for r in data.paper['results']}
    rows = []
    for r in data.best:
        n, ours = int(r['n']), r['source'] == 'this paper'
        authors = 'Coniglio et al.' if ours else escape(r['source'])
        source = ('<a href="results.html">Our paper</a>' if ours else f'<a href="{escape(r["url"], quote=True)}">Construction</a>')
        gain = int(r['best_known_lower_bound']) - paper[n]['bound']
        rows.append(f'<tr id="r-3-{n}"><th scope="row">R(3,{n})</th>'
                    + cell('Best known', f'<strong>{r["best_known_lower_bound"]}</strong>', 'num')
                    + cell('Our paper', f'{paper[n]["bound"]}{f"<small>+{gain} since</small>" if gain else "<small>still best</small>"}', 'num')
                    + cell('Construction', escape(r['family'][0].upper() + r['family'][1:])) + cell('Authors', authors)
                    + cell('Source', f'{source}<small>{r["record_type"]}</small>') + cell('Date', long_date(r['result_date']))
                    + cell('Checked by us', 'Yes' if r['checked_by_us'] == 'yes' else 'No') + '</tr>')
    return '\n'.join(rows)


def paper_results(data):
    """The 25 bounds of the paper. The values come from the historical record, the fourth column from the current bounds."""
    best_known_rows = {int(r['n']): r for r in data.best}
    rows = []
    for row in data.paper['results']:
        best = best_known_rows[row['n']]
        source = escape(best['source'])
        if best['url']:
            source = f'<a href="{escape(best["url"], quote=True)}">{source}</a>'
        certificate = escape(row['certificate'], quote=True)
        rows.append(f'<tr><td data-label="Ramsey number">R(3,{row["n"]})</td><td data-label="Vertices">{row["order"]:,}</td>'
                    f'<td data-label="Lower bound of the paper">R(3,{row["n"]}) ≥ {row["bound"]}</td>'
                    f'<td data-label="Best known now"><strong>{best["best_known_lower_bound"]}</strong> <span class="bound-source">{source}</span></td><td data-label="Download">'
                    f'<a href="certificates/{certificate}" download="{certificate}" '
                    f'aria-label="Download the certificate for R(3,{row["n"]})">Certificate ↓</a></td></tr>')
    return '\n'.join(rows)


def paper_new_values(data):
    rows = []
    for r in data.paper_circulant:
        if r['status_in_paper'] == 'new':
            m, n = r['m'], r['n']
            rows.append(f'<tr><th scope="row">R<sub>C</sub>({m},{n})</th>' + cell('Value', f'<strong>{r["circulant_number"]}</strong>', 'num')
                        + cell('Colouring', f'<a href="{witness_url(m, n)}">{r["vertices"]} vertices</a>')
                        + cell('Current evidence', f'<a href="restricted-numbers.html#r-{m}-{n}">Row of ({m},{n})</a>') + '</tr>')
    return '\n'.join(rows)


def gallery(witnesses, selection, version):
    """Cards of the selected circulant constructions and of the distance ones, on at most 52 vertices, and their SVG files."""
    cards, files = [], {}
    chosen = [w for w in witnesses if w['order'] <= 52 and (w['family'] == 'distance' or (w['m'], w['n'], w['order']) in selection)]
    for w in sorted(chosen, key=lambda w: (w['order'], w['m'], w['n'])):
        m, n, order, family = w['m'], w['n'], w['order'], w['family']
        suffix = '' if family == 'circulant' else '_distance'
        address, views, images = witness_url(m, n, family), [], {}
        for colour, target in [('blue', m), ('red', n)]:
            path = f'assets/gallery/R_{m}_{n}_{order}{suffix}_{colour}.svg'
            svg, count = svg_file(w, colour)
            files[path] = svg
            images[colour] = image = version(path, svg)
            views.append(f'<a class="gallery-colour {colour}" href="{image}" data-witness="{address}&amp;colour={colour}" '
                         f'aria-label="View the {colour} graph on {order} vertices for R({m},{n})">'
                         f'<span class="gallery-colour-label">{colour.capitalize()} · no K<sub>{target}</sub></span>'
                         f'<img src="{image}" width="600" height="600" loading="lazy" decoding="async" '
                         f'alt="{colour.capitalize()} {family} graph on {order} vertices with {count:,} edges and no clique of order {target}">'
                         f'<span class="gallery-edge-count">{count:,} edges</span></a>')
        certificate = escape(w['certificate'], quote=True)
        label = 'Graph certificate ↓' if certificate.endswith('.clq') else 'Colourings, CSV ↓'
        cards.append(f'<article class="gallery-card" id="g-{m}-{n}{suffix.replace("_", "-")}" data-m="{m}" data-n="{n}" data-order="{order}" data-family="{family}">'
                     f'<div class="gallery-card-top"><strong>{order}</strong><span>R({m},{n}) · {family}</span></div>'
                     f'<div class="gallery-pair">{"".join(views)}</div>'
                     f'<p class="gallery-card-proof">Together they prove R({m},{n}) ≥ {order + 1}.</p>'
                     f'<a class="gallery-card-bottom gallery-open" href="{images["blue"]}" data-witness="{address}">Open the blue graph image ↗</a>'
                     f'<a class="witness-source-link" href="certificates/{certificate}" download>{label}</a></article>')
    index = ''.join(f'<li><a href="#g-{w["m"]}-{w["n"]}{"" if w["family"] == "circulant" else "-distance"}">R({w["m"]},{w["n"]})'
                    f'<span>{w["order"]} vertices{"" if w["family"] == "circulant" else ", distance"}</span></a></li>'
                    for w in sorted(chosen, key=lambda w: (w['m'], w['n'], w['order'])))
    return '\n'.join(cards), index, files, len(chosen)
