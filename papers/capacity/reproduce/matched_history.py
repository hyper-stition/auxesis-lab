"""Regenerate the synthetic matched histories and the figure in The Capacity to Return.

From the paper directory: python reproduce/matched_history.py --figure matched_history.pdf
All times, signal sizes, and input amounts are in model units. No measurements are fitted.
"""

import argparse
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import minimize_scalar


def calculate():
    c, a, r = 1.0, 0.8, 0.2
    matrix = np.array([[-c-a, r], [a, -r]])
    ages = np.array([3., 1., .25])
    responses = np.array([expm(t * matrix)[:, 0] for t in ages])
    old, middle, recent = responses[:, 0]
    recent_share = (middle - old) / (recent - old)
    doses = np.array([[1-recent_share, 0, recent_share], [0, 1, 0]])
    states = doses @ responses
    fast = ((c+a+r) + np.sqrt((c+a+r)**2 - 4*c*r)) / 2
    slow = c*r / fast
    peak = np.log(fast / slow) / (fast - slow)
    times = np.unique(np.append(np.linspace(0, 8, 401), peak))
    # Both raw outputs are computed from the original communicating-pool model.
    observe = lambda t: states @ expm(t * matrix)[0, :]
    traces = np.array([observe(t) for t in times])
    weights = np.array([(fast-c-a)/(fast-slow), (c+a-slow)/(fast-slow)])
    rates = np.array([slow, fast])
    # Independent parallel relaxation modes have the same impulse response.
    modal = np.exp(-(times[:, None, None] + ages[None, :, None]) * rates) @ weights
    np.testing.assert_allclose(modal @ doses.T, traces, atol=3e-15, rtol=0)
    assert np.all(weights > 0) and np.all(doses >= 0)
    np.testing.assert_allclose(doses.sum(axis=1), 1., atol=1e-15, rtol=0)
    np.testing.assert_allclose(states[0, 0], states[1, 0], atol=1e-15, rtol=0)
    assert states[0, 1] < states[1, 1]
    def gap(t):
        first, second = observe(t)
        return second - first
    optimum = minimize_scalar(lambda t: -gap(t), bounds=(0, 8), method='bounded',
                              options={'xatol': 1e-10})
    assert optimum.success
    np.testing.assert_allclose(optimum.x, peak, atol=1e-6, rtol=0)
    analytic_gap = r * (states[1, 1] - states[0, 1]) * (
        np.exp(-slow*times) - np.exp(-fast*times)) / (fast-slow)
    np.testing.assert_allclose(traces[:, 1]-traces[:, 0], analytic_gap, atol=1e-15, rtol=0)
    for state, trace in zip(states, traces.T):
        # Alternative output + feedback coordinates h=r*z, independently integrated.
        sol = solve_ivp(lambda t, v: [-(c+a)*v[0]+v[1], r*a*v[0]-r*v[1]],
                        [0, times[-1]], [state[0], r*state[1]], t_eval=times,
                        rtol=1e-10, atol=1e-12)
        assert sol.success
        np.testing.assert_allclose(sol.y[0], trace, atol=5e-10, rtol=0)
    for label, dose, state in zip('AB', doses, states):
        print(f'{label}: doses {dose}; f={state[0]:.9f}; z={state[1]:.9f}')
    print(f'ages={ages}; rates={rates}; parallel-mode weights={weights}')
    print(f'peak t={peak:.9f}; B-A={gap(peak):.9f}; [A, B]={observe(peak)}')
    print('Passed: dose, match, store, parallel modes, independent ODE and peak checks.')
    return ages, doses, times, traces, peak


def draw(path, ages, doses, times, traces, peak):
    import matplotlib
    matplotlib.use('Agg')
    from matplotlib import pyplot as plt
    with plt.rc_context({'font.family':'DejaVu Sans','font.size':8,'pdf.fonttype':42,
                         'axes.spines.right':False,'axes.spines.top':False,
                         'axes.labelcolor':'#292f36','axes.edgecolor':'#65717b'}):
        fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.25), layout='constrained')
        colors = ['#176476', '#ac4a27']
        for i, (dose, color) in enumerate(zip(doses, colors)):
            take = dose > 0
            axes[0].vlines(-ages[take], 0, dose[take], color=color, lw=2)
            axes[0].plot(-ages[take], dose[take], 'os'[i], color=color, ms=4)
            axes[1].plot(times, traces[:, i], ('-', '--')[i], color=color, lw=1.6,
                         label='History ' + 'AB'[i])
        axes[0].set(xlim=(-3.4, .1), ylim=(0, 1.12), xticks=[-3,-2,-1,0],
                    yticks=[0,.5,1], xlabel='Time before match', ylabel='Pulse amount')
        axes[1].legend(loc='upper right', frameon=False, fontsize=7)
        axes[1].set(xlabel='Time after match', ylabel='Readout, $f$', xlim=(0,8), ylim=(0,.20),
                    xticks=[0,2,4,6,8], yticks=[0,.05,.1,.15,.2])
        gap = traces[:,1]-traces[:,0]
        axes[2].plot(times, gap, color='#273f53', lw=1.6)
        axes[2].plot([peak,peak], [0,max(gap)], ':', color='#677987', lw=.9)
        axes[2].plot(peak,max(gap),'o',color='#273f53',ms=3)
        axes[2].annotate(f'$t$ = {peak:.2f}', (peak,max(gap)), xytext=(8,3),
                         textcoords='offset points', fontsize=7.5)
        axes[2].set(xlabel='Time after match', ylabel='Readout difference, B − A',
                    xlim=(0,8), ylim=(0,max(gap)*1.25), xticks=[0,2,4,6,8])
        for ax,title in zip(axes, ['a   Equal input amounts','b   Matched initial readout','c   Delayed contrast']):
            ax.set_title(title, loc='left', fontsize=9, fontweight='bold', pad=7)
            ax.tick_params(length=3, labelsize=7)
        fig.savefig(path, metadata={'Title':'Matched histories and delayed separation',
                                    'Author':'Miles Shelley — FEINT Research','Creator':'AUXESIS'})
        plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--figure', type=Path, help='Optional destination PDF')
    args = parser.parse_args()
    result = calculate()
    if args.figure is not None:
        draw(args.figure, *result)
