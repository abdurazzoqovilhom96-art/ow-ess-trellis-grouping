"""Layered automata: construction from a state specification, exact minimisation
(Myhill-Nerode on layered languages), exact width, counts and coverage mass.

Width convention (03_math/DEFINITIONS.md section 2): only states that are both
reachable and co-reachable are counted; layers 1..n-1; the dead state is never
counted.  The minimal layered DFA of a fixed language has, at every layer, one
state per distinct non-empty residual, so its width is W_D(L).  For languages
with nested residuals (threshold languages with a lexicographic tie rule)
Theorem N gives W_A(L) = W_D(L).

Specifications implement:
    n, q                        word length and alphabet size
    start()                     start state (hashable)
    step(t, state, a)           next state at layer t+1, or None (dead)
    accept(state)               bool, for states at layer n
    weight(a)                   integer probability numerator of symbol a
    denom                       integer denominator
Importing this module has no side effects.
"""
from fractions import Fraction

from sources import type_weight_numer, multinomial


class MinTrellis:
    """Minimal layered DFA.  trans[t][c] is a tuple of child class ids at layer
    t+1 (or -1); N[t][c] number of accepted completions; M[t][c] integer mass
    numerator of accepted completions (over denom^(n-t))."""

    def __init__(self, n, q, denom):
        self.n, self.q, self.denom = n, q, denom
        self.trans = [None] * (n + 1)
        self.N = [None] * (n + 1)
        self.M = [None] * (n + 1)
        self.start = -1
        self.raw_states = [0] * (n + 1)

    def widths(self):
        return [len(self.N[t]) for t in range(self.n + 1)]

    def width(self):
        w = self.widths()
        inner = w[1:self.n]
        return max(inner) if inner else 0

    def total_states(self):
        return sum(len(x) for x in self.N)

    def edges(self):
        e = 0
        for t in range(self.n):
            for row in self.trans[t]:
                e += sum(1 for c in row if c >= 0)
        return e

    def size(self):
        return self.N[0][self.start] if self.start >= 0 else 0

    def coverage(self):
        if self.start < 0:
            return Fraction(0)
        return Fraction(self.M[0][self.start], self.denom ** self.n)

    def counter_bits(self):
        """Sum over states of bit lengths of the completion counters (table size)."""
        return sum(int(x).bit_length() for layer in self.N for x in layer)

    def accepts(self, word):
        if self.start < 0:
            return False
        c = self.start
        for t, a in enumerate(word):
            c = self.trans[t][c][a]
            if c < 0:
                return False
        return True


def build_min_trellis(spec, max_raw_states=None):
    """Forward reachability, then backward signature minimisation.

    Raises RuntimeError('STATE_BUDGET') if the raw state budget is exceeded.
    """
    n, q = spec.n, spec.q
    layers = [None] * (n + 1)
    layers[0] = {spec.start()}
    total = 1
    for t in range(n):
        nxt = set()
        for s in layers[t]:
            for a in range(q):
                ns = spec.step(t, s, a)
                if ns is not None:
                    nxt.add(ns)
        layers[t + 1] = nxt
        total += len(nxt)
        if max_raw_states is not None and total > max_raw_states:
            raise RuntimeError("STATE_BUDGET")
    mt = MinTrellis(n, q, spec.denom)
    for t in range(n + 1):
        mt.raw_states[t] = len(layers[t])
    w = [spec.weight(a) for a in range(q)]
    # layer n
    cls_next = {}
    acc = [s for s in layers[n] if spec.accept(s)]
    if acc:
        for s in acc:
            cls_next[s] = 0
        mt.N[n], mt.M[n], mt.trans[n] = [1], [1], [()]
    else:
        mt.N[n], mt.M[n], mt.trans[n] = [], [], []
    for t in range(n - 1, -1, -1):
        sig_to_cls = {}
        cls_cur = {}
        Nn, Mn = mt.N[t + 1], mt.M[t + 1]
        Nt, Mt, Tt = [], [], []
        for s in layers[t]:
            row = []
            alive = False
            for a in range(q):
                ns = spec.step(t, s, a)
                c = cls_next.get(ns, -1) if ns is not None else -1
                row.append(c)
                if c >= 0:
                    alive = True
            if not alive:
                continue
            sig = tuple(row)
            c = sig_to_cls.get(sig)
            if c is None:
                c = len(Tt)
                sig_to_cls[sig] = c
                Tt.append(sig)
                cnt = 0
                mass = 0
                for a, ch in enumerate(sig):
                    if ch >= 0:
                        cnt += Nn[ch]
                        mass += w[a] * Mn[ch]
                Nt.append(cnt)
                Mt.append(mass)
            cls_cur[s] = c
        mt.trans[t], mt.N[t], mt.M[t] = Tt, Nt, Mt
        cls_next = cls_cur
        layers[t + 1] = None          # free memory
    st = spec.start()
    mt.start = cls_next.get(st, -1)
    # forward pruning: classes unreachable from start can exist only if two raw
    # states merge; all raw states were reachable, so every class is reachable.
    return mt


# --------------------------------------------------------------------------
# Specifications
# --------------------------------------------------------------------------
class ExplicitSpec:
    """Language given as an explicit set of words (tuples of symbol indices).
    For tests and tiny exhaustive cases only."""

    def __init__(self, n, q, words, weights=None, denom=None):
        self.n, self.q = n, q
        self.words = frozenset(tuple(x) for x in words)
        self.prefixes = set()
        for x in self.words:
            if len(x) != n:
                raise ValueError("word length")
            for t in range(n + 1):
                self.prefixes.add(x[:t])
        self.weights = tuple(weights) if weights else tuple([1] * q)
        self.denom = denom if denom else q

    def start(self):
        return ()

    def step(self, t, s, a):
        ns = s + (a,)
        return ns if ns in self.prefixes else None

    def accept(self, s):
        return s in self.words

    def weight(self, a):
        return self.weights[a]


def _completions(src, rem):
    """Number of words of a given remaining class-count vector."""
    if any(r < 0 for r in rem):
        return 0
    r = multinomial(rem)
    for (w, mu, _), c in zip(src.classes(), rem):
        r *= mu ** c
    return r


class TieBoundary:
    """Lexicographically s-th word (1-indexed) of a tie group of types."""

    def __init__(self, src, n, tie_types, s):
        self.src, self.n = src, n
        self.tie_types = [tuple(T) for T in tie_types]
        self.s = s
        self.cos = src.class_of_symbol()
        self.word = self._unrank(s - 1) if s > 0 else None

    def count_with_prefix_counts(self, cnt):
        return sum(_completions(self.src, tuple(T[c] - cnt[c] for c in range(len(T))))
                   for T in self.tie_types)

    def _unrank(self, idx):
        k = len(self.src.classes())
        cnt = [0] * k
        word = []
        total = self.count_with_prefix_counts(cnt)
        if not (0 <= idx < total):
            raise ValueError("tie index out of range")
        for t in range(self.n):
            for a in range(self.src.q):
                cnt[self.cos[a]] += 1
                m = self.count_with_prefix_counts(cnt)
                if idx < m:
                    word.append(a)
                    break
                idx -= m
                cnt[self.cos[a]] -= 1
            else:
                raise AssertionError("unrank failed")
        return tuple(word)


# rho codes: 0 '<' (prefix already smaller), 1 '=' (equal so far), 2 '>' (larger), 3 irrelevant
def _rho_next(rho, a, b):
    if rho != 1:
        return rho
    return 0 if a < b else (1 if a == b else 2)


class CStarSpec:
    """C* = all words with p_x > tau plus the lexicographically first s words of
    the tie group (p_x == tau); if the boundary falls at a group end, all words
    with p_x >= tau.  State = (class counts excluding class 0, rho)."""

    def __init__(self, src, n, topk):
        self.src, self.n, self.q, self.denom = src, n, src.q, src.denom
        self.cos = src.class_of_symbol()
        self.k = len(src.classes())
        self.tau_num = topk.tau.numerator * (src.denom ** n // topk.tau.denominator)
        self.tie = [tuple(T) for T in topk.tie_types]
        self.s = topk.tie_taken
        self.tb = TieBoundary(src, n, self.tie, self.s) if self.tie else None
        self.beta = self.tb.word if self.tb else None

    def start(self):
        return (tuple([0] * (self.k - 1)), 1 if self.tie else 3)

    def _compatible(self, cnt_full):
        return any(all(cnt_full[c] <= T[c] for c in range(self.k)) for T in self.tie)

    def step(self, t, s, a):
        rest, rho = s
        c = self.cos[a]
        rest = list(rest)
        if c > 0:
            rest[c - 1] += 1
        rest = tuple(rest)
        if rho != 3:
            rho = _rho_next(rho, a, self.beta[t])
            full = (t + 1 - sum(rest),) + rest
            if not self._compatible(full):
                rho = 3
        return (rest, rho)

    def accept(self, s):
        rest, rho = s
        T = (self.n - sum(rest),) + rest
        num = type_weight_numer(self.src, T)
        if not self.tie:
            return num >= self.tau_num
        if num > self.tau_num:
            return True
        if num == self.tau_num and T in self.tie:
            return rho in (0, 1)
        return False

    def weight(self, a):
        return self.src.weights[a]


class IntThresholdSpec:
    """Integer-weight threshold language: integer class weights h (h[class]),
    words with H(x) < theta, plus the lexicographically first s words with
    H(x) == theta.  State = (partial sum capped at theta+1, rho)."""

    def __init__(self, src, n, h, theta, s, eq_count_fn):
        self.src, self.n, self.q, self.denom = src, n, src.q, src.denom
        self.cos = src.class_of_symbol()
        self.h = tuple(h)
        self.theta, self.s = theta, s
        self.eq_count = eq_count_fn     # (t_done, partial_sum) -> #completions with total == theta
        self.beta = self._boundary_word() if s > 0 else None

    def _boundary_word(self):
        idx = self.s - 1
        part = 0
        word = []
        if not (0 <= idx < self.eq_count(0, 0)):
            raise ValueError("s exceeds tie count")
        for t in range(self.n):
            for a in range(self.q):
                ps = part + self.h[self.cos[a]]
                m = self.eq_count(t + 1, ps) if ps <= self.theta else 0
                if idx < m:
                    word.append(a)
                    part = ps
                    break
                idx -= m
            else:
                raise AssertionError("boundary unrank failed")
        return tuple(word)

    def start(self):
        return (0, 1 if self.s > 0 else 3)

    def step(self, t, s, a):
        ps, rho = s
        ps = ps + self.h[self.cos[a]]
        if ps > self.theta:
            return None
        if rho != 3:
            rho = _rho_next(rho, a, self.beta[t])
        return (ps, rho)

    def accept(self, s):
        ps, rho = s
        if ps < self.theta:
            return True
        if ps == self.theta and self.s > 0:
            return rho in (0, 1)
        return False

    def weight(self, a):
        return self.src.weights[a]


class ProductSpec:
    """Cartesian product language S_1 x ... x S_n (width 1)."""

    def __init__(self, src, sets):
        self.src, self.n, self.q, self.denom = src, len(sets), src.q, src.denom
        self.sets = [frozenset(S) for S in sets]

    def start(self):
        return 0

    def step(self, t, s, a):
        return 0 if a in self.sets[t] else None

    def accept(self, s):
        return True

    def weight(self, a):
        return self.src.weights[a]


def int_sum_count_table(src, n, h, theta):
    """cnt[L][r] = number of words of length L with integer weight sum exactly r,
    for 0 <= r <= theta.  Returns a function eq_count(t_done, partial)."""
    hs = [h[c] for c in src.class_of_symbol()]
    cnt = [[0] * (theta + 1) for _ in range(n + 1)]
    cnt[0][0] = 1
    for L in range(1, n + 1):
        prev, cur = cnt[L - 1], cnt[L]
        for r in range(theta + 1):
            v = prev[r]
            if v:
                for hv in hs:
                    if r + hv <= theta:
                        cur[r + hv] += v
    def eq_count(t_done, partial):
        r = theta - partial
        if r < 0:
            return 0
        return cnt[n - t_done][r]
    return eq_count, cnt


def explicit_residual_width(words, n, q):
    """Independent W_D for tiny explicit languages: max over cuts of the number
    of distinct non-empty residuals (used by tests / verifier cross-check)."""
    words = set(tuple(x) for x in words)
    best = 0
    for j in range(1, n):
        res = {}
        for x in words:
            res.setdefault(x[:j], set()).add(x[j:])
        best = max(best, len({frozenset(v) for v in res.values()}))
    return best
