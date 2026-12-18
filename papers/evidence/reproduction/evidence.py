"""Finite decision calculations for conditional value of information. All probability vectors are rows."""
import argparse
import csv
import itertools
import json

import numpy as np
from scipy.special import logsumexp
from scipy.sparse import csr_matrix
from scipy.stats import binom


P = np.array([.001, .001, .004, .004])
Q = np.array([1., .25, 1., .25])
RATE = P * Q
PRIOR = (1 - RATE)**500
PRIOR /= PRIOR.sum()
K = np.arange(21)
L = np.arange(1001)
LOSS = .01*K + binom.pmf(L[None, :], 1000, P[:, None]) @ np.maximum(L[:, None]-1-K, 0)
COST_PAIRS = np.array(list(itertools.product([0, .00005, .0001, .00015, .0002, .0003, .0005],
                                             [0, .00025, .0005, .001, .002, .004, .008])))
TOL = 1e-14  # absolute LU at the conditional decision, not weighted by path mass


def audit(a):
    complete = np.where(Q == 1, a, 1-a)
    return np.column_stack((complete, 1-complete))  # state x reported outcome


def log_joint(n, z=None):
    """(n+1) x 4 log joint mass of total count and state, including any audit result."""
    x = np.arange(n+1)[:, None]
    return np.log(PRIOR) + binom.logpmf(x, n, RATE) + (0 if z is None else np.log(audit(.9)[:, z]))


def risk(mass):
    return (mass @ LOSS).min(axis=-1)


def gross(n, bought_audit):
    outcomes = [0, 1] if bought_audit else [None]
    return risk(PRIOR) - sum(risk(np.exp(log_joint(n, z))).sum() for z in outcomes)


def verification():
    c = .002
    logm = log_joint(1000)
    pr = np.exp(logsumexp(logm, axis=1))
    post = np.exp(logm-logsumexp(logm, axis=1, keepdims=True))
    nominal = post[:, None, :] * audit(.9).T
    gains = risk(post) - risk(nominal).sum(axis=1)
    selected = np.flatnonzero(gains > c)
    acts = (nominal[selected] @ LOSS).argmin(axis=-1)

    def frozen(a):
        post_joint = post[selected, None, :] * audit(a).T
        outcome_loss = np.take_along_axis(post_joint @ LOSS, acts[..., None], axis=-1)[..., 0]
        return pr[selected] @ (risk(post[selected]) - outcome_loss.sum(axis=1) - c)

    at0, at1 = frozen(0), frozen(1)
    threshold = -at0/(at1-at0)
    cutoff = int(binom.isf(.05, 250, threshold))+1
    truth = binom.sf(cutoff-1, 250, .85)
    echo = binom.sf(cutoff-1, 250, .5+.5*.85)
    counts, alone, joint = gross(1000, False), gross(0, True), gross(1000, True)
    return dict(prior=PRIOR.tolist(), prior_action=int((PRIOR @ LOSS).argmin()),
                audit_only_actions=(audit(.9).T * PRIOR @ LOSS).argmin(axis=1).tolist(),
                counts=counts, audit_alone=alone, joint=joint, audit_after_counts=joint-counts,
                buy_always=joint-counts-c, buy_selectively=frozen(.9), select=selected.tolist(),
                selected_mass=pr[selected].sum(), conditional_gain_y0_to_3=gains[:4].tolist(),
                counts_only_actions=((post[:4] @ LOSS).argmin(axis=1)).tolist(), frozen_actions=acts.tolist(),
                fixed_values={str(a): frozen(a) for a in [.85, .90, .95]}, threshold=threshold,
                cutoff=cutoff, independent_pass=truth, copied_pass=echo, pass_ratio=echo/truth)


def batch_transition(post, likelihood):
    m, d = post.shape[0], likelihood.shape[1]
    # Row y contains probabilities at columns y,...,y+250. No tail bin or mass cutoff.
    data = post @ likelihood
    indices = np.arange(m)[:, None] + np.arange(d)
    return csr_matrix((data.ravel(), indices.ravel(), np.arange(m+1)*d), shape=(m, m+d-1))


def grid():
    """Evaluate all cost pairs as columns. Signed values returned are savings relative to stopping."""
    bc, ac = COST_PAIRS.T
    b_lik = binom.pmf(np.arange(251), 250, RATE[:, None])
    a_lik = audit(.9)
    layers = {}
    for b in range(4, -1, -1):
        for z in [0, 1, None]:  # children with observed audit have already been evaluated
            logm = log_joint(250*b, z)
            post = np.exp(logm-logsumexp(logm, axis=1, keepdims=True))
            stop = np.broadcast_to(risk(post)[:, None], (post.shape[0], len(bc)))
            inf = np.full(stop.shape, np.inf)
            if b < 4:
                transition = batch_transition(post, b_lik)
            if z is None:
                pred = post @ a_lik

            def continuations(field):
                take_b = bc + transition @ layers[b+1, z][field] if b < 4 else inf
                take_a = (ac + pred[:, :1]*layers[b, 0][field] + pred[:, 1:]*layers[b, 1][field]
                          if z is None else inf)
                return take_b, take_a

            def plan(scores, values, tie):
                batch, test = scores
                choose_a = test <= batch+TOL if tie == 'audit' else test < batch-TOL
                improving = np.minimum(batch, test) < stop-TOL
                return np.where(improving, np.where(choose_a, values[1], values[0]), stop)

            scores1 = continuations('stop')
            scores2 = continuations('one')
            layers[b, z] = dict(stop=stop, one=np.minimum(stop, np.minimum(*scores1)),
                                opt=np.minimum(stop, np.minimum(*continuations('opt'))),
                                greedy=plan(scores1, continuations('greedy'), 'audit'),
                                la_a=plan(scores2, continuations('la_a'), 'audit'),
                                la_b=plan(scores2, continuations('la_b'), 'batch'))
    values = {k: risk(PRIOR)-a[0] for k, a in layers[0, None].items() if k not in ('stop','one')}
    bundles = {(n, a): gross(250*n, a)-n*bc-a*ac for n in range(5) for a in (0, 1)}
    values['fixed'] = np.maximum.reduce(list(bundles.values()))
    values['corner_fixed'] = np.maximum.reduce([v for (n, a), v in bundles.items() if n in (0, 4)])
    rows = [dict(batch_cost=float(b), audit_cost=float(a), **{k: float(v[i]) for k, v in values.items()})
            for i, (b, a) in enumerate(COST_PAIRS)]
    opt = values['opt']; pos = opt > 1e-12
    summary = dict(positive=int(pos.sum()), larger_bundle_baseline=int((values['fixed'] > values['corner_fixed']+1e-9).sum()),
                   tie_differences=int((abs(values['la_a']-values['la_b']) > 1e-9).sum()))
    for k, v in values.items():
        if k != 'opt':
            summary[k] = dict(max_regret=float(max(opt-v)), near=int((pos & (v >= .97*opt-1e-12)).sum()),
                              fails=[r for i, r in enumerate(rows) if pos[i] and v[i] < .97*opt[i]-1e-12]
                              if k == 'la_a' else None)
    return rows, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--grid', metavar='CSV', help='write every sequential cost cell')
    args = parser.parse_args()
    single = verification()
    rows, summary = grid()
    if args.grid:
        with open(args.grid, 'w', newline='', encoding='utf-8') as f:
            w = csv.DictWriter(f, fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    assert single['select'] == [1, 2] and single['frozen_actions'] == [[6, 8], [7, 8]]
    assert single['buy_always'] < 0 < single['buy_selectively'] and single['cutoff'] == 229
    assert all(r['opt']+1e-12 >= max(r[k] for k in ('la_a', 'la_b', 'greedy', 'fixed')) for r in rows)
    print(json.dumps(dict(verification=single, sequential=summary), indent=2))


if __name__ == '__main__':
    main()
