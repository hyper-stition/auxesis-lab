from itertools import product

import numpy as np
import pytest

from efe_bench.benchmark import BenchmarkCase
from efe_bench.metrics import action_metrics, expected_value_of_sample_information
from efe_bench.planners import BayesOptimalPlanner, EFEPlanner, PreferenceOnlyPlanner
from efe_bench.scenarios import costly_inspection, noisy_tv, proxy_information


def _case(model, sensing_actions=(0,)) -> BenchmarkCase:
    return BenchmarkCase("test", "test", model, (), sensing_actions, (model.states.index("won"),))


def test_beta_one_scores_complete_open_loop_sequences_without_terminal_censoring() -> None:
    model = costly_inspection(0.85, 0.05)
    planner = EFEPlanner(beta=1.0)
    for sequence in product(range(len(model.actions)), repeat=model.planning_horizon):
        score = planner.sequence_score(model, model.initial_belief, sequence)
        assert score.objective == pytest.approx(score.cross_entropy - score.epistemic_term)
    selection = planner.select_policy(model, model.initial_belief)
    assert selection.full_sequence == selection.effective_sequence
    assert selection.score == min(
        (planner.sequence_score(model, model.initial_belief, sequence) for sequence in product(range(3), repeat=2)),
        key=lambda score: score.objective,
    )


def test_preference_only_is_beta_zero_efe() -> None:
    model = costly_inspection(0.85, 0.05)
    beta_zero = EFEPlanner(beta=0.0)
    preference_only = PreferenceOnlyPlanner()
    for sequence in product(range(len(model.actions)), repeat=model.planning_horizon):
        assert beta_zero.sequence_score(model, model.initial_belief, sequence) == preference_only.sequence_score(model, model.initial_belief, sequence)
    assert beta_zero.select_action(model, model.initial_belief) == preference_only.select_action(model, model.initial_belief)


def test_evsi_is_decision_value_not_information_gain() -> None:
    model = costly_inspection(0.85, 0.05)
    bayes = BayesOptimalPlanner()
    inspect = action_metrics(model, model.initial_belief, 0, 2, bayes)
    advantage = inspect.bayes_action_value - max(
        bayes.action_value(model, model.initial_belief, action, 2) for action in (1, 2)
    )
    assert inspect.evsi == pytest.approx(0.7, abs=1e-10)
    assert advantage == pytest.approx(0.65, abs=1e-10)
    repair = action_metrics(model, model.initial_belief, 1, 2, bayes)
    assert repair.information_gain > 0.0
    assert repair.evsi == 0.0


def test_independent_information_controls_have_zero_evsi() -> None:
    bayes = BayesOptimalPlanner()
    proxy = proxy_information(16, target_correlation=0.0)
    proxy_metrics = action_metrics(proxy, proxy.initial_belief, 0, 2, bayes)
    assert proxy_metrics.information_gain == pytest.approx(np.log(16), abs=1e-10)
    assert proxy_metrics.evsi == 0.0
    television = noisy_tv(8, 0.01)
    tv_metrics = action_metrics(television, television.initial_belief, 0, 2, bayes)
    assert tv_metrics.observation_entropy == pytest.approx(np.log(8), abs=1e-10)
    assert tv_metrics.information_gain == 0.0
    assert tv_metrics.evsi == 0.0
