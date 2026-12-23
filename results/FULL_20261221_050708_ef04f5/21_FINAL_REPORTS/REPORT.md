# Replication study of boundary selection and deterministic trellis width

**V9   /   V8 REPLAY   /   WORKING DRAFT**

## Abstract

The frozen extension included 6 cases. Among 6 exact pairs, 1 had a strictly smaller optimal peak width under free selection and 5 tied. The separate replication cohort contained 24 exact pairs with 3 strict gaps. These finite counts do not estimate a population frequency.

## Introduction

This appendix replays the V8 design. The historical extension label refers to previously studied cases. A fixed energy boundary can be completed in different ways while preserving code size and mean energy. We ask whether keeping whole groups can require more deterministic states at the busiest cut.

## Related work

The branch selection example of Gultekin and Willems (2019) targets the path count. Lafferty and Vardy (1999) discuss a binary fixed-code representation. See T06 and the literature log for the limits of these comparisons. Worldwide priority has not been established.

## Model and objectives

The amplitudes are 1, 3, 5 and 7. A code contains all words below the energy threshold and a fixed number from the threshold shell. Group membership is indexed by the final non-unit position and amplitude. Active states correspond to distinct nonempty continuation sets at each internal cut. We minimize maximum width and separately minimize the sum of internal widths.

## Methods and mathematical checks

A lexicographic partition enumerates selected words or their complements. Flipping one word updates one residual per cut. Histogram counts are reconciled against binomial coefficients. Each selected witness is decoded from its serialized table. Independent external-weight bounds for the equal-deviation model are documented in the proof supplement. This model uses a distinct cost function.

## Complexity and protocol

For D boundary words and m selections there are binomial(D,m) free codes. The exhaustive search is combinatorial. The stress cohort is capped at 50,000 free choices per case. All widths use a fixed coordinate order. Timings are paired, exclude warm-ups and describe this machine only.

## Results

Replication. 3 strict gaps and 21 ties in 24 pairs. Serialized bytes fell in 6 pairs and coordinate marginals changed in 17. Extension. 1 strict gaps in 6 exact pairs. The stress set has 2 cases. Its partial searches are excluded from the V8 replay decision. There are 0 positive objective gaps across all fully enumerated families, including controls.

## Theory checks

The run examined 52278 cut sets. There were 0 discrepancies in first-size checks, 0 unresolved fixed-size checks and 0 family-level cut predictions unresolved or different. Counts based on matching bounds and constructions depend on the first-event argument. They are not exhaustive trials. The separate dynamic program produced 2529 rows.

## Secondary benchmarks

The measured reference comparison gave 39 BCT wins, 106 losses and 15 BCT-only cases. Quality and speed are separate medians. The REL120 speed ratio was 1.88170. See directories 06, 07, 10 and 11 for paired budgets and coverage.

## Discussion and limitations

Free selection includes all feasible whole-group choices. A strict gap demonstrates that the restriction has a cost on that case. Width is not a surrogate for measured speed or channel performance. The study is conditional on its input grid, ordering and hardware. Original Band-ESS and QESS performance was not measured.

## Conclusion

V8 replay decision on previously studied cases is EXISTS_ON_GRID. Any stronger statement requires separate evidence. See the supplementary records for open cases and negative outcomes.

## Availability and declarations

The sealed run includes raw data, certificates and replay scripts. Public deposition, authorship, competing interests, funding, ethics review and the exact AI disclosure are pending author confirmation. This working draft requires independent review.

See REPORT.html for figures and tables.
