# Extended S-box metrics and reproducible EDA

Run from the repository root:
```sh
python -m pip install -r requirements-metrics.txt
python -m unittest discover -s tests -v
python scripts/evaluate_all_sboxes.py
jupyter notebook eda_extended_metrics.ipynb
```
For a fast reference-only run use --references-only; --no-markov skips Markov diagnostics. The default evaluates all stored optimizer best solutions, classical/selected/legacy tables, APN arrays and literature catalogs. Input tables and historical notebooks/results are unchanged. CSV rows retain source, record and SHA-256 table ID; duplicate tables are computed once but retain separate provenance. The EDA reads results/extended/metrics.csv and errors.csv. Blank values indicate unavailable/not applicable, not zero. The manifest describes run scope and error count.

## Definitions
- DDT counts over all x; DU excludes input difference zero, includes output zero. Max differential probability = DU/2^n. Differential entropy uses each normalized DDT row.
- Walsh W(a,b) uses all input masks a and nonzero output masks b; NL = (2^n - max |W|)/2, including rectangular/unbalanced tables. Max absolute correlation = max |W|/2^n. Linear probability is the optimal sign approximation. Linear/differential branch numbers are minimum combined Hamming weights on nonzero Walsh/differential entries (nonzero output mask for Walsh, nonzero input difference for DDT). For permutations these are the usual definitions.
- Algebraic degrees use Boolean Möbius transform across all nonzero components. Autocorrelation is max absolute nontrivial derivative component sum. SAC reports mean and absolute deviation from 1/2; BIC reports maximum absolute Pearson correlation of avalanche bits over defined pairs only. Constant avalanche variables are excluded and count of defined pairs reported.
- BCT uses inverse permutation and exact integer counts. BU excludes row and column zero. AES check: NL=112, DU=4, BU=6, degree=7. Fixed/opposite-fixed points for square maps, cycle metrics for permutations only.
- DES S1 is stored as a 4x16 matrix; the evaluator explicitly uses outer input bits as row and inner four as column.
- FIDES_6 file contains duplicate 0x1c and is not a permutation as stored. No replacement is inferred; BCT and nonzero Markov diagnostics are not applicable. Other malformed records are logged.

## Markov convergence
For a square permutation only, P = DDT[1:,1:]/2^n, on nonzero differences. The omitted zero state is absorbing in the full differential chain; uniformity on all differences does not imply mixing from zero. P is doubly stochastic, so the uniform distribution u is stationary. This is a homogeneous repeated-S-box differential model, not a proof of full cipher security.
- Irreducibility checks reachability in both directions; period via gcd of graph level differences on edges; convergence from all states iff irreducible and aperiodic.
- Report stationarity residual, reversibility, spectral radius of P-J (SLEM), absolute spectral gap, largest singular value of P-J (L2 contraction), and Dobrushin coefficient (worst pair of rows in TV). Eigenvalue gap alone is not a general finite-time bound for nonreversible chains.
- Worst initial-state TV, maximum transition probability, L2, KL divergence (bits), chi-square and separation at rounds 1,2,3,4,5,8,16,32. Uniform baseline max probability is 1/(2^n-1).
- Exact numerical threshold search using monotonic TV for eps=.25,.01,.0001, up to 256 steps by default. A blank mixing time with status censored means not reached within budget, nonergodic means no mixing, not_applicable means no valid kernel. Compare by dimension; report censored observations separately.
- Historical Markov routines are retained for compatibility; use the new convergence module for rigorous comparisons. The EDA does not equate faster mixing with stronger overall cryptography.

References: Cid et al., Boomerang Connectivity Table: A New Cryptanalysis Tool (EUROCRYPT 2018); https://eprint.iacr.org/2019/146 (BCT revisited); Levin and Peres, Markov Chains and Mixing Times, 2nd ed. https://doi.org/10.1090/mbk/107.
