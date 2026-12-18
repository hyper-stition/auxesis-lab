"""Decision-value metrics kept distinct from information-theoretic EFE terms."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .inference import observation_distribution, predict, update_belief
from .model import POMDP
from .objectives import efe_components, entropy
from .planners import BayesOptimalPlanner


FloatArray = NDArray[np.float64]
_EPSILON = 1e-10


class DecisionMetricError(RuntimeError):
    """Raised when an exact decision metric violates its non-negative contract."""


def _nonnegative(value: float, *, name: str) -> float:
    if value < -_EPSILON:
        raise DecisionMetricError(f"{name} must be non-negative, got {value:.17g}")
    return 0.0 if value < 0.0 else value


@dataclass(frozen=True, slots=True)
class ActionMetrics:
    """One action's utility, information, EFE, and decision-value quantities."""

    expected_immediate_utility: float
    information_gain: float
    observation_entropy: float
    ambiguity: float
    cross_entropy: float
    efe: float
    evsi: float
    bayes_action_value: float


def expected_value_of_sample_information(
    model: POMDP,
    belief: FloatArray,
    action: int,
    remaining_horizon: int,
    bayes_planner: BayesOptimalPlanner,
) -> float:
    """Return discounted downstream utility unlocked by observing after one action.

    Information gain remains defined even when the action ends control. EVSI is zero
    there because no later action can use the observation.
    """

    predicted = predict(model, belief, action)
    if remaining_horizon <= 1 or np.isclose(
        predicted[model.terminal_states].sum(), 1.0, rtol=0.0, atol=1e-12
    ):
        return 0.0
    observations = observation_distribution(model, predicted, action)
    posterior_value = 0.0
    for observation, probability in enumerate(observations):
        if probability > 0.0:
            posterior = update_belief(model, predicted, action, observation)
            posterior_value += float(probability) * bayes_planner.value(
                model, posterior, remaining_horizon - 1
            )
    prior_value = bayes_planner.value(model, predicted, remaining_horizon - 1)
    return _nonnegative(
        model.discount * (posterior_value - prior_value), name="EVSI"
    )


def action_metrics(
    model: POMDP,
    belief: FloatArray,
    action: int,
    remaining_horizon: int,
    bayes_planner: BayesOptimalPlanner,
) -> ActionMetrics:
    """Compute exact metrics for a root action in explicit native units."""

    predicted = predict(model, belief, action)
    observations = observation_distribution(model, predicted, action)
    components = efe_components(model, belief, action)
    return ActionMetrics(
        expected_immediate_utility=float(observations @ model.utility),
        information_gain=_nonnegative(components.information_gain, name="information gain"),
        observation_entropy=entropy(observations),
        ambiguity=components.ambiguity,
        cross_entropy=components.cross_entropy,
        efe=components.efe,
        evsi=expected_value_of_sample_information(
            model, belief, action, remaining_horizon, bayes_planner
        ),
        bayes_action_value=bayes_planner.action_value(
            model, belief, action, remaining_horizon
        ),
    )
