"""Independent finite checks for PHASE2.md. Run locally with Python 3.10+, NumPy, SciPy."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import comb, exp, isclose, log, log2, prod, sqrt
import os

if __name__ == '__main__':
    os.environ['OPENBLAS_NUM_THREADS'] = '1'

import numpy as np
from scipy.optimize import linprog


def close(x, y):
    assert np.allclose(x, y, atol=2e-10, rtol=2e-10), (x, y)


def joint(prior, channel):
    j = prior[:, None] * channel
    close(j.sum(axis=1), prior)
    return j[:, j.sum(axis=0) > 0]


def copy_law(j):
    return (j / j.sum(axis=0)) @ j.T


def err(j):
    return 1 - j.max(axis=0).sum()


def rho(j):
    normalised = j / np.sqrt(np.outer(j.sum(axis=1), j.sum(axis=0)))
    return np.linalg.svd(normalised, compute_uv=False)[1]


def risks(j, distance):
    p = j / j.sum(axis=0)
    return ((distance @ j).min(axis=0).sum(), 1 - (j * p).sum(),
            -(j * np.log2(np.where(p > 0, p, 1))).sum())


def partitions(n):
    if not n:
        yield ()
    else:
        for prefix in partitions(n - 1):
            for i in range(max(prefix, default=-1) + 2):
                yield prefix + (i,)


def channel_checks():
    for m in (2, 3, 5, 12):
        prior = np.ones(m) / m
        u = 1 - 1 / m
        identity = np.eye(m)
        for t, eps in product((0, 1e-6, 0.03, 0.25, u), (0, 0.01, 0.49, 1)):
            q = joint(prior, identity * (1 - t / u) + t / (m - 1))
            alpha = min(1, (1 - np.trace(copy_law(q)) + eps) / u)
            p = joint(prior, np.column_stack(((1 - alpha) * identity, np.full(m, alpha))))
            assert abs(copy_law(p) - copy_law(q)).sum() / 2 <= eps + 1e-12
            close(err(q), t)
            for h in (0, 0.499, 0.5, 0.9):
                close((1 - h) * err(p) - err(q), (1 - h) * min(u, 2*t - t*t/u + eps) - t)
            if eps == 0:
                close(copy_law(p), copy_law(q))
                if t == 1e-6:
                    assert 0.501 * err(p) > err(q) > 0.5 * err(p)
                dist = abs(np.subtract.outer(np.arange(m), np.arange(m)))
                rp, rq = risks(p, dist), risks(q, dist)
                close(rp[1], rq[1])
                if t == 1e-6 and m == 2:
                    assert rq[2] > 5 * rp[2]
                if t > 0:
                    assert 0.5 * rp[0] < rq[0] < 2 * rp[0]
            close(u - err(q), rho(q) * u)
    # An exact nonuniform pair: different posterior lotteries, identical moments.
    a, b = np.array([.04, .11, .1, .35, .4]), np.array([.55, .16, .06, .03, .2])
    p = np.column_stack([a/6, (a+b)/3, b/6])
    q = np.column_stack([(a+b + sign*(a-b)/sqrt(3))/4 for sign in (-1, 1)])
    close(copy_law(p), copy_law(q))
    cases = list(partitions(5))
    assert len(cases) == 52
    rng = np.random.default_rng(93)
    random_joint = rng.dirichlet(np.ones(6), size=5) * p.sum(axis=1)[:, None]
    for lab in cases[1:]:
        m = max(lab) + 1
        reduce = np.eye(m)[list(lab)].T
        first, second = reduce @ p, reduce @ q
        assert 0.5 * err(first) < err(second) < 2 * err(first)
        dist = abs(np.subtract.outer(np.arange(m), np.arange(m)))
        x, y = risks(first, dist)[0], risks(second, dist)[0]
        assert .5 * x < y < 2 * x
        for j in (p, q, random_joint):
            u = 1 - (reduce @ j).sum(axis=1).max()
            assert u - err(reduce @ j) <= rho(j)*u + 1e-12
        tv = abs(copy_law(p) - copy_law(random_joint)).sum()/2
        t = err(reduce @ random_joint)
        assert err(first) <= 2*t - t*t/(1-1/m) + tv + 1e-12
    # In a fixed moment fibre, optimise Brier and log loss over a posterior grid.
    pts = np.arange(9)/8
    moments = np.vstack((np.ones(9), pts, pts**2))
    for quadratic in (True, False):
        h = 2 * pts * (1 - pts) if quadratic else np.array([
            -sum(t * log2(t) for t in (u, 1-u) if t) for u in pts])
        opt = [linprog(sign*h, A_eq=moments, b_eq=[1, .5, .390625]) for sign in (-1, 1)]
        assert all(r.success for r in opt)
        spread = -sum(r.fun for r in opt)
        assert abs(spread) < 1e-10 if quadratic else spread > .04
    print('General channels: sharp perturbation, 51 nontrivial partitions, metric/Brier/log and moment fibres')


def board_checks():
    cells = ((1, 2), (4, 8), (5, 10)), ((1, 4), (2, 8), (3, 12))
    answers = np.arange(1, 65535, dtype=np.uint32)
    errors = []
    for ops in cells:
        cost = np.zeros(len(answers), dtype=int)
        for a, b in ops:
            for u, v in product(range(2), repeat=2):
                indices = [w for w in range(16) if (w & a).bit_count()%2 == u
                           and (w & b).bit_count()%2 == v]
                count = sum((answers >> i) & 1 for i in indices).astype(int)
                cost += np.minimum(count, len(indices)-count)
        errors.append(cost)
    p, q = errors
    assert np.all(p > 0) and np.all(q > 0) and np.all(p < 2*q) and np.all(q < 2*p)
    assert sum(p > q) == sum(q > p) == 11136
    idx = np.argmax((p-q)/p)
    infimum = F(int(p[idx] - q[idx]), int(p[idx]))
    assert np.all(infimum.denominator * (p-q) <= infimum.numerator*p)
    print('Four independent fair bits and even parity in every row and column give 16 equally likely 3 by 3 boards.')
    print(f'Board: 65,534 binary tests; exact strict subsidy infimum {infimum}, witness {idx+1:#06x}')


def plane_checks():
    # All polynomial reports and all ordered pairs of worlds in a prime plane.
    q, d = 5, 3
    worlds = np.array(list(product(range(q), repeat=2)))
    x, y = worlds.T
    polynomials = np.array(list(product(range(q), repeat=d))) @ (x ** np.arange(d)[:, None])
    choices = [((polynomials + j*x**d - y) % q == 0).T.astype(float) for j in (0, 1)]
    p, r = [joint(np.ones(q*q)/q**2, c / q**(d-1)) for c in choices]
    close(copy_law(p), copy_law(r))
    close(rho(p), 1/sqrt(q))
    close((choices[1].T @ p).max(axis=0).sum(), d/q)
    close((choices[1].T @ r).max(axis=0).sum(), 1)
    # Explicit simulation: pick a translation with d distinct roots.
    differences = (polynomials + x**d) % q
    roots = (differences[:, ::q] == 0).sum(axis=1)
    assert sum(roots == d) == comb(q, d)
    transition = (choices[0].T @ choices[1] == d).astype(float)
    transition /= transition.sum(axis=1, keepdims=True)
    close(abs(p @ transition - r).sum(axis=1)*q*q/2, 1-d/q)
    # Nonuniform states, some of which straddle boundaries of latent cells.
    mass = np.arange(1, 302, dtype=float)
    mass /= mass.sum()
    ends = np.r_[0, mass.cumsum()]
    cell = np.arange(q*q) / q**2
    coupling = np.maximum(0, np.minimum(ends[1:, None], cell + 1/q**2)
                          - np.maximum(ends[:-1, None], cell))
    reverse = coupling * q*q
    a, b = reverse @ p, reverse @ r
    close(a.sum(axis=1), mass)
    close(copy_law(a), copy_law(b))
    assert rho(a) <= 1/sqrt(q) + 1e-10
    relation = choices[1][coupling.argmax(axis=1)]
    value = lambda rec: (relation.T @ rec).max(axis=0).sum()
    assert value(b) - value(a) >= 1-d/q-2*(q*q-1)*mass.max()
    # Degree one fails interpolation at two points.
    c = [(y[:, None] == (np.arange(q) + j*x[:, None]) % q)/q**2 for j in (0, 1)]
    assert abs(copy_law(c[0])-copy_law(c[1])).sum() > 1
    print('Nonlinear plane: exact menu and simulator, nonuniform split, degree-one failure')


class Field:
    """Polynomial basis, direct multiplication and field-trace duality."""
    def __init__(self, k):
        self.k = k
        self.q = q = 1 << k
        modulus = {2: 7, 3: 11, 4: 19, 5: 37, 6: 67, 8: 283}[k]
        self.words = z = np.arange(q)
        m = np.zeros((q, q), dtype=np.int32)
        power = z.copy()
        for i in range(k):
            m ^= ((z[:, None] >> i) & 1) * power
            power = (power << 1) ^ ((power >> (k-1))*modulus)
        assert np.all(np.sort(m[1:], axis=1) == z)
        self.mul = m
        self.frob = [z]
        for _ in range(k-1):
            self.frob.append(m[self.frob[-1], self.frob[-1]])
        self.trace = np.bitwise_xor.reduce(self.frob)
        assert set(self.trace) == {0, 1}
        self.basis = 1 << np.arange(k)
        self.bits = (((z[:, None] & self.basis) != 0)*1)
        pair = self.trace[m[self.basis[:, None], z]]
        self.dual = pair.T @ self.basis
        assert len(set(self.dual)) == q
        self.from_dual = self.dual.argsort()

    def maps(self, r, family):
        points = np.array(list(product(range(self.q), repeat=r)))
        result = np.zeros((len(points), self.q), dtype=np.int32)
        for i in range(r):
            result ^= self.mul[points[:, i, None], self.frob[i]]
        if family:
            result ^= self.frob[r]
        return result

    def observe(self, x, y, coeff, family):
        for i, a in enumerate((*coeff, family)):
            x ^= self.frob[-i][self.mul[y, a]]
        return x

    def grade(self, x, y, r, family, submission):
        if (type(submission) is not tuple or len(submission) != r+1 or
                any(type(a) is not int or not 0 <= a < self.q for a in submission)):
            return False
        return submission[-1] == self.observe(x, y, submission[:-1], family)

    def rows(self, images):
        return np.column_stack((self.bits[self.dual[self.basis]],
                                self.bits[self.dual[images[self.basis]]]))


def rank(rows):
    a = rows.copy()
    pos = 0
    for col in range(a.shape[1]):
        pivots = np.flatnonzero(a[pos:, col])
        if len(pivots):
            row = pos + pivots[0]
            a[[pos, row]] = a[[row, pos]]
            a[pos+1:] ^= a[pos+1:, col, None] * a[pos]
            pos += 1
    return pos


def entails(v, w, obs, completion, h):
    return (h.shape == (len(w), len(v)) and np.all((h == 0) | (h == 1))
            and np.array_equal(h @ v % 2, w) and np.array_equal(h @ obs % 2, completion))


def reciprocal_prediction(k, r):
    # Counts from the independent-tuple recurrence, not the rational interpolation.
    s, q = r//2 + 1, 2**k
    def law(j):
        sizes = [2**i for i in range(k%2, min(k, 2*j)+1, 2)]
        if q not in sizes:
            sizes.append(q)
        assert len(sizes) == j+1 or k%2 == 0
        if len(sizes) == j+2:
            fixed = F(1, q**j)
            sizes.pop()
            weights = {q: fixed}
        else:
            weights = {}
        # Recover the distribution by solving the triangular change of polynomial basis.
        def term(z, l):
            return prod(z - (1 << i) for i in range(l))
        mat = []
        for l in range(j+1):
            rhs = F(2**(l*(l+1)//2)*term(q, l), q**l)
            rhs -= sum(w*term(z, l) for z, w in weights.items())
            mat.append([F(term(z, l)) for z in sizes] + [rhs])
        for i in range(j+1):
            mat[i] = [v/mat[i][i] for v in mat[i]]
            for h in range(j+1):
                if i != h:
                    mat[h] = [x-mat[h][i]*y for x, y in zip(mat[h], mat[i])]
        weights.update({z: row[-1] for z, row in zip(sizes, mat)})
        assert sum(weights.values()) == 1 and min(weights.values()) >= 0
        return weights
    a, b = law(s-1), law(s)
    nodes = [2**(k%2+2*i) for i in range(s)]
    c = prod(F(q-z, q) for z in nodes)
    for t in (0, F(1, 2), 1, q, q*q):
        direct = sum(v/(z+t) for z, v in a.items()) - sum(v/(z+t) for z, v in b.items())
        bracket = F(q-1, q+t) - (F(2**s-1, 4**s+t) if k%2 == 0 else 0)
        assert direct == (-1)**s * c * bracket / prod(z+t for z in nodes)
    def bias(weights):
        return sum(v/(1 << ((k + z.bit_length()-1)//2)) for z, v in weights.items())
    gap = F(q, 2*(q-1))*(bias(a)-bias(b))
    assert abs(gap) >= 2**(-s*(s-1)-(k%2)*s)/(100*sqrt(q))
    return gap


def literal_witness(field, r):
    # Decode the actual Boolean label on every posterior fibre, using the trace
    # on each basis vector to recover x. No polar forms or kernel-size scoring.
    f = field
    k, q, z = f.k, f.q, f.words
    s = r//2+1
    signs = 1-2*f.trace[f.mul]
    total = []
    for j in (0, 1):
        maps = f.maps(r, j)
        count = 0
        for group in np.array_split(maps, max(1, len(maps)//128)):
            adj = f.from_dual[(f.trace[f.mul[group[:, f.basis, None], z]].transpose(0, 2, 1)
                               @ f.basis)]
            x = adj[:, None, :] ^ z[None, :, None]
            for c in range(1, q):
                count += int(np.abs(signs[x, f.mul[c, f.frob[(s-r)%k]]].sum(axis=2)).sum())
        total.append(F(count, 2 * (q-1) * len(maps) * q**2))
    assert total[0] - total[1] == reciprocal_prediction(k, r)


def rank_eight_witness(f):
    # Polarise the literal phases on all pairs of basis vectors, then eliminate
    # over F2 in parallel. The coefficients include zero in the first census.
    basis = f.basis
    terms = []
    for i in (1, 2):
        mon = f.mul[basis[:, None], f.frob[i][basis]]
        values = f.trace[f.mul[f.words[:, None, None], mon ^ mon.T]]
        terms.append(values @ basis)
    def distribution(rows):
        pivots = np.zeros_like(rows)
        for col in rows.T:
            v = col.copy()
            for j in range(f.k):
                bit = (v >> j) & 1
                slot = pivots[:, j]
                insert = (slot == 0) & (bit != 0)
                slot[insert] = v[insert]
                v ^= bit * slot
        return Counter(np.count_nonzero(pivots, axis=1))
    first = distribution(terms[0])
    second = distribution((terms[0][:, None, :] ^ terms[1]).reshape(-1, f.k))
    assert first[0] == second[0] == 1
    def mean(counts):
        return F(sum(n * (1 << (rank//2)) for rank, n in counts.items()), 256*sum(counts.values()))
    gap = F(128, 255)*(mean(first)-mean(second))
    assert gap == reciprocal_prediction(8, 2) == F(2737, 655360)
    print('  direct rank-eight polar counts:', dict(first), dict(second))


def graph_checks():
    for k in range(2, 21):
        for r in range(1, k):
            if 2*(r//2+1) <= k:
                reciprocal_prediction(k, r)
    for k, r in ((2, 1), (3, 1), (4, 1), (4, 2), (4, 3), (5, 2)):
        literal_witness(Field(k), r)
    # Rectangular k=3, m=5. Restrict all image tables to the first eight inputs.
    f = Field(5)
    for family in (0, 1):
        table = f.maps(2, family)[:, :8]
        assert all(np.all(np.bincount(table[:, i]) == 32) for i in range(1, 8))
        assert len(set(zip(table[:, 1], table[:, 2]))) == 1024
    assert (table == 0).sum(axis=1).max() == 4
    f = Field(8)
    rank_eight_witness(f)
    # Full rank-eight census here only; the verifier below sees one submission.
    table = f.maps(2, 1)
    assert Counter((table == 0).sum(axis=1)) == {1: 21846, 2: 32895, 4: 10795}
    assert F(1, 8) + F(7, 8)*F(4, 256) == F(71, 512)
    print('Graph bounds: exact moments through k=20; literal witnesses; rectangular restriction;')
    print('  rank-eight predicted signed mean binary witness:', reciprocal_prediction(8, 2))


def verifier_checks():
    f = Field(3)
    maps = f.maps(1, 1)
    for x, y, target in product(range(8), repeat=3):
        vec = np.r_[f.bits[x], f.bits[y]]
        rows = f.rows(maps[target])
        expected = rows @ vec % 2
        valid = [a for a in range(8) if f.grade(x, y, 1, 1, (target, a))]
        assert valid == [f.from_dual[expected @ f.basis]]
        assert entails(rows, rows, expected, expected, np.eye(3, dtype=int))
        assert not entails(rows, rows, expected, expected ^ 1, np.eye(3, dtype=int))
    # An entailed target can also be a nontrivial linear combination of full reads.
    eye = np.eye(6, dtype=int)
    assert entails(eye, rows, vec, expected, rows)
    assert not entails(eye, rows, vec, expected, rows ^ 1)
    assert not entails(eye, rows, vec, expected, rows+2)
    g = Field(8)
    for bad in ((), (0, 0), (0, 0, 0, 0), (0, -1, 0), (256, 0, 0),
                (0, 0, False), (0, 0, 0.0), [0, 0, 0]):
        assert not g.grade(0, 0, 2, 1, bad)
    for x, y in ((55, 253), (0, 0), (76, 94)):
        coeff = (37, 204)
        completion = int(g.observe(x, y, coeff, 1))
        assert g.grade(x, y, 2, 1, (*coeff, completion))
        assert not g.grade(x, y, 2, 1, (*coeff, completion ^ 1))
        for z in range(256):
            w = g.mul[z, 37] ^ g.mul[g.frob[1][z], 204] ^ g.frob[2][z]
            assert g.trace[g.mul[z, completion]] == g.trace[g.mul[z, x] ^ g.mul[w, y]]
    print('Verification: all 4,096 small submissions, matrix certificates, malformed and rank-eight cases')


def oracle_checks():
    # Direct posterior histograms for a short menu; compare to consistency and rank.
    f = Field(3)
    q = f.q
    x, y = np.array(list(product(range(q), repeat=2))).T
    worlds = np.column_stack((f.bits[x], f.bits[y]))
    targets = np.array([f.rows(w) for w in f.maps(1, 1)])
    targets_out = (worlds @ targets.transpose(0, 2, 1) % 2) @ f.basis
    for family in (0, 1):
        for images in f.maps(1, family):
            v = f.rows(images)
            reports = worlds @ v.T % 2 @ f.basis
            for obs in range(q):
                hist = np.array([np.bincount(row[reports == obs], minlength=q)
                                 for row in targets_out]) / q
                close(hist.max(), 1 if family else 2/q)
                for w, dist in zip(targets, hist):
                    stack = np.vstack((v, w))
                    r = rank(stack)
                    ceiling = 2**(f.k-r)
                    close(dist.max(), ceiling)
                    for reply in range(q):
                        rhs = np.r_[f.bits[obs], f.bits[reply]]
                        compatible = rank(np.column_stack((stack, rhs))) == r
                        assert dist[reply] == (ceiling if compatible else 0)
    # An adaptive transcript: after reading the first bit, select the second or third.
    w = f.bits
    logbook = np.column_stack((w[:, 0], w[np.arange(8), 1+w[:, 0]]))
    for prefix in product(range(2), repeat=2):
        cell = w[np.all(logbook == prefix, axis=1)]
        assert len(cell) == 2
        assert set(cell[:, 2-prefix[0]]) == {0, 1}
    # Identical joint laws of state and final guess can mask different ceilings.
    blind = Counter((state, coin) for state, coin in product(range(2), repeat=2))
    reader = Counter((state, state ^ coin) for state, coin in product(range(2), repeat=2))
    assert blind == reader
    print('Conditional decoding: posterior histograms agree for every report, target and completion')


def trial_checks():
    # In the offered family, W = L+I loses every dimension. Wrong completions
    # on the correct target are impossible; on the wrong target all are possible.
    f = Field(8)
    rng = np.random.default_rng(7911)
    nmax = 500
    logs = np.zeros((nmax, 2, 5))
    for i in range(nmax):
        x, y, a0, a1 = map(int, rng.integers(256, size=4))
        for side, chance in enumerate((.25, .875)):
            family = int(rng.random() < chance)
            obs = int(f.observe(x, y, (a0, a1), family))
            wrong = bool(family and rng.random() < .2)
            # Across families the difference Z^4+Z has four roots in GF(256).
            coeff = (a0 ^ int(wrong or not family), a1)
            flip = bool(family and not wrong and rng.random() < .1)
            reply = obs ^ int(flip)
            outcome = int(f.grade(x, y, 2, 1, (*coeff, reply)))
            b = 1 if family else 1/64
            s = 1/256 if wrong else b
            d = 0 if flip else s
            logs[i, side] = b, b-s, s-d, s-outcome, outcome
    # The all-zero world is a deterministic lucky completion on a wrong target.
    assert f.grade(0, 0, 2, 1, (1, 0, 0)) and 1/256-1 < 0
    fractions = np.array([.25, .875])
    truth = np.column_stack((fractions + (1-fractions)/64,
                             fractions*.2*(255/256), fractions*.8*.1))
    for n in (100, 250, 500):
        sample = logs[:n].mean(axis=0)
        b, loss, decoding, residual, wins = sample.T
        close(wins, b-loss-residual)
        radius = sqrt(log(280)/(2*n))
        assert np.all(abs(sample[:, :3]-truth) <= radius)
        assert abs(b[1]-b[0] - (truth[1, 0]-truth[0, 0])) <= 2*radius
        for p in (.001, .125, .25, .5, .9, .999):
            tail = sum(comb(n, j)*p**j*(1-p)**(n-j) for j in range(n+1)
                       if abs(j/n-p) > radius)
            assert tail <= .05/7
        print(f'N={n}: G={b[1]-b[0]:.5f}; selection={loss}; conditional decoding={decoding}; '
              f'radii {radius:.5f}/{2*radius:.5f}')


def deficiency(sources, target):
    """Minimax LP using the event definition of TV, independent of the L1 programme."""
    n, outputs = target.shape
    ns = len(sources)
    # Variables: weights, sub-stochastic decoder blocks, slack t.
    size = ns + sum(a.shape[1]*outputs for a in sources) + 1
    eq = np.zeros((1 + sum(a.shape[1] for a in sources), size))
    eq[0, :ns] = 1
    start, row = ns, 1
    for i, a in enumerate(sources):
        for _ in range(a.shape[1]):
            eq[row, i] = -1
            eq[row, start:start+outputs] = 1
            start += outputs
            row += 1
    events = np.array(list(product((0, 1), repeat=outputs)))[1:-1]
    ub = np.zeros((n * len(events), size))
    ub[:, -1] = -1
    start = ns
    for a in sources:
        end = start + a.shape[1]*outputs
        ub[:, start:end] = np.kron(a, events)
        start = end
    solution = linprog(np.r_[np.zeros(size-1), 1], A_ub=ub,
                       b_ub=(target @ events.T).ravel(), A_eq=eq,
                       b_eq=np.r_[1, np.zeros(len(eq)-1)])
    assert solution.success, solution.message
    return solution.fun


def learner_checks():
    # States 00,01,10,11; output alphabet U0,U1,V0,V1.
    bits = np.array(list(product((0, 1), repeat=2)))
    channels = [np.column_stack(((16-i)*np.eye(2)[bits[:, 0]], i*np.eye(2)[bits[:, 1]]))/16
                for i in range(17)]
    def accuracy(channel, axis):
        return (np.eye(2)[bits[:, axis]].T @ channel).max(axis=0).sum()/4
    baseline = channels[0]
    historical = bits[bits[:, 0] == bits[:, 1]]
    assert np.mean(historical[:, 0] == historical[:, 1]) == 1
    assert np.mean(bits[:, 0] == bits[:, 1]) == .5
    # Fit by exact simulation loss. Cache the gain of each new mode and use
    # optimal U score to price loss, checked independently by event LP below.
    gains = [deficiency([baseline], c) for c in channels]
    scores = {}
    for lo, hi in combinations_with_replacement(range(17), 2):
        pair = [channels[lo], channels[hi]]
        g = max(gains[lo], gains[hi])
        loss = 1-max(accuracy(c, 0) for c in pair)
        j = g if loss == 0 else -loss
        scores[lo, hi] = j
        close((g, loss, max(accuracy(c, 1) for c in pair)), (hi/32, lo/32, .5+hi/32))
        if (lo, hi) in ((0, 0), (16, 16), (1, 16), (0, 8), (0, 16), (3, 13)):
            close(deficiency(pair, baseline), loss)
            for goal in (2, 7, 15):
                close(deficiency(pair, channels[goal]), max(lo-goal, goal-hi, 0)/32)
    assert len(scores) == 153
    assert [key for key, val in scores.items() if val == max(scores.values())] == [(0, 16)]
    assert scores[16, 16] == -.5 and scores[1, 16] == -1/32 and scores[0, 0] == 0
    assert scores[0, 8] == .25 and scores[0, 16] == .5
    assert gains[16] - 10/32 > 0 > scores[1, 16]
    print('Learner: 153 policies; unique optimum [0,1], gain 1/2, loss 0; shortcut and amputations rejected')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Checks require assertions; run without -O.')
    channel_checks()
    board_checks()
    plane_checks()
    graph_checks()
    verifier_checks()
    oracle_checks()
    trial_checks()
    learner_checks()
    print('All Phase 2 checks passed offline.')
