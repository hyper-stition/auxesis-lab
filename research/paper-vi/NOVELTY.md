# AUXESIS VI · What can an examiner afford to prescribe?

**Phase 1 · Adversarial prior-art and proof audit · 16 December 2026**  
[Manuscript](paper.tex) · [Reader’s guide](PAPER.md) · [Existing checks](check.py)

## Finding

An investigator who could choose the question after seeing the evidence was already a familiar figure in information theory in 2012. A general theorem comparing whole sets of experiments by their directed Le Cam deficiency was public by September 2026. Both precedents matter. Neither supplies the particular examination in §4 of Paper VI, nor have I located the sharp loss calculation in §5 in either literature.

Section 8 compares information channels with optimal decoders under a uniform prior. At rank eight, revealing the whole world independently with probability 1/8 gives one channel strictly higher accuracy on every nonconstant deterministic finite label, including nonlinear labels. On the rival’s menu its expected score is 71/512 against 1 (65/128 against 1 at half revelation). Both rules may be published in advance. The menu permits the decoder to select a target after observation, and a correct guess earns full credit. The extension beyond linear questions is derived below and is now in the manuscript: §8, Theorem “Answer keys and discovery” (“The price of unanimity” in `paper.tex`) proves the strict win on every nonconstant deterministic label for any revelation fraction $h>2^{-k/2}$, with menu loss $(1-h)(1-2^{r-k})$.

This suggests a narrower research contribution than a general theory of intelligence and a considerably stronger test than an ordinary comparison of active and passive agents. One can ask how much of the cost of replacing one investigation by another is recoverable with a prescribed class of examinations. For the instruments of Paper VI, the right class recovers the entire cost.

## 1. Priority decisions

**Established** means an opened source already supplies the idea or mathematical ingredient. **Recovered** means the draft reaches an earlier result in its own notation or by a short specialisation. **Candidate** means the specific conjunction survived this search. It carries no assertion of priority. **Model** marks conclusions conditional on a stipulated mechanism. **Open** marks empirical claims with no result here.

| Claim | Verdict | Publication consequence |
|---|---|---|
| A signal can settle some question perfectly while being poor evidence for each particular one | Established | Cite Alvim et al., example 1. Even the order of the quantifiers has a precedent. |
| Exact-match value after noiseless parity queries (§3) | Established ingredients; elementary derivation | Retain as an accounting lemma. State the uniform prior, independent auxiliary history and complete record. |
| The vector of all fixed linear exact means contains exactly the one-vector inclusion probabilities | Direct counting identity | An effective reduction; no need to claim a new theory of linear information. |
| Directed shortfall between whole repertoires equals the worst normalised decision-value gap | Recovered, at the general level | Wang, §5.2, Theorem 4. Distinguish the older unrestricted result from the smaller witness class in VI. |
| One uniform prior, priced linear completions and only target-support options suffice for exact pairwise deficiency; all linear menus suffice for convex repertoires (§4) | Candidate, strongest positive identification result | Lead with the restriction of the witness class. Supply the constructive simulator. |
| Lifted graphs interpolate every eligible small subspace once; two systems may have identical incidences | Established | Credit lifted rank-metric codes and subspace trades. The construction alone is a weak priority claim. |
| Sharp directed error at fixed rank and given shadow TV, with equality examples, and the number of rank-constrained options needed for the full gap (§5) | Candidate quantitative synthesis | Distinguish the menu lower bound from equality for every parameter. Exact minimum established here only for the claimed case $r=1$. |
| Finite reserve threshold, persistent versus decaying access (§6.1) | Model; elementary consequences of the added law | A genuine identifiability warning. Persistence enters as an assumption. |
| Late-clock versus trigger gap and price of the calibration light (§§6.2–7.2) | Derived consequences for two specified experiments | Preserve the exact information sets and time horizons. Neither constant transfers to arbitrary agents. |
| Separating acquisition and execution, using another predictor, replaying evidence, learning to explore | Established research programmes | Do not claim a first benchmark or a first decomposition on these grounds. |
| Exact conditional record value, crossed **terminal** decoding, a single-answer control and a multiple-valid-answer witness on the same held-out worlds | Candidate empirical combination | The worthwhile empirical question is whether the theoretical distinction predicts failures of substitution across agents. No model ranking established. |
| Lasting general enlargement in adult humans or trained models | Open | A better score on one selected policy is compatible with specialisation, state change, or an older ability that had gone unused. |

## 2. The direct mathematical precedent

[Zichang Wang, *Complementary Information Sources*, v1](https://arxiv.org/html/2609.29066v1) states the quantitative result in its abstract. The [submission record](https://arxiv.org/abs/2609.29066) dates the first version to 24 September 2026. [Version 2, §5, Proposition 2 and Theorem 4, equations (10)–(13)](https://arxiv.org/html/2609.29066v2#S5) fixes the direction, constants and quantifiers. With rewards in $[0,1]$ and TV equal to half the finite $\ell^1$ distance, Wang obtains

$$
\sup_{q\in\mathrm{co}^{\oplus}(Q)}\min_{p\in\mathrm{co}^{\oplus}(P)}\delta(p,q)
=\sup_{D\in\mathcal D_1}\bigl[U(Q,D)-U(P,D)\bigr].
$$

Here the decision maker knows the problem before choosing a source. A tagged lottery draws a source independently of the state and discloses its name with its observation. The problem on the right may vary the prior and the utility. On the left each requested experiment may have a different simulator, which must then work across states. This is the order of play in VI, including the direction of the error.

**Why it applies despite different notation.** Let $i$ be chosen with probability $a_i$ and source $i$ draw $V$ with law $P_i$. In VI, dropping the tag from $(i,V,Vx)$ gives the experiment with span law $\sum_i a_iP_i$. Conversely, given the latter record, draw the tag with probability $a_iP_i(V)/\sum_j a_jP_j(V)$ on its support. This expression is independent of $x$. Thus tagged and ordinary mixtures are equivalent here, and the left sides coincide. The same argument applies to a mixing measure by conditioning on the finite-valued span. Merely lifting the result from a pair to a repertoire cannot carry a priority claim.

**What remains.** Wang's class of problems allows substantially more freedom than the menus in VI. To match its value with one prior and actions of the form “name $W$ and give $Wx$”, VI needs the geometry of the reports. The pairwise proof at `paper.tex:146` constructs a simulator which chooses $W$ given $V$, then completes missing answers uniformly. Correct mass at $W$ is $s_W=\sum_VP(V)a(W\mid V)c(V,W)$ for *every* input. The target has mass only at correct reports, so TV is $\sum_W[Q(W)-s_W]_+$. Pricing these deficits in $[0,1]$ and using minimax gives an upper bound on unrestricted simulation error. Naming one's own report under $Q$ gives the matching lower bound. No assumption that all optimal simulators have this form is necessary.

For `paper.tex:185`, fix $Q$ and take the minimum over old $P$ **before** optimising over requested $Q$. The dual objective $Q\cdot t-B_P(t)$ is affine in $P$ and concave in prices $t$. Compact convex domains allow the exchange. Replacing $Q\cdot t$ by $B_Q(t)$ gives one inequality; substitution for a $Q$ attaining the new menu maximum gives the other. At equal rank zero error forces an inclusion coupling with equal dimensions and hence identical span laws. That is why the two specialists alone are insufficient evidence of enlargement.

### Closest neighbouring formalisms

- [Blackwell, *Comparison of Experiments*, p. 93](https://digicoll.lib.berkeley.edu/record/112749/files/math_s2_article-08.pdf) compares attainable risk sets. [Raginsky, §III.A](https://maxim.ece.illinois.edu/pubs/raginsky_ISIT11.pdf) gives the channel simulation formulation. The value of testing every bounded decision problem is the baseline for the reduction.
- [Buscemi, §4.1, Corollary 3 and Appendix A, Corollary 6](https://arxiv.org/pdf/1511.08893) already uses guessing to characterise degradation. His auxiliary variable, its law and the encoding into the channel input can vary. The approximate corollary bounds an $\ell^1$ error with a dimension factor. VI uses a fixed uniform world and exact TV equality on structured reports.
- [Alvim, Chatzikokolakis, Palamidessi & Smith, example 1, Definition 3.3 and §III.C](https://inria.hal.science/hal-00734044/document) already allow a guess to name one of many overlapping winning sets. Their example reveals a randomly indexed component completely while revealing little about a component fixed beforehand. VI's menu is a posterior gain function $g((W,y),x)=t_W\mathbf1\{Wx=y\}$. The comparison of **two** instruments matched on every fixed linear exact score, and attainment of the full simulation distance, are the sharper requirements.
- [Sakai, Iwata & Fujisaki, Definition 2](https://arxiv.org/html/1904.11721v1#S3) define a posterior uniform on a group coset. [*Direct Sums for Parity Decision Trees*](https://drops.dagstuhl.de/storage/00lipics/lipics-vol339-ccc2025/LIPIcs.CCC.2025.16/LIPIcs.CCC.2025.16.pdf) uses affine leaves. In VI a randomised, stopped transcript also gives constant likelihood on its leaf: fixing the answers fixes the set of compatible independent random seeds. The pushforward of that leaf has $2^{\dim W-\dim(V\cap W)}$ elements. Counting $|V\cap W|$ establishes the collapse formula, including the zero vector.
- [Bertschinger & Rauh, Lemma 8 and Proposition 9](https://arxiv.org/html/1401.3146v1) relate binary-action comparisons to zonotopes. A two-action decision with arbitrary payoffs is richer than predicting a specified bit under exact scoring. The word *binary* alone does not identify the test class.

## 3. Trying to break the headline

### A fixed nonlinear question already separates the two-bit specialists

Ask, “Is the top row zero?” A row reader knows the answer one third of the time and otherwise optimally reports no, with probability of success $3/4$. Its mean is $5/6$. A column reader knows one entry: a one rules out the event, and a zero leaves a fair guess. Its mean is $3/4$. The two tie at $1/2$ when asked to give the top row itself. The loss of equality requires neither probabilistic reporting nor a choice of target.

In fact, take **any** fixed space $W$ of dimension $d$ and an input-independent span drawn on a uniform world. Test the single bit $\mathbf1\{WX=0\}$. On $W\subseteq V$ there is no error. Otherwise at least one bit is missing, so conditional on the record the event has probability at most $1/2$. Always saying no is optimal on this branch. Independence gives

$$
\Pr(\text{Bayes error})=2^{-d}\,[1-\Pr(W\subseteq V)].
$$

Descending from the largest spaces and subtracting the masses of strict superspaces recovers the **entire law of $V$** from these fixed scores. This identification is exact and potentially very poorly conditioned. In the rank-eight construction take a three-space inside one second-family graph. Its projection has dimension three. Two independent inputs already fix the graph in that family; no first-family graph contains this three-space. The advantage on the associated bit is only $2^{-3}/65{,}536=1/524{,}288$. The choice menu yields $63/64$. Existence of a distinguishing test and size of a useful distinguishing effect are different questions.

### A stronger reading of §8 survives the attack

**Audit deduction, now in the manuscript** as §8, Theorem “Answer keys and discovery”, which states it for any revelation fraction $h>2^{-k/2}$; the fair coin here is $h=1/2$. Let $P,Q$ be the input-independent linear instruments with equal one-vector inclusion probabilities, and $X$ uniform. Let $P_+$ publicly substitute a complete reading for $P$ on an independent fair coin. For any fixed deterministic map $f$ from worlds to a finite label set, write $e_P(f)$ for the minimum probability of mislabelling $f(X)$ from $P$. Then

$$
e_{P_+}(f)=\tfrac12 e_P(f)\le e_Q(f),
$$

strictly whenever $e_Q(f)>0$. In the rank-eight graph example this is strict for **every nonconstant** $f$. A list graded jointly for an exact match counts as one label. The claim is for population-optimal decoders and the specified uniform prior.

**Proof.** Given the record, draw a second world $X'$ independently from the posterior. Equivalently, draw $X$ uniformly and set $X'=X+Z$, where $Z$ is uniform on $V^\perp$ conditional on $V$ and independent of $X$. For every binary vector $v$,

$$
\mathbb E(-1)^{v\cdot Z}=\Pr(v\in V).
$$

The characters form a basis, so equal inclusions give identical laws of $Z$ and hence identical joint laws of $(X,X')$. In particular the disagreement probability $C_f=\Pr(f(X)\ne f(X'))$ is common to both instruments, for every $f$.

For a posterior label vector $q$ and $m=\max_j q_j$, $m^2\le\sum_j q_j^2\le m$. Consequently

$$
1-m\le 1-\sum_j q_j^2\le (1-m)(1+m)\le 2(1-m),
$$

with strict upper comparison to $2(1-m)$ whenever $m<1$. Average the lower bound under $P$ and the upper bound under $Q$: $e_P(f)\le C_f\le 2e_Q(f)$. Full revelation has zero error. For a perfect $Q$ prediction, each label indicator would be constant on every coset of every supported kernel. Its Fourier support must then lie in every supported span. Each nonzero vector belongs to at most a $1/256$ fraction of the graphs, so only constant indicators qualify. ∎

The loss inequality is classical; see [Gneiting, equation (1), on Cover–Hart](https://arxiv.org/pdf/1206.3381). The application uses equality of posterior-copy laws. Equivalently one can extend weak dominance to metric losses on labels by using the triangle inequality on two posterior draws and bounding Bayes risk by the risk of guessing from a draw. Strictness above uses exact scoring.

On the offered graph menu, a world has a valid completion for **each** named graph. No deterministic single label captures all those accepted answers. Here $P_+$ earns $(1+1/64)/2=65/128$ against 1. The gap $63/128$ is the exact directed deficiency: on a complete reading simulate $Q$ exactly, and on the other branch use the old optimal simulator. This gives the matching upper bound. The average information about $X$ is 12 versus 8 bits. The comparison deliberately changes the observation budget. Giving a learner an unpriced option to read the entire world whenever it wishes would be a different experiment.

### How much could a clever single-answer examination recover without the subsidy?

For the original pair each graph family has $p_*:=\max_{v\ne0}\Pr(v\in V)=2^{-8}$: fixing a nonzero first coordinate makes the image uniform and vertical nonzero vectors never occur. Conditional expectation of a character given the report retains that character exactly when $v\in V$ and otherwise kills it. Orthogonality therefore gives $\operatorname{Var}(\mathbb E[h(X)\mid V,VX])\le p_*\operatorname{Var}(h(X))$ for any real function $h$.

Apply this to each label indicator, with prior vector $\pi$ and posterior $q$. The gain over always guessing the common modal label is at most $\mathbb E\|q-\pi\|_2\le\sqrt{p_*(1-\|\pi\|_2^2)}$. Both instruments lie above the same baseline, so their scores on **any one** exact single-label question differ by at most $1/16$. For a binary label the gain is at most $\mathbb E|q_1-\pi_1|\le1/32$. This is the maximal-correlation mechanism of [Li & El Gamal, Theorem 1](https://arxiv.org/html/1412.5374v4), specialised here by computing the spectrum. These are upper bounds, not claimed sharp. Compare the multiple-answer gain of $63/64$ at equal information.

### Independent finite check

Four independent fair bits fill the top left 2 × 2 square of the 3 × 3 board. Even parity in every row and column determines the other cells, yielding 16 equally likely worlds. Exhausting the $2^{16}-2$ nonconstant Boolean truth tables gave 11,136 row wins, 43,262 ties and 11,136 column wins before the subsidy. After giving either side a full reading on a fair coin it won all 65,534 comparisons against the other. The following standalone Python calculation groups worlds by their literal readings, with no import from `check.py`. Errors count equally weighted world–line pairs out of 48. Equality of the posterior-pair counts is a separate check, valid for any relabelling of the worlds.

```python
from collections import Counter
from itertools import product

# World x has upper-left block (a,b;c,d). Keep two entries per line.
def signals(x):
    a,b,c,d = [(x >> i) & 1 for i in range(4)]
    return ((a,b),(c,d),(a^c,b^d),(a,c),(b,d),(a^b,c^d))

cells = [[sum(1 << x for x in range(16) if signals(x)[j] == y)
          for j in family for y in product(range(2), repeat=2)]
         for family in (range(3), range(3,6))]
assert all(m.bit_count() == 4 for C in cells for m in C)

def errors(f,C):
    return sum(2-abs(2-(m & f).bit_count()) for m in C)

def common_pairs(C):
    return Counter((x,y) for m in C for x in range(16) for y in range(16)
                   if (m >> x) & (m >> y) & 1)

assert common_pairs(cells[0]) == common_pairs(cells[1])
assert [errors(0x1111,C) for C in cells] == [8,12]
counts = Counter()
for f in range(1,2**16-1):
    r,c = (errors(f,C) for C in cells)
    assert r < 2*c and c < 2*r
    counts[(r>c)-(r<c)] += 1
print(counts[-1], counts[0], counts[1])
```

## 4. Proof ledger for the remaining claims

### Incidence geometry and the size of a witness

[Etzion & Silberstein, Lemma 4](https://arxiv.org/pdf/1102.2593) give unique coverage of eligible subspaces by a lifted MRD code. [Krotov, Theorem 1](https://arxiv.org/html/1512.02592v2) minimises the cardinality of a subspace bitrade. His quantity counts both sides of an unweighted incidence trade. VI permits probability weights and asks how many rank-$k$ answer options are needed to realise the *largest value gap*. Substituting the trade minimum for the number of options would drop the cross-intersection requirement.

At `paper.tex:243`, match the two random $r$-subspaces with probability $1-\epsilon$ and sample the parent spaces conditionally. Successful matching gives at least $2^{r-k}$ completion probability, failure at least $2^{-k}$. Conditioning on the available parent implements the coupling independently of the state. For equality the difference of two maps in a family has degree at most $2^{r-1}$, while a cross-family difference has degree exactly $2^r$. Interpolation on $r$ independent inputs and the root bound force precisely the stated extremal intersections. Mixing a vertical space into the first law changes the shadow TV by the mixing weight and attains the displayed direction. Equality in both directions is needed only at zero contamination.

At `paper.tex:266`, the matched simulator earns at least $sB_Q$, $s=2^{r-k}$, since the conditional probability of correct simulation given each coupled pair and input is at least $s$. A full $1-s$ gap requires $B_Q=1$ and $B_P=s$. At equal rank every target-support member must itself be offered at unit price. For each old span all its $r$-subspaces are covered, and two cannot be covered by the same new span without forcing an intersection larger than $r$. Hence the lower bound at $(8,2)$ is $255\cdot254/(3\cdot2)=10{,}795$. The exhibited menu has 65,536 options. **The gap between those counts is unresolved by this proof.** Writing down the entire menu in a prompt is unnecessary when it has an algebraic description.

### Where the reductions stop

- **Adaptive observations (§4.3).** The affine-leaf valuation survives adaptive stopping. The input-independent simulation theorem generally does not. Reading bit 1 and using its value to select between bits 2 and 3 gives the same marginal span law as reversing that branch on a uniform world. The requested branch bit still separates the raw experiments by $1/2$. A delayed mask restores equivalence to a span lottery by making the inspected world uniform independently of the true one. Masking removes precisely the content dependence one might wish to investigate.
- **Statistical witness (§4.2).** The stated Hoeffding allowance has the correct squared-range sum $1/n_P+1/n_Q$ for a frozen menu and independent samples of bounded ceilings. A difference on paired worlds is one variable in $[-1,1]$ per independent pair. Applying the independent-arm formula to repeated decodes of a shared record is unjustified. A pairwise lower bound need not lower-bound a repertoire gain if the earlier learner had another policy.
- **Reserve (§6.1).** [I](../../papers/capacity/paper.tex) and [II](../../papers/mathematics/paper.tex) give the zero-supply reserve law after setting $\sigma=0$. Integrating $R d^2=-(d^2)'/(2b)$ gives the stated stock equation. For $\lambda>0$, $I_\infty$ is finite and positive; equality at the threshold gives asymptotic attainment only. Subtracting the two availability equations gives $e'=-\gamma Re+\mu z^\mu$ and $0\le e\le\mu t$. Every positive constant loss rate yields eventual extinction. The case $\mu=0$ stipulates perfect retention once acquired. This proves lack of uniform discrimination over arbitrarily slow alternatives at fixed precision and horizon, not equality of noiseless trajectories or a biological mechanism for permanent storage.
- **Timing (§6.2).** [V, §3](../../papers/observation/paper.tex) supplies the needed uniform late-restart statement under the common initial distribution and hard request cap. For $B(n)=\lfloor\sqrt n\rfloor$ the scheduled series converges while the cap diverges. A binary target of TV 1 and an old source of TV at most $e_s$ require worst simulation error at least $(1-e_s)/2$ by contraction. Ignoring the source and mixing the two target laws gives the upper bound $1/2$. The order of limits matters: an entire future record from a late restart is available.
- **Calibration (§7).** [III](../../papers/evidence/paper.tex) already separates conditional purchase from unconditional purchase. In VI the fair old rule hits the correct direction half the time. Convert fraction $z$ of the wrong half and guess the remaining transverse bit; failure probability $z/4$ matches the value lower bound. The simulator is allowed to use the disclosed commission at the end. If the commission is known before sampling, or the instrument also reports its private calibration state, the experiment has changed.
- **Repeated observations (§9.3).** The signs give $uw/c=m^2$ and $w/v=j$ when denominators are nonzero under the specified independence assumptions. The sign of $m$ is lost, $v/u$ also involves unequal reliabilities, and targeting correction to initially wrong answers breaks the factorisation. Randomising the earlier examination identifies its mean effect without identifying those latent parameters.

**Verification boundary.** The [committed verifier](check.py) exhausts the 16 worlds and 67 target spaces of the small board, compares seven pairs of menu and unrestricted optimisation problems, checks the branching example, works in the field of eight elements for its rank-three graph examples, and enumerates the calibration and delayed-sign models. It does not enumerate rank-eight channel pairs or verify a theorem about all compact repertoires. The earlier separate rank-eight check considered the 65,536 *difference polynomials*, not $65{,}536^2$ graph pairs one by one. The 65,534 Boolean questions above are a third, distinct count.

## 5. What experimental work has already been done?

The relevant predecessors use different nouns for nearly the same intervention. A teacher supplies a resource, a feature-acquisition researcher replaces the classifier, and an agent evaluator hands back a trajectory. All three can separate a failure to obtain evidence from a failure to exploit it. Whether the replay has the same informational content and whether an optimal score can be computed for each record are further questions.

| Primary source and locator | What it already supplies | What to distinguish in AUXESIS |
|---|---|---|
| [Rainforth et al., *Modern Bayesian Experimental Design*, design objective](https://arxiv.org/html/2302.14545); [Javdani et al., AISTATS 2014](https://proceedings.mlr.press/v33/javdani14.html) | Optimising expected utility of acquired data; overlapping decision regions where any one containing all remaining hypotheses suffices. | For a unit menu each action defines a region $\{x:Wx=y\}$. Certainty is a decision-region problem. VI prices partial success at a fixed budget and compares instruments. |
| [Choudhury et al., BED-LLM, §§3–4](https://proceedings.iclr.cc/paper_files/paper/2026/file/87eb265e8898a7e245d61f01cea4d906-Paper-Conference.pdf); [Lee et al., DIVA](https://arxiv.org/html/2610.32181v1) | LLM queries selected by expected information gain or the decision value of buying a check. | All independent noiseless parity looks can supply a bit while yielding different eventual decision values. This is a controlled contrast with entropy reduction. |
| [Dutta, Ramachandran & Sra, Optimal Question Asking](https://arxiv.org/html/2608.19202); [Tang et al., Ask2Decide, §2](https://arxiv.org/html/2611.13015v1) | Exact finite posteriors and a dynamic-programming query oracle; solver-labelled regret of hidden facts, zero-value twins and complete-information controls. | An exact optimal conditional payoff on the *joint record* differs from an optimal query policy, or the marginal cost of omitting one fact. Exact evaluation itself has precedents. |
| [Guan, *Choosing Between Information Bundles*, experimental design](https://economics.indiana.edu/documents/choosing-between.pdf); [Schütz et al., AFABench, §3.2](https://arxiv.org/html/2508.14734) | Human bundle use, assessment and choice measured separately; acquisition policies evaluated by internal predictors and a shared external predictor. | A common fallible decoder can systematically prefer familiar records. A mathematical optimum anchors the same comparison independently of any decoder. |
| [RAGGED](https://arxiv.org/html/2403.09040); [ExplorationBench, conditions and Fig. 4](https://arxiv.org/html/2609.30199v2#S4) | Multiple retriever–reader configurations; autonomous, own-best replay, fixed-probe, no-feedback and open-book comparisons in executable alien worlds. | Neither the crossed table nor replay alone can be the claim. Own-best selection introduces a different comparison from replay of every sampled record. |
| [AdaExploreBench, §5](https://arxiv.org/html/2610.25950#S5); [ActSpace-Bench](https://arxiv.org/html/2611.31215) | Forced probing versus sufficient evidence; same-budget random and oracle routes to separate exploration from spatial reasoning. AdaExploreBench explicitly says probe quality was not directly measured. | Price what was actually acquired, including failed investigations, rather than inferring informativeness solely from the effect of a hint. |
| [(EXPLO)²-Bench](https://arxiv.org/html/2604.13151); [NewtonBench, ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/a0e1c2c40fc245b5fe7251ea33fbb045-Abstract-Conference.html) | Exploration/exploitation error attribution on maps and task graphs; interactive discovery under counterfactual physical laws. | A verifiable final answer need not imply a computable posterior ceiling. Treat transfer out of finite worlds as a further claim. |
| [*The Scheduler Is a Hidden Retriever*](https://arxiv.org/html/2610.26310v1); [*The Replay Gap*](https://arxiv.org/html/2608.08239) | Changing delivery order can redirect subsequent search; replacing an intermediate policy can change the trajectory being scored. | Freeze the entire record and intervene at terminal decoding only. A new interactive policy needs its own rollout. |
| [J. X. Wang et al., *Learning to reinforcement learn*](https://arxiv.org/html/1611.05763v3); [Liu et al., DREAM](https://proceedings.mlr.press/v139/liu21s/liu21s.pdf); [Jiang et al., LAMER](https://proceedings.iclr.cc/paper_files/paper/2026/file/06c6b876c4890d4d57442365d7e6d864-Paper-Conference.pdf) | Learning a fast learning process, decoupling exploration from exploitation, and training language agents to explore and adapt across episodes. | Distinguish the repertoire attainable after a change from a strategy expressed while a transcript is still available. |
| [Oudeyer, Kaplan & Hafner, 2007](https://www.pyoudeyer.com/ims.pdf); [Baranes & Oudeyer, SAGG-RIAC](http://www.pyoudeyer.com/ActiveGoalExploration-RAS-2013.pdf); [*Humans monitor learning progress*, 2021](https://www.nature.com/articles/s41467-021-26196-w) | Prediction progress, self-generated goals and empirical human task choice based on competence and learning progress. | The motivation to select an activity, the speed of improvement and the subsequent set of achievable experiments are distinct quantities. |
| [López-Paz & Ranzato, GEM, transfer metrics](https://arxiv.org/pdf/1706.08840); [Schwartz & Martin, studies 1–2](https://aaalab.stanford.edu/assets/papers/2004/Inventing_to_prepare_for_future_learning.pdf); [examinee-selected items in IRT](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0191600) | Forward and backward transfer, learning during assessment, and selection effects when examinees choose items. | Directional simulation asks for preservation of all experiments in a specified class. A finite matrix of task accuracies tests a smaller proposition. |

### The biological boundary

[Yamaguchi et al., Fig. 7e–f](https://www.nature.com/articles/ncomms2088#Fig7) establish the critical comparison in chicks: day-four T₃ enabled day-eight imprinting where T₃ immediately before day-eight training did not. [Roig et al.](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0044594) studied practice adjacent to exercise or rest and later retention of the practised motor skill. Neither study measures directed experiment substitution. Generating a new key weeks after assignment rules out retention of that particular key during the interval. It leaves open a change in attention, motivation, task familiarity or capacity for learning the rule. This was a targeted boundary check, not a priority review of the entire exercise or developmental biology literature.

## 6. What would justify an empirical claim?

**First establish that the agent had a genuine acquisition problem.** If the agent knows an eligible target and may query its entire basis within budget, it can select the basis, copy the answers and score one. Raising the rank need not increase difficulty. In the theorem the two graph families are *different instruments*; imposing them on two models would manufacture the result. Equalise feasible observations, cost and disclosure time. A witness on the induced records is a property of the resulting policies under those conditions.

**Separate three choices.** For unit prices write $b=\max_W c(V,W)$, $s=c(V,W_{\rm chosen})$ and $a$ for realised correctness. Then $b-s$ is a target-selection loss and $s-a$ is a signed outcome residual. Only the latter's conditional expectation is a decoding shortfall. A lucky answer can give $a>b$. Reporting all of $B-A$ as a computational failure confounds choosing an unnecessarily difficult question with missing an answer one could have supplied. Neither quantity gives the value of the optimal acquisition policy unless that policy has separately been solved for.

**Demand a replay diagonal.** Hand each complete canonical record to every decoder, including a fresh invocation of the investigator itself, with identical public context and no private deliberation. Compare live self-use to fresh self-replay before interpreting the off-diagonal. A model can lose an advantage by losing its working state. Conditional on a frozen record, differences between decoders are differences of use; allowing another search step changes the estimand. Score the optimal ceiling independently. Analyse whole independent worlds or training histories as clusters, not every cell of the matrix as a new draw.

**Do not confuse the sign flip with independent validation.** Under the blind in §7, valid and reversed inputs have identical observable laws and complementary hidden goals. The reversal contrast is forced for *every* policy. It can catch leakage or a broken blind; it cannot on its own identify an internal rule. Clear a stateless model's only record of a uniformly random key and its expected valid ceiling returns to $3/4$ on the nonzero held-out contexts. Preserve an explicit, bounded memory channel or label the condition as in-context inference. The existing learner stores the surviving keys explicitly (`check.py:238–279`).

**Make failure informative.** A model can acquire better records with no improvement in final answers, acquire identical records and decode them better, or exchange one useful habit for another. If a common fresh decoder and the exact ceiling disagree about which records are superior, decoder compatibility is a live explanation. If the agent ranking vanishes under fixed nonlinear controls, the original linear exam was a poor comparator. A gap on one menu is evidence of a gain there; calling it enlargement also requires evidence about losses in the reverse direction.

## 7. Recommended claim and search limits

> For input-independent random linear reports of a uniform binary world, a priced choice of exact linear completions attains the full directed simulation error, also after optimisation over convex repertoires. Matching low-order subspace incidences can conceal a sharp loss on that examination. With a specified information subsidy, the inferior instrument on the menu can outperform its rival on every nonconstant deterministic single-answer task.

Before using the last sentence as a publication claim, put the posterior-copy argument to independent mathematical review. The result compares instruments and optimal use under specified rules. No inference about a performance plateau in deployed LLMs follows from the example. The empirical opportunity is to see whether these controls identify a **real reversal of substitutability** when two agents have the same freedom to investigate.

This was a targeted, adversarial search of open primary papers, preprints and proceedings, including the vocabulary of tagged experiments and source sets, randomisation, guessing games, quantitative information flow, coset erasures, binary decision orders, subspace trades, lifted codes, maximal correlation, decision regions, feature acquisition, active discovery, replay, transfer and curiosity. The dated versions matter: a preprint can defeat a priority claim without having passed peer review. No comprehensive subscription-index search, external referee certification or exhaustive non-English search is implied. In particular, older invariant-experiment results, restricted gain-function comparisons and rank-metric design theory warrant specialist review. A precursor would displace the strongest candidates if it established the same uniform-prior restricted witness, the sharp incidence-constrained error with equality, or the same single-answer dominance coupled to a multiple-answer reversal. No live agent experiments or clinical studies enter this audit.
