"""Static SVG drawings of colourings: the gallery, the figure of the homepage and the comparison of the two families."""
import math


def classes(order, family):
    return order - 1 if family == 'distance' else order // 2


def edge_distance(a, b, order, family):
    return b - a if family == 'distance' else min(b - a, order - b + a)


def svg_file(graph, colour):
    """One colour class as a standalone file: vertices on a circle, or on a line for a distance colouring."""
    order, family, red = graph['order'], graph['family'], set(graph['redDistances'])
    edges = [(a, b) for a in range(order) for b in range(a + 1, order)
             if (edge_distance(a, b, order, family) in red) == (colour == 'red')]
    target = graph['m'] if colour == 'blue' else graph['n']
    stroke = '#2e5e86' if colour == 'blue' else '#992d43'
    if family == 'circulant':
        points = [(300 + 255 * math.cos(2 * math.pi * v / order - math.pi / 2),
                   300 + 255 * math.sin(2 * math.pi * v / order - math.pi / 2)) for v in range(order)]
        path = ''.join(f'M{points[a][0]:.3f},{points[a][1]:.3f}L{points[b][0]:.3f},{points[b][1]:.3f}' for a, b in edges)
        guide = '<circle cx="300" cy="300" r="269.025" fill="none" stroke="#dedfd4" stroke-width=".5" vector-effect="non-scaling-stroke"/>'
        width, radius = (1.05 if order <= 17 else .72 if order <= 35 else .45), (4.1 if order <= 17 else 2.6)
    else:
        # Blue arcs above the line, red arcs below it, as in the distance laboratory.
        y, step = (450 if colour == 'blue' else 150), 540 / (order - 1)
        points = [(30 + v * step, y) for v in range(order)]
        side = -1 if colour == 'blue' else 1
        path = ''.join(f'M{points[a][0]:.1f},{y}Q{(points[a][0] + points[b][0]) / 2:.1f},{y + side * (b - a) * step * 1.1:.1f} {points[b][0]:.1f},{y}'
                       for a, b in edges)
        guide = f'<path d="M15,{y}H585" fill="none" stroke="#dedfd4" stroke-width=".7" vector-effect="non-scaling-stroke"/>'
        width, radius = .45, 2.6
    dots = ''.join(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{radius}"/>' for x, y in points)
    noun = 'circulant witness' if family == 'circulant' else 'distance colouring'
    # In the file of a distance colouring, the edges are the first path after the description; the guide follows the vertices.
    before, after = (guide, '') if family == 'circulant' else ('', guide)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 600" role="img" aria-labelledby="title desc">'
            f'<title id="title">{colour.capitalize()} graph: {order} vertices, no K{target}</title>'
            f'<desc id="desc">{len(edges)} {colour} edges in the {noun} for R({graph["m"]},{graph["n"]}). '
            'The complementary graph uses every remaining edge. Research illustration: CC BY-NC-SA 4.0.</desc>'
            f'{before}<path d="{path}" fill="none" stroke="{stroke}" stroke-width="{width}" vector-effect="non-scaling-stroke"/>'
            f'<g fill="#3b5360">{dots}</g>{after}</svg>\n'), len(edges)


def hero(order, red):
    """The figure of the homepage, with the same marks as graph.js."""
    points = [(250 + 195 * math.cos(2 * math.pi * v / order - math.pi / 2),
               250 + 195 * math.sin(2 * math.pi * v / order - math.pi / 2)) for v in range(order)]
    paths = {'#992d43': '', '#416b91': ''}
    for a in range(order):
        for b in range(a + 1, order):
            stroke = '#992d43' if min(b - a, order - b + a) in red else '#416b91'
            paths[stroke] += f'M{points[a][0]:.1f},{points[a][1]:.1f}L{points[b][0]:.1f},{points[b][1]:.1f}'
    rings = ('<circle cx="250" cy="250" r="212.5" fill="none" stroke="#dddcd1" stroke-width=".7"/>'
             '<circle cx="250" cy="250" r="232.5" fill="none" stroke="#dddcd1" stroke-width=".7" stroke-dasharray="2 7"/>')
    lines = ''.join(f'<path class="graph-edge" d="{d}" fill="none" stroke="{stroke}" stroke-width="1.2" opacity=".62"/>'
                    for stroke, d in paths.items())
    dots = ''.join(f'<circle class="vertex-dot" cx="{x:.1f}" cy="{y:.1f}" r="4.1"/>' for x, y in points)
    return (f'<svg id="hero-graph" viewBox="0 0 500 500" role="img" aria-label="A colouring of the complete graph on {order} vertices '
            f'with no monochromatic clique of order four">{rings}{lines}{dots}</svg>')


def strip(graph):
    """The colour of every linear distance 1, ..., t-1 in one row of cells. The row of a circulant colouring is symmetric."""
    order, red = graph['order'], set(graph['redDistances'])
    if graph['family'] == 'circulant':
        red = {d for d in range(1, order) if min(d, order - d) in red}
    odd = {d for d in range(1, order) if (d in red) != (order - d in red)}
    assert bool(odd) == (graph['family'] == 'distance')
    cells = ''.join(f'<rect x="{d - 1 + .06:.2f}" y="{0 if d not in odd else -.35:.2f}" width=".88" height="{1.9 if d not in odd else 2.6}" '
                    f'fill="{"#992d43" if d in red else "#416b91"}"/>' for d in range(1, order))
    marks = ''.join(f'<text x="{d - .5}" y="4.1" text-anchor="middle">{d}</text>' for d in sorted(odd | {1, order - 1}))
    words = ('the colours of d and t−d are equal for every d' if not odd else
             'the colours of d and t−d differ only for ' + ' and '.join(map(str, sorted(odd))))
    return (f'<svg class="distance-strip" viewBox="-.2 -.6 {order - 1 + .4} 5" role="img" aria-label="Colours of the distances 1 to '
            f'{order - 1}: {words}">{cells}<g class="strip-labels">{marks}</g></svg>'), sorted(odd)
