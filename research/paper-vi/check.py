"""AUXESIS VI. Run with Python 3.10+, NumPy and SciPy. No sampling or data files."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, product
from math import isclose
import os

if __name__ == '__main__':
    # These small problems do not benefit from a BLAS worker pool.
    os.environ['OPENBLAS_NUM_THREADS'] = '1'

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix


# A vector is an integer bit mask; a space contains all its vectors, including 0.
def span(rows):
    space = {0}
    for row in rows:
        space.update({v ^ row for v in space})
    return frozenset(space)


def dot(v, x):
    return (v & x).bit_count() % 2


def answers(rows, x):
    return tuple(dot(v, x) for v in rows)


def uniform(options):
    return {v: F(1, len(options)) for v in options}


def ceiling(v, w):
    return F(len(v & w), len(w))


def mean(values):
    return sum(values, F(0)) / len(values)


ROWS = ((1, 2, 3), (4, 8, 12), (5, 10, 15))
COLS = tuple(zip(*ROWS))
LINES = (ROWS, COLS)
WORLDS = range(16)


def posterior_score(reads, menu):
    """Enumerate actual boards and optimal completions, without using the rank formula."""
    cells = defaultdict(list)
    for x in WORLDS:
        cells[answers(reads, x)].append(x)
    wins = 0
    for cell in cells.values():
        wins += max(max(Counter(answers(w, x) for x in cell).values()) for w in menu)
    return F(wins, len(WORLDS))


def board():
    targets = {span(rows) for k in range(5) for rows in combinations(range(1, 16), k)}
    assert len(targets) == 67
    for w in targets:
        scores = []
        for family in LINES:
            actual = [posterior_score(line[:2], [w]) for line in family]
            assert actual == [ceiling(span(line), w) for line in family]
            scores.append(mean(actual))
        assert scores[0] == scores[1]
    pay = {}
    for d, menu in enumerate(LINES):
        assert posterior_score((), menu) == F(1, 4)
        for j, family in enumerate(LINES):
            results = {posterior_score(pair, menu) for line in family
                       for pair in combinations(line, 2)}
            assert results == {F(1) if d == j else F(1, 2)}
            pay[j, d] = results.pop()
    assert mean([posterior_score(line[:2], [ROWS[0]]) for line in ROWS]) == F(1, 2)
    print('Four independent fair bits and even parity in every row and column give 16 equally likely 3 by 3 boards.')
    print('67 fixed target spaces: equal means. Menu scores (choice, goal):',
          {pair: str(score) for pair, score in pay.items()})
    return pay


def menu_lp(p, q):
    """Theorem 4.1: maximise Q.t - P.b with b_V >= c(V,W) t_W."""
    m, n = len(p), len(q)
    # Each inequality has just two nonzero coefficients.
    indices = np.arange(m*n)
    success = np.fromiter((float(ceiling(v, w)) for v in p for w in q), float, m*n)
    constraints = coo_matrix((np.r_[success, -np.ones(m*n)],
                              (np.r_[indices, indices], np.r_[indices % n, n + indices // n])),
                             shape=(m*n, n+m))
    objective = [-float(x) for x in q.values()] + list(map(float, p.values()))
    result = linprog(objective, A_ub=constraints, b_ub=np.zeros(m*n), bounds=(0, 1))
    assert result.success, result.message
    prices = result.x[:n]

    def score(law):
        return sum(prob * max(t * float(ceiling(v, w)) for t, w in zip(prices, q))
                   for v, prob in law.items())

    assert abs(score(q) - score(p) + result.fun) < 1e-8
    return -result.fun


def channel(law, worlds):
    # Relabel distinct (space, answer) pairs as distinct output symbols.
    return [{(v, answers(v, x)): prob for v, prob in law.items()} for x in worlds]


def full_lp(source, target):
    """Solve the original worst-input TV problem; allow *all* stochastic simulators.

    For each x, TV is the sum of positive shortfalls on the support of Q_x.
    Variables: the post-processing kernel, shortfalls, and their worst row sum.
    """
    s = {y for law in source for y in law}
    t = {z for law in target for z in law}
    edge = {pair: i for i, pair in enumerate(product(s, t))}
    size = len(edge) + sum(map(len, target)) + 1
    eq = np.zeros((len(s), size))
    for row, y in zip(eq, s):
        for z in t:
            row[edge[y, z]] = 1
    constraints, bounds = [], []
    idx = len(edge)
    for before, after in zip(source, target, strict=True):
        total = np.zeros(size)
        total[-1] = -1
        for z, mass in after.items():
            row = np.zeros(size)
            for y, prob in before.items():
                row[edge[y, z]] = -prob
            row[idx] = -1
            constraints.append(row)
            bounds.append(-float(mass))
            total[idx] = 1
            idx += 1
        constraints.append(total)
        bounds.append(0)
    objective = np.zeros(size)
    objective[-1] = 1
    result = linprog(objective, A_ub=constraints, b_ub=bounds, A_eq=eq,
                     b_eq=np.ones(len(s)), bounds=(0, 1))
    assert result.success, result.message
    return result.fun


def comparisons():
    p, q = [uniform([span(line) for line in family]) for family in LINES]
    mixed = {span([]): F(1, 5), span([2]): F(1, 2), span([2, 4]): F(3, 10)}
    other = {span([1, 2]): F(1, 3), span([1, 4]): F(2, 3)}
    for a, b in [(p, q), (q, p), (p, p), (mixed, other), (other, mixed),
                 ({span([1, 2]): 1}, {span([1]): 1}),
                 ({span([]): 1}, {span([1, 2]): 1})]:
        actual = full_lp(channel(a, WORLDS), channel(b, WORLDS))
        assert abs(menu_lp(a, b) - actual) < 1e-8
    assert isclose(menu_lp(p, q), 0.5)
    print('Menu vs unrestricted simulator: 7 comparisons agree, including unequal ranks.')

    def adaptive(reverse, masked):
        masks = range(8) if masked else [0]
        experiment = []
        for x in range(8):
            outputs = {}
            for m in masks:
                y = x ^ m
                second = (2, 4)[dot(1, y) ^ reverse]
                outputs[m, second, answers([1, second], y)] = F(1, len(masks))
            experiment.append(outputs)
        return experiment

    raw = full_lp(adaptive(0, False), adaptive(1, False))
    masked = full_lp(adaptive(0, True), adaptive(1, True))
    assert isclose(raw, 0.5) and abs(masked) < 1e-8
    print(f'Opposite adaptive branches: raw deficiency {raw:g}, masked {abs(masked):g}.')


# GF(8) = GF(2)[z]/(z^3 + z + 1). A graph point occupies six bits.
def mul(x, y):
    value = 0
    while y:
        if y & 1:
            value ^= x
        x <<= 1
        if x & 8:
            x ^= 0b1011
        y >>= 1
    return value


def graph(coeffs, tail):
    def point(x):
        z, y = x, 0
        for a in coeffs:
            y ^= mul(a, z)
            z = mul(z, z)
        return (x << 3) | (y ^ mul(tail, z))
    return frozenset(map(point, range(8)))


def shadow(law, r):
    out = Counter()
    for v, prob in law.items():
        parts = {span(b) for b in combinations(v - {0}, r)}
        assert all(len(s) == 2**r for s in parts)
        for s in parts:
            out[s] += prob / len(parts)
    return out


def sharp_examples():
    for r in (1, 2):
        p, q = [uniform([graph(a, tail) for a in product(range(8), repeat=r)])
                for tail in (0, 1)]
        assert shadow(p, r) == shadow(q, r)
        for a, b in ((p, q), (q, p)):
            assert {max(len(v & w) for w in b) for v in a} == {2**r}
        for eps in (F(0), F(1, 4), F(1)):
            mix = {v: prob*(1-eps) for v, prob in p.items() if eps != 1}
            if eps:
                mix[frozenset(range(8))] = eps
            s, t = shadow(mix, r), shadow(q, r)
            assert sum(abs(s[x] - t[x]) for x in s.keys() | t.keys()) / 2 == eps
            bound = 1 - (1 + (2**r - 1)*(1-eps)) / 8
            assert isclose(menu_lp(mix, q), float(bound))
            print(f'k=3 r={r} shadow TV={eps}: attained deficiency {bound}')
    p = uniform([graph([a], 0) for a in range(1, 8)])
    q = uniform([graph([0], b) for b in range(1, 8)])
    assert shadow(p, 1) == shadow(q, 1)
    assert all(len(v & w) == 2 for v in p for w in q)
    assert isclose(menu_lp(p, q), 0.75)
    print('Seven-option extremal menu: 1 vs 1/4.')


def lesson(pay):
    """Infer the calibration from labelled examples, never from the held-out goals."""
    keys = range(8)
    contexts = (3, 5, 6, 7)
    scores = defaultdict(Counter)
    for theta, lights in product(keys, keys):
        possible = set(keys)
        for u in (1, 2, 4):
            light = dot(lights, u)
            goal = light ^ dot(theta, u)
            possible = {h for h in possible if (light ^ dot(h, u)) == goal}
        assert len(possible) == 1
        # The old answer and expendable scratch bit are not used by the selector.
        old = answers(ROWS[0], lights)
        saved = (old, possible, 1)
        erased = (old, set(keys), 1)
        cases = {'learned': saved, 'sham': (old, possible, 0), 'removed': erased,
                 'restored': (erased[0], saved[1], erased[2]),
                 'one lost': (old, possible | {h ^ 1 for h in possible}, 1),
                 'fixed row': (old, None, 1)}
        for name, (answer, rules, _) in cases.items():
            assert answer == old
            for u, d, coin in product(contexts, range(2), range(2)):
                s = d ^ dot(theta, u)
                for i, signal in enumerate((s, coin, 1 ^ s)):
                    if rules is None:
                        choices = [0]
                    else:
                        votes = Counter(signal ^ dot(h, u) for h in rules)
                        choices = [j for j in votes if votes[j] == max(votes.values())]
                    # Two equal-weight outcomes per state, duplicating a sure choice.
                    for j in (choices[0], choices[-1]):
                        scores[name][i, pay[j, d]] += 1
    baseline = (F(3, 4),)*3
    perfect = (F(1), F(3, 4), F(1, 2))
    expected = {'learned': perfect, 'sham': perfect, 'restored': perfect,
                'removed': baseline, 'fixed row': baseline,
                'one lost': (F(13, 16), F(3, 4), F(11, 16))}
    for name, counts in scores.items():
        values = tuple(sum(p * n for (h, p), n in counts.items() if i == h) /
                       sum(n for (h, p), n in counts.items() if i == h) for i in range(3))
        assert values == expected[name]
        print(name, ' / '.join(map(str, values)))


def delayed_reads():
    """Enumerate latent alignment, two independent read errors, probe and decay flips."""
    def signs(bias):
        return ((1, (1+bias)/2), (-1, (1-bias)/2))

    m, early, late, decay, probe = F(4, 5), F(3, 4), F(2, 3), F(1, 2), F(4, 5)
    u = v = w = c = F(0)
    for (h, a), (e, b), (f, g), (z, i), (j, k) in product(
            *map(signs, (m, early, late, decay, probe))):
        mass = a*b*g*i*k
        first, last = h*e, h*z*f
        u += mass*first
        v += mass*last
        w += mass*last*j
        c += mass*first*last*j
    assert (u*w/c, w/v) == (m*m, probe)
    print('Paired/untouched probes:', *(str(x) for x in (u, v, w, c)),
          'recovered squared alignment', u*w/c, 'probe multiplier', w/v)


if __name__ == '__main__':
    lesson(board())
    comparisons()
    sharp_examples()
    delayed_reads()
