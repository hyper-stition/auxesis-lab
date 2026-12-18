# Stationary Shielding, Exact Reduction, and Regeneration in Finite Markov Systems

Miles Shelley — FEINT Research

`paper.pdf` is the two-column research article. `supplement.pdf` gives additional proofs and examples, including conditioning at stopping times, controlled filtering, and full-trajectory estimates for a nonreversible hidden chain. The editable XeLaTeX sources accompany both PDFs.

## Exact checks and figure

Requires Python 3, NumPy, SymPy and Matplotlib. From this directory:

```sh
python -m pip install numpy sympy matplotlib
python check.py
python figure.py
```

`check.py` checks the directed three-cycle profile example, the boundary diagonal, the asymmetric rate criterion against direct four-state stationarity, the binary filtering energy identity and the critical resource law's fourth-power tail with exact arithmetic. `figure.py` plots the stationary autocorrelation and the two critical-budget upper bounds in `recovery-curves.pdf`.

## Build

The dossier includes the shared style two directories above this paper. With XeLaTeX and Times New Roman available:

```sh
mkdir -p build
for name in paper supplement; do
  xelatex --disable-installer -interaction=nonstopmode -halt-on-error -output-directory=build "$name.tex"
  xelatex --disable-installer -interaction=nonstopmode -halt-on-error -output-directory=build "$name.tex"
  cp "build/$name.pdf" "$name.pdf"
done
```
