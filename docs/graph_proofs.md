# Ordered graph reduction and proof notes

These arguments define the predictions tested in V9. They come from the post-V8 development work. The local labels A–D apply only to this document. The proof drafts await external assessment. See graph_prior_art.md for the distinction between the candidate contribution and existing methods.

## What is measured

For an amplitude word $x$ define $t(x)=\sum_i(x_i^2-1)/8$ on $\{1,3,5,7\}^n$. Its cost vector per symbol is $(0,1,3,6)$. A code contains all words of cost below $T$ and $m$ words of cost $T$. In U select any such subset. In G select whole groups indexed by the last non-unit position and its amplitude.

For a cut after $j$ symbols let $R_j(u)=\{v:uv\in C\}$. Count distinct nonempty rows as $W_j$. Use only $1\le j<n$, with $W=\max_j W_j$ and $S=\sum_j W_j$. Prefixes ending at a common state in any deterministic layered representation have the same residual language. Conversely equal residuals have equal one-symbol derivatives. Merging equal active rows attains this bound. Counting dead states, skipping variables or imposing reverse determinism changes the problem.

At $T=2$ only 1 and 3 occur. Identifying each word with its set of positions carrying 3 gives the empty support, all singletons and the edges of an ordered simple graph. Thus $K=1+n+m$. Consider all $0\le m\le\binom n2$ for $n\ge3$. Only the positive-$m$ cells with dyadic $K$ enter the T02 table. At an internal cut $L|R$ write

$$F(X)=\{\varnothing\}\cup\{\{v\}:v\in X\},\qquad H_R=F(R)\cup E(R).$$

The zero support on the left gives $H_R$, a left singleton $i$ gives $F(N_i)$ for its right neighborhood, and a left edge gives $F(\varnothing)$. These exhaust active rows.

- A right edge distinguishes $H_R$ from every singleton row. Width at most two then makes all singleton rows equal.
- A left edge makes $F(\varnothing)$ active. It differs from $H_R$ since $R$ is nonempty. Any nonempty crossing neighborhood must therefore give $H_R$, requiring an independent right side and the entire right side as neighborhood.

Deleting a vertex amounts to fixing its amplitude to 1 and dropping the coordinate. Each surviving cut corresponds to an original cut. A deletion on the left removes prefix rows. A deletion on the right applies the same restriction to every suffix row. Neither can split equal rows. Peak width cannot increase. This proves the hereditary property used by the extension search. Every accepted child has one parent under deletion of its last vertex and exactly one attachment mask.

## A. Disjoint ordered templates

The empty graph qualifies. Otherwise put $a=\max\{i:ij\in E, i<j\}$ and $b=\min\{j:ij\in E, i<j\}$ with one-based labels. We claim that the following list is necessary and sufficient for $W\le2$.

1. **$b<a$.** Cuts from $b$ to $a-1$ have an edge on each side. The second rule prohibits crossing. In the first block any edge must end at $b$, and in the last any edge must start at $a$. Before $b$ a right edge forces all earlier vertices to see $b$. At $a$ the left edge forces $a$ to see all later vertices. Vertices strictly between the centers are isolated. This gives two disjoint stars.
2. **$b=a$.** The cut before the center forces identical earlier neighborhoods containing the center. The cut after the center makes its outgoing neighborhood full and forces the common outer rectangle to be empty or full. This yields a shared star or the complete tripartite graph with singleton center.
3. **$b>a+1$.** Edges run from $[1,a]$ to $[b,n]$. At cut $a$ the intervening isolates prevent a singleton row equaling $H_R$, so all singleton rows agree and are nonempty as neighborhoods. After reading one isolate the empty neighborhood is present. Another remaining isolate would force three distinct rows. With one isolate the second cut requires the common nonempty neighborhood to be all of $[b,n]$.
4. **$b=a+1$.** Set $p=a$, $q=n-p$, $B=\{b\}$, $D=[b+1,n]$ and $R=B\cup D$. All edges cross the split. When $p>1$, the right edge at $p-1$ forces the first $p-1$ vertices to have identical neighborhoods $X$. Let $Y$ be the neighborhood of $p$. When $q>1$, the left edge at $b$ forces each neighborhood in $D$ to be empty or full. Consequently $X,Y$ lie in $\{\varnothing,B,D,R\}$, $Y$ is nonempty, and $b$ belongs to their union. At cut $p$ there can be at most one distinct proper subset of $R$ among the neighborhoods. With $p,q\ge2$ the pairs are
   $$(\varnothing,R),(B,R),(D,R),(R,R),(B,B),(R,B),(R,D).$$
   When $p=1$ only $Y=B,R$ occur. When $q=1$ we have $Y=R$ and $X=\varnothing,R$.

For sufficiency, in cases 1 and 2 singleton rows agree before the first center. Between distinct centers no edge crosses and from the last center onward each nonempty neighborhood is a full independent suffix. In cases 3 and 4 singleton rows agree before $a$, cut $a$ satisfies the two-row condition directly, and subsequent independent suffixes have only full or empty crossing neighborhoods. Each graph recovers its endpoints and neighborhoods, so the list is disjoint.

## B. Coefficients by number of edges

Peak one at every internal cut would make all active prefixes in each layer have the same set of allowed next symbols. Since each position attains both symbols, every binary word would be accepted. A triple is absent for $n\ge3$, so every accepted template has peak exactly two.

Write $P_n(z)=\sum_m N_{n,m}z^m$ for ordered graphs of peak two. By A,

$$
\begin{aligned}
P_n(z)={}&1+\sum_{i,j\ge1,\ i+j\le n-2}z^{i+j}
 +\sum_{i,j\ge1,\ i+j=n-1}(z^{n-1}+z^{n-1+ij}+z^{ij})\\
 &+2z+2z^{n-1}\\
 &+\sum_{p,q\ge2,\ p+q=n}
 (z^q+z^{n-1}+z^{p(q-1)+1}+z^{pq}+z^p+z^{(p-1)q+1}+z^{pq-1}).
\end{aligned}
$$

For distinct centers the two leaf counts $i=b-1,j=n-a$ fix the gap. For a common center the outer rectangle contributes zero or $ij$ edges beyond the star. A single isolate leaves $ij$ edges. The two end splits each give sizes 1 and $n-1$. The seven internal terms count $(p-1)|X|+|Y|$ in list order. Equal exponents retain multiplicity. Substitution gives

$$P_n(1)=1+\binom{n-2}{2}+3(n-2)+4+7(n-3)=(n^2+15n-38)/2.$$

Thus the minimum U peak is two for positive coefficient and three otherwise, using the grouped upper bound in D. Code paths generate exponents, ordered templates and actual attachment masks separately.

## C. Four-vertex obstructions

For $n\ge4$, having $W\le2$ is equivalent to satisfying the bound on every induced ordered quadruple. Necessity follows by deletion. For sufficiency take a cut with at least three rows.

**A left edge is present.** Choose a singleton $i$ with a row distinct from $F(\varnothing)$ and $H_R$. For a proper neighborhood take a neighbor and a nonneighbor on the right. For a full neighborhood take the endpoints of a right edge, which must exist. Either pair preserves the three rows if $i$ has a left neighbor, by keeping that neighbor too. If no such eligible vertex has a left neighbor, take any left edge $xy$. Each endpoint has empty neighborhood or row $H_R$. If either is empty, keep that endpoint, $i$ and the chosen right pair. The empty singleton row replaces the former edge row. Otherwise both endpoints see all of $R$. Keeping $x,y,i$ and a right neighbor of $i$ gives a triangle with a pendant vertex.

**No left edge is present.** Keep two vertices with distinct neighborhoods $X,Y$ and rows distinct from $H_R$. For incomparable sets keep one vertex from each difference. For $X\subsetneq Y\subsetneq R$ keep one in $Y\setminus X$ and one outside $Y$. For $X\subsetneq Y=R$ pick $w\in Y\setminus X$. There is a right edge since $F(Y)\ne H_R$. If one touches $w$, keep its endpoints. Otherwise keep a right edge, $w$, and just the vertex with neighborhood $Y$. This again gives a triangle with a pendant vertex.

In a triangle with pendant vertex, call the degree-three vertex the center. If it lies on the left of the middle cut, the left edge and full center row occur. If the pendant is also left, the right edge distinguishes the full center row from $H_R$. Otherwise a proper nonempty row also occurs. If the center is right, either the two other triangle vertices are left and see only the center, or the pendant and a triangle vertex are left with distinct neighborhoods and a right edge. All cases give at least three rows.

The end cuts on four vertices have width at most two. On at most three vertices every internal cut is such an end cut (the final binary suffix always permits the empty support). Hence the predicted number of minimal obstructions is $2^6-P_4(1)=45$. This is a prediction from A and B. Figure F02 is constructed independently from literal residuals.

## D. Natural order of grouped graphs

A chosen endpoint $j$ adds $j-1$ edges to earlier vertices. The size generating polynomial is $\prod_{i=1}^{n-1}(1+z^i)$. The sums cover the entire interval from zero through $\binom n2$ by induction, since adding the next integer $r$ leaves no hole when $r\le1+r(r-1)/2$. All left singletons have the same right neighborhood in natural order, so the peak is at most three.

For at most one chosen endpoint a left edge and a nonempty crossing neighborhood cannot coexist. For the pair $\{n-1,n\}$ the first left edge appears at the last cut and its crossing singleton rows equal $H_R$. These cases have peak two.

With at least three chosen endpoints, vertex 1 and any three of them induce a four-clique. With two chosen endpoints $s<t$, the vertices $1,s,t$ form a triangle. If $t<n$, add the isolated vertex $n$. If $t=n$ and $s<n-1$, add $s+1$, which sees only $t$ in this quadruple. The pendant case was checked in C. A clique has three rows at the middle cut by the two edges and a crossing. For a triangle with an isolate, an isolate on the left gives two distinct singleton rows and a right edge. An isolate on the right gives a left edge and a proper nonempty crossing neighborhood. Deletion therefore forces peak at least three under every order in the remaining cases.

Thus the natural order minimizes peak for each grouped graph and $W_G=2$ precisely when $m<n$ or $m=2n-3$, otherwise $W_G=3$. This does not imply invariance under permutation. At $n=4$ a lone edge $12$ has peak two while edge $13$ has peak three. The same reasoning does not optimize $S$.

## Matched witnesses and limits

Take $p=2^r-1$, $q=2^s-1$ for integers $r,s\ge2$ other than $(2,2)$, with $n=p+q$, $m=pq$. Then $K=(p+1)(q+1)=2^{r+s}$ and $m-(2n-3)=(p-2)(q-2)-1>0$. D gives a grouped minimum of three. A complete bipartite graph in consecutive blocks is a Cartesian product of two languages with at most one non-unit symbol each. A block boundary has width one and all other internal cuts have width two, giving $S=2n-3$. Every code contains $n+2m$ threes across $nK$ positions and mean squared amplitude $1+8(n+2m)/(nK)$. The experiment fixes $r=2$ and grouped endpoints $n-3,n-2,n-1$, contributing $(n-4)+(n-3)+(n-2)=3q$. As $r+s$ grows the rate $(r+s)/(2^r+2^s-2)$ tends to zero. A fixed positive-rate advantage cannot be inferred.

At general positive shell cost, let $\sigma_{i,t}$ be +1 or -1 according as the group ending at $(i,t)$ is selected or excluded. For unused groups choose either sign. Put $L(x)=\sum_{i:x_i\ne1}2^{i-1}\sigma_{i,x_i}$. The last non-unit term strictly dominates all earlier terms, whose absolute sum is at most $2^{i-1}-1$. Thus the selected shell words have positive score and the others negative. Any different shell selection decreases the score sum. Equal position-by-amplitude counts fix that sum after cancelling the mandatory words, forcing identical codes. This is an application of threshold uniqueness. Pooled counts impose a weaker condition.

At $T=7$ in lengths 4 and 5, solve $u+3v+6w=7$ for counts of 3, 5 and 7 with $u+v+w\le n$. The possibilities are $(1,0,1)$, $(1,2,0)$ and, when $n=5$, $(4,1,0)$. Selecting $a$ of the first type, $b$ of the last and $c=m-a-b$ of the middle gives total counts of 7, 5 and 3 equal to $a$, $2c+b$ and $a+c+4b$. These counts recover $a,b,c$ uniquely. Choosing within each type independently gives the product of three binomial coefficients. The software checks each stratum against this count and reconstructs optimal witnesses by literal suffix sets.

For the supplied dense table each state has four transitions of eight bytes. A twelve-byte header and one four-byte row count per position give exactly $12+4n+32(1+S)$ bytes, including the root and excluding the terminal. The byte advantage and a lower state sum are the same evidence in this serialization. No implication for runtime, peak RAM or other encodings follows.
