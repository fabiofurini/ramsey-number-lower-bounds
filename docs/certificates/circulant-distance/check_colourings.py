"""Check every colouring of colourings.csv with an exact clique search (Python 3, no other package).

Usage: python3 check_colourings.py [colourings.csv]
Each row gives m, n, the number t of vertices, the class, and the blue distances; all the other distances are red.
In the circulant class the distance of i and j is min(|i-j|, t-|i-j|); in the distance class it is |i-j|.
The colouring must contain neither a blue clique on m vertices nor a red clique on n vertices.
"""
import csv
import sys
from pathlib import Path


def has_clique(neighbours, size):
    """Exact search. A clique can be shifted so that it contains vertex 0, which is therefore fixed."""
    def extend(candidates, k):
        if k == 0:
            return True
        order, left, colour = [], candidates, 0
        while left:                              # greedy colouring: a clique has at most one vertex of each colour
            colour += 1
            free = left
            while free:
                v = (free & -free).bit_length() - 1
                order.append((v, colour))
                left &= ~(1 << v)
                free &= ~(1 << v) & ~neighbours[v]
        for v, colour in reversed(order):
            if colour < k:
                return False
            if extend(candidates & neighbours[v], k - 1):
                return True
            candidates &= ~(1 << v)
        return False
    return extend(neighbours[0], size - 1)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent / 'colourings.csv'
    for row in csv.DictReader(open(path)):
        m, n, t = int(row['m']), int(row['n']), int(row['vertices'])
        blue = set(map(int, row['blue_distances'].split()))
        if row['class'] == 'circulant':
            blue |= {t - d for d in blue}
        graph = lambda wanted: [sum(1 << j for j in range(t) if j != i and (abs(i - j) in blue) == wanted) for i in range(t)]
        ok = not has_clique(graph(True), m) and not has_clique(graph(False), n)
        print(f'({m},{n})  {t} vertices  {row["class"]:9}  {"verified" if ok else "WRONG"}', flush=True)
        if not ok:
            sys.exit(1)


if __name__ == '__main__':
    main()
