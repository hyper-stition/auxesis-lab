# From Return to Auxesis

**AUXESIS VI · Miles Shelley · FEINT Research**  
[Read the paper](paper.pdf) · [TeX](paper.tex) · [Calculations](check.py) · [The series](https://auxesis.feint.cc/)

Which instrument should a laboratory choose if it pays for one correct answer? In §8 the first information channel gives higher accuracy on every nonconstant deterministic finite label fixed in advance. If the decoder may choose a question from the second channel’s menu after observing the evidence, the second channel wins by a margin approaching the entire fee. Both decoders are optimal and the first channel’s advantage in information tends to zero in bits.

The question in Paper VI is whether a brief change in the conditions of life can leave an organism with a new means of finding things out. The severest version of the test postpones the invention of the lesson itself until those conditions have passed. A person who subsequently makes more of the lesson could hardly have spent the interval rehearsing its contents.

## The interval

In [Yamaguchi et al., *Nature Communications* (2012), Fig. 7e–f](https://www.nature.com/articles/ncomms2088#Fig7), dark-reared chicks given T₃ on day four could imprint on a red LEGO object when they first encountered it on day eight. T₃ given just before training on day eight failed to do the same. The red object was absent throughout the interval in which the earlier treatment acquired its advantage. [Figure 6](https://www.nature.com/articles/ncomms2088#Fig6) answers a different question: chicks that learnt a second preference could retain the first. Both comparisons matter, since it is possible to acquire a new competence at the expense of an old one.

The proposed adult work in §9 separates those dates in two ways. Teaching a calibration **before** a single supervised exercise or quiet episode tests what becomes of a lesson already given. Generating the key and teaching it **four weeks afterwards** tests whether the episode altered the ability to profit from subsequent instruction. In either order the decisive observation is the first pair of measurements the subject elects to make on a fresh problem. Revealing the correct commission on that trial supplies a further lesson, even to a subject who receives no mark.

## A calculation to try before reading the proofs

In Fig. 1 four independent fair bits fill the upper left 2 × 2 square of a 3 × 3 board. Even parity in every row and column determines the other five cells, giving 16 equally likely worlds. A learner who reads two cells in a random row will know the top row outright one time in three and have to guess among four patterns the other two times. A learner who reads two cells in a random column always knows one entry of the top row, leaving one bit to guess. The examiner can obtain three verdicts from these same observations.

| Commission | Row sampling | Column sampling |
|---|---:|---:|
| Report the top row, paid only for an exact answer | 1/2 | 1/2 |
| Forecast the top row, mean logarithmic loss in bits (lower is better) | 4/3 | 1 |
| Name and complete any row | 1 | 1/2 |
| Name and complete any column | 1/2 | 1 |

The two specialists can each do something the other cannot. **Enlargement** begins when the second way of looking becomes available without surrendering the first. In §4 the error of reproducing the old experiments with the new repertoire must be zero; the error of going the other way must be positive. The largest gain on a suitably priced choice of questions measures this second error exactly.

The two sampling rules tie on all 67 linear target spaces of the board. Section 5 constructs a much larger pair of instruments on a sixteen-bit world. Each supplies eight bits of information; their mean optimal exact scores agree on every prescribed linear list. Even changing the scoring rule cannot distinguish them on decisions confined to any specified two parities. On the second channel’s menu of 65,536 lists its decoder can repeat its reading and scores 100%. The first decoder’s best choice leaves six independent fair bits to guess, so its expected score is 1/64 (1.5625%). By allowing the learner to name the list after seeing the evidence, the examiner recovers the entire directed Le Cam deficiency of **63/64**.

## Reading across AUXESIS

[The Capacity to Return](https://auxesis.feint.cc/papers/capacity/paper.pdf) asks what a renewed tissue can still do. [Stationary Shielding](https://auxesis.feint.cc/papers/mathematics/paper.pdf) exhibits a material defect invisible even to a complete stationary census. Section 6 of Paper VI uses their reserve equation twice, with the **same repair trajectory**. The extra competence survives exhaustion of the reserve in one case and eventually vanishes in the other, although the two histories can be made arbitrarily hard to distinguish over any finite follow-up. Permanence is a property of one solution of the model; a four-week result in a person would establish a duration.

[Conditional Value of Information](https://auxesis.feint.cc/papers/evidence/paper.pdf) supplies the logic of the calibration light in §7. The light tells the learner nothing about the entries of the board and can nevertheless make a decisive observation possible. [Scheduled and Event-Triggered Observation](https://auxesis.feint.cc/papers/observation/paper.pdf) supplies a second instance of enlargement in §6: keeping the clock and learning when to interrupt it is worth as much as half a unit of directed simulation error in the late, infinite-record comparison.

## The price of an answer key

One yes-or-no question breaks the tie on the little board. Ask whether the top row is all zero. The row observer scores 5/6 and the column observer 3/4. If an argument about the limits of examinations is to survive the ingenuity of an examiner, it must allow every function of the world, including this one.

Section 8 gives the first investigator the entire world on a randomly chosen fraction $h$ of trials. For the rank-$k$ graph pair, any $h>2^{-k/2}$ makes that investigator strictly better at **every nonconstant deterministic question with a unique correct answer**, under uniform inputs, optimal use and exact scoring. The rival’s advantage when either may name a target and complete it is still $(1-h)(1-2^{r-k})$. Taking $h=2^{1-k/2}$ and keeping $r$ fixed makes the extra information $kh$ tend to zero and the discovery advantage tend to one.

| First investigator’s mean information | First score on the rival’s menu | Rival’s score |
|---|---:|---:|
| 8 bits, equal budget | 1/64 | 1 |
| 9 bits, revelation on one trial in eight | 71/512 | 1 |
| 12 bits, revelation on half the trials | 65/128 | 1 |

There is an even sharper equal-budget comparison if we can enlarge the world while keeping the observation rank and the shadow order fixed. In a field of order $2^\ell$ restrict the graph input to a $k$-dimensional binary subspace. The largest single-answer gap is then at most $2^{-\ell/2}$, with **infimum zero at the same discovery gap**. The [mathematical companion](PHASE2.md) develops the matching exponential rate for the square family at fixed $r$, the price of a guarantee over arbitrary channels and a counterexample for log loss.

[Alvim et al. (2012)](https://doi.org/10.1109/CSF.2012.26) illustrate the freedom to report a component one knows. [Wang (2026), Theorem 4](https://arxiv.org/html/2609.29066v2#S5) gives the general decision comparison for sets of sources. Theorem 4.1 identifies a restricted sufficient class for the random linear channels of §4. Under the uniform prior, maximising the gap over priced menus of exact completions recovers the directed Le Cam deficiency. Whether a smaller class suffices is a separate question.

## Who did the investigating?

The graph exam takes three bytes to mark. Two name the coefficients of $az+bz^2+z^4$ over the field of 256 elements; the third must equal $x+ay+(by)^{128}+y^{64}$ in the hidden world $(x,y)$. A candidate can choose among 65,536 targets without obliging the examiner to search through them. Payment for truth allows a lucky guess. A demand for proof from the record adds a check that its rows imply the submitted answers.

[AFABench](https://arxiv.org/html/2508.14734#S3.SS2) asks what a common predictor can do with different investigators’ observations. [ExplorationBench](https://arxiv.org/html/2609.30199v2#S4) includes replay of an agent’s own selected exploration. Here every record goes to every reader, including a fresh invocation of the investigator who obtained it. Compare that diagonal with the original live response: a line of reasoning still available to the investigator at the time of observation may be absent from the record. The exact ceiling $b$ prices the evidence independently of any reader. Subtract the cost $b-s$ of selecting the wrong undertaking and the cost $s-d$ of supplying an incompatible completion to obtain the conditional probability $d$ of success.

An animal that can still employ its old method of inquiry after acquiring a new one has passed a more demanding test than either specialist. Section 8 writes the gain as $G=\mathcal D(\mathcal A,\mathcal B)$ and the loss as $L=\mathcal D(\mathcal B,\mathcal A)$. We maximise $G$ subject to $L=0$, retaining the incumbent unless the gain is positive. In the offline search over 153 two-slot policies, a specialist and a learner with both routes tie on the new examination. Only the latter attains the maximal growth objective. The [priority review](NOVELTY.md) distinguishes what this test can establish from what a finite table of replay scores leaves undecided.

## Further reading

[Programme, biological sources and discriminating experiments](../../PROGRAMME.md) · [Replay the 100 bugs](../../README.md#replay-the-experiment)

## Reproduction

```sh
python check.py
python check_phase2.py
```

[check.py](check.py) uses Python 3.10+, NumPy and SciPy. It exhausts the small board and the calibration learner, compares seven menu optimisations with unrestricted channel simulations, checks both branching rules before and after masking, constructs small finite-field examples and enumerates the paired observations. The linear programmes use numerical tolerances; the enumerations use integers or rational arithmetic. The rank-eight result follows by interpolation and the polynomial root bound in §5. The board enumeration and the seven pairs of optimisations test distinct parts of the argument.

With the shared AUXESIS style and fonts installed, run XeLaTeX twice to resolve the internal references.

```sh
mkdir -p build
xelatex -halt-on-error -output-directory=build paper.tex
xelatex -halt-on-error -output-directory=build paper.tex
cp build/paper.pdf paper.pdf
```
