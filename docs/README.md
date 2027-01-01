# Editing and publishing the Ramsey website

Live website: https://fabiofurini.github.io/ramsey-number-lower-bounds/

`docs/` is the published website: static HTML, CSS and JavaScript, without external libraries. The pages are **generated**. Do not edit `docs/*.html`: edit the page sources in `website-tools/pages/` or the data, then run one command from the root of the repository:

```bash
python3 website-tools/build_site.py           # write what has changed
python3 website-tools/build_site.py --check   # only say what is not current
```

It needs Python 3 and no other package. A second run changes nothing. Commit the sources together with the files in `docs/`. GitHub Pages publishes `main` → `/docs`; keep `.nojekyll`.

## Pages

| Section | Page | Purpose |
| --- | --- | --- |
| | `index.html` | What the project is, the three entry points, highlights, one example |
| Explore | `explore.html` | Overview |
| | `circulant-colourings.html`, `distance-colourings.html` | The two laboratories; they share `pages/_lab.html` and `assets/app.js` |
| | `gallery.html` | Small constructions, as static figures |
| | `witness.html?m=3&n=13` | Viewer for one colouring; `&family=distance` for the distance ones, `&colour=red` for the red graph |
| Numbers & Bounds | `classical-numbers.html` | Ordinary Ramsey numbers |
| | `restricted-numbers.html` | The only full table of circulant and distance numbers; each row has an address, such as `#r-4-8` |
| | `lower-bounds.html` | Best known lower bounds on R(3,n) |
| Research | `research.html` | Overview of the studies |
| | `results.html`, `certified-values.html`, `multicolour.html` | One page for each study |
| Methods | `method.html` | Formulation, algorithms, verification |
| Resources | `resources.html` | Papers, downloads, software, authors |
| Old address | `known-numbers.html` | Links to the pages that have replaced it |

## Data

Each kind of data has one source. `website-tools/site_data.py` reads all of them and checks that they agree; the build stops if they do not.

| Data | Source |
| --- | --- |
| Bounds of the paper (historical, must not change) | `lower-bounds/certificates/`, `lower-bounds/ramsey-number-lower-bounds.md` |
| Circulant values of the paper (historical, must not change) | `lower-bounds/paper-circulant-values.csv` |
| Best known lower bounds on R(3,n) | `lower-bounds/best-known-lower-bounds.csv` |
| Ordinary Ramsey numbers | `docs/data/ordinary-ramsey-numbers.csv` |
| Circulant and distance numbers, with their evidence | `docs/certificates/circulant-distance/values.csv` |
| Their colourings | `docs/certificates/circulant-distance/colourings.csv` |
| Three-colour constructions | `docs/certificates/multicolour/bounds.csv` and its certificates |
| Navigation, authors, papers, BibTeX, date of the restricted values | `website-tools/data/site.json` |

Generated, and never edited: `docs/*.html`, `docs/assets/data.js`, `witness-data.js`, `multicolour-data.js`, `docs/assets/gallery/`, `docs/certificates/results.csv`, the copies and the zip archives in `docs/data/`, and the two `ramsey_…_bound` columns of `values.csv`, which come from the ordinary numbers.

The totals in the text (“25 bounds”, “21 of them improved”) are placeholders such as `{{paper_bounds}}` and `{{improved_word}}`; `counts()` in `site_data.py` defines them.

## Common changes

Run `build_site.py` after each of these, then the checks below.

- **A best known bound has improved.** Edit its row in `best-known-lower-bounds.csv`: value, source, address, family, kind of record, date, whether we have checked it, date of the check. The bounds of the paper stay as they are. If the sentence about the improvements in `pages/results.html` no longer describes the sources, change it too.
- **An ordinary bound has improved.** Edit `ordinary-ramsey-numbers.csv`. Keep the survey columns; they show what is newer than the survey.
- **A circulant or distance value has new evidence.** Edit `values.csv` (labels: `proof by hand`, `certified`, `reproduced`, `not recomputed`, `open`; an open distance number is written `>=98`) and the date in `site.json`. The totals and the lists of missing cases follow.
- **A new circulant or distance colouring.** Add it to `colourings.csv` and run `python3 docs/certificates/circulant-distance/check_colourings.py`. The viewer and the table show it; the gallery shows distance colourings up to 52 vertices.
- **A three-colour colouring.** Copy the certificate to `docs/certificates/multicolour/`, check it with `verify.cpp`, and add a row to `bounds.csv`. Before calling a bound new, compare it with the [Ramsey Graph Repository](https://www.ramseygraphs.org/numbers) and with Beisel's copy construction.
- **A paper.** Add it to `papers` in `site.json`, with its own authors.
- **A study.** Write `pages/name.html`, add it to the Research links in `site.json` and to `pages/research.html`. Do not add a new section to the navigation.
- **The navigation or the footer.** Edit `navigation` in `site.json`, or `footer()` in `site_components.py`.
- **A page.** Edit its source: lines `key: value`, a line `---`, then the content of `<main>`. `section` chooses the menu, `crumb` and `summary` are used in the breadcrumb and in the related pages.
- **Style or scripts.** Edit `docs/assets/style.css` or the scripts directly. The build renews the `?v=` fingerprints, so that browsers load the new version.

The other modules of the generator are `site_tables.py` (tables and gallery), `site_graphics.py` (figures), `site_components.py` (common parts), `build_data.py`, `build_witness_data.py` and `build_multicolour.py` (import and check of the certificates). `build_static_content.py` is the old name of the same command.

## Old addresses

Addresses that have been public keep working: `assets/legacy.js` sends the old fragments of `index.html` and `known-numbers.html` to the new pages, and both pages contain ordinary links for readers without JavaScript. The folders `results/`, `gallery/`, `method/` and so on are short addresses that redirect. Do not move files below `certificates/`.

## Preview

```bash
python3 -m http.server 8765 --bind 127.0.0.1
```

from the root of the repository, then open http://127.0.0.1:8765/docs/ . All the computation of the laboratories runs in the browser.

## Checks

```bash
python3 website-tools/build_site.py --check
python3 website-tools/tests/static-content-check.py
python3 website-tools/tests/site-structure-check.py
node website-tools/tests/clique-counts.cjs
```

- `static-content-check.py` compares the results and the figures with the certificates.
- `site-structure-check.py` checks links, fragments, ids, headings, navigation, old addresses, totals and archives.
- `clique-counts.cjs` compares the clique counts of the browser with independent enumeration.

With the preview running, open these pages under http://127.0.0.1:8765/website-tools/tests/ ; each of them ends with `ALL CHECKS PASSED`:

- `browser-check.html`: circulant laboratory, results, gallery, tables;
- `distance-check.html`: distance laboratory and transfer to the circle;
- `witness-check.html`: viewer, image export, certificates;
- `no-script-check.html`: content and navigation without JavaScript;
- `layout-check.html`: every page at nine widths in both themes, menus and keyboard, filters, transfers, old addresses. It takes about a minute.

`visual-review.html?page=results.html&width=375&theme=dark` shows one page for a screenshot.

## Analytics

`assets/analytics.js` uses Cloudflare Web Analytics with the public site token of the other pages on `fabiofurini.github.io`. It runs only on the live hostname, and there is no visible counter.

## Licences and provenance

Website software is GPL-3.0-or-later. Certificate-derived data, graph certificates, illustrations and accompanying research documentation retain CC BY-NC-SA 4.0. See `../NOTICE.md`, `assets/SOFTWARE-LICENSE.txt` and `certificates/LICENSE.txt`.

The paper results and certificates originate from repository snapshot `38e59da36155bdcbbaec6252586603cc8ef602b4`. The 5-vertex and 17-vertex introductory colourings are classical examples. `build_data.py` verifies the format, the circulant symmetry and the absence of blue triangles of the 25 large certificates; the absence of large red cliques comes from the paper and from the independent checker.
