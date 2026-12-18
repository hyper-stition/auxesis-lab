[![AUXESIS — When incomplete information suffices for decision, control, and learning.](auxesis.jpg)](https://auxesis.feint.cc/)

AUXESIS studies how living systems acquire new abilities while retaining the ones they already have. One question is how a learner comes to recognise where to look for information in an unfamiliar task.

This repository contains [six papers](#papers), the [Withdrawal Test](experiments/self_repair_demo/README.md), the data from a study of 100 software bugs, and [Python code for testing AI models](HARNESS.md). In the [AUXESIS Lab](https://auxesis.feint.cc/lab/), you can [try the grid from Paper VI](https://auxesis.feint.cc/lab/#theorem) or [inspect the code, proposed fixes and test results from all 900 attempts](https://auxesis.feint.cc/lab/#replay). The [calculations run offline](#reproduce-the-calculation).

## Results in brief

[Interactive example](https://auxesis.feint.cc/#benchmark-blindness) · Paper VI ([online](https://auxesis.feint.cc/papers/auxesis/paper.pdf) · [in this repo](research/paper-vi/paper.pdf)) · [Withdrawal Test](experiments/self_repair_demo/README.md) · [AUXESIS Lab](https://auxesis.feint.cc/lab/)

In Paper VI §5, two rank-eight information structures supply eight bits each and tie on every prescribed linear exam under optimal exact scoring. When the investigator may choose which linear list to complete after seeing the evidence, the scores on the specified menu are 100% and 1.5625%, a ratio of 64 to 1.

In §8 the structure that scores lower on that menu also receives a complete observation with independent probability *h* = 1/8 on each trial. Under the uniform prior and optimal exact scoring, it then strictly outperforms its rival on every nonconstant deterministic finite label. On the rival’s choice menu it scores 71/512 against 1, a ratio of about 7 to 1 in favour of the rival.

In the [coding replay](#ai-coding-experiment), with Claude Sonnet 5.5 writing the patches, 77 of 100 passed using GPT-6.2 Sol’s search evidence, compared with 58 using Claude Haiku 5.5’s (+19 percentage points; Holm-adjusted *p* = 0.00046). With Sol searching and Haiku writing, 71 passed, compared with 58 when Haiku searched and Sonnet wrote (+13 percentage points). The latter comparison changes both roles and is descriptive.

The [Withdrawal Test](experiments/self_repair_demo/README.md) compares diagnostic policies that share a fixed reading budget. The checked-in numbers come from scripted policies run over 256 paired worlds. After the host stops supplying corrections and the response of one instrument reverses, the adaptive self-calibrating policy scores 81.38%, compared with 50.06% for the policy that retains the last host correction. During the calibrated phase the self-calibrating policy scores 82.20%, 4.55 percentage points below the host-corrected policy. The control that starts refitting when signalled at withdrawal matches the adaptive policy in the final phase (+0.16 pp; paired 95% CI [−0.05, +0.38] pp). Live API execution is wired in [`live.py`](experiments/self_repair_demo/live.py); no live results are included.

```sh
python experiments/self_repair_demo/run_demo.py
```

With NumPy installed, the command runs offline and writes the results. It also writes the chart if Matplotlib is installed.

[![Withdrawal Test results: when instrument A drifts, accuracy drops for the fixed-calibration policy. After host updates stop and instrument B’s response reverses, accuracy for the fixed-calibration and host-corrected policies is near 50%, while the self-calibrating policy returns to about 81%.](experiments/self_repair_demo/results/withdrawal_curve.png)](experiments/self_repair_demo/README.md)

*Diagnostic accuracy by episode across 256 paired worlds. The line labels correspond to the policy identifiers in the [Withdrawal Test README](experiments/self_repair_demo/README.md#one-world-three-agents).*

## AI coding experiment

[One SymPy case](https://auxesis.feint.cc/lab/#replay/sympy__sympy-15017/OS/HS) concerned a one-element array for which `len()` returned zero. With Haiku’s search, Sonnet added a special case to the function that returned the length, passing three of four tests. Sol’s search also found the code that calculated the length at creation. The patch that changed this calculation passed all four tests.

### Replay the experiment

For each bug we asked three models to search the repository independently. We saved the lines of code each model read and any test output, then gave those materials and the bug report to each of the three models in turn. Each started a fresh session and had one attempt to write a patch, with no further access to the repository.

That gave us nine attempts per bug. Each number below is the **number of patches that applied and passed all selected tests out of 100**. Read down a column to keep the model writing the patch the same. Read across a row to give different models exactly the same information.

| Searched the codebase | Haiku wrote the patch | Sonnet wrote the patch | Sol wrote the patch |
|---|---:|---:|---:|
| Haiku | 58 | **58** | 69 |
| Sonnet | 66 | **72** | 81 |
| Sol | 71 | **77** | 77 |

With Haiku’s search held fixed, the Haiku and Sonnet writers each produced 58 passing patches out of 100. Requiring exact formatting for both search commands and patches (`strict_both`) reduced Sonnet’s self-replay from 72% to 5% and the Sonnet-search, Sol-writer pairing from 81% to 10%. Sol’s self-replay remained at 77%. These figures rescore the same attempts under a stricter rule.

[Inspect all 900 attempts](https://auxesis.feint.cc/lab/#replay) · [Download the data](data/cases.json) · [Test your own models](HARNESS.md)

<details>
<summary>Which bugs account for the 19 extra passes?</summary>

With Sonnet writing the patch, 57 bugs passed both ways and 22 failed both ways. On 20 bugs only the attempt using Sol’s search passed. On one bug only the attempt using Haiku’s search passed. The difference was 19 percentage points (paired 95% confidence interval: 10.5 to 27.2; Holm-adjusted *p* = 0.00046).

Of those 20 gains, 11 involved a patch that applied but failed a test with Haiku’s input. The other nine attempts with Haiku’s input failed before testing: the proposed edit could not be applied. The comparison includes the ability to reproduce source text exactly.

We selected 100 [SWE-bench Verified issues](data/README.md) from five Python projects and used a subset of tests that ran on Windows. A provider quota interrupted the [original run](data/PRIMARY.md) on 38 bugs. The [completed analysis](data/RECOVERY.md) kept 713 of the original 900 attempts and filled the gaps, repeating a completed attempt only if its input changed.

We use Verified to test the Replay Matrix method; [OpenAI’s February 2026 audit](https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/) found flawed tests and evidence of training contamination, so these scores should not be read as a frontier ranking. None of the 629 passing patches (out of 900 attempts) edited a file absent from the writer’s evidence packet. That includes 16 passes whose packets missed at least one file from the original fix, and it does not rule out memorisation.

</details>

## Grid experiment

We assigned the models every bug. If they could inspect a project first and **choose which bug to fix**, would we still prefer the same model? The coding results above leave that question open.

[Try the grid experiment](https://auxesis.feint.cc/lab/#theorem). You get one point for reporting all three digits in one column of a hidden grid. We show you a randomly selected column. If you can choose which column to report, you can always score by naming the one you saw. If we ask for column 1, you may have to guess.

An alternative instrument reveals the whole grid with probability 1/2 and otherwise reveals a random row. Its success probability is 75% for either report rule. The column instrument scores 50% on an assigned column and 100% when the column is chosen after observation.

[Paper VI, §8](research/paper-vi/paper.pdf) proves a stronger result. In a larger example, one way of gathering information gives better odds on every question with a single correct answer that varies from case to case. When you may choose which question to answer, the other way has the advantage on its own menu. The advantage approaches 100 percentage points in the limiting family of examples. The comparison assumes equally likely cases, optimal guesses and credit only for exact answers.

## Reproduce the calculation

Python 3.10 or later. After cloning, both commands run offline with no packages to install.

```sh
git clone https://github.com/hyper-stition/auxesis-lab.git
cd auxesis-lab
python auxesis.py
python demo.py
```

- `auxesis.py` checks the 900 saved test results and recalculates the table and 18 single-role switches. The [full report](data/RECOVERY.md) adjusts for 22 tests using Holm’s method. The script uses recorded outcomes without calling a model or running generated code.
- `demo.py` calculates the best possible scores on all 16 grids and checks all 65,534 yes-or-no questions whose answers vary across those grids.

### Use your own models

The [integration guide](HARNESS.md) covers Python functions, command-line programs and OpenAI-compatible chat endpoints. You can reuse the searches from the coding experiment to compare new models without paying to search the repositories again.

```sh
python example.py
python auxesis.py export --id sympy__sympy-15017 --file prompts.jsonl
python -m unittest -v
```

`example.py` runs the grid task with two local solvers. The export command saves the three inputs for the SymPy bug. Give your model the [writing instructions](data/writer.txt) and only the `prompt` field of each record. Keep the model names and outcomes out of its input.

## Papers

The biological question behind the series is whether a temporary change in a person’s metabolism could have a lasting effect on how they learn. [The proposed study](PROGRAMME.md#a-biological-prediction-that-could-fail) introduces a new task four weeks later and records which clues participants choose before they receive any feedback.

| | Manuscript | Proofs and reproduction |
|---|---|---|
| 01 | [The Capacity to Return](papers/capacity/paper.pdf) | [Matched histories](papers/capacity/reproduce/README.md) |
| 02 | [Stationary Shielding, Exact Reduction, and Regeneration in Finite Markov Systems](papers/mathematics/paper.pdf) | [Supplement](papers/mathematics/supplement.pdf) · [Calculations](papers/mathematics/README.md) |
| 03 | [Conditional Value of Information in Finite Sequential Decision Problems](papers/evidence/paper.pdf) | [Finite experiments](papers/evidence/README.md) |
| 04 | [Finite-Sample Audit Threshold Calibration and the Safety of AI-Control Monitoring](papers/monitor/paper.pdf) | [Data and analysis](papers/monitor/README.md) |
| 05 | [Equivalence and Singularity of Markov-Modulated Poisson Processes under Scheduled and Event-Triggered Observation](papers/observation/paper.pdf) | [Numerical checks](papers/observation/README.md) |
| 06 | [From Return to Auxesis: How a living system acquires the means of learning again](research/paper-vi/paper.pdf) | [Guide](research/paper-vi/PAPER.md) · [Proofs](research/paper-vi/PHASE2.md) · [Prior work](research/paper-vi/NOVELTY.md) |

[Research background and open problems](PROGRAMME.md) · [Read the series online](https://auxesis.feint.cc/#papers) · [Download all six papers and supporting files](https://auxesis.feint.cc/auxesis-research.zip)

<details>
<summary>Run the mathematical checks for Paper VI</summary>

These checks include seven independent optimisation comparisons. They require NumPy and SciPy.

```sh
python -m pip install numpy scipy
python research/paper-vi/check.py
python research/paper-vi/check_phase2.py
```

</details>

[Miles Shelley](mailto:miles@feint.cc) · [FEINT Research](https://feint.cc/) · [Citation](CITATION.cff) · [Source notices](data/README.md#sources-and-rights)
