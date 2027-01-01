"""Read the datasets behind the website and check that they agree with each other.

Every category of scientific data has one source:
  results of the paper            docs/assets/data.js and lower-bounds/paper-circulant-values.csv (never change)
  best known bounds on R(3,n)     lower-bounds/best-known-lower-bounds.csv
  ordinary Ramsey numbers         docs/data/ordinary-ramsey-numbers.csv
  circulant and distance numbers  docs/certificates/circulant-distance/values.csv, colourings.csv
  three colours                   docs/certificates/multicolour/bounds.csv
  navigation, authors, papers     website-tools/data/site.json
"""
import csv
from datetime import date
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
RESTRICTED = DOCS / 'certificates/circulant-distance'
EVIDENCE = ['proof by hand', 'certified', 'reproduced', 'not recomputed', 'open']
WORDS = 'zero one two three four five six seven eight nine ten eleven twelve'.split()
# Fingerprints of the historical record: the results of the paper must not change when newer bounds appear.
PAPER_BOUNDS_SHA256 = '53eb5b65fc02c3818217b69771e5f8f132f59b75ef33bdf9efb3f7fa9d9e8145'
PAPER_CIRCULANT_SHA256 = 'd914af3f5f13ae3f9f54bff42823d62ace2a2204667c27f5069ac788ea65c6c4'


def read_csv(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def read_script(name):
    """The JSON value assigned in one of the data scripts of docs/assets."""
    text = (DOCS / 'assets' / name).read_text()
    return json.loads(text[text.index('=') + 1:].strip().removesuffix(';'))


def write_csv(rows, columns):
    out = io.StringIO()
    writer = csv.DictWriter(out, columns, lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def sha256(text):
    return hashlib.sha256(text.encode()).hexdigest()


def word(number):
    return WORDS[number] if number < len(WORDS) else str(number)


def long_date(text):
    day = date.fromisoformat(text)
    return f'{day.day} {day:%B %Y}'


def paper_bounds_record(results):
    return ''.join(f"{r['n']},{r['order']},{r['bound']},{r['certificate']},"
                   f"{sha256((DOCS / 'certificates' / r['certificate']).read_text())}\n" for r in results)


class Data:
    def __init__(self):
        self.site = json.loads((ROOT / 'website-tools/data/site.json').read_text())
        self.paper = read_script('data.js')
        self.paper_circulant = read_csv(ROOT / 'lower-bounds/paper-circulant-values.csv')
        self.best = read_csv(ROOT / 'lower-bounds/best-known-lower-bounds.csv')
        self.ordinary = read_csv(DOCS / 'data/ordinary-ramsey-numbers.csv')
        self.restricted = read_csv(RESTRICTED / 'values.csv')
        self.colourings = read_csv(RESTRICTED / 'colourings.csv')
        self.multicolour = read_csv(DOCS / 'certificates/multicolour/bounds.csv')
        self.check()

    def check(self):
        # The historical record.
        results = self.paper['results']
        assert sha256(paper_bounds_record(results)) == PAPER_BOUNDS_SHA256, 'the lower bounds of the paper have changed'
        assert sha256((ROOT / 'lower-bounds/paper-circulant-values.csv').read_text()) == PAPER_CIRCULANT_SHA256, \
            'the circulant values of the paper have changed'
        assert all(r['bound'] == r['order'] + 1 for r in results)

        # Best known bounds: one row for each bound of the paper, never below it.
        best = {int(r['n']): r for r in self.best}
        assert list(best) == [r['n'] for r in results]
        for r in results:
            row = best[r['n']]
            value, ours = int(row['best_known_lower_bound']), row['source'] == 'this paper'
            assert value >= r['bound'] and (value == r['bound']) == ours, row
            assert ours or row['url'], row
            assert row['checked_by_us'] in ('yes', 'no')
            assert row['result_date'] <= row['last_checked']

        # Ordinary numbers: a current bound is never weaker than the survey, and a better one names its source.
        ordinary = {(int(r['m']), int(r['n'])): r for r in self.ordinary}
        assert len(ordinary) == len(self.ordinary)
        for r in self.ordinary:
            low, high, old_low, old_high = (int(r[c]) for c in
                                            ('lower_bound', 'upper_bound', 'survey_lower_bound', 'survey_upper_bound'))
            assert old_low <= low <= high <= old_high, r
            assert (low == old_low) == (r['lower_source_type'] == 'survey'), r

        # Circulant and distance numbers: R_C <= R_D <= R, and a colouring on one vertex fewer for each number.
        orders = {(int(r['m']), int(r['n']), r['class']): int(r['vertices']) for r in self.colourings}
        assert len(orders) == len(self.colourings)
        for r in self.restricted:
            m, n = int(r['m']), int(r['n'])
            circulant, distance = int(r['circulant_number']), int(r['distance_number'].removeprefix('>='))
            assert {r['circulant_evidence'], r['distance_evidence']} <= set(EVIDENCE) and r['circulant_evidence'] != 'open'
            assert (r['distance_evidence'] == 'open') == r['distance_number'].startswith('>='), r
            assert orders[m, n, 'circulant'] == circulant - 1
            assert distance == circulant or orders[m, n, 'distance'] == distance - 1
            assert circulant <= distance <= int(ordinary[m, n]['lower_bound']), r
        values = {(r['m'], r['n']): r for r in self.restricted}
        assert len(values) == len(self.restricted)
        for r in self.paper_circulant:
            assert values[r['m'], r['n']]['circulant_number'] == r['circulant_number']
            assert int(r['circulant_number']) == int(r['vertices']) + 1
            # The survey credits the paper exactly for the values that the paper reports as new.
            assert (values[r['m'], r['n']]['circulant_first_source'] == 'Coniglio et al. (2026)') == (r['status_in_paper'] == 'new')

        for r in self.multicolour:
            assert int(r['lower_bound']) == int(r['vertices']) + 1
            assert int(r['lower_bound']) < int(r['best_known_lower_bound']), 'the page says that none of them is a record'

    def values_csv(self):
        """values.csv with its two columns on R(m,n) copied from the table of the ordinary numbers."""
        ordinary = {(r['m'], r['n']): r for r in self.ordinary}
        rows = [r | {'ramsey_lower_bound': ordinary[r['m'], r['n']]['lower_bound'],
                     'ramsey_upper_bound': ordinary[r['m'], r['n']]['upper_bound']} for r in self.restricted]
        return write_csv(rows, list(self.restricted[0]))

    def results_csv(self):
        best = {int(r['n']): r for r in self.best}
        rows = [dict(m=3, n=r['n'], vertices=r['order'], lower_bound=r['bound'], certificate=r['certificate'],
                     best_known_lower_bound=best[r['n']]['best_known_lower_bound'], best_known_source=best[r['n']]['source'])
                for r in self.paper['results']]
        return write_csv(rows, list(rows[0])).replace('\n', '\r\n')     # the published file has these line ends

    def counts(self):
        """Every number that the text of the pages quotes."""
        rows, c = self.restricted, {}
        circulant = [r['circulant_evidence'] for r in rows]
        distance = [r['distance_evidence'] for r in rows]
        for kind in EVIDENCE:
            key = kind.replace(' ', '_')
            c[f'circulant_{key}'], c[f'distance_{key}'] = circulant.count(kind), distance.count(kind)
            c[f'both_{key}'] = circulant.count(kind) + distance.count(kind)
        pairs = lambda test: [f"({r['m']},{r['n']})" for r in rows if test(r)]
        exact = [r for r in rows if r['distance_evidence'] != 'open']
        differ = [r for r in exact if r['circulant_number'] != r['distance_number']]
        assert all(int(r['distance_number']) - int(r['circulant_number']) == 1 for r in differ)
        missing = ('reproduced', 'not recomputed')
        both = pairs(lambda r: r['circulant_evidence'] in missing and r['distance_evidence'] in missing)
        paper, best = self.paper['results'], self.best
        new = [r for r in self.paper_circulant if r['status_in_paper'] == 'new']
        ordinary = self.ordinary
        newer = [r for r in ordinary if r['lower_bound'] != r['survey_lower_bound']]
        c.update(
            circulant_values=len(rows), distance_values=len(exact), colourings=len(self.colourings),
            equal_pairs=len(exact) - len(differ), different_pairs=len(differ),
            different_list=listed([f"({r['m']},{r['n']})" for r in differ]),
            not_recomputed_both=listed(pairs(lambda r: r['circulant_evidence'] == r['distance_evidence'] == 'not recomputed')),
            not_recomputed_distance_only=listed(pairs(lambda r: r['distance_evidence'] == 'not recomputed' != r['circulant_evidence'])),
            open_list=listed([f"R<sub>D</sub>({r['m']},{r['n']})" for r in rows if r['distance_evidence'] == 'open']),
            open_orders=listed([r['distance_number'].removeprefix('>=') for r in rows if r['distance_evidence'] == 'open']),
            missing_both=listed(both),
            missing_distance_only=listed(pairs(lambda r: r['distance_evidence'] in missing and r['circulant_evidence'] not in missing)),
            paper_bounds=len(paper), paper_largest=max(r['order'] for r in paper), paper_new=len(new),
            paper_circulant=len(self.paper_circulant),
            paper_reproduced=sum(r['status_in_paper'] == 'reproduced' for r in self.paper_circulant),
            paper_baseline=sum(r['status_in_paper'] == 'baseline' for r in self.paper_circulant),
            improved=sum(r['source'] != 'this paper' for r in best),
            still_best=listed([r['n'] for r in best if r['source'] == 'this paper']),
            by_liu=sum(r['source'] == 'J. A. Liu' for r in best),
            liu_cayley=sum(r['source'] == 'J. A. Liu' and r['family'].startswith('Cayley') for r in best),
            liu_checked=listed([r['n'] for r in best if r['source'] == 'J. A. Liu' and r['checked_by_us'] == 'yes']),
            multicolour=len(self.multicolour),
            exact_ordinary=sum(r['lower_bound'] == r['upper_bound'] for r in ordinary),
            newer_bounds=len(newer), newer_list=listed([f"R({r['m']},{r['n']})" for r in newer]),
            best_date=long_date(min(r['last_checked'] for r in best)),
            ordinary_date=long_date(min(r['last_checked'] for r in ordinary)),
            restricted_date=long_date(self.site['restricted_values_date']),
            both_total=len(self.restricted) + sum(r['distance_evidence'] != 'open' for r in self.restricted),
            snapshot=self.paper['sourceCommit'][:7],
        )
        words = {f'{key}_word': word(value) for key, value in c.items() if isinstance(value, int)}
        words |= {key.replace('_word', '_Word'): value.capitalize() for key, value in words.items()}
        return {key: str(value) for key, value in (c | words).items()}


def listed(items):
    items = list(map(str, items))
    return items[0] if len(items) == 1 else ', '.join(items[:-1]) + ' and ' + items[-1]
