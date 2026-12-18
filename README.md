[![AUXESIS: the science of systems that get better at getting better.](auxesis.jpg)](https://auxesis.feint.cc/)

Today's AI is **prosthetic**. It scales on fixed benchmarks, but pull out the human scaffolding or shift the environment and it cannot repair its own blind spots. Biology solved recursive intelligence long ago: activity physically remakes the machinery of learning. AUXESIS turns that principle into hard math ([Papers I–VI](#papers)) and causal evaluations for agents that acquire, repair and transfer their own investigative capabilities. Call that **auxetic**.

The first result is a no-go theorem about evaluators. An AI can match a rival on every prescribed exam and still lose 64-to-1 when it gets to choose the question (100% vs 1.5625%, Paper VI §5). Make it strictly better on every single exam question and it still loses 7-to-1 (71/512, about 13.9%, against 100%, Paper VI §8). An exam that averages over questions fixed in advance cannot see which answers are jointly available to the investigator.

So who actually gets better at investigating? That is what the **Withdrawal Test** is for. One simulated instrument world, three agents: Frozen, Prosthetic, Auxetic. An instrument drifts silently, then all human scaffolding is withdrawn and a failure nobody has seen before hits the other one. In the scripted reference run, Auxetic holds 81.38% after withdrawal while Prosthetic falls to 50.06%, which is chance; Auxetic paid 4.55 points of upkeep while everything was calibrated. One command runs it in seconds with no API calls; a live mode lets you plug in your own model.

**Start here:** [60-second widget](https://auxesis.feint.cc/#benchmark-blindness) · Paper VI ([online](https://auxesis.feint.cc/papers/auxesis/paper.pdf) · [in this repo](research/paper-vi/paper.pdf)) · [Withdrawal Test](experiments/self_repair_demo/) · [AUXESIS Lab](https://auxesis.feint.cc/lab/)

```sh
python experiments/self_repair_demo/run_demo.py
```

[![Withdrawal curve: Frozen, Prosthetic and Auxetic agents across normal diagnosis, silent drift and withdrawal of scaffolding](experiments/self_repair_demo/results/withdrawal_curve.png)](experiments/self_repair_demo/README.md)

**AUXESIS is a research programme on how living systems acquire new abilities whilst retaining the ones they already have.** One ability we study is learning where to look for information when faced with an unfamiliar problem.

This repository contains [six papers](#papers), the [Withdrawal Test](experiments/self_repair_demo/README.md), the data from a study of 100 software bugs, and [Python code for testing AI models](HARNESS.md). In the [AUXESIS Lab](https://auxesis.feint.cc/lab/), you can [try the grid from Paper VI](https://auxesis.feint.cc/lab/#theorem) or [inspect the code, proposed fixes and test results from all 900 attempts](https://auxesis.feint.cc/lab/#replay). The [calculations run offline](#reproduce-the-calculation).

## AI coding experiment

Fixing a bug involves finding the relevant code and knowing how to change it. To measure how much the search mattered, we asked Claude Sonnet 5.5 to fix the same 100 bugs twice, using code that two other models had found.

When Claude Haiku 5.5 did the search, **58 of Sonnet’s fixes passed the tests**. When GPT-6.2 Sol did the search, **77 passed**.

[Compare the two attempts on a bug in SymPy](https://auxesis.feint.cc/lab/#replay/sympy__sympy-15017/OS/HS). An array contained one number, but `len()` returned zero.

- **Haiku** found the function that returned the length. Sonnet added a special case to return one. Three of four tests passed.
- **Sol** also found the code that calculated the length when the array was created. Sonnet changed that calculation. All four tests passed.

### Replay the experiment

For each bug we asked three models to search the repository independently. We saved the lines of code each model read and any test output, then gave those materials and the bug report to each of the three models in turn. Each started a fresh session and had one attempt to write a patch, with no further access to the repository.

That gave us nine attempts per bug. Each number below is the **number of patches that applied and passed all selected tests out of 100**. Read down a column to keep the model writing the patch the same. Read across a row to give different models exactly the same information.

| Searched the codebase | Haiku wrote the patch | Sonnet wrote the patch | Sol wrote the patch |
|---|---:|---:|---:|
| Haiku | 58 | **58** | 69 |
| Sonnet | 66 | **72** | 81 |
| Sol | 71 | **77** | 77 |

- **Routing trade-off:** Haiku with Sol’s search nearly matched Sonnet’s self-replay (71% vs 72%). With Haiku’s search held fixed, switching the writer from Haiku to Sonnet added zero net passes (58% each).
- **Formatting confound:** Requiring exact formatting for both search commands and patches (`strict_both`) changes Sonnet’s self-replay from **72% to 5%** and Sonnet search → Sol writer from **81% to 10%**. Sol’s self-replay stays at **77%**. These are the same attempts under a stricter scoring rule.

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

Now suppose we offer you a coin flip instead. Heads, you see the whole grid. Tails, you see one random row. For **any column we assign in advance**, taking the offer improves your odds from 50% to 75%. If you can choose a column after seeing the clue, taking the same offer cuts your odds from 100% to 75%.

[Paper VI, §8](research/paper-vi/paper.pdf) proves a stronger result. In a larger example, one way of gathering information gives better odds on every question with a single correct answer that varies from case to case. Yet the other can win by nearly 100 percentage points when you may choose which question to answer. The comparison assumes equally likely cases, optimal guesses and credit only for exact answers.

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
