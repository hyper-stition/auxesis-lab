"""Expected-free-energy components under categorical softmax preferences."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .inference import observation_distribution, predict
from .model import POMDP


class NumericalIdentityError(RuntimeError):
    """Raised when the two algebraically equivalent EFE forms disagree."""


FloatArray = NDArray[np.float64]


@dataclass(frozen=True, slots=True)
class EFEComponents:
    """One-action EFE quantities in natural-log units."""

    risk: float
    ambiguity: float
    cross_entropy: float
    information_gain: float
    efe: float


def _xlogx(probabilities: FloatArray) -> FloatArray:
    """Return x log(x), defining 0 log(0) as zero."""

    safe_probabilities = np.where(probabilities > 0.0, probabilities, 1.0)
    return probabilities * np.log(safe_probabilities)


def entropy(probabilities: FloatArray) -> float:
    """Categorical entropy in nats, with exact zero handling."""

    return float(-_xlogx(probabilities).sum())


def preference_distribution(model: POMDP) -> FloatArray:
    """Return strictly positive preferences from observation utility."""

    scaled = model.utility / model.preference_temperature
    shifted = scaled - np.max(scaled)
    weights = np.maximum(np.exp(shifted), np.finfo(np.float64).tiny)
    return weights / weights.sum()


def efe_components(model: POMDP, belief: object, action: int) -> EFEComponents:
    """Compute risk, ambiguity, cross-entropy, information gain, and EFE."""

    predicted = predict(model, belief, action)
    predicted_observations = observation_distribution(model, predicted, action)
    preferences = preference_distribution(model)
    likelihood_entropy = np.array(
        [entropy(row) for row in model.likelihood[action]], dtype=np.float64
    )
    ambiguity = float(predicted @ likelihood_entropy)
    observation_entropy = entropy(predicted_observations)
    information_gain = observation_entropy - ambiguity
    cross_entropy = float(-np.sum(predicted_observations * np.log(preferences)))
    safe_observations = np.where(predicted_observations > 0.0, predicted_observations, 1.0)
    risk = float(np.sum(
        predicted_observations * (np.log(safe_observations) - np.log(preferences))
    ))
    efe = risk + ambiguity
    alternate = cross_entropy - information_gain
    if not np.isclose(efe, alternate, rtol=0.0, atol=1e-10):
        raise NumericalIdentityError(
            f"EFE decompositions disagree: {efe:.17g} != {alternate:.17g}"
        )
    return EFEComponents(
        risk=risk,
        ambiguity=ambiguity,
        cross_entropy=cross_entropy,
        information_gain=information_gain,
        efe=efe,
    )
