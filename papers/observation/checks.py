"""Finite checks for paper.tex. Run: python checks.py [--output PATH].

Deterministic; no simulated observations and no claim about infinite series from a
finite prefix. The default output is results.json beside this script.
"""
from argparse import ArgumentParser
from datetime import date
from fractions import Fraction
from itertools import combinations_with_replacement, product
import json
from math import comb, cosh, exp, expm1, hypot, isclose, sinh
from pathlib import Path

import numpy as np
import scipy
from scipy.integrate import quad
from scipy.linalg import expm
from scipy.stats import poisson

A, K, C, RHO = 1.25, 0.7, 0.6, 0.8
SIGN = np.array([1.0, -1.0])
HGEN = K / 2 * np.array([[-1.0, 1.0], [1.0, -1.0]])
STATES = list(product((1, -1), repeat=2))  # (visible sign, hidden sign)


def close(x, y, tol=2e-12):
    assert isclose(x, y, rel_tol=tol, abs_tol=tol), (x, y)


def square(theta):
    q = np.zeros((4, 4))
    visible = np.zeros_like(q)
    for i, (y, h) in enumerate(STATES):
        visible[i, STATES.index((-y, h))] = A + theta * h
        q[i, STATES.index((y, -h))] = K / 2
    q += visible
    q -= np.diag(q.sum(axis=1))
    return q, visible


def chi_pulse(c, width, rho, distance):
    # Independent implementation: keep all four ordered pairs of hidden signs,
    # propagate each replica through the gap separately, then average both read values.
    moment_gen = (np.kron(HGEN, np.eye(2)) + np.kron(np.eye(2), HGEN)
                  + np.diag(c * c / A * np.kron(SIGN, SIGN)))
    transition = expm(HGEN * distance)
    terminal = expm(moment_gen * width) @ np.ones(4)
    replicated = 0.0
    for z in (1, -1):
        row = ((1 + z * rho * SIGN) / 2) @ transition
        replicated += 0.5 * np.kron(row, row) @ terminal
    q = c * c / A
    omega = hypot(K, q)
    reduced = exp(-K * width) * (cosh(omega * width) +
              (K + rho**2 * exp(-2 * K * distance) * q) / omega * sinh(omega * width))
    close(reduced, replicated)
    return float(replicated - 1)


def pulse_check():
    distances = [0.0, 1.0, 4.0]
    values = [chi_pulse(C, 0.2, RHO, d) for d in distances]
    base = chi_pulse(C, 0.2, 0.0, 0.0)
    for d, v in zip(distances, values):
        close((v - base) / (values[0] - base), exp(-2 * K * d))
    for c in (-C, 0.0, C):
        for width in (0.0, 0.001, 1.3):
            for rho in (0.0, 0.4, 1.0):
                chi_pulse(c, width, rho, 0.31)
    return {'distances': distances, 'chi_squared': values, 'no_read': base}


def pair_check():
    # One unit block with a narrow active part and interruptions; also demodulate
    # very fast deterministic sign changes. Cut by f mass, not by elapsed time.
    cases = [[(0.31, 0.0), (0.07, -0.7), (0.12, 0.4), (0.43, 0.0), (0.07, 0.8)],
             [(1 / 32, 0.65 * (-1)**i) for i in range(32)]]
    out = []
    for pieces in cases:
        b = sum(length * theta**2 for length, theta in pieces)
        t, mass, pos, neg = 0.0, 0.0, 0.0, 0.0
        segments = []
        for length, theta in pieces:
            first = (min(length, max(0.0, (b / 2 - mass) / theta**2))
                     if theta else length * (mass < b / 2))
            for duration, half in [(first, 0), (length - first, 1)]:
                if duration <= 0:
                    continue
                segments.append((duration, theta, half))
                if half == 0:
                    pos += theta**2 * exp(K * t) * expm1(K * duration) / K
                else:
                    neg += theta**2 * exp(-K * t) * (-expm1(-K * duration)) / K
                t += duration
            mass += length * theta**2
        target = pos * neg
        assert target >= exp(-K) * b**2 / 4 - 1e-14
        errors = []
        for active in (False, True):
            for initial in ([1., 0., 0., 0.], [0.4, 0.1, 0.0, 0.5]):
                # Differentiate the full visible-jump counting transform with respect
                # to the two readout arguments. Row blocks track 1,X-,X+,X-X+.
                row = np.r_[initial, np.zeros(12)]
                for duration, theta, half in segments:
                    q, flux = square(theta if active else 0.0)
                    slope = theta * (flux - A * np.eye(4))
                    gen = np.kron(np.eye(4), q)
                    mark, other = 1 + half, 2 - half
                    gen[:4, 4 * mark:4 * mark + 4] = slope
                    gen[4 * other:4 * other + 4, 12:] = slope
                    row = row @ expm(gen * duration)
                observed = row[12:].sum()
                expected = target if active else 0.0
                close(observed, expected)
                errors.append(abs(observed - expected))
        out.append({'block_mass': b, 'paired_mean': target,
                    'four_state_max_abs_error': float(max(errors))})
    return out


def trigger_check():
    # With stationary starting distribution, condition on a visible jump at time
    # zero via its jump flux. Propagate the post-jump state by its actual generator.
    h = np.array([state[1] for state in STATES])
    pi = np.full(4, 0.25)
    out = []
    for theta in (0.0, C):
        _, flux = square(theta)
        arrival = pi @ flux
        for delta in (0.0, 0.5, 3.0):
            # Switch the visible rate arbitrarily during the delay: H is autonomous.
            q1, _ = square(-0.3)
            q2, _ = square(0.55)
            mean = RHO * arrival @ expm(q1 * delta / 3) @ expm(q2 * 2 * delta / 3) @ h / arrival.sum()
            close(mean, RHO * theta * exp(-K * delta) / A)
            out.append({'theta': theta, 'delay': delta, 'mean_mark': float(mean)})
    return out


def budget_check():
    # Exhaust *all* possible integer read patterns on a short horizon. Greedy must
    # maximize the harmonic occupation sum even when tokens arrive in late bursts.
    schedules = [[0, 0, 0, 0, 8, 8, 8, 8, 8, 8], [1, 1, 1, 2, 2, 2, 2, 4, 4, 9],
                 [0] * 10, list(range(1, 11))]
    checked = []
    for cap in schedules:
        used = 0
        chosen = []
        for n, limit in enumerate(cap, 1):
            if used < limit:
                used += 1
                chosen.append(n)
        greedy = sum(1/n for n in chosen)
        eligible = (bits for bits in product((0, 1), repeat=len(cap))
                    if np.all(np.cumsum(bits) <= cap))
        best = max(sum(b/n for n, b in enumerate(bits, 1)) for bits in eligible)
        close(greedy, best)
        # The cap proof uses G[2n] >= min(n,B[n]) independently of the prefix.
        assert all(sum(k <= 2*n for k in chosen) >= min(n, cap[n-1])
                   for n in range(1, len(cap)//2+1))
        # Deliberately flood each time, including when no token is available.
        used, skipped = 0, 0
        for limit in cap:
            for _ in range(32):
                if used < limit:
                    used += 1
                else:
                    skipped += 1
                assert used <= limit
        checked.append({'cap': cap, 'greedy_times': chosen, 'harmonic_weight': greedy,
                        'forced_skips': skipped})
    prefixes = {}
    for nmax in (128, 2048, 32768):
        n = np.arange(1, nmax+1, dtype=float)
        # Monotone from n=1, even for q=2; no small-n logarithmic singularity.
        budgets = {'log': np.log(2+n), 'sqrt': np.sqrt(n),
                   'n/log': n/(2+np.log(n)), 'n/log^2': n/(2+np.log(n))**2,
                   'linear': n}
        prefixes[str(nmax)] = {key: float((np.minimum(np.floor(v), n) / n**2).sum())
                               for key, v in budgets.items()}
    return {'exhaustive_short_horizon': checked, 'budget_series_prefixes': prefixes}


def partition_check():
    # Integrate constant-height harmonic pulses exactly on the shifted unit grid,
    # retaining the cut initial/final cells. The two l2 block sums are within 2x.
    sums = {}
    for offset in (0, 0.031, 0.49, 0.99):
        masses = {}
        for j in range(1, 513):
            start, stop = j, j + 1/j
            i = int(np.floor(start - offset))
            while start < stop:
                end = min(stop, i + 1 + offset)
                masses[i] = masses.get(i, 0.0) + (end-start)*C**2
                start, i = end, i+1
        sums[str(offset)] = sum(v*v for v in masses.values())
    unshifted = C**4 * sum(1/j**2 for j in range(1, 513))
    close(sums['0'], unshifted)
    assert all(unshifted/2 <= v <= 2*unshifted for v in sums.values())
    return {'block_squares': sums, 'L4_prefix': C**4 * sum(1/j for j in range(1, 513))}


def uniform_tail_check():
    # Theorem 2, uniformity over predetermined designs. Exhaust every read pattern on
    # [0, H) over a grid holding each cell start m (also a pulse start), each pulse end
    # m+1/m (a read there lies just outside the half-open pulse) and a point late in
    # each cell, so reads cluster within cells and straddle cell and pulse boundaries.
    # Caps are right-continuous steps B(T) = b[floor T] counted on [0, T]; checking at
    # the grid points covers all real T. One cap is real-valued.
    H = 6
    points = sorted({Fraction(m) for m in range(H)} | {m + Fraction(15, 16) for m in range(H)}
                    | {m + Fraction(1, m) for m in range(2, H)})
    cells = np.array([int(p) for p in points])
    bits = (np.arange(1 << len(points))[:, None] >> np.arange(len(points))) & 1
    counts = np.cumsum(bits, axis=1)
    occupied = np.bitwise_or.reduce(bits * np.where(cells >= 1, 1 << cells, 0), axis=1)
    budgets = {'late burst': [0, 0, 0, 0, 0, 5, 5, 5], 'early burst, long plateau': [3] * 8,
               'long plateau, then burst': [1, 1, 1, 1, 1, 1, 9, 9],
               'real-valued': [0.5, 1.7, 1.7, 2.2, 2.2, 4.9, 4.9, 6.1],
               'slow staircase': [0, 1, 1, 2, 2, 3, 3, 4], 'linear': list(range(8)),
               'zero': [0] * 8, 'unlimited': [16] * 8}
    out = {}
    for name, b in budgets.items():
        cap = np.array(b, dtype=float)[cells]
        feasible = np.all(counts <= cap, axis=1)
        # Request counts are integers, so rounding a real cap down changes nothing.
        assert np.array_equal(feasible, np.all(counts <= np.floor(cap), axis=1))
        B = [int(np.floor(x)) for x in b]
        bound = {t: sum((Fraction(min(n, B[n+1]), n*(n+1)) for n in range(t, H+1)), Fraction(0))
                 + Fraction(min(H, B[H+1]), H+1) for t in range(1, H)}
        # The last term is below the infinite tail sum since min{n, B(n+1)} is nondecreasing.
        worst = dict.fromkeys(bound, Fraction(0))
        distinct = np.unique(occupied[feasible]).tolist()
        for occ in distinct:
            O = [m for m in range(1, H) if occ >> m & 1]
            D = [sum(m <= n for m in O) for n in range(H+1)]
            assert all(D[n] <= min(n, B[n+1]) for n in range(1, H+1))
            for t in bound:
                tail = sum((Fraction(1, m) for m in O if m >= t), Fraction(0))
                tonelli = (sum((Fraction(D[n]-D[t-1], n*(n+1)) for n in range(t, H+1)), Fraction(0))
                           + Fraction(D[H]-D[t-1], H+1))
                assert tail == tonelli <= bound[t]
                worst[t] = max(worst[t], tail)
        out[name] = {'cap': b, 'feasible_designs': int(feasible.sum()), 'occupied_sets': len(distinct),
                     'max_tail_by_restart_cell': {str(t): float(v) for t, v in worst.items()},
                     'design_free_bound': {str(t): float(v) for t, v in bound.items()}}
    return {'horizon_cells': H, 'grid': [str(p) for p in points], 'caps': out}


def greedy_check():
    # Theorem 2's integer rule: probe at integer n >= 1 while fewer than B(n) probes are
    # used. Check G_2n >= min{n, B(n)}, the cap at every probe (hence on [n, n+1)) and the
    # exact even-term inequality sum_{m<=2N} G_m/[m(m+1)] >= sum_{n<=N} min{n,B(n)}/(6n^2),
    # first for every nondecreasing cap of length 12 with values 0..7 (all bursts and
    # plateaus at that size), then for long caps with late bursts and long plateaus.
    def greedy(B):
        used, G = 0, [0]
        for limit in B:
            if used < limit:
                used += 1
            assert used <= limit
            G.append(used)
        for n in range(1, len(B)//2 + 1):
            assert G[2*n] >= min(n, B[n-1])
        return G

    def even_terms(B, G):
        N = len(B) // 2
        lhs = sum((Fraction(G[m], m*(m+1)) for m in range(1, 2*N+1)), Fraction(0))
        rhs = sum((Fraction(min(n, B[n-1]), 6*n*n) for n in range(1, N+1)), Fraction(0))
        assert lhs >= rhs
        return lhs, rhs

    exhaustive = 0
    for B in combinations_with_replacement(range(8), 12):
        even_terms(B, greedy(B))
        exhaustive += 1
    n = range(1, 513)
    families = {'late burst': [0]*100 + [400]*412,
                'long plateau, then burst': [1]*255 + [10**4]*257,
                'bursts after long plateaus': [4**int(np.log2(k)//2) for k in n],
                'floor log': [int(np.floor(np.log(2+k))) for k in n],
                'floor sqrt': [int(np.floor(np.sqrt(k))) for k in n],
                'floor n/log': [int(np.floor(k/(2+np.log(k)))) for k in n],
                'linear': list(n)}
    long = {}
    for name, B in families.items():
        assert all(x <= y for x, y in zip(B, B[1:]))
        G = greedy(B)
        lhs, rhs = even_terms(B, G)
        long[name] = {'length': len(B), 'probes': G[-1], 'even_terms': float(lhs),
                      'min_series_over_6': float(rhs)}
    return {'exhaustive_nondecreasing_caps': {'length': 12, 'values': '0..7', 'count': exhaustive},
            'long_caps': long}


def binomial_tv(k, eta):
    p = (1 + eta) / 2
    return sum(comb(k, j) * abs(p**j * (1-p)**(k-j) - 0.5**k) for j in range(k+1)) / 2


def capped_tv(mean_count, m, eta):
    return float(sum(poisson.pmf(k, mean_count) * binomial_tv(k, eta) for k in range(m))
                 + poisson.sf(m-1, mean_count) * binomial_tv(m, eta))


def pair_coupling_check():
    # Direct enumeration on each union of observation sites, including an
    # interleaved pair of lag intervals. No independent real marks are assumed.
    out = []
    for sites, delta in [([0., 1., 2.], 0.), ([0., 1., 2.], 0.25),
                         ([0., 0.7, 1.], 0.7), ([0., 0.2, 0.5], 0.3)]:
        times = sorted(set(sites) | {s+delta for s in sites})
        actual = {}
        for values in product((1, -1), repeat=len(times)):
            h = dict(zip(times, values))
            prob = 0.5
            for s, t in zip(times, times[1:]):
                prob *= (1 + h[s]*h[t]*exp(-K*(t-s))) / 2
            word = tuple(v for s in sites for v in (h[s], h[s+delta]))
            actual[word] = actual.get(word, 0.) + prob
        distance = 0.
        for word in product((1, -1), repeat=2*len(sites)):
            prob = np.prod([(1+x*y*exp(-K*delta))/4 for x, y in zip(word[::2], word[1::2])])
            distance += abs(actual.get(word, 0.) - prob) / 2
        bound = sum(1 if t-s < delta else exp(-K*(t-s-delta))/2
                    for i, s in enumerate(sites) for t in sites[i+1:])
        close(sum(actual.values()), 1.)
        assert distance <= bound + 1e-12
        out.append({'sites': sites, 'latency': delta, 'pair_law_TV': float(distance), 'bound': bound})
    return out


def low_count_tv(a, c, kappa, rho, T, delta, scheduled):
    # Independent joint-record calculation for one read: exact densities for
    # zero or one point; numerical integration over the sole event's time. Each
    # omitted >=2 branch costs at most half the sum of its two probabilities.
    W = T-delta
    pi = np.array([0.5, 0.5])
    q = kappa/2 * np.array([[-1., 1.], [1., -1.]])

    def density(theta, s):
        rate = a + theta*SIGN
        killed = q - np.diag(rate)
        if s is None:
            row = pi @ expm(T*killed)
            if not scheduled:
                return np.array([row.sum()])
        else:
            row = (pi @ expm(s*killed)) * rate
            if not scheduled and s > W:
                return np.array([row @ expm((T-s)*killed) @ np.ones(2)])
            delay = T-s if scheduled else delta
            row = row @ expm(delay*killed)
            row *= expm((T-s-delay)*killed) @ np.ones(2)
        return np.array([row @ ((1+z*rho*SIGN)/2) for z in (1, -1)])

    def tv_at(s):
        null = density(0., s)
        close(null.sum(), exp(-a*T) * (1 if s is None else a))
        return np.abs(density(c, s) - null).sum()/2

    partial = tv_at(None) + quad(tv_at, 0., T, points=[W], epsabs=1e-12)[0]
    tail = (poisson.sf(1, (a+c)*T) + poisson.sf(1, a*T)) / 2
    return {'zero_one_TV': float(partial), 'omitted_TV_at_most': float(tail)}


def finite_budget_check():
    # Verify binomial sufficiency against full sign-word likelihoods.
    for m in range(9):
        for eta in (0., 0.07, 0.5, 1.):
            word_tv = sum(abs(np.prod([(1+eta*z)/2 for z in w])-0.5**m)
                          for w in product((1, -1), repeat=m))/2
            close(word_tv, binomial_tv(m, eta))

    def J(k, t):
        val = (k*t + expm1(-k*t))/k**2
        close(val, quad(lambda u: (t-u)*exp(-k*u), 0., t, epsabs=1e-13)[0])
        return val

    a, c, rho = 1., 0.6, 0.8
    T, k, delta, m, U = 3., 100., 0.002, 3, 2.9
    W = T-delta
    eta = rho*c/a*exp(-k*delta)
    eps = (a+c)**2*T*(delta+1/(2*k)) + a*a*J(k, W)/2
    schedule = 2*c*c*J(k, T) + 2*c*rho*m/k
    ref = capped_tv(a*W, m, eta)
    padded = capped_tv(a*U, m, eta)-eps
    assert ref-eps >= padded > schedule
    # Figures printed in Section 4, each rounded in the safe direction.
    assert schedule < 0.05033 and eps < 0.06871 and round(ref, 5) == 0.24323
    assert ref-eps > 0.17452 and padded > 0.17194
    fast = {'a': a, 'c': c, 'rho': rho, 'T': T, 'kappa': k, 'm': m, 'delta': delta,
            'W': W, 'fallback_cutoff_U': U, 'eta': eta, 'epsilon': eps, 'scheduled_TV_upper': schedule,
            'first_m_reference_TV': ref, 'first_m_TV_lower': ref-eps, 'padded_TV_lower': padded,
            'reference_TV_by_cap': [capped_tv(a*W, n, eta) for n in range(7)]}

    T, k, delta = 0.1, 1., 0.09
    W = T-delta
    v = hypot(k/2, 2*c)
    lower = rho*c*exp(-(2*a+k/2)*T)*sinh(v*T)/v
    # Direct parity transform on the unreduced visible-sign x hidden-sign chain.
    gen = np.zeros((4, 4))
    for i, (y, h) in enumerate(STATES):
        gen[i, STATES.index((-y, h))] = a+c*h
        gen[i, STATES.index((y, -h))] = k/2
        gen[i, i] = -gen[i].sum()
    mean_parity_mark = rho*np.array([0.5, 0.5, 0., 0.]) @ expm(T*gen) @ np.prod(STATES, axis=1)
    close(-mean_parity_mark/2, lower)
    upper = 2*c*c*J(k, T) - expm1(-a*W)
    scheduled = low_count_tv(a, c, k, rho, T, delta, True)
    triggered = low_count_tv(a, c, k, rho, T, delta, False)
    assert scheduled['zero_one_TV'] > upper >= triggered['zero_one_TV'] + triggered['omitted_TV_at_most']
    assert lower <= scheduled['zero_one_TV'] + scheduled['omitted_TV_at_most']
    assert lower > 0.03748 > 0.01344 > upper
    short = {'a': a, 'c': c, 'rho': rho, 'T': T, 'kappa': k, 'delta': delta, 'm': 1,
             'scheduled_TV_lower': lower, 'event_only_TV_upper': upper,
             'scheduled_joint_density_check': scheduled, 'first_event_joint_density_check': triggered}
    return {'fast_mixing': fast, 'short_window': short, 'conditional_hidden_pairs': pair_coupling_check()}


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('results.json'))
    path = parser.parse_args().output
    result = {'computed': date.today().isoformat(), 'numpy': np.__version__, 'scipy': scipy.__version__,
              'finite_pulse': pulse_check(), 'paired_counts': pair_check(),
              'event_trigger': trigger_check(), 'budgets': budget_check(), 'pulses': partition_check(),
              'uniform_tail': uniform_tail_check(), 'greedy': greedy_check(),
              'finite_budget': finite_budget_check()}
    path.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    print(f'All deterministic checks passed; output: {path}')
