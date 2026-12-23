"""Independent re-check of the manuscript's key numbers against data/v9.

Usage:  python -I -B scripts/verify_manuscript.py [--brute]
Standard library only. --brute adds an exhaustive reading-order search
for all grouped codes with n <= 9 (about 1 minute).
"""
import csv, itertools, sys
from functools import lru_cache
from math import comb, isqrt
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "data" / "v9"
FAIL = []

def rows(name):
    with open(D / name, newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

def check(label, got, want):
    ok = got == want
    print(("OK   " if ok else "FAIL ") + f"{label}: {got}" + ("" if ok else f" (expected {want})"))
    if not ok: FAIL.append(label)

FAM = [(-1, 0), (-1, 1), (0, 0), (0, -1), (1, -1)]

def in_gamma(n, m):                       # Theorem 3
    if m < n or m == 2 * n - 3 or m > comb(n, 2): return False
    for s, d in FAM:
        disc = (n + s) ** 2 - 4 * (m - d)
        if disc >= 0:
            r = isqrt(disc)
            if r * r == disc and r < n + s and (n + s - r) % 2 == 0 \
               and 1 <= (n + s - r) // 2 <= (n + s) // 2:
                return True
    return False

def s_grouped(n, m):                      # Theorem 5
    if m < n: return 2 * n - 3 if m == n - 1 else 2 * n - 2
    M = lambda t: t * (2 * n - t - 1) // 2
    t = 1
    while M(t) < m: t += 1
    dd, b = M(t) - m, n - t - 1
    if dd == 0: eta = 0
    elif dd <= t or dd % t == 0 or (t > 1 and dd % (t - 1) == 0) or dd == b: eta = 1
    else: eta = 2
    return 2 * n - 4 + t + eta

def s_free(n, m):                         # section 4.3, N(n,m) > 0
    return 2 * n - 3 if any(m == j * (n - j) for j in range(1, n)) else 2 * n - 2

# 1. enumeration totals
cov = rows("coverage.csv")
check("graphs retained", sum(int(r["retained"]) for r in cov), 1730)
check("extensions tested", sum(int(r["tested"]) for r in cov), 27131992)
check("grouped selections", sum(int(r["grouped"]) for r in cov), 131068)
check("coverage discrepancies", sum(int(r["discrepancies"]) for r in cov), 0)

# 2. Theorems 2 and 3 on the 830 archived cells
C = rows("coefficients.csv")
eq2 = eq3 = low = low15 = bad2 = bad3 = 0
for r in C:
    n, m, N = int(r["n"]), int(r["m"]), int(r["N_observed"])
    wg, wu = int(r["W_G"]), int(r["W_U"])
    if wg == wu == 2: eq2 += 1
    elif wg == wu == 3: eq3 += 1
    else:
        low += 1; low15 += n >= 15
    if (wg, wu) != (2 if (m < n or m == 2 * n - 3) else 3, 2 if N > 0 else 3): bad2 += 1
    if m >= n and m != 2 * n - 3 and (wg > wu) != in_gamma(n, m): bad3 += 1
check("cells", len(C), 830)
check("equal peak 2 / equal peak 3 / free lower", (eq2, eq3, low), (165, 468, 197))
check("free lower at n=15..17", low15, 79)
check("Theorem 2 mismatches", bad2, 0)
check("Theorem 3 mismatches", bad3, 0)

# 3. power-of-two cases up to length 65,536
A = B = 0
for n in range(3, 65537):
    k = 1
    while 2 ** k - 1 - n < 1: k += 1
    while 2 ** k - 1 - n <= comb(n, 2):
        A += 1; B += in_gamma(n, 2 ** k - 1 - n); k += 1
check("eligible power-of-two cases", A, 890363)
check("strict gains", B, 511)

# 4. Table 1 and Table 2
dy = rows("dyadic.csv")
t1 = [(int(r["n"]), int(r["m"]), int(r["K"]), int(r["N_observed"]), int(r["G_codes"]))
      for r in dy if r["delta"] != "0"]
check("Table 1 rows", t1, [(7, 8, 16, 2, 4), (10, 21, 32, 6, 23), (12, 19, 32, 6, 35),
                           (14, 49, 64, 3, 215), (15, 48, 64, 2, 384), (16, 47, 64, 2, 564)])
check("Table 1 S_G", [s_grouped(n, m) for n, m, *_ in t1], [13, 20, 23, 31, 31, 34])
check("Table 1 S_U", [s_free(n, m) for n, m, *_ in t1], [12, 17, 22, 25, 28, 30])
for r in rows("products.csv"):
    n, S_G, S_U = int(r["n"]), int(r["S_G"]), int(r["S_U"])
    check(f"Table 2 n={n} bytes", (12 + 4 * n + 32 * (1 + S_G), 12 + 4 * n + 32 * (1 + S_U)),
          (int(r["bytes_G"]), int(r["bytes_U"])))
    check(f"Table 2 n={n} S_G vs Theorem 5", s_grouped(n, int(r["m"])), S_G)

# 5. Corollary 2
n = 2046; m = 1023 ** 2
check("Corollary 2: S_G, S_U, excess", (s_grouped(n, m), 2 * n - 3, s_grouped(n, m) - (2 * n - 3)),
      (4690, 4089, 601))

# 6. optional exhaustive check of Theorem 5
def min_s(n, E):
    Es = frozenset(frozenset(e) for e in E); full = (1 << n) - 1
    code = set(Es) | {frozenset()} | {frozenset([i]) for i in range(n)}
    @lru_cache(None)
    def w(a):
        if a == full: return 0
        av = [v for v in range(n) if a >> v & 1]
        pref = [frozenset()] + [frozenset([i]) for i in av] + [e for e in Es if all(a >> x & 1 for x in e)]
        return len({frozenset(frozenset(c - u) for c in code if u <= c and all(not a >> x & 1 for x in c - u))
                    for u in pref})
    f = [0] * (full + 1)
    for a in range(1, full + 1):
        f[a] = w(a) + min(f[a & ~(1 << v)] for v in range(n) if a >> v & 1)
    return f[full]

if "--brute" in sys.argv:
    cells = bad = 0
    for n in range(3, 10):
        best = {}
        for r in range(n):
            for J in itertools.combinations(range(1, n), r):
                m = sum(J)
                if m < n: continue
                s = min_s(n, [(i, a) for a in J for i in range(a)])
                best[m] = min(best.get(m, s), s)
        for m, s in best.items():
            cells += 1; bad += s != s_grouped(n, m)
    check(f"Theorem 5 vs exhaustive search ({cells} cells)", bad, 0)

print("\nALL CHECKS PASSED" if not FAIL else f"\n{len(FAIL)} CHECK(S) FAILED: {FAIL}")
sys.exit(1 if FAIL else 0)
