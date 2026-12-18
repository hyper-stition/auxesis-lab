"""Command-line entry point for the versioned exact EFE benchmark."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .analysis import build_findings, write_findings
from .evaluate import run_benchmark, write_machine_results
from .report import generate_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the exact EFE POMDP benchmark")
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run", help="evaluate and write all benchmark artifacts")
    run_parser.add_argument("--output", type=Path, required=True, metavar="PATH")
    arguments = parser.parse_args(argv)
    if arguments.command != "run":
        parser.error("unknown command")
    output = arguments.output.expanduser().resolve()
    try:
        results = run_benchmark()
        findings = build_findings(results)
        policy_json, policy_csv, action_json, action_csv, manifest = write_machine_results(results, output)
        findings_path = write_findings(findings, output)
        report_path, *_ = generate_report(results, findings, output)
        for obsolete in (
            "valuable_probe_phase.svg",
            "bayes_regret_beta.svg",
            "information_pathologies.svg",
        ):
            (output / obsolete).unlink(missing_ok=True)
    except Exception as error:
        parser.exit(1, f"efe-bench: {type(error).__name__}: {error}\n")

    manifest_data = results.manifest
    print(
        f"benchmark: {manifest_data['benchmark_version']} "
        f"({manifest_data['case_count']} cases, {manifest_data['policy_row_count']} policy rows, "
        f"{manifest_data['action_row_count']} action rows)"
    )
    print("useful-information: " + json.dumps(findings["useful_information"], sort_keys=True, separators=(",", ":")))
    print("irrelevant-information: " + json.dumps(findings["irrelevant_information"], sort_keys=True, separators=(",", ":")))
    print("maintenance: " + json.dumps(findings["maintenance"], sort_keys=True, separators=(",", ":")))
    print(f"report: {report_path}")
    print(f"policy-json: {policy_json}")
    print(f"policy-csv: {policy_csv}")
    print(f"action-json: {action_json}")
    print(f"action-csv: {action_csv}")
    print(f"manifest: {manifest}")
    print(f"findings: {findings_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
