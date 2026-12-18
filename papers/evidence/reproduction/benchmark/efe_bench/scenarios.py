"""Mechanism-controlled finite POMDPs for costly active sensing."""

from __future__ import annotations

import numpy as np

from .model import POMDP


FloatArray = np.ndarray


def _require_probability(value: float, name: str) -> None:
    if not np.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError(f"{name} must be finite and in [0, 1]")


def _require_positive(value: float, name: str) -> None:
    if not np.isfinite(value) or value <= 0.0:
        raise ValueError(f"{name} must be finite and positive")


def _require_nonnegative(value: float, name: str) -> None:
    if not np.isfinite(value) or value < 0.0:
        raise ValueError(f"{name} must be finite and non-negative")


def _terminalized_transition(action_count: int, latent_count: int) -> FloatArray:
    """Create identity latent dynamics with won, lost, and absorbed terminals."""

    state_count = latent_count + 3
    transition = np.zeros((action_count, state_count, state_count), dtype=np.float64)
    for action in range(action_count):
        transition[action, :latent_count, :latent_count] = np.eye(latent_count)
        transition[action, latent_count:, latent_count:] = np.eye(3)
    return transition


def _default_likelihood(
    action_count: int, state_count: int, observation_count: int, silence: int
) -> FloatArray:
    likelihood = np.zeros((action_count, state_count, observation_count), dtype=np.float64)
    likelihood[:, :, silence] = 1.0
    return likelihood


def _set_likelihood_row(
    likelihood: FloatArray, action: int, state: int, values: dict[int, float]
) -> None:
    likelihood[action, state] = 0.0
    for observation, probability in values.items():
        likelihood[action, state, observation] = probability


def _binary_inspection_model(
    *,
    name: str,
    accuracy: float,
    cost: float,
    prior_left: float,
    horizon: int,
    target_flip_probability: float,
    utility_scale: float,
    preference_temperature: float,
) -> POMDP:
    _require_probability(accuracy, "accuracy")
    _require_nonnegative(cost, "cost")
    _require_probability(prior_left, "prior_left")
    _require_probability(target_flip_probability, "target_flip_probability")
    _require_positive(utility_scale, "utility_scale")
    _require_positive(preference_temperature, "preference_temperature")
    if not isinstance(horizon, int) or horizon <= 0:
        raise ValueError("horizon must be a positive integer")

    states = ("target_left", "target_right", "won", "lost", "absorbed")
    actions = ("inspect", "repair_left", "repair_right")
    observations = ("clue_left", "clue_right", "win", "loss", "silence")
    transition = _terminalized_transition(len(actions), latent_count=2)
    won, lost = 2, 3
    flip = target_flip_probability
    transition[1, 0] = (0.0, 0.0, 1.0 - flip, flip, 0.0)
    transition[1, 1] = (0.0, 0.0, flip, 1.0 - flip, 0.0)
    transition[2, 0] = (0.0, 0.0, flip, 1.0 - flip, 0.0)
    transition[2, 1] = (0.0, 0.0, 1.0 - flip, flip, 0.0)
    likelihood = _default_likelihood(len(actions), len(states), len(observations), silence=4)
    _set_likelihood_row(likelihood, 0, 0, {0: accuracy, 1: 1.0 - accuracy})
    _set_likelihood_row(likelihood, 0, 1, {0: 1.0 - accuracy, 1: accuracy})
    for action in (1, 2):
        _set_likelihood_row(likelihood, action, won, {2: 1.0})
        _set_likelihood_row(likelihood, action, lost, {3: 1.0})
    return POMDP(
        name=name,
        states=states,
        actions=actions,
        observations=observations,
        transition=transition,
        likelihood=likelihood,
        utility=np.array((-cost, -cost, utility_scale, -utility_scale, 0.0)),
        initial_belief=np.array((prior_left, 1.0 - prior_left, 0.0, 0.0, 0.0)),
        terminal_states=np.array((False, False, True, True, True)),
        episode_horizon=horizon,
        planning_horizon=horizon,
        discount=1.0,
        preference_temperature=preference_temperature,
    )


def costly_inspection(
    accuracy: float,
    cost: float,
    prior_left: float = 0.5,
    horizon: int = 2,
    target_flip_probability: float = 0.0,
    utility_scale: float = 1.0,
    preference_temperature: float = 1.0,
) -> POMDP:
    """A binary fault task with a reusable costly inspection and irreversible repairs."""

    return _binary_inspection_model(
        name="costly_inspection",
        accuracy=accuracy,
        cost=cost,
        prior_left=prior_left,
        horizon=horizon,
        target_flip_probability=target_flip_probability,
        utility_scale=utility_scale,
        preference_temperature=preference_temperature,
    )


def proxy_information(
    cardinality: int,
    target_correlation: float = 0.0,
    cost: float = 0.05,
    target_accuracy: float = 0.85,
    preference_temperature: float = 1.0,
) -> POMDP:
    """A proxy whose entropy need not be useful for the binary repair decision."""

    if not isinstance(cardinality, int) or cardinality <= 0 or cardinality % 2:
        raise ValueError("cardinality must be a positive even integer")
    _require_probability(target_correlation, "target_correlation")
    _require_nonnegative(cost, "cost")
    _require_probability(target_accuracy, "target_accuracy")
    _require_positive(preference_temperature, "preference_temperature")

    latent_count = 2 * cardinality
    states = tuple(
        f"target_{side}_proxy_{proxy}"
        for side in ("left", "right")
        for proxy in range(cardinality)
    ) + ("won", "lost", "absorbed")
    actions = ("inspect_proxy", "inspect_target", "repair_left", "repair_right")
    observations = (
        *(f"proxy_{proxy}" for proxy in range(cardinality)),
        "clue_left",
        "clue_right",
        "win",
        "loss",
        "silence",
    )
    transition = _terminalized_transition(len(actions), latent_count)
    won, lost = latent_count, latent_count + 1
    for proxy in range(cardinality):
        left, right = proxy, cardinality + proxy
        transition[2, left, won] = 1.0
        transition[2, left, :latent_count] = 0.0
        transition[2, right, lost] = 1.0
        transition[2, right, :latent_count] = 0.0
        transition[3, left, lost] = 1.0
        transition[3, left, :latent_count] = 0.0
        transition[3, right, won] = 1.0
        transition[3, right, :latent_count] = 0.0
    silence = cardinality + 4
    likelihood = _default_likelihood(len(actions), len(states), len(observations), silence)
    for proxy in range(cardinality):
        left, right = proxy, cardinality + proxy
        _set_likelihood_row(likelihood, 0, left, {proxy: 1.0})
        _set_likelihood_row(likelihood, 0, right, {proxy: 1.0})
        _set_likelihood_row(
            likelihood, 1, left,
            {cardinality: target_accuracy, cardinality + 1: 1.0 - target_accuracy},
        )
        _set_likelihood_row(
            likelihood, 1, right,
            {cardinality: 1.0 - target_accuracy, cardinality + 1: target_accuracy},
        )
    for action in (2, 3):
        _set_likelihood_row(likelihood, action, won, {cardinality + 2: 1.0})
        _set_likelihood_row(likelihood, action, lost, {cardinality + 3: 1.0})
    priors = np.empty(latent_count, dtype=np.float64)
    for proxy in range(cardinality):
        matching_left = proxy < cardinality // 2
        left_probability = (
            0.5 * (1.0 + target_correlation) / cardinality
            if matching_left
            else 0.5 * (1.0 - target_correlation) / cardinality
        )
        priors[proxy] = left_probability
        priors[cardinality + proxy] = 1.0 / cardinality - left_probability
    utility = np.zeros(len(observations), dtype=np.float64)
    utility[: cardinality + 2] = -cost
    utility[cardinality + 2], utility[cardinality + 3] = 1.0, -1.0
    return POMDP(
        name="proxy_information",
        states=states,
        actions=actions,
        observations=observations,
        transition=transition,
        likelihood=likelihood,
        utility=utility,
        initial_belief=np.concatenate((priors, (0.0, 0.0, 0.0))),
        terminal_states=np.array((False,) * latent_count + (True, True, True)),
        episode_horizon=2,
        planning_horizon=2,
        discount=1.0,
        preference_temperature=preference_temperature,
    )


def noisy_tv(
    cardinality: int, tv_cost: float, target_accuracy: float = 0.85, target_probe_cost: float = 0.05
) -> POMDP:
    """A high-entropy but target-independent broadcast signal."""

    if not isinstance(cardinality, int) or cardinality <= 0:
        raise ValueError("cardinality must be positive")
    _require_nonnegative(tv_cost, "tv_cost")
    _require_probability(target_accuracy, "target_accuracy")
    _require_nonnegative(target_probe_cost, "target_probe_cost")
    states = ("target_left", "target_right", "won", "lost", "absorbed")
    actions = ("watch_tv", "inspect_target", "repair_left", "repair_right")
    observations = (
        *(f"tv_{index}" for index in range(cardinality)),
        "clue_left", "clue_right", "win", "loss", "silence",
    )
    transition = _terminalized_transition(len(actions), latent_count=2)
    transition[2, 0] = (0.0, 0.0, 1.0, 0.0, 0.0)
    transition[2, 1] = (0.0, 0.0, 0.0, 1.0, 0.0)
    transition[3, 0] = (0.0, 0.0, 0.0, 1.0, 0.0)
    transition[3, 1] = (0.0, 0.0, 1.0, 0.0, 0.0)
    silence = cardinality + 4
    likelihood = _default_likelihood(len(actions), len(states), len(observations), silence)
    for state in (0, 1):
        _set_likelihood_row(likelihood, 0, state, {index: 1.0 / cardinality for index in range(cardinality)})
    _set_likelihood_row(likelihood, 1, 0, {cardinality: target_accuracy, cardinality + 1: 1.0 - target_accuracy})
    _set_likelihood_row(likelihood, 1, 1, {cardinality: 1.0 - target_accuracy, cardinality + 1: target_accuracy})
    for action in (2, 3):
        _set_likelihood_row(likelihood, action, 2, {cardinality + 2: 1.0})
        _set_likelihood_row(likelihood, action, 3, {cardinality + 3: 1.0})
    utility = np.zeros(len(observations), dtype=np.float64)
    utility[:cardinality] = -tv_cost
    utility[cardinality : cardinality + 2] = -target_probe_cost
    utility[cardinality + 2], utility[cardinality + 3] = 1.0, -1.0
    return POMDP(
        name="noisy_tv",
        states=states,
        actions=actions,
        observations=observations,
        transition=transition,
        likelihood=likelihood,
        utility=utility,
        initial_belief=np.array((0.5, 0.5, 0.0, 0.0, 0.0)),
        terminal_states=np.array((False, False, True, True, True)),
        episode_horizon=2,
        planning_horizon=2,
        discount=1.0,
        preference_temperature=1.0,
    )


def maintenance_inspection(
    inspection_cost_scale: float = 1.0,
    failure_loss_scale: float = 1.0,
    preference_temperature: float = 1.0,
) -> POMDP:
    """Stylized bearing/electrical fault maintenance with action-specific sensing costs."""

    _require_positive(inspection_cost_scale, "inspection_cost_scale")
    _require_positive(failure_loss_scale, "failure_loss_scale")
    _require_positive(preference_temperature, "preference_temperature")
    states = ("healthy", "bearing_fault", "electrical_fault", "won", "lost", "absorbed")
    actions = (
        "inspect_vibration", "inspect_electrical", "continue",
        "repair_bearing", "repair_electrical", "replace",
    )
    observations = (
        "vibration_clear", "vibration_alarm", "electrical_clear", "electrical_alarm",
        "continue_ok", "failure", "repair_correct", "repair_wrong", "replacement", "silence",
    )
    transition = _terminalized_transition(len(actions), latent_count=3)
    won, lost = 3, 4
    # Continuing through a fault causes failure; healthy equipment remains available.
    transition[2, 1] = (0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    transition[2, 2] = (0.0, 0.0, 0.0, 0.0, 1.0, 0.0)
    for action, correct_state in ((3, 1), (4, 2)):
        for state in range(3):
            transition[action, state] = 0.0
            transition[action, state, won if state == correct_state else lost] = 1.0
    for state in range(3):
        transition[5, state] = 0.0
        transition[5, state, won] = 1.0
    likelihood = _default_likelihood(len(actions), len(states), len(observations), silence=9)
    vibration = ((0.9, 0.1), (0.6, 0.4), (0.7, 0.3))
    electrical = ((0.95, 0.05), (0.85, 0.15), (0.1, 0.9))
    for state in range(3):
        _set_likelihood_row(likelihood, 0, state, {0: vibration[state][0], 1: vibration[state][1]})
        _set_likelihood_row(likelihood, 1, state, {2: electrical[state][0], 3: electrical[state][1]})
    _set_likelihood_row(likelihood, 2, 0, {4: 1.0})
    for state in (1, 2):
        _set_likelihood_row(likelihood, 2, lost, {5: 1.0})
    for action in (3, 4):
        _set_likelihood_row(likelihood, action, won, {6: 1.0})
        _set_likelihood_row(likelihood, action, lost, {7: 1.0})
    _set_likelihood_row(likelihood, 5, won, {8: 1.0})
    utility = np.zeros(len(observations), dtype=np.float64)
    utility[0:2] = -0.02 * inspection_cost_scale
    utility[2:4] = -0.3 * inspection_cost_scale
    utility[4] = -0.9
    utility[5] = -20.0 * failure_loss_scale
    utility[6], utility[7], utility[8] = -2.0, -8.0, -5.0
    return POMDP(
        name="maintenance_inspection",
        states=states,
        actions=actions,
        observations=observations,
        transition=transition,
        likelihood=likelihood,
        utility=utility,
        initial_belief=np.array((0.6, 0.25, 0.15, 0.0, 0.0, 0.0)),
        terminal_states=np.array((False, False, False, True, True, True)),
        episode_horizon=3,
        planning_horizon=3,
        discount=1.0,
        preference_temperature=preference_temperature,
    )


def tiger(listen_accuracy: float = 0.85, listen_cost: float = 1.0) -> POMDP:
    """Parameterized Tiger control, retained as a recognizable external benchmark."""

    _require_probability(listen_accuracy, "listen_accuracy")
    _require_nonnegative(listen_cost, "listen_cost")
    states = ("tiger_left", "tiger_right", "won", "lost", "absorbed")
    actions = ("listen", "open_left", "open_right")
    observations = ("hear_left", "hear_right", "treasure", "tiger", "silence")
    transition = _terminalized_transition(len(actions), latent_count=2)
    transition[1, 0] = (0.0, 0.0, 0.0, 1.0, 0.0)
    transition[1, 1] = (0.0, 0.0, 1.0, 0.0, 0.0)
    transition[2, 0] = (0.0, 0.0, 1.0, 0.0, 0.0)
    transition[2, 1] = (0.0, 0.0, 0.0, 1.0, 0.0)
    likelihood = _default_likelihood(len(actions), len(states), len(observations), silence=4)
    _set_likelihood_row(likelihood, 0, 0, {0: listen_accuracy, 1: 1.0 - listen_accuracy})
    _set_likelihood_row(likelihood, 0, 1, {0: 1.0 - listen_accuracy, 1: listen_accuracy})
    for action in (1, 2):
        _set_likelihood_row(likelihood, action, 2, {2: 1.0})
        _set_likelihood_row(likelihood, action, 3, {3: 1.0})
    return POMDP(
        name="tiger",
        states=states,
        actions=actions,
        observations=observations,
        transition=transition,
        likelihood=likelihood,
        utility=np.array((-listen_cost, -listen_cost, 10.0, -100.0, 0.0)),
        initial_belief=np.array((0.5, 0.5, 0.0, 0.0, 0.0)),
        terminal_states=np.array((False, False, True, True, True)),
        episode_horizon=3,
        planning_horizon=3,
        discount=1.0,
        preference_temperature=1.0,
    )
