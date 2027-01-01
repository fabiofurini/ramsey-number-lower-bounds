"""Prepare viewable witnesses, preserving study certificates and provenance.

26 circulant colourings have a graph file: six classical ones and those of the paper's circulant study. The other
colourings come from docs/certificates/circulant-distance/colourings.csv, whose cliques are checked by check_colourings.py.
"""
import csv
import json
import re
from itertools import combinations
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
CLASSICAL = [(3,3,5,[1]), (3,4,8,[2,3]), (3,5,13,[2,3,4,6]),
             (3,6,16,[1,2,3,4,6]), (4,4,17,[1,2,4,8]),
             (4,5,24,[1,5,6,7,9,10,12])]
def distance(a,b,N): return min(abs(a-b),N-abs(a-b))
def build(certificates):
    """The files {path: text}; certificates gives the text of the study certificates written by build_data.py."""
    rows=[];output={}
    for m,n,N,distances in CLASSICAL:
        red=set(distances)
        for target,colour in [(m,False),(n,True)]:
            assert not any(all((distance(a,b,N) in red)==colour for a,b in combinations(vertices,2))
                           for vertices in combinations(range(N),target)),(m,n,N)
        edges=[(a,b) for a,b in combinations(range(N),2) if distance(a,b,N) in red]
        filename=f'classical/R_{m}_{n}_graphSize_{N}.clq'
        lines=['c Classical illustrative representative reconstructed for the website.',
               'c Not a new Ramsey result or a claimed historical original.',
               'c Both forbidden clique sizes checked by exhaustive subset enumeration.',
               'c Listed edges are red; blue is the complement. Licence: CC BY-NC-SA 4.0.',
               f'p edge {N} {len(edges)}']
        lines += [f'e {a+1} {b+1}' for a,b in edges]
        output[DOCS/'certificates'/filename]='\n'.join(lines)+'\n'
        rows.append(dict(m=m,n=n,order=N,redDistances=distances,certificate=filename,source='classical',family='circulant'))
    source=(ROOT/'lower-bounds/circulant-ramsey-numbers.md').read_text()
    for m,n,N,filename in re.findall(r'\| R\((\d+),(\d+)\) \| (\d+) \| \[([^\]]+\.clq)\]',source):
        m,n,N=int(m),int(n),int(N);edges=set();expected=None
        for line in certificates.get(DOCS/'certificates'/filename,(ROOT/'lower-bounds/certificates'/filename).read_text()).splitlines():
            parts=line.split()
            if parts and parts[0]=='p':assert int(parts[2])==N;expected=int(parts[3])
            if parts and parts[0]=='e':
                a,b=sorted([int(parts[1])-1,int(parts[2])-1]);assert 0<=a<b<N;edges.add((a,b))
        assert len(edges)==expected
        distances=[d for d in range(1,N//2+1) if (0,d) in edges];red=set(distances)
        assert all(((a,b) in edges)==(distance(a,b,N) in red) for a,b in combinations(range(N),2))
        rows.append(dict(m=m,n=n,order=N,redDistances=distances,certificate=filename,source='study',family='circulant'))
    assert len(rows)==26
    done={(row['m'],row['n'],row['family']) for row in rows}
    with (DOCS/'certificates/circulant-distance/colourings.csv').open() as stream:
        for row in csv.DictReader(stream):
            m,n,N,family=int(row['m']),int(row['n']),int(row['vertices']),row['class']
            if (m,n,family) in done:continue
            blue={int(d) for d in row['blue_distances'].split()};every=set(range(1,N if family=='distance' else N//2+1))
            assert blue<=every
            rows.append(dict(m=m,n=n,order=N,redDistances=sorted(every-blue),certificate='circulant-distance/colourings.csv',source='survey',family=family))
    rows.sort(key=lambda row:(row['m'],row['n'],row['family']))
    output[DOCS/'assets/witness-data.js']='window.RAMSEY_WITNESSES = '+json.dumps(rows)+';\n'
    return output,rows
