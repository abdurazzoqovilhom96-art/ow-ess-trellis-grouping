# Mathematical checks and proof dependencies

These notes apply to the replication study. See graph_proofs.md for the V9 statements. The observations below are arguments to review, not a claim of independent refereeing.

## Deterministic width and counting

Prefixes leading to a common deterministic state must accept the same suffixes. Conversely equality of residuals is preserved by taking a one-symbol derivative. Merge equal nonempty residuals, keeping the layer index. This attains the lower bound for the fixed order. Equality of row cardinalities alone is insufficient. The empty residual is never active.

Every nonzero-cost boundary word has exactly one final non-unit symbol at position h. Its prefix has cost T minus the cost of that symbol and its remaining symbols are all 1. This partitions the shell. The coefficient of z^m in the product of (1+z^g) over the group sizes g counts complete group selections, even when several sizes coincide. The U count is the binomial coefficient. Changing the selected subset cannot change mean energy at a fixed size, since each boundary word has energy n+8T.

The U recursion traverses disjoint intervals of lexicographic ranks. For a majority selection the traversal indexes the complement, a bijection. The row-mask representation is injective on suffix sets. A toggle changes one row per cut. Reconcile joint multiplicities and the output table recovered by rank and unrank. In a second decision search, once a prefix row closes, no later decision can change it. If w distinct active closed rows exist the whole branch excludes width below w. Count its leaves exactly. A node limit in this second check leaves the independent search partial, while exhaustive primary enumeration still constitutes finite evidence.

## First completed row

Let p=d-1 and take only selected central cuts with both sides of length at least p. Include the endpoints 0,n. Suppose one code has width at most d on the selected cuts. At a central cut all prefix weights 0 to p occur. For weight a the row contains the ball of radius p-a and is contained in the ball of radius d-a.

Call a positive-weight prefix of weight h complete if its residual contains every suffix of weight at most d-h. Different weights separated by at least two cannot share a row, because the larger weight cannot include the other's outer mandatory layer. Adjacent equal rows require the heavier row to be complete. Any active prefix of weight d is already complete. Before the first completion the d mandatory weight classes are distinct. The width limit forces equal rows within each class. For a nonempty selection there is a completion by n.

Take the first completion at j and the preceding retained point i. Write a for the prefix weight at i, h for the weight at j and b=d-h. Then a and b are in [0,p], constrained by their exterior lengths. The fixed middle word has weight d-a-b in [0,j-i]. Completeness forces all weight-b tails. Equality at i forces the same tails for all weight-a prefixes with this middle word. At i=0 the prefix is unique, and at j=n the tail is unique. Thus at least

$$
\binom{i}{a}\binom{n-j}{b}r^{a+b}
$$

distinct boundary words are necessary. Minimize over all allowed integer pairs and then over the consecutive intervals. The program performs this minimization without a formula prediction as input.

For a gap g at least d the bound is one. Otherwise let l=d-g and let s be the smaller positive exterior length. For k=a+b at least p the bound is at least r^p. For k<p, both exterior lengths when positive are at least s, and

$$
\binom{i}{a}\binom{n-j}{b}\ge\binom{s}{a}\binom{s-a}{b}
=\binom{s}{k}\binom{k}{a}\ge\binom{s}{k}.
$$

If a side is empty its weight is zero and the same conclusion follows from the other side. For u in [l,p-1], the adjacent ratio r(s-u)/(u+1) is decreasing. Therefore the minimum of the positive sequence on [l,p] is attained at an endpoint. The p endpoint is at least r^p. These inequalities give the proposed lower expression.

## Upper witnesses

- Cap. All first p symbols are nonzero, the next symbol is fixed nonzero and the rest zero. Up to cut p each touched weight class changes uniformly. At subsequent cuts a weight-d prefix has the zero tail already found in a weight-p row.
- Long gap. Place one weight-d word inside it. No selected central cut splits its support. Before the support only the zero prefix changes. After it only a zero-tail row is added. A noncentral cut has at most p base row types and gains at most one.
- Short gap with left exterior chosen. Take all weight-l prefixes on the left and append g fixed nonzeros and a zero tail. Up to i, continuation sets depend only on prefix weight. From j on, any added weight-d prefix has a zero tail. If j=n, a split inside the terminal gap can create only one extra row type at an outer cut.
- Short gap with right exterior chosen. Use zero prefixes, g fixed nonzeros and all weight-l tails. Up to i only the zero prefix changes. From j onward the affected rows become complete balls already represented by base radii between zero and p. If i=0, any selected outer split inside the initial gap changes just one prefix.

Each construction has the stated cardinality. At n=2p the single central position is treated by the same rules. With no central cut the whole interval permits one added word. For actual test instances the code separately recomputes each profile. A disagreement blocks the corresponding claim. A first feasible size makes no monotonicity assertion.

## Fixed size and DP

At m=rp the program uses actual words and checks their width at every selected cut. It rules out a cut set only by a strict lower bound or complete enumeration. An open smaller set blocks a definitive first failing cut count. A missing general proof of the t-star expression remains an open item.

The historical forward DP supplies candidate languages only. The reverse computation keeps possible child row sizes, relaxed by forgetting row identities. A row with remaining allowance u can have sizes only between the ball counts for u-1 and u. The zero child uses the same allowance and each of r nonzero children uses u-1. Every actual parent size must be a sum from these menus. Retaining supersets of size up to the width bound preserves each realizable table by induction from the unit terminal. A size outside the resulting superset is impossible. Membership alone proves no simultaneous realization. The explicit route or lexicographic witness supplies the upper bound. This avoids relying on unsupported sufficiency or symmetry claims for L5 and L6.

## Historical proof checks

For (4,7), verify disjoint row-size intervals at cut 2 for five prefix costs and the selected width-five code against the three feasible grouped choices. For (5,9), deleting five boundary words affects at most five prefix rows at cut 3. Seven distinct size classes appear at least six times each before deletion. For (7,4), width one would make the language a Cartesian product of its coordinate supports, requiring at least 128 words instead of 16. The small known-witness fixtures are confined to tests/test_release.py. These are regression checks only.
