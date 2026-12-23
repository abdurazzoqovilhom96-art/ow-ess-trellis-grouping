# OW-ESS 9.1 experiment protocol

**version**  
9.1

**seed**  
12027

**chunk**  
180000

**stress_limit**  
50000

**verify_nodes**  
180000

**legacy_steps**  
4000000

**replicates**  
9

**warmups**  
2

**bootstrap**  
3000

**brute_limit**  
18000

**order**  
natural fixed

**objective**  
W,S,arcs,selected word indices

**exposure**  
All 33 energy cases are prior exposures. Their cohort names belong to the V8 replay. Only n=15..17 extend the supplied deletion run.

**decision**  
Secondary V8 replication only. Any exact extension G>U establishes existence. All eligible complete without a gap means none on this grid. Otherwise inconclusive.

**limits**  
Single CPU worker. Stress: first 50000 combinations. No replacement. Each external timing call at most 3600 s.

**statistics**  
Fixed grid, exact rational counts, descriptive paired medians. Paired bootstrap by trial, conditional on this host. No hypothesis tests on timings.

**historical_input_hash**  
dfb8b8f1e2840560c7fc2286cad989e801281a208715085592abcd8f3815820b

**graph**  
{'full': [17, 7, 8, 6], 'smoke': [6, 5, 5, 4], 'axes': ['extension max', 'cube max', 'local max', 'order max'], 'products': [3, 4, 5, 6], 'paired': 12, 'warmups': 2, 'conditioned': [[4, 6], [5, 7]]}

**primary**  
Zero mismatches for the finite ordered graph checks A-D. A mismatch challenges its named claim. SMOKE never decides.

**secondary**  
Condition on pooled amplitude counts at T=7. Use all strata. Report position differences. Product examples and timings are descriptive only.

See protocol.json for exact lists and screen.csv for all candidates. Theoretical checks and controls are separate. Read DESIGN.md before running.
