"""Build the table of certified-values.html from docs/certificates/circulant-distance/values.csv.

--check verifies that the tracked output is current. The colourings in the same folder are verified by
check_colourings.py; here we only check that each value has the colouring of the order before it.
"""
import argparse
import csv
from pathlib import Path

from build_static_content import replace_block

DOCS = Path(__file__).resolve().parents[1] / 'docs'
FOLDER = DOCS / 'certificates/circulant-distance'
EVIDENCE = {'proof by hand', 'certified', 'reproduced', 'original source', 'open'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    check = parser.parse_args().check
    values = list(csv.DictReader((FOLDER / 'values.csv').open()))
    orders = {(r['m'], r['n'], r['class']): int(r['vertices']) for r in csv.DictReader((FOLDER / 'colourings.csv').open())}
    rows = []
    for r in values:
        pair = r['m'], r['n']
        circulant, distance = int(r['circulant_number']), int(r['distance_number'].removeprefix('>='))
        is_open = r['distance_evidence'] == 'open'
        assert {r['circulant_evidence'], r['distance_evidence']} <= EVIDENCE
        assert is_open == r['distance_number'].startswith('>=')
        assert orders[(*pair, 'circulant')] == circulant - 1
        assert distance == circulant or orders[(*pair, 'distance')] == distance - 1
        low, high = int(r['ramsey_lower_bound']), int(r['ramsey_upper_bound'])
        assert circulant <= distance <= low <= high
        label = f"({r['m']},{r['n']})"
        rows.append(f'<tr><td data-label="(m,n)">{label}</td>'
                    f'<td data-label="Circulant number"><strong>{circulant}</strong><small>{r["circulant_evidence"]}</small></td>'
                    f'<td data-label="Distance number"><strong>{"≥ " if is_open else ""}{distance}</strong><small>{r["distance_evidence"]}</small></td>'
                    f'<td data-label="Ramsey number R(m,n)">{low if low == high else f"{low}–{high}"}</td></tr>')
    page = DOCS / 'certified-values.html'
    old = page.read_text()
    new = replace_block(old, 'VALUES', '\n'.join(rows))
    if check:
        assert new == old, 'certified-values.html is not current: run website-tools/build_certified_values.py'
    else:
        page.write_text(new)
    print(f'{"PASS" if check else "Wrote"} {len(rows)} rows.')


if __name__ == '__main__':
    main()
