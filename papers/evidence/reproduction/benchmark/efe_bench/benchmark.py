"""Versioned, validated benchmark registry and planner roster."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .model import POMDP
from .planners import (
    BayesOptimalPlanner,
    EFEPlanner,
    MyopicExpectedUtilityPlanner,
    ObservationEntropyPlanner,
    Planner,
    PreferenceOnlyPlanner,
)
from .scenarios import (
    costly_inspection,
    maintenance_inspection,
    noisy_tv,
    proxy_information,
    tiger,
)


BENCHMARK_VERSION = "2.0.0"


@dataclass(frozen=True, slots=True)
class BenchmarkCase:
    """A reproducible scenario plus annotations used by all result tables."""

    case_id: str
    family: str
    model: POMDP
    parameters: tuple[tuple[str, float | int], ...]
    sensing_actions: tuple[int, ...]
    success_states: tuple[int, ...]

    def parameter_dict(self) -> dict[str, float | int]:
        return dict(self.parameters)


def validate_benchmark(cases: Iterable[BenchmarkCase]) -> tuple[BenchmarkCase, ...]:
    """Reject duplicate IDs and invalid/empty action and success annotations."""

    validated = tuple(cases)
    case_ids: set[str] = set()
    for case in validated:
        if not case.case_id or case.case_id in case_ids:
            raise ValueError(f"duplicate or empty case_id: {case.case_id!r}")
        case_ids.add(case.case_id)
        for name, annotations, bound in (
            ("sensing_actions", case.sensing_actions, len(case.model.actions)),
            ("success_states", case.success_states, len(case.model.states)),
        ):
            if not annotations:
                raise ValueError(f"{case.case_id}: {name} must not be empty")
            if len(set(annotations)) != len(annotations):
                raise ValueError(f"{case.case_id}: {name} must not contain duplicates")
            if any(not isinstance(index, int) or not 0 <= index < bound for index in annotations):
                raise ValueError(f"{case.case_id}: {name} contains an out-of-range index")
    return validated


def _case(
    family: str,
    ordinal: int,
    model: POMDP,
    parameters: dict[str, float | int],
    sensing_actions: tuple[int, ...],
) -> BenchmarkCase:
    return BenchmarkCase(
        case_id=f"{family}-{ordinal:03d}",
        family=family,
        model=model,
        parameters=tuple(sorted(parameters.items())),
        sensing_actions=sensing_actions,
        success_states=(model.states.index("won"),),
    )


def benchmark_cases() -> tuple[BenchmarkCase, ...]:
    """Return the 297 fixed cases in stable family and parameter order."""

    cases: list[BenchmarkCase] = []

    def add(
        family: str,
        model: POMDP,
        parameters: dict[str, float | int],
        sensing_actions: tuple[int, ...],
    ) -> None:
        cases.append(_case(family, sum(case.family == family for case in cases), model, parameters, sensing_actions))

    accuracies = (0.55, 0.65, 0.75, 0.85, 0.95, 1.0)
    costs = (0.0, 0.05, 0.1, 0.2, 0.4, 0.6)
    for accuracy in accuracies:
        for cost in costs:
            parameters = {
                "accuracy": accuracy, "cost": cost, "prior_left": 0.5, "horizon": 2,
                "target_flip_probability": 0.0, "utility_scale": 1.0, "preference_temperature": 1.0,
            }
            add("cost_accuracy", costly_inspection(**parameters), parameters, (0,))

    for prior_left in (0.1, 0.25, 0.5, 0.75, 0.9):
        for accuracy in (0.65, 0.85, 0.95):
            for cost in (0.01, 0.05, 0.2):
                parameters = {
                    "accuracy": accuracy, "cost": cost, "prior_left": prior_left, "horizon": 2,
                    "target_flip_probability": 0.0, "utility_scale": 1.0, "preference_temperature": 1.0,
                }
                add("prior_asymmetry", costly_inspection(**parameters), parameters, (0,))

    for horizon in (1, 2, 3, 4):
        for accuracy in (0.65, 0.85, 0.95):
            for cost in (0.01, 0.05, 0.2):
                parameters = {
                    "accuracy": accuracy, "cost": cost, "prior_left": 0.5, "horizon": horizon,
                    "target_flip_probability": 0.0, "utility_scale": 1.0, "preference_temperature": 1.0,
                }
                add("planning_horizon", costly_inspection(**parameters), parameters, (0,))

    for target_flip_probability in (0.0, 0.05, 0.15, 0.3, 0.5):
        for accuracy in (0.65, 0.85, 0.95):
            for cost in (0.01, 0.05, 0.2):
                parameters = {
                    "accuracy": accuracy, "cost": cost, "prior_left": 0.5, "horizon": 2,
                    "target_flip_probability": target_flip_probability, "utility_scale": 1.0,
                    "preference_temperature": 1.0,
                }
                add("dynamic_target", costly_inspection(**parameters), parameters, (0,))

    for cardinality in (2, 4, 8, 16):
        for target_correlation in (0.0, 0.25, 0.5, 0.75, 1.0):
            for cost in (0.01, 0.05, 0.2):
                parameters = {
                    "cardinality": cardinality, "target_correlation": target_correlation, "cost": cost,
                    "target_accuracy": 0.85, "preference_temperature": 1.0,
                }
                add("proxy_relevance", proxy_information(**parameters), parameters, (0, 1))

    for cardinality in (2, 4, 8, 32):
        for tv_cost in (0.01, 0.05):
            parameters = {
                "cardinality": cardinality, "tv_cost": tv_cost, "target_accuracy": 0.85,
                "target_probe_cost": 0.05,
            }
            add("noisy_tv", noisy_tv(**parameters), parameters, (0, 1))
    # The seven reliability controls complete the fixed 297-case census while
    # retaining the same independent-TV mechanism and explicit arguments.
    for cardinality, tv_cost in ((2, 0.01), (2, 0.05), (4, 0.01), (4, 0.05), (8, 0.01), (8, 0.05), (32, 0.01)):
        parameters = {
            "cardinality": cardinality, "tv_cost": tv_cost, "target_accuracy": 0.65,
            "target_probe_cost": 0.05,
        }
        add("noisy_tv", noisy_tv(**parameters), parameters, (0, 1))

    for utility_scale in (0.25, 0.5, 1.0, 2.0, 4.0):
        for preference_temperature in (0.25, 0.5, 1.0, 2.0, 4.0):
            parameters = {
                "accuracy": 0.85, "cost": 0.05, "prior_left": 0.5, "horizon": 2,
                "target_flip_probability": 0.0, "utility_scale": utility_scale,
                "preference_temperature": preference_temperature,
            }
            add("utility_temperature", costly_inspection(**parameters), parameters, (0,))

    for inspection_cost_scale in (0.25, 0.5, 1.0, 2.0, 4.0):
        for failure_loss_scale in (0.25, 0.5, 1.0, 2.0, 4.0):
            parameters = {
                "inspection_cost_scale": inspection_cost_scale,
                "failure_loss_scale": failure_loss_scale,
                "preference_temperature": 1.0,
            }
            add("maintenance", maintenance_inspection(**parameters), parameters, (0, 1))

    fully_observed = {
        "accuracy": 0.85, "cost": 0.05, "prior_left": 1.0, "horizon": 2,
        "target_flip_probability": 0.0, "utility_scale": 1.0, "preference_temperature": 1.0,
    }
    add("fully_observed", costly_inspection(**fully_observed), fully_observed, (0,))

    for listen_accuracy in (0.7, 0.85, 0.95):
        for listen_cost in (0.5, 1.0, 2.0):
            parameters = {"listen_accuracy": listen_accuracy, "listen_cost": listen_cost}
            add("tiger", tiger(**parameters), parameters, (0,))

    validated = validate_benchmark(cases)
    if len(validated) != 297:
        raise RuntimeError(f"benchmark must contain 297 cases, got {len(validated)}")
    return validated


def benchmark_planners() -> tuple[Planner, ...]:
    """Return the canonical nine-planner roster without duplicate beta-zero EFE."""

    return (
        *(EFEPlanner(beta) for beta in (0.25, 0.5, 1.0, 2.0, 4.0)),
        PreferenceOnlyPlanner(),
        MyopicExpectedUtilityPlanner(),
        BayesOptimalPlanner(),
        ObservationEntropyPlanner(),
    )
