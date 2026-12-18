"""Exact closed-loop evaluation and deterministic benchmark serialization."""

from __future__ import annotations

import csv
import json
import os
from dataclasses import dataclass
from io import StringIO
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np

from . import __version__
from .benchmark import BENCHMARK_VERSION, BenchmarkCase, benchmark_cases, benchmark_planners
from .inference import observation_distribution, predict, update_belief
from .metrics import ActionMetrics, action_metrics
from .planners import (
    BayesOptimalPlanner,
    EFEPlanner,
    MyopicExpectedUtilityPlanner,
    ObservationEntropyPlanner,
    Planner,
    PolicyScore,
    PreferenceOnlyPlanner,
)


POLICY_COLUMNS = (
    "benchmark_version", "case_id", "family", "parameters", "planner", "beta",
    "root_action", "root_action_role", "bayes_root_action", "acquisition_class",
    "expected_utility", "bayes_regret", "regret_scale", "normalized_bayes_regret",
    "success_probability", "expected_sensing_count", "expected_information_gain",
    "expected_evsi", "action_frequencies", "selected_policy", "policy_cross_entropy",
    "policy_epistemic_term", "policy_epistemic_term_name", "policy_objective",
    "optimal_sensing_advantage",
)
ACTION_COLUMNS = (
    "benchmark_version", "case_id", "family", "parameters", "action_name", "is_sensing",
    "expected_immediate_utility", "information_gain", "observation_entropy", "ambiguity",
    "cross_entropy", "efe", "evsi", "bayes_action_value", "optimal_sensing_advantage",
)


@dataclass(frozen=True, slots=True)
class EvaluationResult:
    expected_utility: float
    bayes_regret: float
    success_probability: float
    expected_sensing_count: float
    expected_information_gain: float
    expected_evsi: float
    root_action: str
    action_frequencies: dict[str, float]


@dataclass(frozen=True, slots=True)
class BenchmarkResults:
    policy_rows: tuple[dict[str, object], ...]
    action_rows: tuple[dict[str, object], ...]
    manifest: dict[str, object]


def _is_terminal(case: BenchmarkCase, belief: np.ndarray) -> bool:
    return bool(np.isclose(belief[case.model.terminal_states].sum(), 1.0, rtol=0.0, atol=1e-12))


def _nonnegative(value: float, name: str) -> float:
    if value < -1e-10:
        raise RuntimeError(f"{name} must be non-negative, got {value:.17g}")
    return 0.0 if value < 0.0 else value


def evaluate(
    case: BenchmarkCase, planner: Planner, bayes_utility: float | None = None
) -> EvaluationResult:
    """Enumerate all nonzero branches under repeated replanning for one case."""

    model = case.model
    bayes_planner = BayesOptimalPlanner()
    frequencies = {action: 0.0 for action in model.actions}

    def visit(
        belief: np.ndarray, depth: int, path_probability: float
    ) -> tuple[float, float, float, float, float]:
        if depth == model.episode_horizon or _is_terminal(case, belief):
            success = float(sum(belief[state] for state in case.success_states))
            return 0.0, success, 0.0, 0.0, 0.0
        remaining = model.episode_horizon - depth
        action = planner.select_action(model, belief, remaining)
        metrics = action_metrics(model, belief, action, remaining, bayes_planner)
        frequencies[model.actions[action]] += path_probability
        predicted = predict(model, belief, action)
        distribution = observation_distribution(model, predicted, action)
        utility = success = sensing_count = information_gain = evsi = 0.0
        for observation, probability in enumerate(distribution):
            if probability == 0.0:
                continue
            posterior = update_belief(model, predicted, action, observation)
            future = visit(posterior, depth + 1, path_probability * float(probability))
            utility += float(probability) * (
                model.discount**depth * float(model.utility[observation]) + future[0]
            )
            success += float(probability) * future[1]
            sensing_count += float(probability) * future[2]
            information_gain += float(probability) * future[3]
            evsi += float(probability) * future[4]
        if action in case.sensing_actions:
            sensing_count += 1.0
        return (
            utility,
            success,
            sensing_count,
            information_gain + metrics.information_gain,
            evsi + metrics.evsi,
        )

    expected_utility, success_probability, sensing_count, information_gain, evsi = visit(
        model.initial_belief, 0, 1.0
    )
    if bayes_utility is None:
        bayes_utility = bayes_planner.value(model, model.initial_belief, model.episode_horizon)
    return EvaluationResult(
        expected_utility=expected_utility,
        bayes_regret=_nonnegative(float(bayes_utility - expected_utility), "Bayes regret"),
        success_probability=success_probability,
        expected_sensing_count=sensing_count,
        expected_information_gain=information_gain,
        expected_evsi=evsi,
        root_action=model.actions[planner.select_action(model, model.initial_belief, model.episode_horizon)],
        action_frequencies=frequencies,
    )


def _beta(planner: Planner) -> float | None:
    if isinstance(planner, EFEPlanner) and not isinstance(
        planner, (PreferenceOnlyPlanner, ObservationEntropyPlanner)
    ):
        return planner.beta
    return None


def _planner_role(planner: Planner) -> str:
    if isinstance(planner, PreferenceOnlyPlanner):
        return "matched_preference_only"
    if isinstance(planner, ObservationEntropyPlanner):
        return "negative_control"
    if isinstance(planner, MyopicExpectedUtilityPlanner):
        return "myopic_utility"
    if isinstance(planner, BayesOptimalPlanner):
        return "bayes_optimal"
    return "canonical_efe"


def _policy_score(
    case: BenchmarkCase, planner: Planner
) -> tuple[list[str], PolicyScore, str]:
    model = case.model
    if isinstance(planner, EFEPlanner):
        selection = planner.select_policy(model, model.initial_belief, model.planning_horizon)
        return (
            [model.actions[action] for action in selection.effective_sequence],
            selection.score,
            "observation_entropy" if isinstance(planner, ObservationEntropyPlanner) else "information_gain",
        )
    action = planner.select_action(model, model.initial_belief, model.planning_horizon)
    metric = action_metrics(model, model.initial_belief, action, model.planning_horizon, BayesOptimalPlanner())
    score = PolicyScore(
        cross_entropy=metric.cross_entropy,
        epistemic_term=metric.information_gain,
        objective=metric.efe,
    )
    return [model.actions[action]], score, "information_gain"


def _regret_scale(case: BenchmarkCase) -> float:
    utility_range = float(np.max(case.model.utility) - np.min(case.model.utility))
    return utility_range * sum(
        case.model.discount**depth for depth in range(case.model.episode_horizon)
    )


def _root_metrics(case: BenchmarkCase, bayes_planner: BayesOptimalPlanner) -> tuple[tuple[ActionMetrics, ...], float]:
    model = case.model
    metrics = tuple(
        action_metrics(model, model.initial_belief, action, model.planning_horizon, bayes_planner)
        for action in range(len(model.actions))
    )
    sensing = max(metrics[action].bayes_action_value for action in case.sensing_actions)
    nonsensing = max(
        metric.bayes_action_value
        for action, metric in enumerate(metrics)
        if action not in case.sensing_actions
    )
    return metrics, sensing - nonsensing


def _action_rows(
    case: BenchmarkCase, metrics: tuple[ActionMetrics, ...], advantage: float
) -> tuple[dict[str, object], ...]:
    parameters = case.parameter_dict()
    return tuple(
        {
            "benchmark_version": BENCHMARK_VERSION,
            "case_id": case.case_id,
            "family": case.family,
            "parameters": parameters,
            "action_name": case.model.actions[action],
            "is_sensing": action in case.sensing_actions,
            "expected_immediate_utility": metric.expected_immediate_utility,
            "information_gain": metric.information_gain,
            "observation_entropy": metric.observation_entropy,
            "ambiguity": metric.ambiguity,
            "cross_entropy": metric.cross_entropy,
            "efe": metric.efe,
            "evsi": metric.evsi,
            "bayes_action_value": metric.bayes_action_value,
            "optimal_sensing_advantage": advantage,
        }
        for action, metric in enumerate(metrics)
    )


def _policy_row(
    case: BenchmarkCase,
    planner: Planner,
    result: EvaluationResult,
    bayes_root_action: str,
    advantage: float,
) -> dict[str, object]:
    selected_policy, score, term_name = _policy_score(case, planner)
    root_action = case.model.actions.index(result.root_action)
    regret_scale = _regret_scale(case)
    return {
        "benchmark_version": BENCHMARK_VERSION,
        "case_id": case.case_id,
        "family": case.family,
        "parameters": case.parameter_dict(),
        "planner": planner.label,
        "beta": _beta(planner),
        "root_action": result.root_action,
        "root_action_role": "sensing" if root_action in case.sensing_actions else "non_sensing",
        "bayes_root_action": bayes_root_action,
        "acquisition_class": "useful" if advantage > 1e-10 else "irrelevant",
        "expected_utility": result.expected_utility,
        "bayes_regret": result.bayes_regret,
        "regret_scale": regret_scale,
        "normalized_bayes_regret": result.bayes_regret / regret_scale,
        "success_probability": result.success_probability,
        "expected_sensing_count": result.expected_sensing_count,
        "expected_information_gain": result.expected_information_gain,
        "expected_evsi": result.expected_evsi,
        "action_frequencies": dict(sorted(result.action_frequencies.items())),
        "selected_policy": selected_policy,
        "policy_cross_entropy": score.cross_entropy,
        "policy_epistemic_term": score.epistemic_term,
        "policy_epistemic_term_name": term_name,
        "policy_objective": score.objective,
        "optimal_sensing_advantage": advantage,
    }


def _manifest(cases: tuple[BenchmarkCase, ...], policy_rows: tuple[dict[str, object], ...], action_rows: tuple[dict[str, object], ...]) -> dict[str, object]:
    families: list[dict[str, object]] = []
    for family in dict.fromkeys(case.family for case in cases):
        members = [case for case in cases if case.family == family]
        parameter_grid = {key: sorted({value for case in members for candidate, value in case.parameters if candidate == key}) for key in dict.fromkeys(key for case in members for key, _ in case.parameters)}
        families.append({"family": family, "case_count": len(members), "parameter_grid": parameter_grid})
    return {
        "benchmark_version": BENCHMARK_VERSION,
        "package_version": __version__,
        "case_count": len(cases),
        "policy_row_count": len(policy_rows),
        "action_row_count": len(action_rows),
        "planner_roster": [
            {"label": planner.label, "beta": _beta(planner), "role": _planner_role(planner)}
            for planner in benchmark_planners()
        ],
        "families": families,
        "policy_columns": list(POLICY_COLUMNS),
        "action_columns": list(ACTION_COLUMNS),
    }


def run_benchmark() -> BenchmarkResults:
    """Evaluate all benchmark cases and planners with deterministic row order."""

    cases = benchmark_cases()
    planners = benchmark_planners()
    policy_rows: list[dict[str, object]] = []
    action_rows: list[dict[str, object]] = []
    for case in cases:
        bayes_planner = BayesOptimalPlanner()
        root_metrics, advantage = _root_metrics(case, bayes_planner)
        action_rows.extend(_action_rows(case, root_metrics, advantage))
        bayes = evaluate(case, bayes_planner)
        for planner in planners:
            result = bayes if isinstance(planner, BayesOptimalPlanner) else evaluate(
                case, planner, bayes.expected_utility
            )
            policy_rows.append(
                _policy_row(case, planner, result, bayes.root_action, advantage)
            )
    policy_tuple = tuple(policy_rows)
    action_tuple = tuple(action_rows)
    return BenchmarkResults(policy_tuple, action_tuple, _manifest(cases, policy_tuple, action_tuple))


def _atomic_write(path: Path, content: str) -> None:
    with NamedTemporaryFile("w", encoding="utf-8", newline="", dir=path.parent, delete=False) as temporary:
        temporary.write(content)
        temporary_path = Path(temporary.name)
    os.replace(temporary_path, path)


def _write_table(path: Path, rows: tuple[dict[str, object], ...], columns: tuple[str, ...]) -> None:
    buffer = StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        csv_row = dict(row)
        for key in ("parameters", "action_frequencies", "selected_policy"):
            if key in csv_row:
                csv_row[key] = json.dumps(csv_row[key], sort_keys=True, separators=(",", ":"), allow_nan=False)
        if "beta" in csv_row:
            csv_row["beta"] = "" if csv_row["beta"] is None else csv_row["beta"]
        for key, value in csv_row.items():
            if isinstance(value, bool):
                csv_row[key] = str(value).lower()
        writer.writerow(csv_row)
    _atomic_write(path, buffer.getvalue())


def write_machine_results(results: BenchmarkResults, output: Path) -> tuple[Path, Path, Path, Path, Path]:
    """Atomically replace all machine-readable benchmark artifacts."""

    output.mkdir(parents=True, exist_ok=True)
    policy_json = output / "results.json"
    policy_csv = output / "results.csv"
    action_json = output / "action_metrics.json"
    action_csv = output / "action_metrics.csv"
    manifest = output / "benchmark_manifest.json"
    _atomic_write(policy_json, json.dumps(results.policy_rows, indent=2, sort_keys=True, allow_nan=False) + "\n")
    _write_table(policy_csv, results.policy_rows, POLICY_COLUMNS)
    _atomic_write(action_json, json.dumps(results.action_rows, indent=2, sort_keys=True, allow_nan=False) + "\n")
    _write_table(action_csv, results.action_rows, ACTION_COLUMNS)
    _atomic_write(manifest, json.dumps(results.manifest, indent=2, sort_keys=True, allow_nan=False) + "\n")
    return policy_json, policy_csv, action_json, action_csv, manifest
