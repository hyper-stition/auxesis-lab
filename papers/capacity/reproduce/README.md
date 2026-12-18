# Reproduce the matched-history figure

From the directory containing `paper.tex`, run:

```sh
python reproduce/matched_history.py --figure matched_history.pdf
```

Requires Python 3 with NumPy, SciPy and Matplotlib. Omit `--figure` for numerical results alone. The script computes the two input schedules, checks their equal totals and matching readouts, compares the traces with an independently integrated feedback system and a parallel-mode realization, and checks the peak against scalar optimization. The model is dimensionless and uses no biological data. The reported calculation was run on 8 December 2026.
