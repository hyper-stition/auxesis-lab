[![AUXESIS — Rediscovering Superintelligence from Biology.](auxesis.jpg)](https://auxesis.feint.cc/)

**Miles Shelley · [FEINT Research](https://feint.cc/)** &nbsp; · &nbsp; [Read the papers](https://auxesis.feint.cc/#papers) &nbsp; · &nbsp; [Download the dossier](https://auxesis.feint.cc/auxesis-research.zip) &nbsp; · &nbsp; [Cite](CITATION.cff)

A tissue can recover from an injury and lose the capacity to recover from the next one. How would we recognise the converse: an organism that appears to have returned to its former condition, yet has acquired a capacity it never had?

In a [study of imprinting](https://www.nature.com/articles/ncomms2088#Fig7), chicks given a thyroid hormone on day four could learn a preference on day eight. Giving the hormone just before training on day eight failed. Throughout the intervening four days the birds had been kept in darkness. Whatever the earlier treatment had done for them, it could hardly have improved their memory of an object they had yet to see.

[Paper VI](research/paper-vi/paper.pdf) takes that interval seriously. In the proposed human experiment, even the content of the lesson is determined *after* the physiological episode has passed. The mathematical problem is to detect a change in what the learner can find out when the choice of what to investigate is left to the learner.

[Biological sources, proposed experiments and open problems](PROGRAMME.md) · [Interactive calculation](https://hyper-stition.github.io/auxesis-lab/#theorem) · [Replay Matrix](https://hyper-stition.github.io/auxesis-lab/#replay) · [Use another harness](HARNESS.md)

## Papers

| | Manuscript | Proofs and reproduction |
|---|---|---|
| 01 | [The Capacity to Return](papers/capacity/paper.pdf) | [Matched histories](papers/capacity/reproduce/README.md) |
| 02 | [Stationary Shielding, Exact Reduction, and Regeneration in Finite Markov Systems](papers/mathematics/paper.pdf) | [Supplement](papers/mathematics/supplement.pdf) · [Calculations](papers/mathematics/README.md) |
| 03 | [Conditional Value of Information in Finite Sequential Decision Problems](papers/evidence/paper.pdf) | [Finite experiments](papers/evidence/README.md) |
| 04 | [Finite-Sample Audit Threshold Calibration and the Safety of AI-Control Monitoring](papers/monitor/paper.pdf) | [Data and analysis](papers/monitor/README.md) |
| 05 | [Equivalence and Singularity of Markov-Modulated Poisson Processes under Scheduled and Event-Triggered Observation](papers/observation/paper.pdf) | [Numerical checks](papers/observation/README.md) |
| 06 | [From Return to Auxesis: How a living system acquires the means of learning again](research/paper-vi/paper.pdf) | [Guide](research/paper-vi/PAPER.md) · [Proofs](research/paper-vi/PHASE2.md) · [Prior work](research/paper-vi/NOVELTY.md) |

## Reproduce the calculation

Python 3.10 or later. Both commands run offline with the standard library.

```sh
git clone https://github.com/hyper-stition/auxesis-lab.git
cd auxesis-lab
python demo.py
python auxesis.py
```

**[The board](https://hyper-stition.github.io/auxesis-lab/#theorem).** Every row and column of a three-by-three grid contains an even number of ones. A reads two cells in a random row, B two in a random column. Their optimal exact scores agree on all 67 fixed linear target spaces. Now let A see the entire board on half the trials. For each of the 65,534 nonconstant yes-or-no questions about the grid, A is strictly more likely to be right. Ask instead for *any complete column*, and B wins 100% to 75%. [The program](demo.py) enumerates every question on all 16 boards.

**[The general result](research/paper-vi/paper.pdf#page=1).** Section 8 constructs a family in which A wins on every nonconstant deterministic single-answer test, including nonlinear tests with any finite number of labels. Under a uniform prior, optimal decoding and exact scoring, A’s advantage in information tends to zero bits while B’s advantage on a verifiable choice of questions tends to one. At equal information, the eight-bit example gives 100% against 1.5625% on a choice of 65,536 lists. Two bytes identify the list; a third supplies the answer.

## Replay the experiment

[Inspect a single bug](https://hyper-stition.github.io/auxesis-lab/#replay/sympy__sympy-15017/OS/HS) · [All 900 trials](https://hyper-stition.github.io/auxesis-lab/#replay) · [Methods and data](data/README.md)

The usual way to compare two readers is to give them the same text. In software repair that precaution removes a large part of the work: deciding what to read. On 100 selected SWE-bench Verified tasks, each investigator had eight read-only actions. We retained the source spans and test output, removed the investigator’s commentary, and gave each record to a fresh instance of every writer. Each writer could submit one patch.

**Patches passing the selected regression and control tests, out of 100.**

| Investigator ↓ / Writer → | Claude Haiku 5.5 | Claude Sonnet 5.5 | GPT-6.2 Sol |
|---|---:|---:|---:|
| Claude Haiku 5.5 | 58 | 58 | 69 |
| Claude Sonnet 5.5 | 66 | 72 | 81 |
| GPT-6.2 Sol | 71 | 77 | 77 |

With Sonnet writing both patches, switching from Haiku’s evidence to Sol’s turned 20 failures into successes and one success into a failure. The paired difference was **+19 percentage points** (95% CI +10.5 to +27.2; Holm-adjusted *p* = 0.00046). In eleven of those twenty wins, the losing patch applied and failed a regression. In nine, it never applied. The difference therefore includes the writer’s ability to reproduce the exact text of an edit.

These are the [recovery results](data/RECOVERY.md). A quota interruption affected 38 bugs in the [original run](data/PRIMARY.md). The recovery reused 713 of the 900 cells; the two tables share observations. The Windows-native test subset differs from official SWE-bench grading. `python auxesis.py` reconstructs the table and 18 paired comparisons from the archived outcomes without executing generated patches.

## Use your own models

[The replay interface](HARNESS.md) accepts Python callbacks, a command reading standard input, or a chat-completions endpoint. Investigators, writers and the grader can come from different harnesses. The small [worked example](example.py) runs locally. To test a writer on an archived issue, pass only the exported `prompt` and the common [writer instruction](data/writer.txt); the investigator label is for the scorer.

```sh
python example.py
python auxesis.py export --id sympy__sympy-15017 --file prompts.jsonl
python -m unittest -v
```

For the numerical companions to Paper VI, including the seven independent optimisation comparisons:

```sh
python -m pip install numpy scipy
python research/paper-vi/check.py
python research/paper-vi/check_phase2.py
```

[Source notices](data/README.md#sources-and-rights) · [Contact Miles Shelley](mailto:miles@feint.cc)
