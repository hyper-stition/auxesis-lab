# AUXESIS · Phase 2 — The price of prescribing the answer

[Proof checks](check_phase2.py) · [Phase 1 and priority review](NOVELTY.md) · [Paper VI](paper.tex)

An examiner may be perfectly willing to accept any true answer and still insist that all successful candidates give the same one. Relaxing the second requirement changes the comparison of investigators. In the example developed below, an investigator who loses on every nonconstant question with a unique correct answer can nevertheless earn almost the entire available reward more than the winner when each may select a question from the menu after observation. We compare information channels with optimal decoders. A correct answer earns the stated reward even if the decoder had to guess. The extra information given to the winner can tend to zero **in bits**.

Two prices enter this result. The price of a guarantee over all channels is revelation of the whole world on half the trials. The price for the particular instruments in Paper VI falls exponentially with the number of bits observed. Confusing the two would turn a worst-case theorem into a very expensive prescription for an experiment.

This note concerns the distinction between a function and a relation. In an answer-key examination the examiner fixes $f$ and pays for $a=f(X)$. In a discovery examination the examiner fixes a relation and pays for any pair $(w,y)$ satisfying $y=f_w(X)$. In both cases the rule can be public before observation. The same action set, verifier and costs must be available to the investigators being compared. Free invention of the criterion of success would make an empty statement an excellent discovery. The examples concern ideal use of information; §5 separates that quantity from the behaviour of an actual solver.

## 1. What two posterior draws determine

Let $X$ have prior $\pi$ and let $E$ be a channel with report $Y$. A report may include the whole transcript of an adaptive investigation. Write $p=\Pr(X=\cdot\mid Y)$ and define the **posterior-copy law**

$$K_E(i,j)=\mathbb E[p_i p_j].$$

It is the joint distribution of two conditionally independent worlds drawn from the posterior, or equivalently of the real world and one posterior copy. Its marginals are $\pi$. We compare channels under a common prior, deleting null states. Distances below are total variations of the **joint laws**, half the entrywise $\ell^1$ distance. For the conditional copy kernels this is the prior-weighted mean row TV; a uniform row bound suffices. A single scalar collision rate $\Pr(X=X')$ is much less informative.

The experiment $E_h$ draws a public independent coin and with probability $h$ reveals $X$ in place of running $E$. Only the resulting report is available. A deterministic answer is then known on the revelation branch. This operation differs from letting the investigator call for complete information on difficult cases.

### Theorem 1. A sharp comparison for arbitrary experiments

For a deterministic label with at most $M\ge2$ values, let $e_E$ be its Bayes error, $u=1-1/M$, and $C_E=\Pr_{K_E}(f(X)\ne f(X'))$. If $\operatorname{TV}(K_P,K_Q)\le\epsilon$, then, writing $t=e_Q$,

$$e_{P_h}-e_Q\ \le\ (1-h)\min\{u,\ 2t-t^2/u+\epsilon\}-t. \tag{1}$$

For every $t\in[0,u]$ and every tolerance the bound is attainable over finite experiments. In particular, at equality of copy laws, half revelation wins strictly whenever the rival can err, with margin at least $t^2/(2u)$. Under perturbation the half-revelation excess error is at most $\epsilon/2-t^2/(2u)$. Uniform strictness without an error floor does not survive an arbitrarily small perturbation.

**Proof.** For a posterior label distribution $q$ let $v=1-\max_i q_i$. Since $\sum q_i^2\le\max q_i$ and the other $M-1$ probabilities have sum $v$,

$$v\le 1-\sum q_i^2\le 1-(1-v)^2-v^2/(M-1)=2v-v^2/u.$$

Averaging and using concavity yields $e_E\le C_E\le 2e_E-e_E^2/u$. Disagreement is an event, so $C_P\le C_Q+\epsilon$. The revelation branch costs no errors. This proves (1).

For equality choose the label as the state, uniform on $M$ points. Under $Q$ the reported label is correct with probability $1-t$ and otherwise uniformly wrong. Every posterior is a permutation of $(1-t,t/(M-1),\ldots,t/(M-1))$. Let $P$ erase everything with probability $\alpha=\min(1,(2t-t^2/u+\epsilon)/u)$ and reveal the state otherwise. Its error and disagreement are both $\alpha u$. Each copy law is constant separately on and off the diagonal, so their TV equals the absolute difference of the disagreements. The constructed difference lies in $[0,\epsilon]$ and all the required bounds are equalities. ∎

**Scope and attempted breaks.** The proof needs only conditional probabilities of the finite labels. It applies to all channels on standard Borel spaces with regular posteriors, arbitrary priors, nonlinear sensors, random stopping and history-dependent choices. On such spaces $K_E$ means the integral of the product posterior. For general measurable labels the lower bound on disagreement still follows from the maximal atom and the upper bound uses $u=1$; use the diagonal of a standard Borel label space. The result requires no assumption on how observation was optimised. For *all finite labels* it even suffices to control $\sup_f(C_P-C_Q)$, a one-sided discrepancy over partitions. For binary labels these are cuts. Equality on all cuts determines the joint law: disjoint sets $A,B$ have $2K(A,B)=[C(1_A)+C(1_B)-C(1_{A\cup B})]/2$ by symmetry, and marginals give the diagonal blocks. Conversely TV controls every cut. On four uniform states revealing the first bit or the second gives the same scalar collision probability but errors zero and one half on the first bit. At $t=0$ the erasure construction attains the perturbation penalty $\epsilon/2$ for $\epsilon\le u$.

### The price of strictness

For equal copy laws on a finite space, the graph joining states with $K(i,j)>0$ is connected exactly when every nonconstant finite label has positive error: zero disagreement means the label is constant along each edge. If both channels reveal a component identity perfectly, no subsidy can improve on the rival there. This qualification is essential even for a large state space.

For a fixed finite pair with $e_Q(f)>0$ on all nonconstant labels under consideration, strict dominance is exactly

$$h>\max_{f:e_P(f)>0}\left(1-\frac{e_Q(f)}{e_P(f)}\right). \tag{2}$$

An empty maximum is $-\infty$; intersect the answer with $[0,1]$. The endpoints follow by multiplying $e_P$ by $1-h$. With matching laws on a connected finite space the maximum is strictly below $1/2$. Over **all** such pairs no smaller universal number works: in the sharp example with $\epsilon=0$ the threshold for the identity label is $1-1/(2-t/u)$, approaching $1/2$ as $t\downarrow0$. This holds for each fixed $M$, including two. A very small absolute error can determine a large relative subsidy.

Equation (2) is computable without representing every answer string. For a partition into label cells $A$, accuracy is $\sum_y\max_A\sum_{x\in A}\pi_x E(y\mid x)$. Enumerating unlabelled partitions with at most $M$ cells gives an exact finite test, usually an expensive one. The 3 × 3 board has 16 equally likely states: four independent fair bits fill the top left 2 × 2 square, and even parity in every row and column fixes the remaining cells. With either direction subsidised, [the verifier](check_phase2.py) computes the binary threshold exhaustively. The large-family bounds below avoid this enumeration.

### Theorem 2. Which losses travel with the copy law?

For a metric on a finite label space of diameter $D$, with the labels themselves admissible reports and metric loss, half revelation leaves excess Bayes risk at most $D\epsilon/2$. With matching laws it wins strictly against positive risk. For normalised proper losses (zero loss at a correctly announced point mass), a different criterion is exact: on a finite label simplex the expected Bayes risk is determined by the copy law for every experiment and prior **if and only if** the Bayes entropy is a polynomial of degree at most two on that simplex.

**Proof.** In any posterior a random label drawn from it is an admissible guess, so the optimal risk is at most mean pairwise distance. The triangle inequality through an optimal label bounds the latter by twice the optimal risk. For nonzero risk the diagonal event of two identical labels different from the optimal one gives strict slack. Pairwise distance lies in $[0,D]$, giving the assertion by integration. The weak comparison extends to integrable metric losses with matching laws by taking infima, without the finite-label strictness argument. This use of a random guess belongs to the [Cover–Hart family](https://arxiv.org/pdf/1206.3381).

For a proper loss let $H(q)$ denote its conditional Bayes risk. All second moments of the label posterior are entries of the coarsened copy law; their row sums include first moments. Thus every quadratic works. Conversely, if $H$ is outside the span of $q_iq_j$, choose finitely many evaluations separating it from that span: take a basis of the evaluation vectors for the quadratic functions, fit $H$ there, and append a point where the fit fails. A signed linear combination of these evaluations annihilates every quadratic but not $H$. As constants and coordinates are in the span, its positive and negative parts have the same mass and barycentre. Normalising gives two posterior lotteries with equal copy law and different mean $H$. Any such finite lottery $(w_j,q^j)$ is realised by $E(j\mid i)=w_jq^j_i/\pi_i$ on the support of its barycentre. ∎

For a given finite label copy law $K$, this argument also gives an exact, if implicit, test for **any** continuous posterior risk, including whether a factor other than two works. Take the smallest and largest $z$ with $(K,z)$ in the convex hull of $(qq^\top,H(q))$. Both endpoints are realised by finite lotteries: linear dependence removes excess support points while preserving moments and mass, leaving at most $M(M+1)/2+1$ points since the matrix entries sum to one. Compactness then gives attainment. Every ordered pair in that fibre obeys a subsidy $h$ precisely when $(1-h)z_{\max}\le z_{\min}$. This characterisation is broader than the quadratic equality criterion.

**Attempted break.** Brier loss has $H(q)=1-\sum q_i^2$ and the two unsubsidised risks agree exactly. Log loss is strictly proper as well. Put a binary symmetric channel of crossover $t$ on the subsidised side and the matching erasure channel on the other. Their entropies in bits are $H_2(t)$ and $4t(1-t)$ respectively. The ratio tends to infinity since $H_2(t)\ge t\log_2(1/t)$. No fixed $h<1$ works for log loss. Properness alone buys no factor-of-two comparison. These results assume a deterministic truth given the world; an irreducibly random future label need not be settled even on the full-information branch.

## 2. How little extra information can suffice?

Let $\rho_E$ be the operator norm of conditional expectation from centred square-integrable functions of the world to functions of the report. It lies between zero and one. The squared norm on each test function $g$ is $\int g(x)g(x')\,dK_E$, so matching copy laws give a common norm. Here the norm controls a **relative** improvement, which matters for rare answers where even a very small absolute difference could require a large subsidy.

### Theorem 3. A spectral price and a nonlinear reversal

For a finite label with no-data error $u_0=1-\max_i\pi_i^f$, where $\pi^f$ is its label distribution, the improvement $u_0-e_E$ is at most $\rho_E$ and at most $\rho_E/2$ for binary labels. In fact, for **every** label count,

$$u_0-e_E\le\rho_E u_0. \tag{3}$$

Consequently **any** instrument subsidised at $h>\rho_Q$ beats $Q$ on every nonconstant finite label. Equality of copy laws is unnecessary for this part.

**Proof.** Write $a$ for the true label distribution, $b$ for the distribution of the optimal guess and $d=a\cdot b$ for the chance agreement of independent draws. The excess of actual agreement over $d$ is the sum of covariances of corresponding label and guess indicators. Centre both vectors, condition the first on the report, and apply Cauchy–Schwarz. The excess is at most

$$\rho_E\sqrt{(1-\|a\|^2)(1-\|b\|^2)}\le\rho_E(1-d),$$

by the arithmetic–geometric mean inequality and $\|a-b\|^2\ge0$. Since $d\le\max_i a_i$, success is at most $\rho_E+(1-\rho_E)\max_i a_i$. Even a subsidised observer who always guesses the modal label on ordinary trials improves by $hu_0$. ∎

**Attempted break.** The coefficient cannot generally be lowered given only $\rho$: on a uniform alphabet, copy the input with probability $\rho$ and otherwise output an independent uniform letter, hiding the coin. Centred conditional expectation is multiplication by $\rho$, and guessing the report attains (3) for the identity label. In contrast, bounding the absolute gain and dividing by the error of a very rare label gives a useless unbounded estimate. The relative form of (3) is what prevents this failure. The absolute bounds have the classical [maximal-correlation interpretation](https://arxiv.org/html/1412.5374v4#S3).

### A construction without binary linear observations

Take a uniform point $(x,y)$ in a field plane of order $q$, and $2\le d<q$. One observer receives a uniformly random polynomial of degree below $d$ passing through the point. The other receives one of the form $z^d+p(z)$ with $\deg p<d$ through the point. Each report leaves $q$ equally likely points and conveys $\log_2 q$ bits. Offer the second family: the answer is a polynomial containing the point. Its owner succeeds surely. A first-family graph meets a second-family graph in at most $d$ points, and can meet it in exactly $d$ by adding a monic product of $d$ distinct linear factors. The first score is $d/q$. Taking $d=3$ over large odd primes avoids the special additive structure of binary Frobenius powers.

**Proof of matching and separation.** Given the true point, draw a posterior copy. Its abscissa is uniform. At the same abscissa it equals the original point; at another its ordinate is uniform by two-point interpolation. These conditional copy laws agree. The copy operator on a function $g$ is $q^{-1}g(x,y)+q^{-1}\sum_{z\ne x}\bar g(z)$, where the bar averages over ordinates. On centred functions this is $1/q$ times projection onto the part with zero ordinate means. Hence $\rho=1/\sqrt q$. To simulate the second report from the first, add a monic product with a uniformly random $d$-subset of roots. Conditional on containing the true abscissa the translated report is uniform over second reports through the point. Otherwise it misses the point. This matches the menu lower bound on worst-state TV. With $h=2/\sqrt q<1$ the first observer now wins all single-answer exams by (3), while the directed gap is exactly $(1-h)(1-d/q)$. The extra information is $h\log_2 q\to0$ and the gap tends to one for $d=o(q)$. If $d=1$ the first report fixes a constant ordinate and the copy laws differ; this is why interpolation at two points was needed.

**How restrictive is a uniform prior?** For a sequence of finite priors, write $m$ for the largest atom. A bounded $[0,1]$ decision-value gap cannot tend to one unless $m\to0$: a constant decision optimal at the heaviest atom leaves a possible gain of at most $1-m$. Conversely partition the unit interval first into state masses and also into $q^2$ equal consecutive cells labelled by field points. Conditional on the state draw uniformly within its interval, obtaining a uniform latent point. Run either polynomial channel on the point. The posterior state is obtained from the posterior point by the same reverse randomisation in both experiments, so the two state copy laws agree. Conditional expectation contracts in $L^2$, retaining the spectral upper bound. Assign each state a representative cell it meets and verify the polynomial there. Only states crossing a cell boundary can change the reward, with total probability at most $(q^2-1)m$. Thus the unsubsidised gap falls by at most twice this quantity. With revelation the subsidised score is at most $h+(1-h)(d/q+(q^2-1)m)$. Taking prime powers tending to infinity with $q^2m\to0$ proves sufficiency even after the vanishing-probability subsidy. The assertion about vanishing *bit cost* above concerns the uniform plane; unrestricted prior entropy may grow much faster. This is a Bayes-value construction, not a uniform worst-state estimate on the split cells.

## 3. Resolution at equal information

Keep Paper VI's original graph pair. Put $q=2^k$, $1\le r<k$, $F=\mathbb F_q$. A report names a map $L$ and gives $S=x+L^*y$ for a uniform world $(x,y)\in F^2$, where the adjoint is for the absolute trace pairing. Thus it gives the answers on the entire graph of $L$ via $\operatorname{Tr}(zS)$. The two laws choose independent uniform coefficients in

$$P:\ L(z)=\sum_{i=0}^{r-1}a_i z^{2^i},\qquad Q:\ L(z)=z^{2^r}+\sum_{i=0}^{r-1}a_i z^{2^i}.$$

Write $\Delta_2$ for the largest absolute difference of optimal exact scores on a fixed binary function and $\Delta_*$ for the corresponding maximum over all deterministic finite labels. Neither maximisation allows changing the observation law in response to the exam.

### Theorem 4. Sharp exponential scale for the graph pair

The following bounds resolve the exponential rate for fixed $r$, and also when $r=o(\sqrt k)$. Set $s=\lfloor r/2\rfloor+1$, $p=k\bmod 2$. When $2s\le k$,

$$\frac{2^{-s(s-1)-ps}}{100\sqrt q}\le\Delta_2\le\frac1{2\sqrt q},\qquad
\Delta_2\le\Delta_*\le\frac1{\sqrt q}. \tag{4}$$

The upper bounds hold for every $r<k$. Meanwhile the optimal multiple-answer gap and the directed deficiency in either direction are $1-2^r/q$. For fixed $r$ the smallest strict subsidy **infimum** is $\Theta_r(2^{-k/2})$ for binary and for unrestricted labels. In the joint regime $r=o(\sqrt k)$ both gaps on single answers and both subsidy infima are $2^{-k/2+o(k)}$. Whenever $k-r\to\infty$, including regimes outside the matching exponent result, the menu gap tends to one while both upper bounds vanish. The exact optimal dependence on fast-growing $r$ for this square family remains open here.

**Upper bounds and menu.** The conditional expectation of a binary character survives precisely when its frequency lies in the observed graph. By orthogonality, the squared norm on centred functions equals the largest nonzero frequency inclusion probability, $1/q$: a nonzero first coordinate gives a uniform image and nonzero vertical vectors never occur. Both observers improve on the same no-data baseline by at most (3), so their difference is at most the larger improvement. The graph difference across families has degree $2^r$. At any $r$ independent inputs the lower coefficients can be fitted uniquely, since a nonzero difference within a family cannot vanish on their $2^r$-element span. Thus exactly $r$ shared dimensions are attainable and the best menu completion probability is $2^{r-k}$. Translating a random first map by a fixed cross-family difference with kernel of dimension $r$ gives a uniform second map. Filling its remaining bits fairly attains the simulation error, and the menu proves the reverse inequality. The same interpolation proves equal $r$-shadows as in [VI §5](paper.tex).

**A binary witness.** A member of a low-degree family distinguishes the two families at the required scale. Use the bit

$$f_c(x,y)=\operatorname{Tr}\big(x c y^{2^{s-r}}\big),\qquad c\in F^*,$$

with Frobenius indices read modulo $k$. Given $L,S$, substitute $x=S+L^*y$. The variable $y$ is still uniform. The phase becomes a uniformly random linear functional of $y$ as $S$ varies, added to $\operatorname{Tr}(yL(cy^{2^{s-r}}))$. For a quadratic with polar radical of size $Z$, the mean absolute bias over linear offsets is $1/\sqrt{qZ}$. Indeed, square the normalised character sum and group pairs by their difference. Only radical differences survive the average over the first member. On the radical the quadratic is linear, so the square is $Z/q$ on a fraction $1/Z$ of offsets and zero elsewhere. The success advantage over a fair guess is half the absolute bias.

Write $U_j$ for the polar form of $\operatorname{Tr}(\sum_{i=1}^j b_i y^{1+2^i})$ with independent uniform coefficients, and $Z_j$ for its radical size. In the first family the indices range from $s-r$ to $s-1$. Index zero contributes only a linear term, and negative indices fold into the corresponding positives by trace invariance. All positive indices $1,\ldots,s-1$ occur with independent uniform coefficients. For the second family the extra index $s$ has coefficient $c^{2^r}$. Averaging over nonzero $c$ therefore gives $U_s$ conditional on the last **coefficient** being nonzero, even at $2s=k$ where the coefficient representation is redundant. The signed mean score difference is

$$\frac{q}{2(q-1)\sqrt q}\left(\mathbb E Z_{s-1}^{-1/2}-\mathbb E Z_s^{-1/2}\right). \tag{5}$$

At least one $c$ witnesses the absolute value. The next calculation rules out cancellation in (5). The rank-distribution problem belongs to the geometry of finite forms; see [Schmidt (2020)](https://alco.centre-mersenne.org/articles/10.5802/alco.88) for background. The calculation here only needs the following counting argument.

**Radical moments.** For $j\le k/2$ and $0\le l\le j$,

$$\mathbb E\prod_{i=0}^{l-1}(Z_j-2^i)=2^{l(l+1)/2}\prod_{i=0}^{l-1}(1-2^i/q). \tag{6}$$

Count ordered independent $l$-tuples in the radical. For any fixed independent $v_1,\ldots,v_l$, the restrictions $B(v_a,\cdot)$ of $U_j$ have the same law as for a uniform alternating form. To see this, a linear constraint vanishing on all the restricted forms has the shape $\sum_a B(v_a,w_a)=0$. Varying the coefficients and using the nondegenerate trace gives

$$\sum_a(v_a w_a^{2^i}+w_a v_a^{2^i})=0\qquad (1\le i\le j).$$

If $\sum_a v_a\wedge w_a$ were nonzero, ordinary elimination on its alternating coefficient matrix would put it into $b\le l$ independent pairs $u_1\wedge u_2+\cdots+u_{2b-1}\wedge u_{2b}$ (pivot a nonzero pair, clear its two rows and columns, repeat). The equations would make the $b+1$ rows $(u_m^{2^i})_{m=1}^{2b}$, $0\le i\le b$, mutually orthogonal for the nondegenerate alternating pairing of these coordinates over $F$: raise each equation for the index difference to the smaller Frobenius power. These rows are independent over $F$, since a dependence would give a nonzero linearised polynomial of degree at most $2^b$ with $2^{2b}$ roots. A totally isotropic space has dimension at most $b$ by inclusion in its orthogonal complement. This contradiction proves the constraint vanishes on *all* alternating forms. The two restriction images are therefore equal, with uniform laws. Vanishing on the tuple imposes $kl-l(l+1)/2$ independent entries in a basis beginning with the tuple. Multiplication by the number of tuples gives (6), including $j=0$ with the empty tuple.

A nonzero form in $U_j$ has radical dimension at most $2j$. Its radical equation is $\sum_i(b_i y^{2^i}+(b_i y)^{2^{k-i}})=0$; raising to $2^j$ gives a polynomial of degree at most $2^{2j}$ after reducing Frobenius indices. For $2j<k$ distinct outer terms show that only all-zero coefficients give the zero form. For $2j=k$ the dimension bound is automatic. Alternating rank is even by the same pair elimination. Hence the nonexceptional nodes for $Z_{s-1}$ are among $x_i=2^{p+2i}$, $0\le i<s$, and the exceptional value $q$ has mass $q^{1-s}$. For $Z_s$ the only possible further nonexceptional node is $4^s$ when $k$ is even. When $k$ is odd its exceptional mass is $q^{-s}$.

**Evaluation between the nodes.** Put $R(X)=\prod_{i<s}(X-x_i)$ and $C=R(q)/q^s$. The first $s-1$ ordinary moments agree by (6). If $k$ is even, $\mathbb E R(Z_s)=2^s C$. Indeed the left side is a polynomial of degree $s$ in $1/q$ by (6), with leading coefficient $(-1)^s2^{s^2}$. Evaluate the same moment formula for a uniform alternating form on each dimension $0,2,\ldots,2s-2$; the independent-tuple count still holds (both sides vanish for tuples too long). Its radical size must be one of the roots, giving all $s$ zeros. This proves the identity by its leading coefficient.

For $t\ge0$, interpolate $1/(X+t)$ at the $s$ nodes by a polynomial of degree below $s$. Multiplying the residual by $X+t$ and evaluating at $-t$ gives residual $(-1)^sR(X)/[(X+t)\prod_i(x_i+t)]$. The interpolant cancels on subtraction of the expectations. In odd dimension only the exceptional masses contribute. In even dimension the $R$-weighted mass under $U_s$ is $C$ at $q$ and $(2^s-1)C$ at $4^s$, combined if these coincide. It follows that the difference of expectations of $1/(Z+t)$, in the order $s-1$ minus $s$, is

$$\frac{(-1)^s C}{\prod_i(x_i+t)}\left[\frac{q-1}{q+t}-\mathbf1_{p=0}\frac{2^s-1}{4^s+t}\right]. \tag{7}$$

The bracket is positive for all $t$, since $q\ge4^s$; on $[0,1]$ it exceeds $1/3$. Also $C\ge1-\sum_i x_i/q\ge2/3$, and $\prod_i(x_i+t)\le e^{4/3}\prod_i x_i$ there. Integrate (7) against $dt/(\pi\sqrt t)$, using $\int_0^\infty dt/[\pi\sqrt t(X+t)]=X^{-1/2}$ by substitution. Keeping just $[0,1]$ in absolute value and using $\prod x_i=2^{s(s-1)+ps}$ gives (4) through (5), with the constant rounded down.

Finally, adding the adjoint of the fixed top monomial times $y$ to $x$ is a bijection of worlds interchanging the two experiments. Either sign of a binary gap is therefore available. To overcome a disadvantage $g$ on a binary test the subsidy must satisfy $he_P>g$, hence $h>2g$. The upper price follows from (3). This finishes the rate assertions. ∎

**Adversarial cases.** At $r=1$ the first polar form vanishes; treating a random linear phase as a balanced quadratic would erase the witness. At $k=2s$ the two exceptional nodes coincide; counting the zero form as if every coefficient representation were unique gives the wrong mass. The verifier compares literal bit predictions with the moment calculation at both boundaries. For odd $k$ with $r=k-1$, $2s>k$ and the shifted indices can fold together. No lower bound from (5) is claimed there. For any $r<k$, testing whether $WX=0$ on an $(r+1)$-space in a second graph still gives a nonzero gap $2^{-(r+1)}q^{-r}$: interpolation fixes its unique containing second graph, and no first graph contains it. On a missing dimension the Bayes rule can always say no, as in [Phase 1](NOVELTY.md).

### The ambient dimension changes the extremal question

At $k=8,r=2$, the exact average signed binary gap in (5) is $2737/655360$. To reproduce the fraction, the radical sizes for $U_1$ are $1,4,256$ and for $U_2$ are $1,4,16,256$. Solve (6) including total mass in each case, fixing the zero-form masses at $1/256$ and $1/65536$ respectively, then substitute into (5). Consequently the infimum subsidy is at least $2737/327680$ even on binary tests, while (3) guarantees all finite-label wins for $h>1/16$. For example, $h=1/8$ gives nine bits on average and a menu score $71/512$ against certainty. As $k$ grows, taking $h=2/\sqrt q$ gives $k h\to0$ extra bits and a menu gap $(1-h)(1-2^{r-k})$. The coincidence of collision laws alone would have cost $k/2$ extra bits to guarantee the same ordering across arbitrary channels.

Without the square-world restriction the infimum of the equal-information single-answer gap is **zero even at fixed $k,r$**. Embed the $k$-dimensional input of the graph as a binary subspace of $\mathbb F_{2^m}$ for any $m\ge k$ and use coefficients in that larger field. The question space now has dimension $k+m$ and the reported graph still has rank $k$. The interpolation and root arguments are unchanged; a nonvertical vector with nonzero input occurs with probability $2^{-m}$. The bounds become $2^{-m/2}$ and $2^{-m/2-1}$ at the very same menu gap. Zero cannot be attained by distinct finite span laws: the fixed event $WX=0$ recovers every containment probability, and descending subtraction recovers the law. Enlarging the world in this way increases the description length of the instrument even as the number of observed bits stays fixed.

## 4. A verifier with a short answer sheet

For the graph exam in §3, publish the field representation, $k,r$, and family bit $j$ before the run. Keep the world $(x,y)$ private. The submitted target is an ordered tuple of $r$ field words; the leading coefficient is fixed by $j$. Require exactly one further field word $v$ as completion. Accept precisely when

$$v=x+W^*y,\qquad W^*y=\sum_{i<r}(a_i y)^{2^{k-i}}+j\,y^{2^{k-r}}. \tag{8}$$

This is a procedural verifier of a true answer. A stronger request, that the answer *follow from the record*, needs a different check. For that request submit a binary matrix $H$ expressing the target rows as combinations of the actual logged observation rows. Check $W_{\rm rows}=H V_{\rm rows}$ and $v=H v_{\rm obs}$ in the corresponding bit coordinates. The verifier builds those rows itself, including the identity block of the graph, and uses authenticated logs. A hidden-world grading service needs no such matrix to score correctness. Mixing up these two services would turn every lucky completion into a proof.

**Proof and adversarial inputs.** Invariance of trace under Frobenius gives $\operatorname{Tr}(az^{2^i}y)=\operatorname{Tr}(z(ay)^{2^{k-i}})$, hence (8) checks all $k$ answers at once. The matrix check is sound by multiplication; if a target row is outside the observed span, a null vector of the record flips that row, proving completeness of the criterion for logical entailment on the uniform world. With polynomial-basis arithmetic, even schoolbook multiplication and repeated squaring take $O((r+1)k^3)$ bit operations per completion; Gaussian elimination and the matrix certificate are polynomial too. At $(8,2)$ the completion service reads three bytes, with fixed field tables and a constant operation count. Malformed lengths, alternative leading coefficients, out-of-range encodings and multiple attempts are rejected. Scoring neither searches the 65,536 targets nor lets the solver define their rank. A zero completion can be correct by chance; a zero-row target cannot be submitted.

## 5. Measuring the value of a record

In Paper VI the useful counterfactual is what a fully competent solver could have earned from the very same record. Conditioning on the answer actually attempted gives a second counterfactual. The difference between them prices a decision about what to pursue.

For one trial write $b=\max_W c(V,W)$, $s=c(V,W_{\rm chosen})$, $a=1\{\text{accepted}\}$ and $c(V,W)=2^{\dim(V\cap W)-k}$. Set $s=0$ on an invalid target, retain its value for a valid target with a malformed completion, and record all failures. In a matched graph family $b=1$; across the two families $b=2^{r-k}$; after revelation $b=1$. Compute $s$ from the rank of the difference of the two maps, or ordinary row reduction. This is where the structure of the exercise saves the search over targets. For an arbitrary implicit menu, an efficient membership test alone gives no such oracle for $b$.

### Theorem 5. Paired estimation and the price of observing only wins

Suppose each trial is a fresh uniform world, and each policy uses only its private random coins and the logged evidence, with no correctness feedback before commitment. In a linear transcript, conditional on the coins and report, worlds satisfying the logged equations are equiprobable: each induces exactly the same path by induction on its prefixes. This permits adaptive linear queries. If the policy also sees a correlated hint, the hint must be included in the conditioning. The following decomposition applies whenever the evaluator knows the conditional success ceilings for the record and chosen target:

$$\mathbb E a=\mathbb E b-\mathbb E(b-s)-\mathbb E(s-a). \tag{9}$$

Both expected losses are nonnegative. For two policies, record both outcomes on each independently generated instance; coupling within a pair is unrestricted provided each marginal experiment is valid. The sample mean difference of ceilings estimates $G=\mathbb E(b_B-b_A)$ without bias. The analogous differences of the two losses subtract from $G$ to yield the observed advantage. This isolates the investigative increment even if the raw accuracy ordering is reversed. In the directed graph comparison the chosen menu attains deficiency by §3. For general experiments a fixed menu measures its own value gap and supplies a lower bound in the favourable direction. A population maximum over previously unspecified menus cannot be estimated by silently optimising on the evaluation trials.

**A lower-variance readout.** For a submitted completion compute $d$ as its conditional probability of acceptance. In the linear experiment (assign $d=0$ to malformed submissions), stack the proposed target equations under the observed ones. If consistent, $d=s$; otherwise $d=0$. Indeed a compatible system cuts down the affine posterior by exactly the additional rank, and all compatible answers have equal mass. Consequently $s-d$ is a nonnegative observation of decoding loss in conditional expectation; $s-a$ is a signed residual which can be negative on a lucky trial. The conditional mean has variance no larger than the raw residual by the variance decomposition. Equations (9) and its paired version follow by adding and subtracting $b,s$ and conditioning. When both policies are scored on a common world, conditioning on both transcripts can change each posterior; compute each $d$ on its **own** transcript. The paired conditional substitution is unbiased, without a general paired variance guarantee.

**Finite samples.** Freeze policies and target families before evaluation. Use $J=7$ simultaneous intervals: $G$ and the three means $b,b-s,s-d$ for each arm. For a sample mean of independent observations in an interval of known width $w$, use half-width

$$w\sqrt{\log(2J/\alpha)/(2N)}. \tag{10}$$

For a proof, the second derivative of the log moment-generating function under exponential tilt is a variance, at most $w^2/4$ by comparison with the midpoint. Integrating twice after centring gives the bound $\lambda^2 w^2/8$ on the log mgf. Independence, Markov's inequality and optimisation in $\lambda$ give the two-sided tail $2\exp(-2Nt^2/w^2)$. Summing the tail probabilities proves simultaneous coverage; width zero means exact knowledge. This is [Hoeffding's range bound](https://link.springer.com/chapter/10.1007/978-1-4612-0865-5_26). Use $w=1$ for the conditional components and $w=2$ for an unrestricted paired difference or raw signed decoding residual. If reporting both raw and conditional intervals, count both in $J$.

| Independent pairs | 95% simultaneous radius, unit range | Radius, unrestricted paired gap |
|---:|---:|---:|
| 100 | 0.168 | 0.336 |
| 250 | 0.106 | 0.212 |
| 500 | 0.075 | 0.150 |

Values are rounded for display. There is a much better design when the instruments themselves supply the only randomness in the ceiling. In the direct graph comparison $G$ is known analytically. If A receives a random revelation while B always reads the offered family, $b_B-b_A$ is either zero or $1-2^{r-k}$, a known shorter range. Stratifying by the coin and weighting the two strata by their design probabilities removes even this fluctuation. To estimate small unknown gains, the required sample size from (10) is $w^2\log(2J/\alpha)/(2t^2)$ rounded up for radius $t$. A few hundred worlds cannot generally resolve a gap of a few percentage points.

**Adversarial reconstruction.** A perfect reader instructed to flip a known bit on a fair coin toss and a blind guesser both win half the time. Their ceilings are one and one half. Even the joint distribution of the state and answer can be identical. Logging just final rewards loses the very quantity of interest. A second failure occurs if an unlogged hint supplies the missing bit: expected success can exceed the computed ceiling. Repeated completions of one world, adaptive selection of a winning checkpoint and selective omission of timeouts each violate a different premise of (10). Use new independent worlds for the frozen winner and preserve the full failure log.

## 6. A training objective that remembers what it could do

A repertoire is a set of experiments the learner may choose **before** it sees the world. The learner can randomise among them and remember the choice. At deployment it has the same observation budget in every mode. A change of policy can therefore enlarge the set of feasible investigations without making any one investigation longer. The biological interpretation of retention in VI is particularly demanding here: once the facilitating condition has been withdrawn, an earlier competence must still be callable.

For old repertoire $\mathcal A$ and candidate $\mathcal B$ put

$$G=\mathcal D(\mathcal A,\mathcal B),\qquad L=\mathcal D(\mathcal B,\mathcal A),\qquad
J_{\rm grow}=\begin{cases}G&L=0,\\-L&L>0.\end{cases} \tag{11}$$

Retain the incumbent as a candidate and accept a change only for strictly positive objective. Here $\mathcal D$ takes the worst target experiment, then the best simulation by the source repertoire, then worst-state TV inside the simulation problem, as in [VI §4](paper.tex) and [Wang, Theorem 4](https://arxiv.org/html/2609.29066v2#S5). More precisely, for each target channel $T$, minimise $t$ over source weights $\lambda_i\ge0$, $\sum_i\lambda_i=1$, and nonnegative matrices $H_i$ with every row summing to $\lambda_i$, subject to

$$\tfrac12\sum_z\left|T(z\mid x)-\sum_{i,y} E_i(y\mid x) H_i(y,z)\right|\le t \quad\text{for every }x.$$

Absolute values use two linear inequalities each and nonnegative upper bounds. Take the largest minimum over target generators. This is a finite training rule for small policy libraries. We use it to select a policy, rather than backpropagating through the strict boundary.

**Proof and failure of a soft penalty.** Factoring $H_i=\lambda_i R_i$ recovers a randomised instrument and stochastic decoder, with zero-weight branches immaterial. Tagged mixtures of target generators can be simulated by choosing the target branch first, then using its simulator, with TV at most the worst component error by convexity. The finite programmes attain their minima. Hence zero loss supplies a simulator for every old mode, and positive gain exhibits a new mode with no exact old simulator. Equation (11) is positive exactly for strict enlargement. Successive accepted steps retain every preceding mode by composition. For large learners one can freeze the old instruments, their routings and resource envelopes and add a selectable mode. This enforces $L=0$ by construction. A held-out menu with a positive lower confidence bound against the **best** old policy for that menu then certifies gain, provided old optimality is established or bounded above. A comparison against one poorly trained incumbent alone cannot do this. In particular finite samples cannot certify exact zero loss on untested skills.

To see the difficulty with a scalar tradeoff, consider independent uniform bits $U,V$. Let $R_z$ choose to reveal $V$ with probability $z$, otherwise $U$, tagging the choice. The old learner has $R_0$. The accessible mixtures of a finite set of these modes give an interval $I$ of probabilities. For target $R_z$ the simulation error is exactly $\operatorname{dist}(z,I)/2$: overlapping choices are copied, and on mismatches the missing bit is guessed fairly. The lower bound is the improvement in guessing $V$ above the upper endpoint or $U$ below the lower endpoint under the uniform prior. For intervals $I=[l,u], I'=[l',u']$ the directed error is thus $\max\{0,l-l',u'-u\}/2$. A replacement with interval $[\eta,1]$ has gain $1/2$ and loss $\eta/2$. For any finite positive penalty $\lambda$, $G-\lambda L$ rewards this amputation when $0<\eta<1/\lambda$. Retention has to constrain which policies may win.

### Offline learner

The learner searches two callable slots on a grid of 17 values $z=i/16$. Each action reads one bit. A slot may duplicate another. The training menu asks for $V$; the adversarial version uses historical cases with $U=V$, so reporting the observed $U$ as $V$ scores perfectly in training. The held-out world set contains all four pairs, including the two counterexamples suppressed by this shortcut. An ordinary score on the $V$ exam ties the specialist and the enlarged learner, while the historical score also admits the shortcut. Each candidate below is evaluated after training with the original one-bit limit.

| Available modes | Best fresh $V$ score | Gain | Loss | Objective |
|---|---:|---:|---:|---:|
| Copied baseline or shortcut, $[0,0]$ | 1/2 | 0 | 0 | 0 |
| Replace with specialist, $[1,1]$ | 1 | 1/2 | 1/2 | −1/2 |
| Almost retain, $[1/16,1]$ | 1 | 1/2 | 1/32 | −1/32 |
| Keep old route, add partial route, $[0,1/2]$ | 3/4 | 1/4 | 0 | 1/4 |
| Keep both pure routes, $[0,1]$ | 1 | 1/2 | 0 | 1/2 |

Exhaustive policy improvement has a unique optimal interval $[0,1]$ among the 153 unordered pairs with repetition. The verifier evaluates the grid from statewise channel matrices and checks the interval formula against an independent minimax linear programme on representative comparisons, including intermediate mixtures. The score refers to capabilities available on demand. If a routing controller is inaccessible after training, the experiment it would have selected must be removed from the repertoire before applying (11).

This gives the series a concrete test of the word *growth*. The old route can be called again, the new route settles something the old one could not, and no training-time privilege is needed to call either. The short answer sheet in §4 makes one part of that test cheap. The expensive scientific judgement is still deciding which truths merit an answer.

### What the offline trials measure

For the stochastic check, run two synthetic investigators on each world. They obtain the offered graph family with probabilities $1/4$ and $7/8$ respectively, otherwise the opposite family. The population ceiling difference is $(7/8-1/4)(63/64)=315/512$. On an offered record they choose a disjoint target with probability $1/5$ and otherwise choose their own, corrupting one answer bit with probability $1/10$ in the latter case. Across families they add $z^4+z$ to their graph and submit their unmodified reading. This difference has four roots in the field of order 256 (zero and the three cube roots of unity), so the completion is compatible and has conditional probability $1/64$. For offered-record probability $p$, mean selection loss is $p(255/256)/5$ and mean conditional decoding loss is $p(4/5)/10$. The script compares the 100, 250 and 500 paired estimates to these known values and checks the range inequality separately against exact binomial tails. The three prefixes illustrate precision at different sizes; the displayed confidence levels are per planned sample size, not a sequential stopping rule.

## Reproduction and scope

Run `python check_phase2.py` from this directory with Python 3.10+, NumPy and SciPy. The script is independent of `check.py`, uses fixed seeds for illustrative trials and makes no network calls. It checks finite instances of the results against posterior enumeration, direct predictions, rank counts, exact probability tails and channel simulations. The proofs carry the quantifiers. The numerical learner is a finite policy search; none of these measurements is a result about a deployed model or a biological intervention. The [Phase 1 source review](NOVELTY.md) records the earlier literature on decision problems, selection and replay. Priority for the deductions in this note remains open.
