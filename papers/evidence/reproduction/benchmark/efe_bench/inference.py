"""Exact categorical belief prediction and Bayesian observation updates."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from .model import ModelValidationError, POMDP


class ImpossibleObservationError(ValueError):
    """Raised when conditioning on an observation with zero predicted mass."""


FloatArray = NDArray[np.float64]


def _validated_belief(model: POMDP, belief: object) -> FloatArray:
    array = np.asarray(belief, dtype=np.float64)
    if array.shape != (len(model.states),):
        raise ModelValidationError("belief must have shape [states]")
    if not np.all(np.isfinite(array)) or np.any(array < 0.0):
        raise ModelValidationError("belief must be finite and non-negative")
    if not np.isclose(array.sum(), 1.0, rtol=0.0, atol=1e-12):
        raise ModelValidationError("belief must be normalized")
    return array


def _validated_action(model: POMDP, action: int) -> int:
    if isinstance(action, bool) or not isinstance(action, (int, np.integer)):
        raise ModelValidationError("action must be an integer index")
    if not 0 <= action < len(model.actions):
        raise ModelValidationError("action index is out of range")
    return int(action)


def predict(model: POMDP, belief: object, action: int) -> FloatArray:
    """Return ``q(s') = sum_s q(s) P(s'|s,a)``."""

    validated_belief = _validated_belief(model, belief)
    action_index = _validated_action(model, action)
    return validated_belief @ model.transition[action_index]


def observation_distribution(model: POMDP, predicted: object, action: int) -> FloatArray:
    """Return ``q(o) = sum_s' q(s') P(o|s',a)``."""

    validated_predicted = _validated_belief(model, predicted)
    action_index = _validated_action(model, action)
    return validated_predicted @ model.likelihood[action_index]


def update_belief(model: POMDP, predicted: object, action: int, observation: int) -> FloatArray:
    """Condition ``predicted`` on one observation under the selected action."""

    validated_predicted = _validated_belief(model, predicted)
    action_index = _validated_action(model, action)
    if isinstance(observation, bool) or not isinstance(observation, (int, np.integer)):
        raise ModelValidationError("observation must be an integer index")
    if not 0 <= observation < len(model.observations):
        raise ModelValidationError("observation index is out of range")
    posterior = validated_predicted * model.likelihood[action_index, :, int(observation)]
    probability = float(posterior.sum())
    if probability <= 0.0:
        raise ImpossibleObservationError("observation has zero predicted probability")
    return posterior / probability
