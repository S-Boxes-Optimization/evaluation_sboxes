# S-Box data layout

All stored S-Box datasets are under `data/`. The evaluation code is under `evaluation/`.

- `data/clasics/`: original classical and APN reference tables (spelling retained for compatibility).
- `data/{n}x{n}_sboxes/`: original run JSON files, including fitness histories. Their schema and contents are unchanged.
- `data/literature_sboxes/`: literature catalogs, bibliography and optional single-table exports.
- `data/selected_sboxes/{5x5,6x6}/`: four standalone historical project tables. Kept apart from run files to avoid mixing different schemas.
- `data/legacy/genetic1.json`: formerly `other papers/aes.json`; the internal name is genetic1, and its provenance is not verified.
- `data/legacy/markov_variants.txt`: historical Markov tables, formerly `evaluation/markov_chains/results.txt`.

The 17 duplicated JSON files formerly in the old data directory were identical to their classical counterparts (Git blob SHA equality). The four selected tables and two legacy files are moved without changing their bytes. The extra FIDES notebook is retained at the repository root as `fides_proof_legacy.ipynb`.

## Loading

```python
from evaluation.sbox import SBox
from evaluation.loader import load, resolve_path

aes = load("data/clasics/aes.json")
selected = load("data/selected_sboxes/5x5/nuestro 5.v1.json")
```

Paths beginning with `data/` resolve from the repository root even when the current working directory differs. Bare filenames may be resolved in the classical, selected or legacy directories if unambiguous. Use explicit paths for new code. Run JSONs and literature catalogs are separate schemas, not inputs to the single-table loader.

## Historical notebooks

- The obsolete unversioned 5x5 example in the Markov script now explicitly uses v1; the nonexistent v2 comment was removed.
- The historical ASCON notebook referred to an absent aggregate JSON. It now reads the recorded best solutions in the existing 5x5 run files. This is a different sample; the old saved outputs are preserved and are not evidence of a rerun.
- The two hard-coded FIDES example tables match historical entries 1 and 3 (zero-based among the 5x5 entries) and are now read from the legacy data file instead of being duplicated in notebook source.
- Both FIDES notebooks now use the current evaluation modules and the moved historical variant file in place of missing external modules. Their old outputs were preserved. Mixing time is calculated using the existing iterative routine in those historical cells; the equivalence of the former external implementation has not been established.
- No evaluation metric or objective function formula was changed. Notebook dependencies and execution still require a local environment; historical outputs were not regenerated.

## Verification

From the repository root, install the project's numerical dependencies and run:
```sh
python -m unittest discover -s tests -v
python scripts/validar_sboxes_literatura.py
```

Open the notebooks with a kernel whose working directory is the repository root. Full notebook execution (including optional plotting dependencies and long-running Markov computations) is not covered by the data-layout smoke tests.
