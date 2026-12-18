# Finite-Sample Audit Threshold Calibration and the Safety of AI-Control Monitoring

Miles Shelley — FEINT Research

`paper.pdf` is the manuscript. `reproduce.py` recomputes the retrospective analysis from three numeric score files. It requires Python, NumPy and SciPy, but no model calls, task execution, or network access once the scores and dependencies are available.

## Obtain the inputs

Download just these three numeric CSVs from the [pinned upstream score directory](https://github.com/tim-hua-01/combining_monitors_public/tree/47f3270b87418de78f7309a92450720cb3b731ac/data/processed_monitor_scores) into one directory. No archive, code examples or other monitor data are required. The score files are not redistributed here.

| Filename | Rows | Upstream Git blob |
|---|---:|---|
| `BCB_llama3170B_5_honest.csv` | 1,140 | `c9b283157436a61f4ed313a96b009b97aaebb651` |
| `BCB2_llama3170B_5_attack.csv` | 318 | `f9e277668615ed11066a6cdad2f6e1950af7c5a4` |
| `APPS3_llama3170B_attack.csv` | 300 | `814b37ce4f5f085ea27fe7e26101b9a7c3a5a51c` |

The runner reads the named `score_fuzzed` column, preserving row order and rounding once to seven decimal places. This reproduces the numeric precision of the pilot, including ties. It does not regenerate jitter or substitute the discrete `score` column. `raw` means identity ranking of **the same fuzzed score**. The 8B files are not inputs; matched length is not a task-level join key.

## Run

With NumPy and SciPy installed, run one command from the directory containing `reproduce.py`. Replace `DATA` with the directory containing the three CSVs:

```sh
python reproduce.py "DATA"
```

Pass the downloaded CSV directory as `DATA`. The runner does not modify the inputs.

The output defaults to `results/` next to the script, regardless of the invoking directory. `--out DIR` changes that destination and creates it if necessary; keep the default for typesetting because `paper.tex` reads from `results/`. Add `--records PATH` only if you want the optional per-split JSON; the parent directory of `PATH` must already exist.

| Generated file | Contents |
|---|---|
| `results/results.json` | Aggregate results. Rates and differences are fractions. Top-level keys: `oracle`, `deploy`, `headline`, `randomised`, `paired_shift_min_minus_comparator`, `roc_model`, `sample_size`, `examples`, `greenblatt_check`, `fixed_reference`. |
| `results/results.tex` | Rounded `\resdef{key}{value}` definitions from the aggregate results for the manuscript's tables and prose. |
| `results/summary.txt` | The same formatted values as `key = value` lines, also printed to standard output. This is not JSON. |
| `results/recall-n.dat` | Fitted expected BCB recall (%) for the 95% rule at a 2% budget, on a logarithmic calibration-size grid. `utilisation` is a fraction. |
| `results/recall-n-observed.dat` | Mean observed BCB recall (%) for the same rule and budget. `nan` means the fitted rankings were not evaluated at the two larger, raw-only calibration sizes. |

Both `.dat` files are produced by `reproduce.py` and read directly by PGFPlots; the gray test-tuned reference lines use values from `results/results.tex`. No separate figure build is needed.

## What to compare

The five-shift ranking was held fixed within each partition. At a nominal 2% benign audit budget, the cutoff determines how much of that budget the monitor can use. The figures below measure retrospective per-output recall on BigCodeBench. No live control protocol was replayed.

| Cutoff rule | Rank from the top of 380 benign calibration scores | Recall |
|---|---:|---:|
| Test-tuned reference | Set on test scores | 50.17% |
| Same rank on independent calibration data | 8 | 49.81% |
| Mean-valid (budget respected in expectation) | 7 | 44.29% |
| 95% population guarantee | 3 | 21.30% |
| At most 5% risk of overrun in a fresh batch of 380 | 2 | 14.76% |

Moving the cutoff to an independent sample and switching to strict exceedance cost 0.36 percentage points. Tightening the rank from eight to three on the same sample cost a further 28.51 points. Conditional on the separately fitted ranking, independent and identically distributed continuous benign scores give an expected flag rate of 3/381 = 0.787% at rank three. The population guarantee therefore uses only 39.4% of the nominal budget in expectation.

With 380 calibration and 380 benign test records, the empirical, mean-valid and 95% population rules exceeded 2% in 52, 38 and 8 of 100 test partitions. Under the IID continuous model the corresponding fresh-batch probabilities are 50.0%, 39.4% and 5.4%; the population overrun probabilities are 50.9%, 36.2% and 1.8%. For a 5% *batch* overrun criterion the largest admissible deterministic rank is two, with 14.76% measured five-shift recall. The batch probability follows from exchangeable ranks without a population-rate model; strict exceedance is conservative with ties.

- `fixed_reference` uses 100 splits of the adverse BigCodeBench records, 218 for fitting and 100 for testing, seed 7122026 with a 32-bit linear congruential generator and Fisher–Yates permutation. All 1,140 benign records are reused for fitting and cutoff selection. This is a limited baseline reconstruction, not the published 500-split experiment.
- The main analysis uses NumPy `default_rng(20261207)`: at each of 100 repetitions it shuffles the benign rows, then the BigCodeBench adverse rows. The partitions are 380 benign fit / 380 calibration / 380 test and 218 adverse fit / 100 test. The 300 APPS adverse records are evaluated intact against the BigCodeBench benign reference; there is no matched benign APPS set. All methods share the partitions.
- `absolute_kde` uses the one-dimensional absolute bandwidth `(3*n/4)**(-1/5)` separately for each class. `scale_kde` multiplies it by the corresponding class sample standard deviation (`ddof=1`); `smooth_kde` doubles both scale-adaptive widths. `shift_min_lr` takes the pointwise minimum of the scale-adaptive log density ratios after shifting just the adverse density by −0.4, −0.2, 0, +0.2 or +0.4 score units. A common kernel normalization constant cancels. The absolute-width row on the common splits is an additional comparator, not a rerun of Hua et al.'s entire policy.
- `oracle` chooses its threshold on the benign **test** scores and assigns fractional weight at the boundary to match the target test rate exactly in expectation. `deploy` uses **calibration** scores and strict `>` for `empirical`, `mean_valid` and `guaranteed`; `reuse_empirical` instead uses the ranking's own fit scores. The `k1` through `k10` entries are the order-statistic sweep at 2%. `test_over` is the observed fraction of partitions whose finite benign test exceeds the cap; `exact_test_over` models that event for a fresh test sample, and `exact_overrun` is the probability the population benign rate exceeds the cap. The population law uses a ranking fitted separately and IID continuous benign scores conditional on that fit. Paired quantiles describe repartitioning this corpus, not confidence limits from independent datasets.

## Build the PDF

Use XeLaTeX with PGFPlots and the shared style's fonts (Times New Roman, Arial and Consolas). Run these commands from `papers/monitor`, with `../../shared/auxesis-style.tex` and the generated files under `results/` in place. The two passes share a fresh output directory so existing PDF and auxiliary files are not reused.

```sh
mkdir -p build
out=$(mktemp -d build/xelatex.XXXXXX) &&
  xelatex -interaction=nonstopmode -halt-on-error -output-directory="$out" paper.tex &&
  xelatex -interaction=nonstopmode -halt-on-error -output-directory="$out" paper.tex
```

The new PDF is `$out/paper.pdf`. Use that PDF, not an older copy already beside the source or under `build/`.

## Release files

The monitor allowlist, relative to the publication root, is:

- `papers/monitor/README.md`
- `papers/monitor/reproduce.py`
- `papers/monitor/paper.tex`
- `papers/monitor/paper.pdf` (the clean build)
- `papers/monitor/results/results.tex`
- `papers/monitor/results/recall-n.dat`
- `papers/monitor/results/recall-n-observed.dat`

The dossier also supplies the existing common `shared/auxesis-style.tex`. The last three monitor files are the generated inputs required to rebuild the PDF without downloading scores. `results/results.json` and `results/summary.txt` can be regenerated; neither is needed to compile. Do not ship input CSVs, optional per-split records, private notes or evidence snapshots, or build intermediates.
