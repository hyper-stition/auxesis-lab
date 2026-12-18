"""Deterministic paper-style report and figures from canonical benchmark artifacts."""

from __future__ import annotations

import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Any

import matplotlib
import matplotlib.pyplot as plt
import numpy as np

from .evaluate import BenchmarkResults, _atomic_write


matplotlib.rcParams["svg.hashsalt"] = "efe-benchmark-v2"


def _save_svg(figure: plt.Figure, path: Path) -> None:
    with NamedTemporaryFile("wb", suffix=".svg", dir=path.parent, delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        figure.savefig(temporary_path, format="svg", metadata={"Date": None})
        os.replace(temporary_path, path)
    finally:
        plt.close(figure)
        temporary_path.unlink(missing_ok=True)


def _parameters(row: dict[str, Any]) -> dict[str, Any]:
    return dict(row["parameters"])


def _rows(results: BenchmarkResults, *, planner: str | None = None, family: str | None = None) -> list[dict[str, Any]]:
    return [
        row for row in results.policy_rows
        if (planner is None or row["planner"] == planner)
        and (family is None or row["family"] == family)
    ]


def _information_vs_evsi(results: BenchmarkResults, path: Path) -> None:
    figure, axis = plt.subplots(figsize=(6.4, 4.2), constrained_layout=True)
    families = list(dict.fromkeys(str(row["family"]) for row in results.action_rows))
    for family in families:
        rows = [row for row in results.action_rows if row["family"] == family]
        axis.scatter(
            [float(row["information_gain"]) for row in rows],
            [float(row["evsi"]) for row in rows],
            s=12,
            alpha=0.65,
            label=family,
        )
    terminal = [
        row for row in results.action_rows
        if str(row["action_name"]).startswith(("repair_", "open_"))
        and float(row["information_gain"]) > 1e-10
        and abs(float(row["evsi"])) <= 1e-10
    ]
    if terminal:
        axis.scatter(
            [float(row["information_gain"]) for row in terminal],
            [float(row["evsi"]) for row in terminal],
            marker="x", c="black", s=20, label="terminal action",
        )
    axis.set(xlabel="Information gain (nats)", ylabel="EVSI (utility)", title="Information and downstream decision value")
    axis.legend(fontsize=6, ncol=2)
    _save_svg(figure, path)


def _acquisition_phase(results: BenchmarkResults, path: Path) -> None:
    figure, axes = plt.subplots(1, 2, figsize=(7.2, 3.2), constrained_layout=True)
    rows = _rows(results, planner="efe_beta_1", family="cost_accuracy")
    accuracies = sorted({float(_parameters(row)["accuracy"]) for row in rows})
    costs = sorted({float(_parameters(row)["cost"]) for row in rows})
    values = np.zeros((len(costs), len(accuracies)))
    for row in rows:
        parameters = _parameters(row)
        values[costs.index(float(parameters["cost"])) , accuracies.index(float(parameters["accuracy"]))] = row["root_action_role"] == "sensing"
    image = axes[0].imshow(values, vmin=0, vmax=1, aspect="auto", cmap="viridis")
    axes[0].set(title="Costly inspection", xlabel="accuracy", ylabel="inspection cost", xticks=range(len(accuracies)), xticklabels=accuracies, yticks=range(len(costs)), yticklabels=costs)
    figure.colorbar(image, ax=axes[0], ticks=(0, 1), label="EFE senses")
    rows = [
        row for row in _rows(results, planner="efe_beta_1", family="proxy_relevance")
        if float(_parameters(row)["cost"]) == 0.05
    ]
    cardinalities = sorted({int(_parameters(row)["cardinality"]) for row in rows})
    correlations = sorted({float(_parameters(row)["target_correlation"]) for row in rows})
    values = np.zeros((len(correlations), len(cardinalities)))
    for row in rows:
        parameters = _parameters(row)
        values[correlations.index(float(parameters["target_correlation"])) , cardinalities.index(int(parameters["cardinality"]))] = row["root_action_role"] == "sensing"
    image = axes[1].imshow(values, vmin=0, vmax=1, aspect="auto", cmap="viridis")
    axes[1].set(title="Proxy relevance (cost 0.05)", xlabel="proxy cardinality", ylabel="target correlation", xticks=range(len(cardinalities)), xticklabels=cardinalities, yticks=range(len(correlations)), yticklabels=correlations)
    figure.colorbar(image, ax=axes[1], ticks=(0, 1), label="EFE senses")
    _save_svg(figure, path)


def _family_regret(findings: dict[str, Any], path: Path) -> None:
    figure, axis = plt.subplots(figsize=(7.2, 3.5), constrained_layout=True)
    families = list(findings["family_summaries"])
    labels = ("efe_beta_1", "preference_only", "myopic_utility", "naive_entropy_bonus")
    positions = np.arange(len(families))
    width = 0.19
    for offset, label in enumerate(labels):
        values = [float(findings["family_summaries"][family][label]["mean_normalized_bayes_regret"]) for family in families]
        axis.bar(positions + (offset - 1.5) * width, values, width, label=label)
    axis.set(title="Family-balanced normalized Bayes regret", ylabel="mean normalized regret", xticks=positions, xticklabels=families)
    axis.tick_params(axis="x", rotation=50, labelsize=7)
    axis.legend(fontsize=7, ncol=2)
    _save_svg(figure, path)


def _beta_sensitivity(findings: dict[str, Any], path: Path) -> None:
    figure, axis = plt.subplots(figsize=(6.4, 3.8), constrained_layout=True)
    beta = ("0", "0.25", "0.5", "1", "2", "4")
    for family, values in findings["beta_sensitivity"]["families"].items():
        axis.plot(beta, [values[key] for key in beta], marker="o", linewidth=1, label=family)
    macro = findings["beta_sensitivity"]["macro"]
    axis.plot(beta, [macro[key] for key in beta], color="black", marker="o", linewidth=2.5, label="macro")
    axis.set(title="Beta sensitivity", xlabel="beta", ylabel="mean normalized Bayes regret")
    axis.legend(fontsize=6, ncol=2)
    _save_svg(figure, path)


def _scale_temperature(results: BenchmarkResults, path: Path) -> None:
    rows = _rows(results, planner="efe_beta_1", family="utility_temperature")
    scales = sorted({float(_parameters(row)["utility_scale"]) for row in rows})
    temperatures = sorted({float(_parameters(row)["preference_temperature"]) for row in rows})
    actions = sorted({str(row["root_action"]) for row in rows})
    action_values = np.zeros((len(temperatures), len(scales)))
    regret_values = np.zeros_like(action_values)
    for row in rows:
        parameters = _parameters(row)
        y, x = temperatures.index(float(parameters["preference_temperature"])), scales.index(float(parameters["utility_scale"]))
        action_values[y, x] = actions.index(str(row["root_action"]))
        regret_values[y, x] = float(row["normalized_bayes_regret"])
    figure, axes = plt.subplots(1, 2, figsize=(6.6, 3.0), constrained_layout=True)
    image = axes[0].imshow(action_values, aspect="auto", cmap="tab10")
    axes[0].set(title="EFE root action", xlabel="utility scale", ylabel="preference temperature", xticks=range(5), xticklabels=scales, yticks=range(5), yticklabels=temperatures)
    figure.colorbar(image, ax=axes[0], ticks=range(len(actions))).ax.set_yticklabels(actions)
    image = axes[1].imshow(regret_values, aspect="auto", cmap="magma")
    axes[1].set(title="Normalized Bayes regret", xlabel="utility scale", ylabel="preference temperature", xticks=range(5), xticklabels=scales, yticks=range(5), yticklabels=temperatures)
    figure.colorbar(image, ax=axes[1])
    _save_svg(figure, path)


def _maintenance_policy(findings: dict[str, Any], path: Path) -> None:
    cells = findings["maintenance"]["cells"]
    costs = sorted({float(cell["inspection_cost_scale"]) for cell in cells})
    losses = sorted({float(cell["failure_loss_scale"]) for cell in cells})
    actions = sorted({str(cell["efe_root_action"]) for cell in cells})
    action_values = np.zeros((len(losses), len(costs)))
    regret_values = np.zeros_like(action_values)
    for cell in cells:
        y, x = losses.index(float(cell["failure_loss_scale"])), costs.index(float(cell["inspection_cost_scale"]))
        action_values[y, x] = actions.index(str(cell["efe_root_action"]))
        regret_values[y, x] = float(cell["normalized_bayes_regret"])
    figure, axes = plt.subplots(1, 2, figsize=(6.6, 3.0), constrained_layout=True)
    image = axes[0].imshow(action_values, aspect="auto", cmap="tab10")
    axes[0].set(title="EFE maintenance action", xlabel="inspection cost scale", ylabel="failure loss scale", xticks=range(5), xticklabels=costs, yticks=range(5), yticklabels=losses)
    figure.colorbar(image, ax=axes[0], ticks=range(len(actions))).ax.set_yticklabels(actions)
    image = axes[1].imshow(regret_values, aspect="auto", cmap="magma")
    axes[1].set(title="Normalized Bayes regret", xlabel="inspection cost scale", ylabel="failure loss scale", xticks=range(5), xticklabels=costs, yticks=range(5), yticklabels=losses)
    figure.colorbar(image, ax=axes[1])
    _save_svg(figure, path)


def generate_report(results: BenchmarkResults, findings: dict[str, Any], output: Path) -> tuple[Path, ...]:
    """Write the report and six deterministic SVG figures from canonical artifacts."""

    output.mkdir(parents=True, exist_ok=True)
    figure_paths = (
        output / "information_vs_evsi.svg",
        output / "acquisition_phase.svg",
        output / "family_regret.svg",
        output / "beta_sensitivity.svg",
        output / "scale_temperature.svg",
        output / "maintenance_policy.svg",
    )
    _information_vs_evsi(results, figure_paths[0])
    _acquisition_phase(results, figure_paths[1])
    _family_regret(findings, figure_paths[2])
    _beta_sensitivity(findings, figure_paths[3])
    _scale_temperature(results, figure_paths[4])
    _maintenance_policy(findings, figure_paths[5])

    useful = findings["useful_information"]["case_count"]
    irrelevant = findings["irrelevant_information"]["case_count"]
    proxy = findings["irrelevant_information"]["proxy_identity"]
    maintenance = findings["maintenance"]
    report = f"""# Useful Information or Just Information? Expected Free Energy for Costly Active Sensing

## Abstract

This exact {findings['case_count']}-case finite-POMDP census compares canonical open-loop EFE with matched preference-only, myopic-utility, Bayes-optimal, and raw-entropy controls. Information gain and expected value of sample information (EVSI) are reported in different units: nats and utility, respectively.

## Applied question

When should an agent inspect equipment, request a diagnostic, or acquire a sensor reading before committing to irreversible maintenance? The benchmark represents those choices as explicit observation channels, costs, dynamics, and terminal feedback.

## EFE and decision value are different quantities

For softmax preferences, one-step EFE uses $G = \\text{{constant}} - E[u]/T - I(S;O)$. EVSI instead measures the discounted improvement in downstream Bayes-optimal expected utility after seeing an observation. The quantities therefore answer different questions and must not be subtracted or ratioed as though they shared units.

## Exact benchmark

The versioned census contains {findings['case_count']} cases, {len(results.policy_rows)} policy rows, and {len(results.action_rows)} action rows. Every trajectory is enumerated exactly; the report summarizes deterministic rows rather than Monte Carlo confidence intervals or p-values.

## When information helps

{useful} cases have positive optimal sensing advantage. Cost, reliability, priors, finite planning horizon, target dynamics, utility scaling, and preference temperature are varied independently so sensing can be useful for a later decision rather than merely uncertain.

## When information is merely informative

{irrelevant} cases have no positive optimal sensing advantage. In the independent-proxy check, the maximum error from $I(S;O)=\\log K$ is {proxy['max_information_gain_error_from_log_cardinality']:.3g} and the maximum absolute EVSI is {proxy['max_evsi_absolute_error']:.3g}. Thus $IG>0$ does not imply $EVSI>0$.

## Calibration and horizon

The scale/temperature grid tests the softmax ratio directly, while the horizon and dynamic-target families separate a reusable observation channel from information that becomes stale before repair.

## Predictive-maintenance case study

The maintenance grid has {len(maintenance['cells'])} cost/loss cells. Canonical EFE matches the Bayes root action in {maintenance['efe_action_agreement_count']} cells; its mean normalized Bayes regret is {maintenance['efe_mean_normalized_regret']:.3g}.

## Limitations

Utilities and maintenance parameters are normalized modeling choices, not empirical claims. Exact enumeration covers small finite POMDPs; larger deployments need approximation and separately validated utility elicitation.

## Reproducibility

Run `python -m efe_bench run --output PATH`. The command writes versioned policy/action tables, manifest, findings, report, and fixed-content SVGs atomically.

## References

- Da Costa et al. (2020), *Active inference on discrete state-spaces*, [Journal of Mathematical Psychology](https://doi.org/10.1016/j.jmp.2020.102447).
- Millidge et al. (2021), *Whence the expected free energy?*, [Neural Computation](https://doi.org/10.1162/neco_a_01354).
- Lindley (1956), *On a measure of the information provided by an experiment*, [Annals of Mathematical Statistics](https://doi.org/10.1214/aoms/1177728069).
- Chaloner and Verdinelli (1995), *Bayesian experimental design*, [Statistical Science](https://doi.org/10.1214/ss/1177009939).
- Smallwood and Sondik (1973), *The optimal control of partially observable Markov processes*, [Operations Research](https://doi.org/10.1287/opre.21.5.1071).
- Jardine et al. (2006), *Maintenance, replacement, and reliability*, [Journal of Quality in Maintenance Engineering](https://doi.org/10.1108/13552510610685044).
"""
    report_path = output / "report.md"
    _atomic_write(report_path, report)
    return (report_path, *figure_paths)
