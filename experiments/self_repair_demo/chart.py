"""A white-page, directly labelled figure in the AUXESIS reading-room palette."""
from math import floor

from simulation import AGENTS


INK = '#111111'
COLORS = {'Frozen': '#555955', 'Prosthetic': '#794026', 'Auxetic': '#225638'}
LINES = {'Frozen': (0, (2, 2)), 'Prosthetic': (0, (5, 2)), 'Auxetic': '-'}
BANDS = ('#f5f5f3', '#f6f0e9', '#edf2ec')
HEADINGS = ('Calibrated', 'Instrument A\ndrifts silently', 'Scaffolding withdrawn\n+ novel fault on B')


def render(report, stem):
    import matplotlib as mpl
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from matplotlib.ticker import PercentFormatter

    curves = report['rolling_accuracy']
    episodes = len(curves['Frozen'])
    x = range(1, episodes + 1)
    floor_y = max(0, min(0.35, floor(min(min(curve) for curve in curves.values()) * 10) / 10 - 0.05))
    with mpl.rc_context({'font.family': 'STIXGeneral', 'text.color': INK, 'svg.hashsalt': 'auxesis-withdrawal-v1',
                         'axes.edgecolor': INK, 'axes.labelcolor': INK, 'xtick.color': INK, 'ytick.color': INK}):
        fig = Figure(figsize=(16, 9), dpi=120, facecolor='white')
        FigureCanvasAgg(fig)
        fig.text(.102, .842, 'The Withdrawal Test', fontsize=61)
        fig.text(.105, .795, 'Same instruments. Same reading budget. Who can keep working when support stops?',
                 fontsize=22)
        ax = fig.add_axes([.105, .209, .745, .536])
        for phase, tint, heading in zip(report['phases'], BANDS, HEADINGS):
            left = phase['start_episode'] - .5
            right = phase['end_episode'] + .5
            ax.axvspan(left, right, facecolor=tint, edgecolor='none', zorder=0)
            ax.axvline(left, color='white', lw=1.5)
            ax.text((left + right) / 2, 1.077, heading, ha='center', va='center', fontsize=20,
                    linespacing=.93)
        ax.set(xlim=(.5, episodes + .5), ylim=(floor_y, 1.15), xlabel='Episode')
        ticks = sorted({1, *(phase['end_episode'] for phase in report['phases'])})
        ax.set_xticks(ticks)
        ax.set_yticks([t / 5 for t in range(6) if t / 5 >= floor_y])
        ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=0))
        ax.xaxis.label.set_size(19)
        ax.set_ylabel('Diagnostic accuracy', fontsize=20, labelpad=13)
        ax.tick_params(axis='both', labelsize=17, length=0, pad=8)
        ax.spines[['top', 'right', 'left']].set_visible(False)
        ax.spines['bottom'].set_color('#999999')
        ax.grid(axis='y', color='white', lw=1.25)
        ax.axhline(.5, color='#777777', ls=(0, (2, 3)), lw=1.2)
        ax.text(0.012, .511, 'Chance', transform=ax.get_yaxis_transform(), fontsize=14, color='#555955',
                va='bottom', bbox=dict(facecolor=BANDS[0], edgecolor='none', pad=1))
        for agent in AGENTS:
            ax.plot(x, curves[agent], color=COLORS[agent], linestyle=LINES[agent],
                    lw=3.3 if agent == 'Auxetic' else 2.7, solid_capstyle='round')
        calibrated_end = report['phases'][0]['end_episode']
        if 'closed_form_check' in report and curves['Frozen'][:calibrated_end] == curves['Prosthetic'][:calibrated_end]:
            ax.text((calibrated_end + 1) / 2, .72, 'Frozen and Prosthetic overlap', ha='center',
                    fontsize=16, color='#555955')
        # Keep direct labels distinct even if two endpoints coincide in a live run.
        pos = {}
        last = floor_y - .065
        order = sorted(AGENTS, key=lambda name: curves[name][-1])
        for agent in order:
            pos[agent] = max(curves[agent][-1], last + .067)
            last = pos[agent]
        ceiling = 1.08
        for agent in reversed(order):
            pos[agent] = min(pos[agent], ceiling)
            ceiling = pos[agent] - .067
        for agent in AGENTS:
            ax.annotate(agent, (episodes, curves[agent][-1]), (1.023, pos[agent]),
                        textcoords=ax.get_yaxis_transform(), color=COLORS[agent], fontsize=21,
                        ha='left', va='center', annotation_clip=False,
                        arrowprops=dict(arrowstyle='-', color=COLORS[agent], lw=1.15, shrinkB=0, shrinkA=4))
        params = report['parameters']
        mode = (f"Scripted reference policies  ·  {report['independent_runs']} paired worlds"
                if 'closed_form_check' in report else 'Live model  ·  One paired world')
        fig.text(.105, .097, f"{mode}  ·  {params['rolling_episodes']}-episode trailing accuracy, reset at each phase",
                 fontsize=17)
        fig.text(.105, .057, f"A reference sweep costs four of {2 * params['read_pairs']} instrument reads. "
                             'Maintenance comes out of the task budget.', fontsize=17, color='#444444')
        fig.savefig(stem.parent / f'{stem.name}.png', metadata={'Software': 'AUXESIS'})
        fig.savefig(stem.parent / f'{stem.name}.svg', metadata={'Creator': 'AUXESIS', 'Date': None})
