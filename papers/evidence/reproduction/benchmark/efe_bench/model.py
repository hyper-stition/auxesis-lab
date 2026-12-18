"""Validated immutable representation of a finite categorical POMDP."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


class ModelValidationError(ValueError):
    """Raised when a POMDP violates its probability or shape contract."""


FloatArray = NDArray[np.float64]
BoolArray = NDArray[np.bool_]


def _frozen_float_array(value: object, *, name: str) -> FloatArray:
    array = np.array(value, dtype=np.float64, copy=True)
    if not np.all(np.isfinite(array)):
        raise ModelValidationError(f"{name} must contain only finite values")
    array.setflags(write=False)
    return array


def _frozen_bool_array(value: object) -> BoolArray:
    array = np.array(value, dtype=np.bool_, copy=True)
    array.setflags(write=False)
    return array


def _validate_distribution_rows(array: FloatArray, *, name: str) -> None:
    if np.any(array < 0.0):
        raise ModelValidationError(f"{name} must not contain negative probabilities")
    if not np.allclose(array.sum(axis=-1), 1.0, rtol=0.0, atol=1e-12):
        raise ModelValidationError(f"{name} rows must be normalized")


@dataclass(frozen=True, slots=True)
class POMDP:
    """A finite POMDP using ``P(s'|s,a) P(o|s',a)`` factorization."""

    name: str
    states: tuple[str, ...]
    actions: tuple[str, ...]
    observations: tuple[str, ...]
    transition: FloatArray
    likelihood: FloatArray
    utility: FloatArray
    initial_belief: FloatArray
    terminal_states: BoolArray
    episode_horizon: int
    planning_horizon: int
    discount: float
    preference_temperature: float

    def __post_init__(self) -> None:
        states = tuple(self.states)
        actions = tuple(self.actions)
        observations = tuple(self.observations)
        if not states or not actions or not observations:
            raise ModelValidationError("states, actions, and observations must be non-empty")
        if len(set(states)) != len(states) or len(set(actions)) != len(actions) or len(set(observations)) != len(observations):
            raise ModelValidationError("state, action, and observation names must be unique")
        if not isinstance(self.episode_horizon, int) or not isinstance(self.planning_horizon, int):
            raise ModelValidationError("horizons must be integers")
        if self.episode_horizon <= 0 or self.planning_horizon <= 0 or self.planning_horizon > self.episode_horizon:
            raise ModelValidationError("planning horizon must be positive and no greater than episode horizon")
        if not np.isfinite(self.discount) or not 0.0 <= self.discount <= 1.0:
            raise ModelValidationError("discount must be finite and in [0, 1]")
        if not np.isfinite(self.preference_temperature) or self.preference_temperature <= 0.0:
            raise ModelValidationError("preference_temperature must be finite and positive")

        transition = _frozen_float_array(self.transition, name="transition")
        likelihood = _frozen_float_array(self.likelihood, name="likelihood")
        utility = _frozen_float_array(self.utility, name="utility")
        initial_belief = _frozen_float_array(self.initial_belief, name="initial_belief")
        terminal_states = _frozen_bool_array(self.terminal_states)
        state_count, action_count, observation_count = len(states), len(actions), len(observations)
        if transition.shape != (action_count, state_count, state_count):
            raise ModelValidationError("transition must have shape [actions, states, states]")
        if likelihood.shape != (action_count, state_count, observation_count):
            raise ModelValidationError("likelihood must have shape [actions, states, observations]")
        if utility.shape != (observation_count,):
            raise ModelValidationError("utility must have shape [observations]")
        if initial_belief.shape != (state_count,):
            raise ModelValidationError("initial_belief must have shape [states]")
        if terminal_states.shape != (state_count,):
            raise ModelValidationError("terminal_states must have shape [states]")
        _validate_distribution_rows(transition, name="transition")
        _validate_distribution_rows(likelihood, name="likelihood")
        _validate_distribution_rows(initial_belief[np.newaxis, :], name="initial_belief")

        object.__setattr__(self, "states", states)
        object.__setattr__(self, "actions", actions)
        object.__setattr__(self, "observations", observations)
        object.__setattr__(self, "transition", transition)
        object.__setattr__(self, "likelihood", likelihood)
        object.__setattr__(self, "utility", utility)
        object.__setattr__(self, "initial_belief", initial_belief)
        object.__setattr__(self, "terminal_states", terminal_states)
