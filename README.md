[![AUXESIS — Rediscovering Superintelligence from Biology.](auxesis.jpg)](https://auxesis.feint.cc/)

**Miles Shelley · [FEINT Research](https://feint.cc/)** &nbsp; · &nbsp; [Read the papers](https://auxesis.feint.cc/#papers) &nbsp; · &nbsp; [Download the dossier](https://auxesis.feint.cc/auxesis-research.zip) &nbsp; · &nbsp; [Cite](CITATION.cff)

A tissue that heals once may fail to heal a second time. To find out whether it has recovered the ability to repair itself, we would have to observe its response to another injury. [The first paper](papers/capacity/paper.pdf) asks what has to survive the replacement of the tissue’s original cells for that second repair to succeed.

[The sixth paper](research/paper-vi/paper.pdf) asks whether a temporary change in metabolism could leave a person better able to learn weeks later. There is a simple way to rule out one explanation for an improvement: **wait until those weeks have elapsed before inventing the lesson**. The participant could then have benefited from the earlier experience without having had any opportunity to practise or remember the answer. [The proposed human study](PROGRAMME.md#a-biological-prediction-that-could-fail) measures which clues people choose to inspect when they first put the lesson to use.

The examples below let you change two things usually held fixed in a test: who chooses the question, and who gathers the evidence.

* [Give the first column of a grid, or give any column.](https://hyper-stition.github.io/auxesis-lab/#theorem) The reader who wins 75% to 50% under the first instruction loses 75% to 100% under the second. You can see exactly which digits each reader knows.
* [Give the same model the same bug report, but change the files it can read.](https://hyper-stition.github.io/auxesis-lab/#replay) Claude Sonnet fixed 58 of 100 bugs with the material Haiku collected and 77 with the material Sol collected. [Compare the two patches for one bug](https://hyper-stition.github.io/auxesis-lab/#replay/sympy__sympy-15017/OS/HS) or [run the comparison with your own models](HARNESS.md).

[Biological sources and open problems](PROGRAMME.md) · [Run the calculations locally](#reproduce-the-calculation) · [Software repair results](#replay-the-experiment)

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

**`demo.py`** works through every possible grid in [the first example](https://hyper-stition.github.io/auxesis-lab/#theorem). Each row and column contains zero or two ones, so a row beginning `1 0` must end in `1`. One reader sees a random row, the other a random column. On half the rounds the row reader also gets to see the entire grid.

| What the examiner asks for | Row reader, with the extra look | Column reader |
|---|---:|---:|
| Give all three digits of **the first** column | 75% | 50% |
| Name **any** column and give all three digits | 75% | 100% |

The row reader knows one digit of every column. Whichever column they pick, two equally likely ways of filling it in remain. They get half of those guesses right, plus every round on which they see the whole grid. The column reader knows one column in full. On the first test that happens to be the required column one time in three; otherwise the reader must guess among four possible columns. On the second test the reader can always report the column they saw.

Could the examiner restore the column reader’s advantage by asking a particularly clever yes-or-no question? There are only 16 legal grids, so we can try every way of dividing them into a “yes” set and a “no” set. The row reader does better on **all 65,534** divisions with at least one grid on each side.

[Section 8 of Paper VI](research/paper-vi/paper.pdf) proves a stronger result for a different family of examples. One reader can be more likely to answer correctly on every fixed question with a unique answer, even when there are more than two possible answers. Yet the other reader can win by nearly 100 percentage points when allowed to choose which question to answer. Both readers use the best possible rule for their observations, all hidden states are equally likely, and only exact answers score.

**`auxesis.py`** reads the saved test results for 900 proposed patches and reconstructs the table below. It runs neither the models nor their code.

## Replay the experiment

[Inspect a single bug](https://hyper-stition.github.io/auxesis-lab/#replay/sympy__sympy-15017/OS/HS) · [All 900 trials](https://hyper-stition.github.io/auxesis-lab/#replay) · [Methods and data](data/README.md)

In [SymPy issue 15017](https://hyper-stition.github.io/auxesis-lab/#replay/sympy__sympy-15017/OS/HS), `len(sympy.Array(3))` returned zero even though iterating over the array produced one item. Haiku sent Sonnet the 31 lines around `__len__`. Sonnet added a special case there to return one. The patch applied, but a test of array construction still failed.

Sol also retrieved the code that **calculated the length when the array was created**. This time Sonnet changed that calculation in both the dense and sparse array implementations. All four selected tests passed. The two attempts had the same bug report and the same model writing the fix.

This was one of 100 selected SWE-bench Verified bugs. On each bug, three models could each take up to eight actions to search the repository, read files or run tests. We saved the lines read and the test output, then discarded the model’s commentary. Each of the three models got a fresh attempt to write a patch from each of the three records, with no further access to the repository.

**Patches passing the selected regression and control tests, out of 100.**

| Searched the repository ↓ / Wrote the patch → | Claude Haiku 5.5 | Claude Sonnet 5.5 | GPT-6.2 Sol |
|---|---:|---:|---:|
| Claude Haiku 5.5 | 58 | 58 | 69 |
| Claude Sonnet 5.5 | 66 | 72 | 81 |
| GPT-6.2 Sol | 71 | 77 | 77 |

With Sonnet writing both patches, switching from Haiku’s evidence to Sol’s turned 20 failures into successes and one success into a failure. The paired difference was **+19 percentage points** (95% CI +10.5 to +27.2; Holm-adjusted *p* = 0.00046). In eleven of those twenty wins, the losing patch applied and failed a regression. In nine, it never applied. The difference therefore includes the writer’s ability to reproduce the exact text of an edit.

A provider quota interrupted work on 38 bugs in the [original run](data/PRIMARY.md). The [completed analysis](data/RECOVERY.md) retained 713 of the original 900 attempts and filled the gaps, rerunning writers when the material they received changed. The two reports therefore share most of their data. We used a subset of tests that ran on Windows, so these scores cannot be compared directly with the official SWE-bench leaderboard.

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
