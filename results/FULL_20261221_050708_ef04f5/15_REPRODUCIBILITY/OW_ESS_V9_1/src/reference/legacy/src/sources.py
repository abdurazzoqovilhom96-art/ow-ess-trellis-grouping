"""Exact rational sources for the legacy finite-alphabet benchmark.

A source is a product distribution over a finite ordered alphabet whose symbol
probabilities are integer weights over a common integer denominator.  Symbols
with equal weight form a *class*; a word's *type* is its vector of class counts.
All quantities are exact Python integers / Fractions.  Importing this module has
no side effects.
"""
from dataclasses import dataclass
from fractions import Fraction
from math import comb, factorial


@dataclass(frozen=True)
class RationalSource:
    name: str
    symbols: tuple          # frozen symbol order (lexicographic order of words)
    weights: tuple          # integer weight per symbol, same order
    denom: int              # sum(weights) == denom

    def __post_init__(self):
        if len(self.symbols) != len(self.weights):
            raise ValueError("symbols/weights length mismatch")
        if any((not isinstance(w, int)) or w <= 0 for w in self.weights):
            raise ValueError("weights must be positive integers")
        if sum(self.weights) != self.denom:
            raise ValueError("weights must sum to denom")

    @property
    def q(self):
        return len(self.symbols)

    def prob(self, i):
        return Fraction(self.weights[i], self.denom)

    # ----- classes (equal-probability symbol groups) -----------------------
    def classes(self):
        """Return list of (weight, multiplicity, member_indices), ordered by
        decreasing weight, ties broken by first symbol index."""
        groups = {}
        for i, w in enumerate(self.weights):
            groups.setdefault(w, []).append(i)
        out = [(w, len(ix), tuple(ix)) for w, ix in groups.items()]
        out.sort(key=lambda t: (-t[0], t[2][0]))
        return out

    def class_of_symbol(self):
        cl = self.classes()
        m = [None] * self.q
        for c, (_, _, ix) in enumerate(cl):
            for i in ix:
                m[i] = c
        return m


def cbd_source(eta):
    """Signed centred binomial distribution CBD_eta, symbols -eta..eta."""
    syms = tuple(range(-eta, eta + 1))
    w = tuple(comb(2 * eta, eta + v) for v in syms)
    return RationalSource("CBD%d" % eta, syms, w, 4 ** eta)


CBD2 = cbd_source(2)     # weights (1,4,6,4,1)/16
CBD3 = cbd_source(3)     # weights (1,6,15,20,15,6,1)/64
TOY_A2B1 = RationalSource("TOY_2/3_1/3", ("A", "B"), (2, 1), 3)
UNIFORM3 = RationalSource("UNIFORM3", (0, 1, 2), (1, 1, 1), 3)


def compositions(n, parts):
    """All tuples of `parts` non-negative ints summing to n (lexicographic)."""
    if parts == 1:
        yield (n,)
        return
    for a in range(n, -1, -1):
        for rest in compositions(n - a, parts - 1):
            yield (a,) + rest


def multinomial(counts):
    n = sum(counts)
    r = factorial(n)
    for c in counts:
        r //= factorial(c)
    return r


def type_count(src, T):
    """N_T = multinomial(T) * prod mu_c^{T_c}."""
    cl = src.classes()
    if len(T) != len(cl):
        raise ValueError("type length mismatch")
    r = multinomial(T)
    for (w, mu, _), t in zip(cl, T):
        r *= mu ** t
    return r


def type_weight_numer(src, T):
    """Integer numerator of p_T: prod w_c^{T_c}; p_T = numer / denom^n."""
    cl = src.classes()
    r = 1
    for (w, _, _), t in zip(cl, T):
        r *= w ** t
    return r


def type_prob(src, T):
    n = sum(T)
    return Fraction(type_weight_numer(src, T), src.denom ** n)


def all_types(src, n):
    return list(compositions(n, len(src.classes())))


def check_invariants(src, n):
    """sum N_T == q^n and sum N_T p_T == 1 (exact).  Returns dict."""
    tot_n = 0
    tot_mass_num = 0
    for T in all_types(src, n):
        NT = type_count(src, T)
        tot_n += NT
        tot_mass_num += NT * type_weight_numer(src, T)
    ok_count = tot_n == src.q ** n
    ok_mass = tot_mass_num == src.denom ** n
    return {"count_ok": ok_count, "mass_ok": ok_mass,
            "count": tot_n, "mass_numer": tot_mass_num, "mass_denom": src.denom ** n}


def word_type(src, word_idx):
    """Type of a word given as a sequence of symbol indices."""
    cos = src.class_of_symbol()
    T = [0] * len(src.classes())
    for i in word_idx:
        T[cos[i]] += 1
    return tuple(T)


def word_prob(src, word_idx):
    num = 1
    for i in word_idx:
        num *= src.weights[i]
    return Fraction(num, src.denom ** len(word_idx))
