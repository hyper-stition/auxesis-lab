# AUXESIS research programme

**Miles Shelley · FEINT Research** &nbsp; / &nbsp; [AUXESIS](https://auxesis.feint.cc/) · [Repository](README.md) · [Paper VI](https://auxesis.feint.cc/papers/auxesis/paper.pdf) · [Withdrawal Test](experiments/self_repair_demo/README.md)

We study how living systems preserve existing abilities and acquire new ones. The distinction matters when we evaluate learning. A person who has practised a task may remember the answers, know how to work them out, or have acquired a method they can use on unfamiliar problems. To tell those explanations apart we need to vary what the person has seen before and what they can choose to investigate.

In the [Withdrawal Test](experiments/self_repair_demo/README.md), we vary how a simulated agent obtains its calibration. The experiment then withdraws updates to the external calibration while introducing an instrument fault. Run it with `python experiments/self_repair_demo/run_demo.py`.

## The six papers

Papers I and II examine what a system must retain to recover after a disturbance. Papers III and V examine how the order and timing of observations affect what we can learn. Paper VI brings the two questions together: can we acquire a new way of gathering information while retaining the old one? Paper IV deals with a related issue in testing AI systems: how to choose a threshold for auditing model behaviour and evaluate it on independent data.

Paper IV compares retrospective per-output recall on BigCodeBench at a nominal 2% benign audit budget. With the five-shift ranking, recall was 50.17% with a test-tuned cutoff, 49.81% at the same rank on independent calibration data and 44.29% under the mean-valid rule. The 95% population guarantee required the third-highest of 380 calibration scores, reducing recall to 21.30%. Under independent, identically distributed continuous benign scores, this cutoff flags 3/381 = 0.787% in expectation, using 39.4% of the budget. Separately, limiting the chance of overrun in a fresh batch of 380 benign outputs to 5% gave 14.76% recall. No live control protocol was replayed.

[Paper VI §5](research/paper-vi/paper.pdf) compares two rank-eight information channels with optimal decoders. Each supplies eight bits about a uniform sixteen-bit world, and the channels tie on every prescribed linear exam. On the second channel’s menu of 65,536 targets, its decoder can repeat the reading and scores 100%. The first decoder’s best choice leaves six independent fair bits to guess. Even with full credit for a correct guess, its expected score is 1/64 (1.5625%), a ratio of 64 to 1.

In §8, the structure that scores lower on that menu also receives a complete observation with independent probability *h* = 1/8 on each trial. Under the uniform prior and optimal exact scoring, it strictly outperforms its rival on every nonconstant deterministic finite label. On the rival’s choice menu it scores 71/512 against 1, a ratio of about 7 to 1 in favour of the rival.

| Paper | The question | Reproduction |
|---|---|---|
| I · [The Capacity to Return](papers/capacity/paper.pdf) | What must a tissue preserve as its constituents turn over? | [Matched histories](papers/capacity/reproduce/README.md) |
| II · [Stationary Shielding, Exact Reduction, and Regeneration in Finite Markov Systems](papers/mathematics/paper.pdf) | Can stationary agreement conceal different future responses? | [Proof supplement](papers/mathematics/supplement.pdf) · [Checks](papers/mathematics/README.md) |
| III · [Conditional Value of Information in Finite Sequential Decision Problems](papers/evidence/paper.pdf) | When can an observation with no immediate value justify acquiring a second one? | [Code](papers/evidence/README.md) |
| IV · [Finite-Sample Audit Threshold Calibration and the Safety of AI-Control Monitoring](papers/monitor/paper.pdf) | What changes if an audit threshold is chosen on an independent sample? | [Data and reproduction](papers/monitor/README.md) |
| V · [Equivalence and Singularity of Markov-Modulated Poisson Processes under Scheduled and Event-Triggered Observation](papers/observation/paper.pdf) | What can we detect by recording events as they occur that we would miss by checking at regular intervals? | [Checks](papers/observation/README.md) |
| VI · [From Return to Auxesis](research/paper-vi/paper.pdf) | How far can optimal scores diverge on a menu when two channels tie on every prescribed linear exam? | [Guide](research/paper-vi/PAPER.md) · [Mathematical companion](research/paper-vi/PHASE2.md) |

## Next step: the Withdrawal Test

The [Withdrawal Test](experiments/self_repair_demo/README.md) compares diagnostic policies in a simulated instrument environment. A fixed-calibration policy uses the factory settings throughout. A host-corrected policy uses the most recent host correction. An adaptive self-calibrating policy fits each instrument from reference readings, which count against the same twelve-read budget as readings of the unknown sample.

Both instruments start calibrated. After instrument A begins to drift, accuracy falls from 86.75% to 57.34% with fixed calibration and is 86.50% with host corrections. In the final phase, host updates stop and instrument B’s response reverses sign. The host-corrected policy retains its last correction and scores 50.06%, close to chance. The self-calibrating policy scores 81.38% in that phase, having scored 82.20% while calibrated, 4.55 percentage points below the host-corrected policy.

The checked-in figures come from scripted policies run over 256 paired worlds. The [late-refitter control](experiments/self_repair_demo/README.md#controls) starts with an empty probe history when signalled at withdrawal. Its final accuracy was 81.54%, a difference of +0.16 percentage points relative to the adaptive policy (paired 95% CI [−0.05, +0.38]). The experiment gives no evidence of a benefit from refitting earlier, and the combined intervention leaves the separate effects of withdrawal and fault unresolved. Live API execution is wired in [`live.py`](experiments/self_repair_demo/live.py); no live results are included. With Matplotlib installed, the runner writes the chart to `experiments/self_repair_demo/results/withdrawal_curve.png`.

## Search and patch writing

In the separate [coding replay](README.md#ai-coding-experiment), each of 100 SWE-bench Verified bugs was assigned in advance. With Claude Sonnet 5.5 writing, changing the searcher from Claude Haiku 5.5 to GPT-6.2 Sol increased the pass rate from 58% to 77% (+19 percentage points; Holm-adjusted *p* = 0.00046). With Sonnet searching, changing the writer from Haiku to Sol increased it from 66% to 81% (+15 points; Holm-adjusted *p* = 0.00577). The replay measures how evidence and writing affect repairs on assigned bugs. It does not test open choice.

Sol searching with Haiku writing scored 71%, compared with 58% for Haiku searching with Sonnet writing. This 13-point difference is descriptive because both roles changed. Mean pass rates ranked Sol above Sonnet above Haiku in both roles.

To test whether the choice of target changes the ranking, we would have each searcher inspect the same menu of bugs under a common budget. Freeze each evidence packet before assigning a bug at random or allowing the writer to select one. With the writer and grader fixed, compare the gain from choice between searchers on paired menus.

## Intellectual genealogy

Vernadsky begins with the energy that reaches living matter and asks which transformations it sustains. Peat adds a historical question: can earlier use of that energy leave a structure that changes what becomes possible next? In *Generative Energy* (pp. 36–38), the difference between adjustment to present food and anticipation of its arrival suggests a telling experiment: withhold the expected event. The preparation that precedes it may reveal more than the response to the event itself.

[Pavlov and Anokhin](https://www.evolocus.com/Textbooks/Anokhin1974.pdf#page=252) supply a difficulty for an observer who records only reward. A dog accustomed to crumbs investigates when meat arrives instead. Both deliveries satisfy the examiner’s category of food. The animal's expectation distinguishes them. Ukhtomskii’s dominant complicates the interpretation: new evidence can reinforce a disposition already in command. Reverse a learned cue and a well-learned rule should initially lead the learner astray in a predictable direction.

[Polanyi’s boundary conditions](https://inters.org/Polanyi-Life-Irreducible-Structure) separate constraints imposed by an apparatus from those a learner elects to impose. Two people may read the same squares because the shutter permits no alternative or because both know where to look. Removing the shutter tests acquisition; reinstating it tests interpretation. In the code experiment, replaying an identical packet to different writers is the latter operation.

[Shannon](https://moser-isi.ethz.ch/nctu/doc/shannon1948.pdf) measures information. [Blackwell](https://digicoll.lib.berkeley.edu/record/112749/files/math_s2_article-08.pdf) and [Le Cam](https://www.stat.berkeley.edu/~rice/LeCam/papers/92ms_an.pdf) bring the alternatives available to a decision maker into the comparison. Paper VI asks how restricted an examination can be and still reveal the cost of replacing one investigation by another. [Alvim et al.](https://doi.org/10.1109/CSF.2012.26) already allow the observer to report a component it knows; [Wang](https://arxiv.org/abs/2609.29066v2) compares sets of information sources. For random linear observations, Theorem 4.1 identifies a restricted sufficient class for recovering directed Le Cam deficiency: priced menus of exact completions under the uniform prior. See the [prior-art and proof audit](research/paper-vi/NOVELTY.md) for the limits of the claim.

## A biological prediction that could fail

In [Yamaguchi et al., Fig. 7e–f](https://www.nature.com/articles/ncomms2088#Fig7), dark-reared chicks exposed to T₃ on day four could imprint on an object first presented on day eight. Day-eight T₃ alone did not produce the same result. The missing object matters: the earlier episode could not have helped the chicks retain a view of it.

**Adult transfer is a hypothesis.** Paper VI §9 proposes supervised exercise versus matched rest, with the calibration key generated and taught four weeks later. The first choices of what to inspect are recorded before feedback. The proposed adult comparison neither administers thyroid hormone nor establishes a CO₂ mechanism.

* Teach one cohort before the episode and another only after the delay. A benefit restricted to the earlier lesson would favour retention over greater readiness to learn.
* Randomise whether the cue is valid, unrelated or reversed. Acquiring the relation should improve performance with a valid cue and reduce it under reversal. A similar gain across conditions would weaken that account.
* Test whether earlier strategies remain available after the new one is acquired. A gain accompanied by a loss on the earlier task fails the strict growth criterion. The follow-up establishes retention only over the observed interval.

## Three open problems

1. At rank eight and shadow order two, a menu that attains the full gap requires at least 10,795 targets. The explicit construction uses 65,536. It remains to tighten either bound.
2. For the rank-eight pair, the mathematical companion gives a binary lower bound of 2737/327680 and guarantees a strict advantage on every nonconstant finite label for subsidies above 1/16. Which label partitions set the threshold remains open.
3. In the [recovery analysis](data/RECOVERY.md), nine of twenty wins in one comparison involved a losing proposal that could not be applied. An interface that lets the writer identify an edit without transcribing source text would help separate the effect of the evidence from the cost of exact matching.

