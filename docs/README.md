# Editing and publishing the Ramsey website

Live website: https://fabiofurini.github.io/ramsey-number-lower-bounds/

The files in this directory are the website source and the published website. There is no compilation step, external JavaScript dependency, CPLEX dependency, or Sites hosting dependency.

## Edit a page

- `index.html`: Ramsey definition, R(4,4) counterexample, graph families, circulant builder and colouring laboratory.
- `distance-colourings.html`: linear-distance twin of the homepage, with curved edges above/below a vertex line, t−1 independent colours, size selection and exact clique checks. Presets embed existing circulant witnesses. This is presented as an open research direction outside the paper.
- `known-numbers.html`: exact classical values, Radziszowski survey citation, circulant study values and their proof procedure.
- `gallery.html`: static paired blue/red graph gallery and certificate links, readable without JavaScript.
- `assets/gallery/`: 22 generated SVG figures, also viewable directly without JavaScript.
- `witness.html?m=3&n=13`: visual witness page, colour selection, zoom, distance inspection, SVG image export and certificate download.
- `assets/witness-data.js`: 26 study and classical witness distance sets; rebuild with `python3 website-tools/build_witness_data.py`.
- `results.html`: all 25 results, the best known bounds (from `lower-bounds/best-known-lower-bounds.csv`) and certificate links in static HTML; JavaScript adds the distance inspector and compact table view.
- `multicolour.html`: circulant colourings for R(3,3,k) and R(3,4,k) compared with the best known lower bounds, a three-colour distance inspector and certificate links. Presented as ongoing research outside the paper.
- `assets/multicolour.js` and `assets/multicolour-data.js`: the inspector of that page and its data, generated from the certificates.
- `certified-values.html`: circulant and distance Ramsey numbers with the evidence for each value, from the survey in preparation. Presented as ongoing research outside the paper.
- `method.html`: the mathematical and computational method.
- `assets/style.css`: shared layout, colours, fonts and responsive rules.
- `assets/app.js`: homepage builder and colouring laboratory.
- `assets/gallery.js`: progressively links the static figures to the interactive witness viewer.
- `assets/results.js`: results selector, distance grid and table expansion; it does not create the table data.
- `assets/graph.js`: graph rendering and exact clique counts in the browser.
- `assets/data.js`: certificate-derived data and example presets.
- `assets/analytics.js`: Cloudflare Web Analytics, using the same public site token as the teaching pages on `fabiofurini.github.io`. Analytics runs only on the live hostname; visits are viewed in the Cloudflare dashboard, filtered by the `/ramsey-number-lower-bounds/` path. It is not a visible public counter.
- `assets/navigation.js`: shared mobile navigation.

On GitHub, open a file, choose **Edit**, make the change and commit it to `main`. GitHub Pages publishes `main` → `/docs` automatically. The deployment status is visible under the repository’s **Actions** tab and **Settings → Pages**. Keep `.nojekyll`: this is a static HTML website.

The `gallery/`, `results/`, `known-numbers/`, `certified-values/`, `multicolour/`, `distance-colourings/` and `method/` directories provide short URL redirects; edit the corresponding `.html` files above for the actual page content.

After changing a CSS or JavaScript asset locally, run `python3 website-tools/version_assets.py` and commit the updated HTML files together with the assets. This refreshes their URLs so browsers load the matching version instead of reusing an older cached script or stylesheet.

## Preview locally

From the repository root:

```bash
python3 -m http.server 8765 --bind 127.0.0.1 --directory docs
```

Open http://127.0.0.1:8765/ . Stop the server with Ctrl+C. All computation for the demos runs in the visitor’s browser.

## Verify changes

Run `python3 website-tools/tests/static-content-check.py` to compare all static result rows and gallery edge counts with the downloadable certificates. In the browser, `website-tools/tests/no-script-check.html` checks results, figures, direct SVG links and mobile navigation in sandboxed pages where scripts are disabled.

For exact counting and preset checks, using Node.js:

```bash
node website-tools/tests/clique-counts.cjs
```

For the browser interaction checks, serve the repository root:

```bash
python3 -m http.server 8766 --bind 127.0.0.1
```

Open http://127.0.0.1:8766/website-tools/tests/browser-check.html . It checks the demos, custom circulant construction, all preset sizes, cross-page navigation, gallery and paper-result interactions. `website-tools/tests/distance-check.html` checks the linear-distance UI, independent edits to d and t−d, curved rendering, builder edge counts and a separately enumerated custom graph.

## Refresh static scientific content

```bash
python3 website-tools/build_static_content.py
python3 website-tools/build_static_content.py --check
python3 website-tools/version_assets.py
```

This reads the existing certificate-derived `data.js` and `witness-data.js`, regenerates the result rows and gallery SVGs, and checks that the gallery colours agree with the witness distances. It preserves the rest of the HTML. The figures retain the research material's CC BY-NC-SA 4.0 licence. `build_data.py` also refreshes this static content when it rebuilds the data.

With JavaScript disabled, every result row and certificate link remains visible, gallery links open the standalone SVG figures, and mobile navigation uses ordinary links. With JavaScript enabled, the existing six-row table, distance inspector and interactive witness links remain available. The initial “Browse all 25 results” link opens the full table.

## Update a certified value

Edit `docs/certificates/circulant-distance/values.csv` (and `colourings.csv`, checked by `check_colourings.py` in the same folder), then run `python3 website-tools/build_certified_values.py`. The numbers of values with each kind of evidence, the missing certificates and the date also appear in the text of `certified-values.html`; update them by hand.

## Add a multicolour colouring

Copy the certificate to `docs/certificates/multicolour/`, check it with `verify.cpp` in the same folder, add a row to `bounds.csv` (with the date on which the bound was found) and run:

```bash
python3 website-tools/build_multicolour.py
python3 website-tools/version_assets.py
```

The number of colourings and their dates also appear in the text of `multicolour.html`; update them by hand. Before calling a bound new, compare it with the [Ramsey Graph Repository](https://www.ramseygraphs.org/numbers) and with Beisel's copy construction, and update `best_known_lower_bound`.

## Regenerate certificate data

```bash
python3 website-tools/build_data.py
```

This uses the source files already present in this repository, verifies DIMACS format, circulant symmetry and blue triangle-freeness for the 25 large certificates, and checks the classical K<sub>17</sub> illustration. It rebuilds `assets/data.js` and the downloadable certificate copies. It does not independently prove the large red-clique exclusions; those come from the paper and the research checker.

## Licences and provenance

Website software is GPL-3.0-or-later. Certificate-derived data, graph certificates, illustrations and accompanying research documentation retain CC BY-NC-SA 4.0. See `../NOTICE.md`, `assets/SOFTWARE-LICENSE.txt` and `certificates/LICENSE.txt`.

The paper results and certificates originate from repository snapshot `38e59da36155bdcbbaec6252586603cc8ef602b4`. The 5-vertex and 17-vertex introductory colourings are classical examples. The result table describes the paper and is not a live world-record survey.
