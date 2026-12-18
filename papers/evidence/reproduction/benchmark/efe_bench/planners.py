"""Exact finite-horizon decision rules for the benchmark."""

from __future__ import annotations

from dataclasses import dataclass
from itertools import product

import numpy as np
from numpy.typing import NDArray

from .inference import observation_distribution, predict, update_belief
from .model import ModelValidationError, POMDP
from .objectives import efe_components, entropy


FloatArray = NDArray[np.float64]


def _horizon(model: POMDP, remaining_horizon: int | None) -> int:
    horizon = model.planning_horizon if remaining_horizon is None else remaining_horizon
    if isinstance(horizon, bool) or not isinstance(horizon, (int, np.integer)) or horizon <= 0:
        raise ModelValidationError("remaining_horizon must be a positive integer")
    return min(int(horizon), model.planning_horizon)


def _action_sequences(model: POMDP, horizon: int):
    return product(range(len(model.actions)), repeat=horizon)


@dataclass(frozen=True, slots=True)
class PolicyScore:
    """Discounted open-loop EFE components in their native units."""

    cross_entropy: float
    epistemic_term: float
    objective: float


@dataclass(frozen=True, slots=True)
class PolicySelection:
    """The lexicographically first optimum fixed-horizon action sequence."""

    full_sequence: tuple[int, ...]
    effective_sequence: tuple[int, ...]
    score: PolicyScore


@dataclass(frozen=True, slots=True)
class EFEPlanner:
    """Canonical open-loop EFE planner, replanned after real observations."""

    beta: float = 1.0

    def __post_init__(self) -> None:
        if not np.isfinite(self.beta):
            raise ValueError("beta must be finite")

    @property
    def label(self) -> str:
        return f"efe_beta_{self.beta:g}"

    def sequence_score(
        self, model: POMDP, belief: FloatArray, sequence: tuple[int, ...]
    ) -> PolicyScore:
        """Score a complete fixed-horizon open-loop sequence without censoring information."""

        predicted_belief = belief
        cross_entropy = 0.0
        epistemic_term = 0.0
        for depth, action in enumerate(sequence):
            components = efe_components(model, predicted_belief, action)
            weight = model.discount**depth
            cross_entropy += weight * components.cross_entropy
            epistemic_term += weight * components.information_gain
            predicted_belief = predict(model, predicted_belief, action)
        return PolicyScore(
            cross_entropy=cross_entropy,
            epistemic_term=epistemic_term,
            objective=cross_entropy - self.beta * epistemic_term,
        )

    def select_policy(
        self, model: POMDP, belief: FloatArray, remaining_horizon: int | None = None
    ) -> PolicySelection:
        """Enumerate and choose the minimum-scoring action sequence in lexical order."""

        horizon = _horizon(model, remaining_horizon)
        best_sequence: tuple[int, ...] | None = None
        best_score: PolicyScore | None = None
        for sequence in _action_sequences(model, horizon):
            score = self.sequence_score(model, belief, sequence)
            if best_score is None or score.objective < best_score.objective:
                best_sequence, best_score = sequence, score
        if best_sequence is None or best_score is None:  # POMDP validation forbids no actions.
            raise RuntimeError("no policy sequence was generated")
        return PolicySelection(
            full_sequence=best_sequence,
            effective_sequence=best_sequence,
            score=best_score,
        )

    def select_action(
        self, model: POMDP, belief: FloatArray, remaining_horizon: int | None = None
    ) -> int:
        return self.select_policy(model, belief, remaining_horizon).effective_sequence[0]


@dataclass(frozen=True, slots=True)
class PreferenceOnlyPlanner(EFEPlanner):
    """The beta-zero EFE comparator with identical open-loop planning."""

    beta: float = 0.0

    @property
    def label(self) -> str:
        return "preference_only"


@dataclass(frozen=True, slots=True)
class ObservationEntropyPlanner(EFEPlanner):
    """Negative control that rewards raw observation entropy, not information."""

    beta: float = 1.0

    @property
    def label(self) -> str:
        return "naive_entropy_bonus"

    def sequence_score(
        self, model: POMDP, belief: FloatArray, sequence: tuple[int, ...]
    ) -> PolicyScore:
        predicted_belief = belief
        cross_entropy = 0.0
        entropy_bonus = 0.0
        for depth, action in enumerate(sequence):
            components = efe_components(model, predicted_belief, action)
            predicted_observations = observation_distribution(
                model, predict(model, predicted_belief, action), action
            )
            weight = model.discount**depth
            cross_entropy += weight * components.cross_entropy
            entropy_bonus += weight * entropy(predicted_observations)
            predicted_belief = predict(model, predicted_belief, action)
        return PolicyScore(
            cross_entropy=cross_entropy,
            epistemic_term=entropy_bonus,
            objective=cross_entropy - self.beta * entropy_bonus,
        )


@dataclass(frozen=True, slots=True)
class BayesOptimalPlanner:
    """Closed-loop expected-utility Bellman planner over exact beliefs."""

    @property
    def label(self) -> str:
        return "bayes_optimal"

    @staticmethod
    def _terminal(model: POMDP, belief: FloatArray) -> bool:
        return bool(np.isclose(belief[model.terminal_states].sum(), 1.0, rtol=0.0, atol=1e-12))

    @staticmethod
    def _key(belief: FloatArray, remaining_horizon: int) -> tuple[tuple[float, ...], int]:
        return (tuple(float(value) for value in belief), remaining_horizon)

    def _value(
        self,
        model: POMDP,
        belief: FloatArray,
        remaining_horizon: int,
        memo: dict[tuple[tuple[float, ...], int], float],
    ) -> float:
        if self._terminal(model, belief):
            return 0.0
        key = self._key(belief, remaining_horizon)
        cached = memo.get(key)
        if cached is not None:
            return cached
        value = max(
            self._action_value(model, belief, action, remaining_horizon, memo)
            for action in range(len(model.actions))
        )
        memo[key] = value
        return value

    def _action_value(
        self,
        model: POMDP,
        belief: FloatArray,
        action: int,
        remaining_horizon: int,
        memo: dict[tuple[tuple[float, ...], int], float],
    ) -> float:
        predicted = predict(model, belief, action)
        observations = observation_distribution(model, predicted, action)
        value = float(observations @ model.utility)
        if remaining_horizon > 1:
            continuation = 0.0
            for observation, probability in enumerate(observations):
                if probability > 0.0:
                    posterior = update_belief(model, predicted, action, observation)
                    continuation += float(probability) * self._value(
                        model, posterior, remaining_horizon - 1, memo
                    )
            value += model.discount * continuation
        return value

    def action_value(
        self,
        model: POMDP,
        belief: FloatArray,
        action: int,
        remaining_horizon: int | None = None,
    ) -> float:
        """Return exact closed-loop utility after committing to ``action`` now."""

        horizon = _horizon(model, remaining_horizon)
        if self._terminal(model, belief):
            return 0.0
        return self._action_value(model, belief, action, horizon, {})

    def select_action(
        self, model: POMDP, belief: FloatArray, remaining_horizon: int | None = None
    ) -> int:
        horizon = _horizon(model, remaining_horizon)
        if self._terminal(model, belief):
            return 0
        memo: dict[tuple[tuple[float, ...], int], float] = {}
        best_action = 0
        best_value = -float("inf")
        for action in range(len(model.actions)):
            value = self._action_value(model, belief, action, horizon, memo)
            if value > best_value:
                best_action, best_value = action, value
        return best_action

    def value(self, model: POMDP, belief: FloatArray, remaining_horizon: int | None = None) -> float:
        horizon = _horizon(model, remaining_horizon)
        return self._value(model, belief, horizon, {})


@dataclass(frozen=True, slots=True)
class MyopicExpectedUtilityPlanner:
    """One-step expected-utility control with the shared lower-index tie rule."""

    @property
    def label(self) -> str:
        return "myopic_utility"

    def select_action(
        self, model: POMDP, belief: FloatArray, remaining_horizon: int | None = None
    ) -> int:
        _horizon(model, remaining_horizon)
        best_action = 0
        best_value = -float("inf")
        for action in range(len(model.actions)):
            predicted = predict(model, belief, action)
            value = float(observation_distribution(model, predicted, action) @ model.utility)
            if value > best_value:
                best_action, best_value = action, value
        return best_action


Planner = (
    EFEPlanner
    | PreferenceOnlyPlanner
    | ObservationEntropyPlanner
    | BayesOptimalPlanner
    | MyopicExpectedUtilityPlanner
)
