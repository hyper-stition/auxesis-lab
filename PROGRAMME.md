# AUXESIS research programme

**Miles Shelley · FEINT Research** &nbsp; / &nbsp; [AUXESIS](https://auxesis.feint.cc/) · [Repository](README.md) · [Paper VI](https://auxesis.feint.cc/papers/auxesis/paper.pdf) · [Withdrawal Test](experiments/self_repair_demo/README.md)

## Prosthetic versus auxetic

Today's AI is **prosthetic**. It scales on fixed benchmarks, but pull out the human scaffolding or shift the environment and it cannot repair its own blind spots. Biology solved recursive intelligence long ago by using activity to physically remake the machinery of learning itself. **Auxetic** systems do the same: they acquire, repair and transfer their own investigative capabilities. AUXESIS studies how living systems preserve existing abilities and acquire new ones, and turns that principle into mathematics and causal evaluation.

The distinction matters when we evaluate learning. A person who has practised a task may remember the answers, know how to work them out, or have acquired a method they can use on unfamiliar problems. A prosthetic agent holds up only while the scaffold is there. To tell the explanations apart we need to vary what the learner has seen before and what it can choose to investigate, and to withdraw the support.

**Phase 1 is the mathematical vault: Papers I–VI.** They fix what a rigorous test must be able to see. **The next step is the [Withdrawal Test](experiments/self_repair_demo/README.md)**, which puts the distinction in front of agents. Run it with `python experiments/self_repair_demo/run_demo.py`.

## The six papers

Papers I and II examine what a system must retain to recover after a disturbance. Papers III and V examine how the order and timing of observations affect what we can learn. Paper VI brings the two questions together: can we acquire a new way of gathering information while retaining the old one? Its headline is a no-go theorem about evaluators: an exam that averages over questions fixed in advance cannot see which answers are jointly available to the investigator. Paper IV deals with a related issue in testing AI systems: how to choose a threshold for auditing model behaviour and evaluate it on independent data.

| Paper | The question | Reproduction |
|---|---|---|
| I · [The Capacity to Return](papers/capacity/paper.pdf) | What must a tissue preserve as its constituents turn over? | [Matched histories](papers/capacity/reproduce/README.md) |
| II · [Stationary Shielding, Exact Reduction, and Regeneration in Finite Markov Systems](papers/mathematics/paper.pdf) | Can stationary agreement conceal different future responses? | [Proof supplement](papers/mathematics/supplement.pdf) · [Checks](papers/mathematics/README.md) |
| III · [Conditional Value of Information in Finite Sequential Decision Problems](papers/evidence/paper.pdf) | When can an observation with no immediate value justify acquiring a second one? | [Code](papers/evidence/README.md) |
| IV · [Finite-Sample Audit Threshold Calibration and the Safety of AI-Control Monitoring](papers/monitor/paper.pdf) | What changes if an audit threshold is chosen on an independent sample? | [Data and reproduction](papers/monitor/README.md) |
| V · [Equivalence and Singularity of Markov-Modulated Poisson Processes under Scheduled and Event-Triggered Observation](papers/observation/paper.pdf) | What can we detect by recording events as they occur that we would miss by checking at regular intervals? | [Checks](papers/observation/README.md) |
| VI · [From Return to Auxesis](research/paper-vi/paper.pdf) | Can two learners agree on every prescribed linear exam yet differ almost maximally in what they can discover? | [Guide](research/paper-vi/PAPER.md) · [Mathematical companion](research/paper-vi/PHASE2.md) |

## Next step: the Withdrawal Test

Paper VI shows that a prescribed exam can miss what an investigator can do when it chooses the question. It does not show which agent actually gets better at investigating. The Withdrawal Test asks that question causally. [`experiments/self_repair_demo/`](experiments/self_repair_demo/README.md) holds one simulated instrument world and three agents:

* **Frozen** follows a fixed baseline policy.
* **Prosthetic** gets an external, host-supplied correction in Phases 1–2. The correction is removed in Phase 3.
* **Auxetic** builds and maintains its own recalibration routine from its own probes. It pays a small maintenance cost, detects drift without host cues, repairs, and survives withdrawal.

Phase 1 is normal diagnosis with two instruments. In Phase 2, instrument A drifts silently. In Phase 3, all human scaffolding is withdrawn and a failure nobody has seen before hits instrument B. In the scripted reference run over 256 paired worlds, Frozen falls from 86.75% to 57.34% when A drifts. Prosthetic holds 86.50% until withdrawal, then drops to 50.06%, which is chance. Auxetic pays 4.55 points of upkeep while calibrated (82.20%) and holds 81.38% after withdrawal. A control that starts refitting only at withdrawal does as well, so the test credits the capacity to repair, not early maintenance ([controls](experiments/self_repair_demo/README.md#controls)). The deterministic mode runs scripted reference policies in seconds at zero API cost, and a live mode lets anyone plug in an OpenAI or Anthropic model. The chart lands at `experiments/self_repair_demo/results/withdrawal_curve.png`.

The code experiment in the [repository](README.md#ai-coding-experiment) is a separate, narrower measurement: better investigation improved a fixed writer.

## Intellectual genealogy

Vernadsky begins with the energy that reaches living matter and asks which transformations it sustains. Peat adds a historical question: can earlier use of that energy leave a structure that changes what becomes possible next? In *Generative Energy* (pp. 36–38), the difference between adjustment to present food and anticipation of its arrival suggests a telling experiment: withhold the expected event. The preparation that precedes it may reveal more than the response to the event itself.

[Pavlov and Anokhin](https://www.evolocus.com/Textbooks/Anokhin1974.pdf#page=252) supply a difficulty for an observer who records only reward. A dog accustomed to crumbs investigates when meat arrives instead. Both deliveries satisfy the examiner’s category of food. The animal's expectation distinguishes them. Ukhtomskii’s dominant complicates the interpretation: new evidence can reinforce a disposition already in command. Reverse a learned cue and a well-learned rule should initially lead the learner astray in a predictable direction.

[Polanyi’s boundary conditions](https://inters.org/Polanyi-Life-Irreducible-Structure) separate constraints imposed by an apparatus from those a learner elects to impose. Two people may read the same squares because the shutter permits no alternative or because both know where to look. Removing the shutter tests acquisition; reinstating it tests interpretation. In the code experiment, replaying an identical packet to different writers is the latter operation.

[Shannon](https://moser-isi.ethz.ch/nctu/doc/shannon1948.pdf) measures information. [Blackwell](https://digicoll.lib.berkeley.edu/record/112749/files/math_s2_article-08.pdf) and [Le Cam](https://www.stat.berkeley.edu/~rice/LeCam/papers/92ms_an.pdf) bring the alternatives available to a decision maker into the comparison. Paper VI asks how restricted an examination can be and still reveal the cost of replacing one investigation by another. [Alvim et al.](https://doi.org/10.1109/CSF.2012.26) already allow the observer to report a component it knows; [Wang](https://arxiv.org/abs/2609.29066v2) compares sets of information sources. The proposed contribution is the separation and the restricted class of witnesses. See the [prior-art and proof audit](research/paper-vi/NOVELTY.md) for the limits of the claim.

## A biological prediction that could fail

In [Yamaguchi et al., Fig. 7e–f](https://www.nature.com/articles/ncomms2088#Fig7), dark-reared chicks exposed to T₃ on day four could imprint on an object first presented on day eight. Day-eight T₃ alone did not produce the same result. The missing object matters: the earlier episode could not have helped the chicks retain a view of it.

**Adult transfer is a hypothesis.** Paper VI §9 proposes supervised exercise versus matched rest, with the calibration key generated and taught four weeks later. The first choices of what to inspect are recorded before feedback. The proposed adult comparison neither administers thyroid hormone nor establishes a CO₂ mechanism.

* **Retention versus readiness.** Teach one cohort before the episode, another only after the delay. A benefit restricted to the earlier lesson would favour retention over greater readiness to learn.
* **Selection versus general arousal.** Randomise the signal to valid, unrelated or reversed. A learner who acquired the relation should benefit from a valid cue and pay a cost under reversal. An indiscriminate gain across conditions would weaken that account.
* **Enlargement versus substitution.** Ask whether old strategies remain available when the new one is acquired. A gain paid for by a loss on the old commission fails the strict growth criterion. No finite follow-up establishes permanence.

## Three open problems

1. **Shortest witness.** At rank eight and shadow order two, the audit gives a lower bound of 10,795 targets for the full gap and an explicit 65,536-target menu. Can either bound be tightened?
2. **A sharp subsidy.** For the rank-eight pair, the mathematical companion gives a binary lower bound of 2737/327680 and guarantees every finite-label win above 1/16. Which label partitions set the threshold?
3. **A cleaner intervention on investigation.** If a patch writer can point to an edit rather than transcribe it, how much of the observed evidence advantage remains? In the [recovery analysis](data/RECOVERY.md), nine of twenty wins in one comparison involved a losing proposal that never applied.

