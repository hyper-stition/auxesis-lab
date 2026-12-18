"""Plot exact model formulas, not samples or biological data."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    a, kappa, theta0, eta = 1., .6, .8, 1.
    fig, ax = plt.subplots(1, 2, figsize=(8.8, 3.15), layout='constrained')
    lag = np.linspace(0, 3, 301)
    for theta, color, ls in [(0, '#252525', ':'), (.4, '#337080', '--'), (.8, '#a64e2c', '-')]:
        w = np.sqrt(kappa**2/4 + 4*theta**2)
        c = np.exp(-(2*a + kappa/2)*lag) * (np.cosh(w*lag) + kappa/(2*w)*np.sinh(w*lag))
        ax[0].plot(lag, c, ls, color=color, label=fr'$|\theta|={theta:g}$')
    ax[0].set(xlabel='Lag', ylabel='Stationary autocorrelation', title='Retained autocorrelation', ylim=(0, 1.05))
    t = np.linspace(0, 32, 321)
    x = theta0**2/(1 + eta*theta0**2*t)
    bound = np.sqrt(x*(1 + 1/(eta*(a-theta0)))/(4*a*kappa))
    ax[1].axhline(1, color='#252525', ls=':', label='Jump coupling')
    ax[1].plot(t, np.minimum(1, bound), color='#a64e2c', label='Observed intensity')
    ax[1].set(xlabel='Restart time', ylabel='Upper bound on full-path TV', title='Trajectory bounds at critical reserve', ylim=(0, 1.08))
    for axis in ax:
        axis.legend(frameon=False, fontsize=9)
        axis.spines[['top', 'right']].set_visible(False)
    fig.savefig(Path(__file__).with_name('recovery-curves.pdf'), metadata={'Author':'Miles Shelley — FEINT Research','Title':'Collective response and critical recovery'})
    plt.close(fig)

if __name__ == '__main__':
    main()
