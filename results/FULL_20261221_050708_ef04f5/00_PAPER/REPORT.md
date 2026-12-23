# Active width in ordered energy shells

**FULL STUDY   /   REVIEW DRAFT**  
FULL_20261221_050708_ef04f5

[Report PDF](REPORT.pdf) · [Workbook](tables/Tables.xlsx) · [Negative results](../13_NEGATIVE_RESULTS/V9_limits.csv) · [Discrepancies](../12_COUNTEREXAMPLES/graph_and_control_flags.csv) · [Proofs](../04_PROOFS/graph_proofs.md) · [Data dictionary](../18_SUPPLEMENTARY/dictionary.md) · [V8 replay](../21_FINAL_REPORTS/REPORT.html) · [Prior art](../05_NOVELTY/graph_prior_art.md) · [Protocol](../15_REPRODUCIBILITY/DESIGN.md)

## Finite decision

No discrepancies were found in the specified finite checks of the ordered-graph predictions. The search covered 830 size cells. The T = 2 overlap has 0 differences across 14 paired cells. Product flags = 0. Position flags = 0. The run has 12 previously studied lengths and 3 additional lengths in the extension search.

## Question and measurement

At cost T = 2 the zero support and all singletons are mandatory. Pairs of non-unit positions form the selected edges. At every internal cut we count distinct nonempty suffix languages. W is their peak count and S their sum. G selects whole groups indexed by the last non-unit position and amplitude. U allows any size-m selection. Inclusion guarantees a nonnegative optimum gap whenever G exists.

## Coverage

At lengths 3 through 17, the search tested 27,131,992 attachments, retaining 1,730 graphs in total. A separate traversal covered 2,131,016 graphs through n = 7. Ordered quadruple constraints were compared through n = 8. Of 64 four-vertex masks, 19 met the peak bound.

## Size and order

Among 32 positive-shell power-of-two cells, 6 had G above U and 26 tied. In 25,176 reading orders across 60 grouped graphs through n = 6, 0 orders improved on the natural peak and 15736 worsened it. Counts include each natural order.

## Evidence boundary

For sizes beyond the full traversal, U uses vertex deletion, the width-one exclusion and the grouped upper bound. An empty coefficient is informative only under these arguments. Review the derivation in 04_PROOFS. Finite agreement cannot prove an infinite statement or priority. Discrepancies are retained in 12_COUNTEREXAMPLES.

## Composition control

At T = 7, 10 of 34 composition strata admitted both families. Of these, 4 had a strict gap and 6 tied. The comparison includes every eligible stratum. The remaining 24 had no grouped choice. Boundary witnesses are supplied for direct replay.

## Position and prior work

Of 31 exact energy pairs, 25 selected pairs had the same pooled counts and 8 had identical coordinate counts. At (4,6), 1 of 12 grouped choices matched the transcribed labels of Gultekin (2020), Fig. 7.3. Of the matches, 1 equaled the chosen G boundary. This is a prior-art control.

## Fixed constructions

The product comparison used n = 10, 18, 34, 66. The witnesses shared pooled counts at every tested length. Position counts differed at 4 lengths. Dense-table bytes equal 12 + 4n + 32(1 + S), so their difference measures S in this format. These examples make no claim about minimum storage.

## Timing and replay

Of 8 timing comparisons, 4 had a positive median G minus U. Results describe this implementation and host. The V8 extension label denotes a replay with 6 exact pairs and 1 strict gaps. Capped searches are excluded. See the separate replay report for legacy measures.

## Interpretation

The product family has vanishing rate as length increases. No channel, hardware, or competing implementation advantage follows. The proof notes and comparison sources need human review. International priority and external expert approval are unverified. Negative and incomplete outcomes remain in 13_NEGATIVE_RESULTS.

## Figures

![Counting ordered graphs](figures/F01.png)

**F01** The left panel compares counts over all edge sizes. The right panel retains zero coefficients. A cross at the tip of a bar indicates agreement.

![All ordered four-vertex patterns](figures/F02.png)

**F02** Cells show peak active width. Each bit indicates the presence of the corresponding edge. Panel bits specify edges 12 and 34, row bits 13 and 14, and column bits 23 and 24. Teal cells satisfy the width bound.

![Matching pooled amplitude counts at T = 7](figures/F03.png)

**F03** Each row compares the same pooled counts. The pair (a, b) counts words with a seven and words with four threes. A dot inside a square means a tie. Strata without grouped codes are listed separately.

![Fixed witness profiles and storage](figures/F04.png)

**F04** The grouped graph and consecutive bipartite graph have equal size and pooled amplitude counts. Storage follows the state sum in the specified format. These are fixed witnesses.

![Rank and unrank timings](figures/F05.png)

**F05** Positive differences mean less time for U. Markers show within-trial differences after warm-up. Vertical offsets separate trial indices. Segments show descriptive paired bootstrap intervals on this machine.

## Tables

![Coverage by graph order](tables/T01.png)

**T01** Extensions are tested attachments to retained parents. Observed gives the number of masks with peak at most two. The Grouped column counts endpoint subsets. Flags count discrepancies, which can share a cause.

![Power-of-two code sizes at T = 2  (1/2)](tables/T02_01.png)

**T02_01** K = 1 + n + m is two to the power k, with m positive. N2 counts width-two graphs. Groups gives the number of grouped codes. G and U give minimum peaks under the graph reduction. Gap is G minus U.

![Power-of-two code sizes at T = 2  (2/2)](tables/T02_02.png)

**T02_02** K = 1 + n + m is two to the power k, with m positive. N2 counts width-two graphs. Groups gives the number of grouped codes. G and U give minimum peaks under the graph reduction. Gap is G minus U.

![Peak width at matched composition](tables/T03.png)

**T03** a counts boundary words containing 7. b counts those with four threes. Size columns count codes. Ref marks the stratum of the selected grouped witness. Only strata admitting G are paired. All strata appear in pooled.csv.

![Order sensitivity of fixed witnesses](tables/T04.png)

**T04** Each row varies the reading order of a single selected code at T = 7. Better and worse refer to changes in peak width relative to natural order. The code is held fixed.

![Fixed product and grouped witnesses](tables/T05.png)

**T05** Rate is k/n. Mean is squared amplitude per symbol. TV is the largest coordinate total variation. G and U are peaks, SG and SU are internal state sums. Bytes are for the supplied dense format.

![Paired costs per word in nanoseconds](tables/T06.png)

**T06** G and U are medians. Paired is the median within-trial difference G minus U. Low and High are descriptive paired bootstrap endpoints. Values are rounded to two decimal places. NA means no interval was computed.
