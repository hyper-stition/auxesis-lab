"""Deterministic descriptive analyses for the exact benchmark census."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path
from statistics import median
from typing import Iterable

from .evaluate import BenchmarkResults, _atomic_write


_EPSILON = 1e-10


def _mean(values: Iterable[float]) -> float:
    values = tuple(values)
    return sum(values) / len(values) if values else 0.0


def _planner_delta_summary(rows: list[dict[str, object]], preference: dict[str, dict[str, object]]) -> dict[str, object]:
    deltas: list[float] = []
    agreement_count = positive_count = zero_count = negative_count = 0
    for row in rows:
        baseline = preference[str(row["case_id"])]
        delta = (float(row["expected_utility"]) - float(baseline["expected_utility"])) / float(row["regret_scale"])
        deltas.append(delta)
        agreement_count += row["root_action"] == baseline["root_action"]
        if delta > _EPSILON:
            positive_count += 1
        elif delta < -_EPSILON:
            negative_count += 1
        else:
            zero_count += 1
    return {
        "agreement_count": agreement_count,
        "agreement_rate": agreement_count / len(rows) if rows else 0.0,
        "positive_count": positive_count,
        "zero_count": zero_count,
        "negative_count": negative_count,
        "min": min(deltas, default=0.0),
        "median": median(deltas) if deltas else 0.0,
        "mean": _mean(deltas),
        "max": max(deltas, default=0.0),
    }


def _family_summaries(policy_rows: tuple[dict[str, object], ...]) -> dict[str, object]:
    grouped: dict[str, dict[str, list[dict[str, object]]]] = defaultdict(lambda: defaultdict(list))
    preference: dict[str, dict[str, object]] = {}
    for row in policy_rows:
        grouped[str(row["family"])][str(row["planner"])].append(row)
        if row["planner"] == "preference_only":
            preference[str(row["case_id"])] = row
    result: dict[str, object] = {}
    for family, planners in grouped.items():
        summaries: dict[str, object] = {}
        for label, rows in planners.items():
            summaries[label] = {
                "case_count": len(rows),
                "mean_expected_utility": _mean(float(row["expected_utility"]) for row in rows),
                "mean_bayes_regret": _mean(float(row["bayes_regret"]) for row in rows),
                "max_bayes_regret": max(float(row["bayes_regret"]) for row in rows),
                "mean_normalized_bayes_regret": _mean(float(row["normalized_bayes_regret"]) for row in rows),
                "max_normalized_bayes_regret": max(float(row["normalized_bayes_regret"]) for row in rows),
                "acquisition_agreement_rate": _mean(
                    float(row["root_action"] == row["bayes_root_action"]) for row in rows
                ),
                "mean_utility_delta_vs_preference": _mean(
                    (float(row["expected_utility"]) - float(preference[str(row["case_id"])]["expected_utility"]))
                    / float(row["regret_scale"])
                    for row in rows
                ),
            }
        result[family] = summaries
    return result


def _information_groups(policy_rows: tuple[dict[str, object], ...]) -> tuple[dict[str, object], dict[str, object]]:
    preference = {
        str(row["case_id"]): row for row in policy_rows if row["planner"] == "preference_only"
    }
    by_planner: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in policy_rows:
        by_planner[str(row["planner"])].append(row)

    def describe(rows: list[dict[str, object]], *, useful: bool) -> dict[str, object]:
        selected = [
            row for row in rows
            if (float(row["optimal_sensing_advantage"]) > _EPSILON) == useful
        ]
        planners = {
            label: _planner_delta_summary(
                [row for row in planner_rows if (float(row["optimal_sensing_advantage"]) > _EPSILON) == useful],
                preference,
            )
            for label, planner_rows in by_planner.items()
        }
        return selected, planners

    useful_rows, useful_planners = describe(list(policy_rows), useful=True)
    irrelevant_rows, irrelevant_planners = describe(list(policy_rows), useful=False)
    unique_useful = {str(row["case_id"]) for row in useful_rows}
    unique_irrelevant = {str(row["case_id"]) for row in irrelevant_rows}
    useful = {"case_count": len(unique_useful), "planners": useful_planners}
    irrelevant = {
        "case_count": len(unique_irrelevant),
        "planners": irrelevant_planners,
        "over_acquisition_rate": _mean(
            float(row["root_action_role"] == "sensing")
            for row in irrelevant_rows
        ),
        "mean_normalized_regret": _mean(float(row["normalized_bayes_regret"]) for row in irrelevant_rows),
        "max_normalized_regret": max(
            (float(row["normalized_bayes_regret"]) for row in irrelevant_rows), default=0.0
        ),
        "proxy_identity": {},
    }
    return useful, irrelevant


def _proxy_and_terminal(action_rows: tuple[dict[str, object], ...]) -> tuple[dict[str, object], dict[str, object]]:
    proxy_rows = [
        row for row in action_rows
        if row["family"] == "proxy_relevance"
        and row["action_name"] == "inspect_proxy"
        and float(dict(row["parameters"])["target_correlation"]) == 0.0
    ]
    proxy_identity = {
        "case_count": len(proxy_rows),
        "max_information_gain_error_from_log_cardinality": max(
            (
                abs(float(row["information_gain"]) - __import__("math").log(int(dict(row["parameters"])["cardinality"])))
                for row in proxy_rows
            ),
            default=0.0,
        ),
        "max_evsi_absolute_error": max((abs(float(row["evsi"])) for row in proxy_rows), default=0.0),
    }
    terminal_information = {
        "action_count": sum(
            float(row["information_gain"]) > _EPSILON and abs(float(row["evsi"])) <= _EPSILON
            for row in action_rows
            if row["action_name"].startswith(("repair_", "open_"))
        )
    }
    return proxy_identity, terminal_information


def _calibration(policy_rows: tuple[dict[str, object], ...]) -> dict[str, object]:
    groups: dict[str, list[dict[str, object]]] = defaultdict(list)
    for row in policy_rows:
        if row["planner"] != "efe_beta_1" or row["family"] != "utility_temperature":
            continue
        parameters = dict(row["parameters"])
        ratio = float(parameters["utility_scale"]) / float(parameters["preference_temperature"])
        groups[f"{ratio:.12g}"].append(row)
    group_rows: list[dict[str, object]] = []
    for ratio, rows in sorted(groups.items(), key=lambda item: float(item[0])):
        root_actions = sorted({str(row["root_action"]) for row in rows})
        group_rows.append({
            "ratio": ratio,
            "case_ids": sorted(str(row["case_id"]) for row in rows),
            "root_actions": root_actions,
            "violation": len(root_actions) > 1,
        })
    return {"groups": group_rows, "violation_count": sum(group["violation"] for group in group_rows)}


def _maintenance(policy_rows: tuple[dict[str, object], ...]) -> dict[str, object]:
    rows = [row for row in policy_rows if row["family"] == "maintenance"]
    cells: list[dict[str, object]] = []
    for row in rows:
        if row["planner"] != "efe_beta_1":
            continue
        parameters = dict(row["parameters"])
        cells.append({
            "inspection_cost_scale": parameters["inspection_cost_scale"],
            "failure_loss_scale": parameters["failure_loss_scale"],
            "efe_root_action": row["root_action"],
            "bayes_root_action": row["bayes_root_action"],
            "acquisition_class": row["acquisition_class"],
            "bayes_regret": row["bayes_regret"],
            "normalized_bayes_regret": row["normalized_bayes_regret"],
        })
    cells.sort(key=lambda cell: (float(cell["inspection_cost_scale"]), float(cell["failure_loss_scale"])))
    return {
        "cells": cells,
        "efe_action_agreement_count": sum(cell["efe_root_action"] == cell["bayes_root_action"] for cell in cells),
        "efe_mean_normalized_regret": _mean(float(cell["normalized_bayes_regret"]) for cell in cells),
        "efe_max_normalized_regret": max((float(cell["normalized_bayes_regret"]) for cell in cells), default=0.0),
    }


def _beta_sensitivity(policy_rows: tuple[dict[str, object], ...]) -> dict[str, object]:
    beta_labels = (("0", "preference_only"), ("0.25", "efe_beta_0.25"), ("0.5", "efe_beta_0.5"), ("1", "efe_beta_1"), ("2", "efe_beta_2"), ("4", "efe_beta_4"))
    families: dict[str, dict[str, float]] = {}
    for family in dict.fromkeys(str(row["family"]) for row in policy_rows):
        family_rows = [row for row in policy_rows if row["family"] == family]
        families[family] = {
            beta: _mean(float(row["normalized_bayes_regret"]) for row in family_rows if row["planner"] == label)
            for beta, label in beta_labels
        }
    return {
        "families": families,
        "macro": {
            beta: _mean(family[beta] for family in families.values())
            for beta, _ in beta_labels
        },
    }


def build_findings(results: BenchmarkResults) -> dict[str, object]:
    """Build all descriptive findings directly from canonical result rows."""

    useful, irrelevant = _information_groups(results.policy_rows)
    proxy_identity, terminal_information = _proxy_and_terminal(results.action_rows)
    irrelevant["proxy_identity"] = proxy_identity
    irrelevant["terminal_information"] = terminal_information
    return {
        "benchmark_version": results.manifest["benchmark_version"],
        "case_count": results.manifest["case_count"],
        "family_summaries": _family_summaries(results.policy_rows),
        "useful_information": useful,
        "irrelevant_information": irrelevant,
        "calibration": _calibration(results.policy_rows),
        "maintenance": _maintenance(results.policy_rows),
        "beta_sensitivity": _beta_sensitivity(results.policy_rows),
    }


def write_findings(findings: dict[str, object], output: Path) -> Path:
    path = output / "findings.json"
    _atomic_write(path, json.dumps(findings, indent=2, sort_keys=True, allow_nan=False) + "\n")
    return path
