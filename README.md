# AUXESIS

**The capacity to acquire capacities** &nbsp; · &nbsp; Miles Shelley / FEINT Research

[**Try the theorem**](https://hyper-stition.github.io/auxesis-lab/#theorem) &nbsp; · &nbsp; [**Explore 900 replays**](https://hyper-stition.github.io/auxesis-lab/#replay) &nbsp; · &nbsp; [**Run your own models**](HARNESS.md) &nbsp; · &nbsp; [**Read Paper VI**](research/paper-vi/paper.pdf)

Suppose you can hire one of two investigators. For **every question with a unique correct answer** you might put to them, A has the better chance of being right. But you have a list of unsolved problems, and you will pay for a verifiable solution to *any one*. You should hire B. The cost of choosing A can approach the entire fee.

[![Two observation records on the same parity grid. The row observer can certify a row; the column observer can certify a column. Open the interactive demonstration.](board.svg)](https://hyper-stition.github.io/auxesis-lab/#theorem)

## Reproduce the reversal in under a minute

```sh
git clone https://github.com/hyper-stition/auxesis-lab.git
cd auxesis-lab
python demo.py
python auxesis.py
```

Python 3.10+, standard library only. No API key, GPU, Docker or model calls. [Download ZIP](https://github.com/hyper-stition/auxesis-lab/archive/refs/heads/main.zip) if you don’t use Git.

`demo.py` enumerates all 16 boards and every nonconstant yes-or-no question about them. Give the row observer the entire board on half the trials. It now wins **65,534 out of 65,534** fixed binary comparisons. Ask for any complete column and it loses **75% to 100%**.

`auxesis.py` reconstructs the nine pass counts from the archived per-test outcomes, then checks all 18 paired investigator and writer switches. It reads recorded results; it does not run generated code.

### Beyond the board

In the larger construction, two instruments each convey eight bits and tie on every fixed linear exact-answer list. Give the investigator a choice among 65,536 lists, and the scores become **100% and 1.5625%**. The verifier needs three bytes: two to name the target and one for its completion.

The stronger result in [Paper VI, §8](research/paper-vi/paper.pdf) allows *all* nonconstant deterministic finite labels, including nonlinear ones. Under a uniform prior, Bayes-optimal decoding and exact scoring, an information advantage tending to zero bits can secure universal single-answer dominance while the loss on a multiple-valid-answer task tends to one. The verification rule is public before either investigator starts.

[Proofs and counterexamples](research/paper-vi/PHASE2.md) · [Priority and limits](research/paper-vi/NOVELTY.md) · [Numerical checks](research/paper-vi/check_phase2.py)

## Replay the experiment

What if the score we call “coding ability” depends on who went looking for the evidence? On 100 selected [SWE-bench Verified](https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified) bugs, each investigator had at most eight read-only actions. We removed the investigator’s commentary, preserved the source spans and test traces, and gave the same record to three fresh writers. Each had one patch attempt.

**Rows acquire evidence. Columns write patches.** Each entry is a count out of 100. [Open the interactive matrix](https://hyper-stition.github.io/auxesis-lab/#replay).

| Evidence ↓ / writer → | Haiku 5.5 | Sonnet 5.5 | GPT-6.2 Sol |
|---|---:|---:|---:|
| Haiku 5.5 | 58 | 58 | 69 |
| Sonnet 5.5 | 66 | 72 | **81** |
| GPT-6.2 Sol | 71 | **77** | 77 |

**Hold Sonnet fixed as writer.** Switching the evidence from Haiku to Sol produced 20 wins, one loss and 79 ties: **+19 percentage points**, paired 95% CI +10.5 to +27.2, Holm-adjusted *p* = 0.00046. In eleven of the twenty wins the other patch applied and failed a regression. In nine it never applied. [Inspect one such paired trial](https://hyper-stition.github.io/auxesis-lab/#replay/sympy__sympy-15017/OS/HS).

**Hold Sonnet fixed as investigator.** Switching the writer from Haiku to Sol gained 15 points (16 wins, one loss; adjusted *p* = 0.00577). The highest-scoring pair did not establish an advantage over Sol self-replay. No pair showed a rank inversion across roles.

> **Which run?** These are the [post-outage recovery results](data/RECOVERY.md). A provider quota outage affected 38 bugs in the [original run](data/PRIMARY.md). The recovery retained 713 entire cells; new calls were limited to missing answers and writers whose inputs changed. This is one sample, not two replications. The native test subset is not the official SWE-bench leaderboard protocol. The coding study measures evidence dependence; it does not empirically prove the theorem.

[Case data](data/cases.json) · [All comparisons](data/recovery.json) · [Protocol, selection and licensing](data/README.md) · [Python API / JSONL / CLI / HTTP](HARNESS.md)

## The six papers

The biological question is older than the benchmark. Can a temporary change leave an organism better able to learn a lesson that has not yet been invented? [Follow the intellectual genealogy, proposed experiments and open problems](PROGRAMME.md).

| | Paper | Starting question |
|---|---|---|
| I | [The Capacity to Return](papers/capacity/paper.pdf) | What survives material renewal? |
| II | [Stationary Shielding and Regeneration](papers/mathematics/paper.pdf) · [Proofs](papers/mathematics/supplement.pdf) | When does a restored appearance conceal a different future? |
| III | [Conditional Value of Information](papers/evidence/paper.pdf) | Which evidence changes what to observe next? |
| IV | [Audit Threshold Calibration](papers/monitor/paper.pdf) | What does a held-out audit budget guarantee? |
| V | [Scheduled and Event-Triggered Observation](papers/observation/paper.pdf) | What is the value of choosing when to look? |
| VI | [From Return to Auxesis](research/paper-vi/paper.pdf) · [Reader’s guide](research/paper-vi/PAPER.md) | Can a learner gain a new way to investigate without losing an old one? |

## Further checks

```sh
python -m unittest -v
python example.py
# Optional full numerical companions to Paper VI
python -m pip install numpy scipy
python research/paper-vi/check.py
python research/paper-vi/check_phase2.py
```

The mathematical proofs are in the manuscripts. The programs check finite instances, bounds and numerical optimisations; they are not formal proof-assistant certificates. To cite the research, see [CITATION.cff](CITATION.cff). [FEINT Research](https://feint.cc/) · [Reading room](https://auxesis.feint.cc/)
