"""Build the data, result rows and example figure of multicolour.html from its certificates.

Input: docs/certificates/multicolour/bounds.csv and the certificates that it names.
--check verifies that the tracked output is current. Every certificate is checked to be a
partition of the distances 1..floor(t/2) whose classes with target 3 contain no triangle. The larger
cliques, of order m and k for R(3,m,k), are excluded by verify.cpp in the same folder, not by this script.
"""
import argparse
import csv
from datetime import date
from html import escape
import json
import math
from pathlib import Path

from build_static_content import replace_block

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
FOLDER = DOCS / 'certificates/multicolour'
COLOURS = [('blue', '#416b91'), ('ochre', '#b3862b'), ('red', '#992d43')]


def read_certificate(path):
    order, targets, classes = 0, [], []
    for line in path.read_text().splitlines():
        word, *values = line.split()
        if word == 'order':
            order = int(values[0])
        elif word == 'targets':
            targets = [int(v) for v in values]
        elif word == 'color':
            classes.append({int(v) for v in values[1:]})
    assert len(targets) == len(classes) == 3
    assert sorted(d for c in classes for d in c) == list(range(1, order // 2 + 1)), path
    for target, chosen in zip(targets, classes):
        if target == 3:
            steps = chosen | {order - d for d in chosen}
            assert not any((a + b) % order in steps for a in steps for b in steps), path
    return order, targets, classes


def edge_count(order, chosen):
    return sum(order // 2 if 2 * d == order else order for d in chosen)


def example_panels():
    order, _, classes = read_certificate(FOLDER / 'R_3_3_3_t14.txt')
    points = [(150 + 118 * math.sin(2 * math.pi * v / order), 150 - 118 * math.cos(2 * math.pi * v / order))
              for v in range(order)]
    panels = []
    for (name, stroke), chosen in zip(COLOURS, classes):
        path = ''.join(f'M{points[a][0]:.1f},{points[a][1]:.1f}L{points[b][0]:.1f},{points[b][1]:.1f}'
                       for a in range(order) for b in range(a + 1, order) if min(b - a, order - b + a) in chosen)
        dots = ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4"/>' for x, y in points)
        listed = ', '.join(map(str, sorted(chosen)))
        panels.append(f'<figure><svg viewBox="0 0 300 300" role="img" aria-label="{name.capitalize()} graph on {order} vertices, '
                      f'distances {listed}, no triangle"><path d="{path}" fill="none" stroke="{stroke}" stroke-width="1.6"/>'
                      f'<g fill="#3b5360">{dots}</g></svg><figcaption><strong>{name.capitalize()}</strong> · distances {listed} · '
                      f'{edge_count(order, chosen)} edges</figcaption></figure>')
    return '\n'.join(panels)


def build(check=False):
    with (FOLDER / 'bounds.csv').open() as stream:
        bounds = list(csv.DictReader(stream))
    data, rows = [], []
    for row in bounds:
        m, k, order, bound = (int(row[c]) for c in ('m', 'k', 'vertices', 'lower_bound'))
        found, targets, classes = read_certificate(FOLDER / row['certificate'])
        assert found == order == bound - 1 and targets == [3, m, k] and bound > int(row['previous_lower_bound'])
        day = date.fromisoformat(row['date_found'])
        shown = f'{day.day} {day:%B %Y}'
        data.append({'m': m, 'k': k, 'order': order, 'bound': bound, 'previous': int(row['previous_lower_bound']), 'date': shown,
                     'certificate': row['certificate'],
                     'distances': [next(i for i, c in enumerate(classes) if d in c) for d in range(1, order // 2 + 1)]})
        name = escape(row['certificate'], quote=True)
        rows.append(f'<tr><td data-label="Ramsey number">R(3,{m},{k})</td>'
                    f'<td data-label="New lower bound"><strong>R(3,{m},{k}) ≥ {bound}</strong></td>'
                    f'<td data-label="Found on"><time datetime="{row["date_found"]}">{shown}</time></td>'
                    f'<td data-label="Best bound known before">{row["previous_lower_bound"]}'
                    f'<small>{escape(row["previous_source"])}</small></td>'
                    f'<td data-label="Vertices">{order}</td>'
                    f'<td data-label="Download"><a href="certificates/multicolour/{name}" download="{name}" '
                    f'aria-label="Download the certificate for R(3,{m},{k})">Certificate ↓</a></td></tr>')
    page = DOCS / 'multicolour.html'
    text = replace_block(page.read_text(), 'MULTICOLOUR ROWS', '\n'.join(rows))
    text = replace_block(text, 'EXAMPLE PANELS', example_panels())
    output = {page: text, DOCS / 'assets/multicolour-data.js':
              'window.RAMSEY_MULTICOLOUR = ' + json.dumps(data, separators=(',', ':')) + ';\n'}
    changed = [path for path, content in output.items() if not path.exists() or path.read_text() != content]
    if check and changed:
        raise SystemExit('Stale multicolour content: ' + ', '.join(str(p.relative_to(ROOT)) for p in changed))
    for path in changed:
        path.write_text(output[path])
    print(f'{"Checked" if check else "Prepared"} {len(rows)} multicolour bounds; {len(changed)} files changed.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    build(check=parser.parse_args().check)
