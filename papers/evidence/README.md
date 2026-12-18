# Conditional Value of Information in Finite Sequential Decision Problems

Miles Shelley — FEINT Research

The paper combines finite active-sensing examples with a four-state sequential-verification problem. Machine utility, nats and reserve-loss units are not interchangeable.

## Reproduce the paper's calculations

Requires Python 3.12 or later, NumPy and SciPy. From this directory:

```sh
python -m pip install numpy scipy
python reproduction/evidence.py --grid grid.csv > evidence-results.json
python reproduction/benchmark/census.py > census-results.json
```

The first command evaluates the complete 49-pair sequential cost grid, both heuristic tie conventions, all ten fixed bundles, and the audit reliability example. The second recomputes the benchmark's root-action census and the maintenance comparisons cited in the paper, rather than rerunning every historical policy experiment.

The benchmark implementation is included in `reproduction/benchmark/efe_bench/`. Its objective and planner checks (five tests; the historical model, command-line and evaluation tests are not included) can be run with:

```sh
python -m pip install pytest
cd reproduction/benchmark
python -m pytest tests -q
```

In the independent-label cases the label reading has positive information gain and zero downstream value. The reserve calculation includes an audit with zero standalone value and positive value after some count observations. The scripts assert the independent-label witness, the selected purchase states and reserve actions, the sign of unconditional versus conditional purchase, the 229-reading cutoff and that no heuristic beats the optimum; the audit's zero standalone value is printed (`audit_alone`, `audit_only_actions`) rather than asserted. Outputs are deterministic up to floating-point precision.

## Build

The dossier includes the shared style two directories above this paper. With XeLaTeX and Times New Roman available:

```sh
mkdir -p build
xelatex -interaction=nonstopmode -halt-on-error -output-directory=build paper.tex
xelatex -interaction=nonstopmode -halt-on-error -output-directory=build paper.tex
```

The historical benchmark is dated September 2026. The consolidated calculations and this research edition were checked on 9 December 2026. The historical implementation was recovered from a private repository at revision `8bfd136e99e8530f3c00dc5a92ad604076e3eeda` (an initial snapshot with a Git timestamp of 25 September 2026; not publicly fetchable). The shipped `efe_bench` modules and the two test modules are identical to that revision apart from line endings.
