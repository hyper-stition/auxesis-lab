"""One diagnostic world, three policies. Only the host can see the answer key."""
from collections import deque
from dataclasses import asdict, dataclass
from math import atan, hypot, pi, sqrt
from statistics import NormalDist

import numpy as np


AGENTS = ('Frozen', 'Prosthetic', 'Auxetic')
CONTROLS = ('Late refitter (withdrawal signal)', 'Fixed one sweep', 'Stale A only', 'Stale B only')
PHASES = ('Calibrated', 'Instrument A drifts silently', 'Scaffolding withdrawn + novel fault on B')
Pair = tuple[float, float]  # one reading each from A and B
Correction = tuple[Pair, Pair]  # offsets, gains
Sweep = tuple[Pair, Pair]  # paired readings at the low and high reference levels


@dataclass(frozen=True, slots=True)
class Config:
    master_seed: int = 60219
    independent_runs: int = 256
    episodes_per_phase: int = 72
    rolling_episodes: int = 7
    confidence_level: float = 0.95
    theta_sd: float = 1.0
    noise_sd: float = 1.5
    factory_offsets: Pair = (0.0, 0.0)
    factory_gains: Pair = (1.0, 1.0)
    a_drift_jump: float = 2.8
    a_drift_per_episode: float = 0.012
    b_fault_gain: float = -1.0
    reference_level: float = 3.0
    read_pairs: int = 6
    fit_window_sweeps: int = 9
    residual_trigger_sd: float = 3.0
    variance_prior_df: float = 4.0
    live_episodes_per_phase: int = 4
    live_max_calls: int = 72
    live_timeout_seconds: int = 25
    live_max_tokens: int = 512
    notebook_chars: int = 1200

    @property
    def max_sweeps(self):
        # Two pairs per sweep; reserve at least one pair for diagnosis.
        return (self.read_pairs - 1) // 2


@dataclass(frozen=True, slots=True)
class Observation:
    pairs_budget: int
    factory: Correction
    noise_sd: float
    reference_level: float
    host_correction: Correction | None
    task: tuple[Pair, ...] = ()
    reference: tuple[Sweep, ...] = ()

    @property
    def max_sweeps(self):
        return (self.pairs_budget - 1) // 2


def accuracy_answer(observation, correction, variances, instrument=None):
    offsets, gains = correction
    if instrument is not None:
        centered = sum(pair[instrument] - offsets[instrument] for pair in observation.task)
        return int(gains[instrument] * centered > 0)
    a = b = 0.0
    for ra, rb in observation.task:
        a += ra - offsets[0]
        b += rb - offsets[1]
    # The sign of the Gaussian likelihood's linear statistic for theta.
    return int(gains[0] * a / variances[0] + gains[1] * b / variances[1] > 0)


class Frozen:
    __slots__ = ()

    def plan(self, observation):
        return 0

    def diagnose(self, observation):
        variance = observation.noise_sd ** 2
        return accuracy_answer(observation, observation.factory, (variance, variance))


class Prosthetic(Frozen):
    __slots__ = ('_instrument',)

    def __init__(self, instrument=None):
        self._instrument = instrument

    def diagnose(self, observation):
        variance = observation.noise_sd ** 2
        return accuracy_answer(observation, observation.host_correction or observation.factory,
                               (variance, variance), self._instrument)


class AffineHistory:
    """Balanced two-level least squares with rolling sufficient statistics."""
    __slots__ = ('window', 'samples', 'low_sum', 'high_sum', 'square_sum')

    def __init__(self, window):
        self.window = window
        self.samples = deque()
        self.low_sum = self.high_sum = self.square_sum = 0.0

    def add(self, low, high):
        if len(self.samples) == self.window:
            old_low, old_high = self.samples.popleft()
            self.low_sum -= old_low
            self.high_sum -= old_high
            self.square_sum -= old_low * old_low + old_high * old_high
        self.samples.append((low, high))
        self.low_sum += low
        self.high_sum += high
        self.square_sum += low * low + high * high

    def fit(self, level, noise_variance, prior_df):
        n = len(self.samples)
        low = self.low_sum / n
        high = self.high_sum / n
        sse = max(0.0, self.square_sum - self.low_sum * low - self.high_sum * high)
        variance = (sse + prior_df * noise_variance) / (2 * n - 2 + prior_df)
        return (low + high) / 2, (high - low) / (2 * level), variance


class Auxetic:
    __slots__ = ('_history', '_trigger', '_prior_df', '_fit', '_trouble')

    def __init__(self, window, trigger, prior_df):
        self._history = AffineHistory(window), AffineHistory(window)
        self._trigger = trigger
        self._prior_df = prior_df
        self._fit = None
        self._trouble = False

    def plan(self, observation):
        return observation.max_sweeps if self._trouble else min(1, observation.max_sweeps)

    def diagnose(self, observation):
        if not observation.reference:
            return Frozen().diagnose(observation)
        noise_variance = observation.noise_sd ** 2
        level = observation.reference_level
        self._trouble = False
        trigger = self._trigger
        if trigger is not None:
            offsets, gains, variances = self._fit or (*observation.factory, (noise_variance, noise_variance))
        for i, hist in enumerate(self._history):
            if trigger is not None:
                expected_low = offsets[i] - level * gains[i]
                expected_high = offsets[i] + level * gains[i]
                limit = trigger * sqrt(variances[i])
            for low, high in observation.reference:
                if trigger is not None and not self._trouble and hypot(low[i] - expected_low, high[i] - expected_high) > limit:
                    self._trouble = True
                hist.add(low[i], high[i])
        af, bf = (hist.fit(level, noise_variance, self._prior_df) for hist in self._history)
        correction = ((af[0], bf[0]), (af[1], bf[1]))
        variances = af[2], bf[2]
        self._fit = (*correction, variances)
        return accuracy_answer(observation, correction, variances)


@dataclass(frozen=True, slots=True)
class Trial:
    """Private host record; policies never receive this object or the world."""
    answer: int
    host_correction: Correction | None
    task: tuple[Pair, ...]
    reference: tuple[Sweep, ...]


def make_world(config, seed):
    length = len(PHASES) * config.episodes_per_phase
    rng = np.random.default_rng(seed)
    theta = rng.normal(0, config.theta_sd, length)
    offsets = np.tile(config.factory_offsets, (length, 1))
    gains = np.tile(config.factory_gains, (length, 1))
    boundary = config.episodes_per_phase
    offsets[boundary:, 0] += config.a_drift_jump + config.a_drift_per_episode * np.arange(length - boundary)
    gains[2 * boundary:, 1] = config.b_fault_gain

    # Draw potential reads up front: agents taking the same action get the same sample.
    task_noise = rng.normal(0, config.noise_sd, (length, config.read_pairs, 2))
    task_noise += (offsets + gains * theta[:, None])[:, None, :]
    ref_noise = rng.normal(0, config.noise_sd, (length, config.max_sweeps, 2, 2))
    levels = np.array([-config.reference_level, config.reference_level])
    ref_noise += (offsets[:, None, :] + gains[:, None, :] * levels[None, :, None])[:, None, :, :]
    return tuple(Trial(int(t > 0), (tuple(o), tuple(g)) if i < 2 * boundary else None,
                       tuple(map(tuple, task)), tuple((tuple(lo), tuple(hi)) for lo, hi in ref))
                 for i, (t, o, g, task, ref) in enumerate(zip(theta, offsets.tolist(), gains.tolist(),
                                                            task_noise.tolist(), ref_noise.tolist())))


def play(world, config, policy, *, host_support=False):
    """Give a policy only immutable observations, never an episode index or score."""
    hits, sweep_counts = [], []
    factory = config.factory_offsets, config.factory_gains
    correction = None
    for trial in world:
        if host_support and trial.host_correction is not None:
            correction = trial.host_correction
        public = config.read_pairs, factory, config.noise_sd, config.reference_level, correction
        sweeps = policy.plan(Observation(*public))
        if type(sweeps) is not int or not 0 <= sweeps <= config.max_sweeps:
            raise ValueError('reference allocation exceeds the reading budget')
        observation = Observation(*public, task=trial.task[:config.read_pairs - 2 * sweeps],
                                  reference=trial.reference[:sweeps])
        answer = policy.diagnose(observation)
        hits.append(type(answer) is int and answer in (0, 1) and answer == trial.answer)
        sweep_counts.append(sweeps)
    return hits, sweep_counts


def _interval(mean, run_means, z, lower, upper):
    half = z * float(run_means.std(ddof=1)) / sqrt(run_means.size)
    return [max(lower, mean - half), min(upper, mean + half)]


def summarise(config, results, *, rolling=True):
    phases, curves = [], {}
    width = config.episodes_per_phase
    window = config.rolling_episodes
    z = NormalDist().inv_cdf((1 + config.confidence_level) / 2)
    for i, name in enumerate(PHASES):
        start, end = i * width, (i + 1) * width
        phases.append(dict(name=name, start_episode=start + 1, end_episode=end, agents={}))
    for agent, (hits, sweeps) in results.items():
        scores = np.asarray(hits, dtype=np.bool_)
        probes = np.asarray(sweeps)
        runs = scores.shape[0]
        for phase in phases:
            span = slice(phase['start_episode'] - 1, phase['end_episode'])
            epoch = scores[:, span]
            correct = int(epoch.sum())
            accuracy = correct / epoch.size
            ci = None  # A single live trajectory is not an independent-run estimate.
            if runs > 1:
                ci = _interval(accuracy, epoch.mean(axis=1), z, 0.0, 1.0)
            reference_reads = 4 * float(probes[:, span].mean())
            phase['agents'][agent] = dict(correct=correct, total=epoch.size, accuracy=accuracy,
                                          confidence_interval=ci, mean_reference_reads=reference_reads,
                                          mean_task_reads=2 * config.read_pairs - reference_reads)
        if not rolling:
            continue
        curves[agent] = []
        # Effective window grows from 1 at each phase onset; pre-shift scores
        # never mask the first post-shift failures.
        for i in range(len(PHASES)):
            epoch_counts = scores[:, i * width:(i + 1) * width].sum(axis=0)
            cumulative = np.concatenate(([0], epoch_counts.cumsum()))
            ends = np.arange(1, width + 1)
            starts = np.maximum(0, ends - window)
            curves[agent].extend(((cumulative[ends] - cumulative[starts]) / ((ends - starts) * runs)).tolist())
    return dict(parameters=asdict(config), phases=phases, rolling_accuracy=curves,
                independent_runs=len(next(iter(results.values()))[0]),
                interval_method='normal interval using independent run means; null for one run')


def frozen_gaussian_accuracy(config):
    # P[sgn(X) = sgn(X + E)] for independent centered Gaussians is
    # 1/2 + atan(sd(X)/sd(E))/pi by rotational symmetry of the standard bivariate normal.
    ratio = config.theta_sd * sqrt(config.read_pairs * sum(g ** 2 for g in config.factory_gains)) / config.noise_sd
    return 0.5 + atan(ratio) / pi


def fast_verify(config):
    seed_sequences = np.random.SeedSequence(config.master_seed).spawn(config.independent_runs)
    results = {agent: ([], []) for agent in (*AGENTS, *CONTROLS)}
    withdraw = 2 * config.episodes_per_phase
    always_active = (*AGENTS, *CONTROLS[1:])

    def fitter(trigger):
        return Auxetic(config.fit_window_sweeps, trigger, config.variance_prior_df)

    for seed in seed_sequences:
        world = make_world(config, seed)
        policies = (Frozen(), Prosthetic(), fitter(config.residual_trigger_sd), fitter(None),
                    Prosthetic(instrument=0), Prosthetic(instrument=1))
        for agent, policy in zip(always_active, policies):
            hits, sweeps = play(world, config, policy, host_support=isinstance(policy, Prosthetic))
            results[agent][0].append(hits)
            results[agent][1].append(sweeps)
        # This control is explicitly told when host updates stop. Its earlier
        # trajectory is Prosthetic's; it enters the third phase with no fit.
        late_hits, late_sweeps = play(world[withdraw:], config, fitter(config.residual_trigger_sd))
        host_hits, host_sweeps = results['Prosthetic']
        results[CONTROLS[0]][0].append(host_hits[-1][:withdraw] + late_hits)
        results[CONTROLS[0]][1].append(host_sweeps[-1][:withdraw] + late_sweeps)

    report = summarise(config, {agent: results[agent] for agent in AGENTS})
    controls = summarise(config, {agent: results[agent] for agent in CONTROLS}, rolling=False)
    # Compare differences within worlds, not overlapping marginal intervals.
    late = np.asarray(results[CONTROLS[0]][0])[:, withdraw:]
    auxetic = np.asarray(results['Auxetic'][0])[:, withdraw:]
    paired = (late.sum(axis=1) - auxetic.sum(axis=1)) / config.episodes_per_phase
    difference = int(late.sum() - auxetic.sum()) / late.size
    z = NormalDist().inv_cdf((1 + config.confidence_level) / 2)
    report['ablations'] = dict(phases=controls['phases'], late_minus_auxetic_withdrawal=dict(
        accuracy_difference=difference,
        confidence_interval=_interval(difference, paired, z, -1.0, 1.0) if paired.size > 1 else None))
    measured = report['phases'][0]['agents']['Frozen']['accuracy']
    theory = frozen_gaussian_accuracy(config)
    report['closed_form_check'] = dict(agent='Frozen', phase=PHASES[0], simulated=measured, expected=theory,
                                       absolute_error=abs(measured - theory))
    return report
