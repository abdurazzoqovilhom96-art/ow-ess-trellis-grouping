"""Exact cost rounding from the original grid."""
def _round_ratio_cbd2(h1):
    """round(h1 * (log2 3 + 1)/(log2 3 - 1)) exactly.

    x = h1*(L+1)/(L-1) with L = log2 3.  For integer m, x >= m + 1/2 iff
    h1 (L+1) >= (m + 1/2)(L-1)  iff  L (h1 - m - 1/2) >= -(h1 + m + 1/2)
    iff (since m > h1 here) L (2m + 1 - 2h1) <= 2h1 + 2m + 1
    iff 3^(2m+1-2h1) <= 2^(2h1+2m+1)."""
    m = 4 * h1
    while True:
        a = 2 * (m + 1) + 1 - 2 * h1
        b = 2 * h1 + 2 * (m + 1) + 1
        if 3 ** a <= 2 ** b:      # x >= (m+1) + 1/2 -> try larger m
            m += 1
            continue
        a0 = 2 * m + 1 - 2 * h1
        b0 = 2 * h1 + 2 * m + 1
        if 3 ** a0 <= 2 ** b0:    # x >= m + 1/2 -> round to m+1
            return m + 1
        return m


