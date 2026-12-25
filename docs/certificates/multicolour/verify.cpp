// Independent verifier, written from scratch: shares no code with the search program.
// Reads the certificate, writes out the full t x t color matrix, checks that every edge has exactly one color, that the
// matrix is invariant under i -> i+1 (so every clique can be moved to contain vertex 0), then searches for a clique of
// size m-1 among the neighbors of vertex 0, with a coloring bound (branch-and-bound on bitsets).
#include <bitset>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <sstream>
#include <vector>
using B = std::bitset<1024>;
std::vector<B> adj; unsigned long long nodes = 0; std::vector<int> cur;
bool grow(B cand, int need) {   // is there a clique of `need` vertices in cand?
  nodes++;
  if (need == 0) return true;
  std::vector<int> v, col; B rest = cand; int k = 0;
  while (rest.any()) { k++; B q = rest; for (int i = q._Find_first(); i < 1024; i = q._Find_first()) { v.push_back(i); col.push_back(k); rest.reset(i); q.reset(i); q &= ~adj[i]; } }
  for (int j = (int)v.size() - 1; j >= 0; j--) {
    if (col[j] < need) return false;
    cur.push_back(v[j]);
    if (grow(cand & adj[v[j]], need - 1)) return true;
    cur.pop_back(); cand.reset(v[j]);
  }
  return false;
}
int main(int, char** a) {
  std::ifstream f(a[1]); std::string l, w; int t = 0; std::vector<int> m; std::vector<std::vector<int>> D;
  while (std::getline(f, l)) { std::istringstream s(l); if (!(s >> w)) continue;
    if (w == "order") s >> t; else if (w == "targets") { int x; while (s >> x) m.push_back(x); }
    else if (w == "color") { int c, x; s >> c; D.emplace_back(); while (s >> x) D.back().push_back(x); } }
  const int r = m.size(); if ((int)D.size() != r || t < 2 || t > 1024) return puts("BAD FILE"), 1;
  std::vector<std::vector<int>> C(t, std::vector<int>(t, -1));
  for (int c = 0; c < r; c++) for (int d : D[c]) for (int i = 0; i < t; i++) for (int j : {(i + d) % t, ((i - d) % t + t) % t}) {
    if (i == j || (C[i][j] != -1 && C[i][j] != c)) return puts("TWO COLORS ON AN EDGE"), 1; C[i][j] = C[j][i] = c; }
  for (int i = 0; i < t; i++) for (int j = 0; j < t; j++) {
    if (i != j && C[i][j] < 0) return puts("EDGE WITHOUT COLOR"), 1;
    if (C[i][j] != C[(i + 1) % t][(j + 1) % t] || C[i][j] != C[j][i]) return puts("NOT CIRCULANT"), 1; }
  for (int c = 0; c < r; c++) {
    if (m[c] == 3) { long long tri = 0;   // all triples, no symmetry used
      for (int i = 0; i < t; i++) for (int j = i + 1; j < t; j++) if (C[i][j] == c) for (int k = j + 1; k < t; k++) tri += C[i][k] == c && C[j][k] == c;
      printf("color %d: %lld triangles over all triples\n", c + 1, tri); if (tri) return puts("INVALID"), 1; continue; }
    adj.assign(1024, B()); B nb; for (int i = 0; i < t; i++) for (int j = 0; j < t; j++) if (C[i][j] == c) adj[i].set(j);
    nb = adj[0]; nodes = 0; cur.clear();
    if (grow(nb, m[c] - 2)) printf("color %d: a clique of size %d exists (search works)\n", c + 1, m[c] - 1); else printf("color %d: no clique of size %d\n", c + 1, m[c] - 1);
    fflush(stdout); nodes = 0; cur.clear(); bool bad = grow(nb, m[c] - 1);
    printf("color %d: clique of size %d %s, %llu nodes\n", c + 1, m[c], bad ? "FOUND" : "does not exist", nodes); if (bad) return puts("INVALID"), 1; }
  printf("VALID: R(%d", m[0]); for (int c = 1; c < r; c++) printf(",%d", m[c]); printf(") >= %d\n", t + 1); }
