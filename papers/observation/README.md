# Equivalence and Singularity of Markov-Modulated Poisson Processes under Scheduled and Event-Triggered Observation

Miles Shelley — FEINT Research

`paper.pdf` is the article; `paper.tex` is its XeLaTeX source (build from this directory with two passes; it reads `../../shared/auxesis-style.tex`).

The first two theorems characterize equivalence versus singularity of the infinite observation record and the read budgets that permit detection on a train of shrinking pulses. The finite-horizon section asks a different question: with a stationary hidden sign, constant coupling, a fixed delivery delay and at most `m` noisy snapshots, how well can the two full-record laws be distinguished by the deadline? It bounds all predetermined schedules and compares event-only policies to an explicit Poisson mixture of binomial tests. Examples give both orderings; a hybrid can retain the triggered advantage while spending exactly `m` reads. The two channels share the same state. Independence of successive marks holds only in the reference experiment, with an explicit approximation error for the actual record.

`checks.py` reproduces the finite calculations and writes `results.json` beside itself with the execution date. It requires Python 3, NumPy and SciPy:

```
python checks.py
```

For another destination, run `python checks.py --output path/to/results.json` (the parent directory must exist). Under `finite_budget` the output gives the finite-horizon bounds, a sign-pair enumeration and a separate zero-/one-event joint-density calculation for the short-window example. The script also checks the single-read chi-squared divergence, paired-count signal, delayed marks, feasible read patterns under burst, plateau and real-valued budgets, design-uniform tail bound and greedy schedule bound. These are deterministic numerical sanity checks; the theorems rest on the written proofs. No market data or simulation is required.
