"""Exact unconstrained top-K coverage V(C*) by type aggregation (task 4.1).

No enumeration of q^n words: types are sorted by the exact integer p_T numerator
(descending); equal-probability types form one tie group.  Within the partially
taken tie group the frozen lexicographic rule selects the lexicographically
first words (coverage does not depend on that choice; width does).
"""
from fractions import Fraction

from sources import all_types, type_count, type_weight_numer, check_invariants


class TopK:
    __slots__ = ("n", "K", "src_name", "V", "tau", "full_types", "tie_types",
                 "tie_taken", "tie_group_count", "denom_pow", "V_numer")

    def as_dict(self):
        return {
            "n": self.n, "K": str(self.K), "source": self.src_name,
            "V_star": "%d/%d" % (self.V.numerator, self.V.denominator),
            "V_star_float": float(self.V),
            "tau": "%d/%d" % (self.tau.numerator, self.tau.denominator),
            "n_full_types": len(self.full_types),
            "tie_types": [list(t) for t in self.tie_types],
            "tie_taken": str(self.tie_taken),
            "tie_group_count": str(self.tie_group_count),
        }


def exact_topk(src, n, K, check=True):
    """Return TopK with V(C*) exact.  Requires 1 <= K <= q^n."""
    if check:
        inv = check_invariants(src, n)
        if not (inv["count_ok"] and inv["mass_ok"]):
            raise AssertionError("type invariants failed: %r" % inv)
    total = src.q ** n
    if not (1 <= K <= total):
        raise ValueError("K must satisfy 1 <= K <= q^n")
    # group types by exact integer numerator of p_T
    groups = {}
    for T in all_types(src, n):
        groups.setdefault(type_weight_numer(src, T), []).append(T)
    keys = sorted(groups, reverse=True)
    R = K
    vnum = 0                        # numerator over denom^n
    full = []
    res = TopK()
    res.n, res.K, res.src_name = n, K, src.name
    res.denom_pow = src.denom ** n
    res.tie_types, res.tie_taken, res.tie_group_count = [], 0, 0
    tau_num = None
    for key in keys:
        Ts = groups[key]
        m = sum(type_count(src, T) for T in Ts)
        s = m if m <= R else R
        vnum += s * key
        R -= s
        tau_num = key
        if s == m:
            full.extend(Ts)
        else:
            res.tie_types = sorted(Ts, reverse=True)
            res.tie_taken = s
            res.tie_group_count = m
        if R == 0:
            if s == m:
                # boundary exactly at a group end: tau = last fully taken group
                res.tie_types = []
                res.tie_taken = 0
                res.tie_group_count = 0
            break
    res.full_types = full
    res.V_numer = vnum
    res.V = Fraction(vnum, res.denom_pow)
    res.tau = Fraction(tau_num, res.denom_pow)
    return res


def mean_length_two_branch(V, b, k):
    """Exact mean block length 1 + b - (b-k) V (bits/block)."""
    return Fraction(1 + b) - (b - k) * Fraction(V)


def radix_bits(q, n):
    """b = ceil(n log2 q) computed exactly as bit_length of q^n - 1."""
    return (q ** n - 1).bit_length()
