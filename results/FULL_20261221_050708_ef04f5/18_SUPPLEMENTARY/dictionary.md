# V9 data map

Start with 00_PAPER/REPORT.html. Raw committed tasks live in 01_RAW_DATA/tasks. All V9 CSV reductions below live in 01_RAW_DATA/v9. CSV cells containing arrays are JSON. Empty fields denote unavailable or inapplicable values. Preserve fractions as text when importing. For Excel use the formatted workbook instead of opening CSV directly. Do not edit sealed files.

## Graph records

- **coverage** uses one row per n. tested counts all attachments to accepted parents. retained counts accepted children. formula is the analytic total. all_graphs records the separate unpruned traversal when present. local indicates a local-obstruction search. discrepancies counts individual differences and can exceed the number of faulty graphs. Inputs are extend_n, group_n, cube_n and local_n JSON tasks, with n replaced by a length.
- **graphs** lists every retained mask in hexadecimal. Edge bits use increasing lexicographic pairs with (1,2) least significant. profile counts separate nonempty suffix languages at cuts 1 through n minus one. shape is the template lookup. Compare literal masks before summing by size.
- **patterns** reports all quadruples. Read edges as a six-character string in the order 12, 13, 14, 23, 24, 34. Enumerate the empty support, four singletons and the indicated pairs to recompute peak. The bit at string index zero has integer weight one.
- **coefficients** includes all edge counts m. N_formula counts template exponents and N_observed counts retained masks. G_codes counts complete endpoint selections. W_G is the grouped minimum from enumeration. W_U uses the graph reduction in graph_proofs.md. delta is W_G minus W_U. If a graph flag occurs, treat affected minima as provisional.
- **dyadic** filters to m positive and K = 1 + n + m = 2^k. Full shells are permitted here. The older energy grid uses a different screen.
- **gray_joint** gives frequencies of (W,S) at each (n,m) for the complete traversal. The totals per size must equal binomial(binomial(n,2),m).
- **orders** describes all reading orders of each tested grouped graph. Bit j-1 in endpoints marks the chosen one-based endpoint j. better/equal/worse compare each order with natural order. example gives one improving order if it exists.

## Composition and prior control

- **position_test** compares the chosen witnesses for each energy case. same_pool ignores position. same_positions retains each coordinate and symbol. same_code compares sorted boundary indices. A partially searched U candidate gives U_seen. valid_upper also considers G by inclusion. The partial lower bound is a disjoint row-size interval bound. No partial row is a measured optimum gap.
- **pooled** groups all T = 7 selections by the two counts a = sevens and b = four_threes. boundary_counts is in amplitude order 1, 3, 5, 7. G_choices and U_choices count codes, ties_U counts peak minimizers, chosen_G marks the stratum containing the unconstrained grouped optimum chosen by the fixed tie rule. No G means no paired gap.
- **pooled_hist** gives W frequencies by stratum. **pooled_witnesses** gives a concrete minimizing boundary per available family, breaking ties by S and lexicographic indices. Reconstruct the mandatory words by t(x) < 7. Take their union with boundary and evaluate every suffix set. The V8 unconstrained fit also uses arc count and can pick a different tie. The partition tasks eN_K_U_start contain joint counts and U witnesses.
- **fixed_orders** keeps each selected T = 7 code fixed and enumerates every reading order. order is a string of one-based positions. For the separate replay across all cases see 11_SENSITIVITY/fixed_witness_orders.csv.
- **prior_control** compares all G boundaries at (4,6) to historical input labels in src/bridge9.py. fits checks path counts by prefix energy. same_G compares to this run's selected code. Transcription is an external assumption. A match supports reproduction of this example only.

## Paired products

- **products** reports fixed examples. k is log base two of K. rate = k/n. threes_G and threes_U count amplitude 3 over all words. TV_max is max over positions of half the absolute difference sum between empirical amplitude proportions. bytes are file lengths of binary/prod_b_F.bin, with exponent b and family F. The internal representation uses 0,1 for amplitudes 1,3. Neither code is selected by a timing outcome.
- **product_profiles** retains W by cut. **product_trials** records elapsed nanoseconds, order, phase and batch size in words from prod_b.json. Within each trial the two families use the same batch count and the same operation order. Include only measured rows for inference about this session.
- **product_times** reports exact rational nanoseconds per word. G and U are separate medians. diff is the median of within-trial differences. low/high are sorted draws 75 and 2925 of 3000 resampled paired medians. Each draw uses the measured trial count with replacement. Resampling uses seed 12027+b for each operation. These are descriptive intervals, conditional on a fixed machine and code. No cross-machine or population inference is justified.

## Audit and exceptions

02_VALIDATION/V9.json contains the primary decision and all recorded flags. 12_COUNTEREXAMPLES/graph_and_control_flags.csv contains expected and observed values indexed by test. For a mask mismatch, decode the edge list and recompute literal residual sets before interpreting the direction. 13_NEGATIVE_RESULTS/V9_limits.csv retains ties, ineligible strata, partial searches, distribution changes and timing limitations. The historical study has separate exceptions in the same folders.

00_PAPER/assets.json maps every V9 PNG to source CSV paths and a digest. The six V9 tables are regenerated in verification. The 08_TABLES and 09_FIGURES identifiers refer to the V8 replay only. 15_REPRODUCIBILITY contains the exact source snapshot, including the protocol and numeric tests. See audit/REPLAY.md for the independent transfer check.

## Additional audit fields in 9.1

- `T2_overlap.csv` joins by n and m. Columns ending in _graph and _energy are paired. N2 counts width-two codes, count counts grouped codes, and G and U give the respective minimum widths. Agreement requires all four equalities. Check the discrepancy register even when the primary criterion is met.
- `U_seen` is the smallest observed unrestricted width. When grouped codes are feasible, they also belong to the unrestricted family, so the smaller of the observed width and W_G is a valid U_upper. Without a grouped candidate, use U_seen. Equality of a partial bound to an incumbent does not certify that all configurations have been enumerated. The exact W_U field stays empty for an incomplete enumeration.
