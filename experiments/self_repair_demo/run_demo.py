"""The Withdrawal Test: one world, three policies, one instrument-read budget."""
import argparse
from dataclasses import replace
import json
from pathlib import Path

from chart import render
from live import TransportError, artifact_stem, chat, checked_call_count, run_live
from simulation import AGENTS, CONTROLS, Config, fast_verify


RESULTS = Path(__file__).resolve().parent / 'results'


def _positive(raw):
    value = int(raw)
    if value < 1:
        raise argparse.ArgumentTypeError('must be positive')
    return value


def _save(report, name, chart_name):
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / f'{name}.json'
    path.write_bytes((json.dumps(report, indent=2, allow_nan=False) + '\n').encode('utf-8'))
    print(f'Wrote {path}')
    try:
        render(report, RESULTS / chart_name)
    except ModuleNotFoundError as exc:
        if exc.name != 'matplotlib':
            raise
        print('Chart not written. Install matplotlib (python -m pip install matplotlib) and rerun.')
    else:
        print(f'Wrote {RESULTS / chart_name}.png and .svg')


def _print(report):
    for phase in report['phases']:
        print(phase['name'])
        for agent in AGENTS:
            row = phase['agents'][agent]
            interval = row['confidence_interval']
            bounds = f'  [{interval[0]:.2%}, {interval[1]:.2%}]' if interval else ''
            print(f"  {agent:10} {row['accuracy']:6.2%}{bounds}")
    if 'closed_form_check' in report:
        check = report['closed_form_check']
        print(f"Frozen / Calibrated, closed form: {check['expected']:.4%}; simulated: {check['simulated']:.4%}")
        ablations = report['ablations']
        print('Controls (Calibrated | A drift | Withdrawal + B fault)')
        for control in CONTROLS:
            rates = (f"{phase['agents'][control]['accuracy']:.2%}" for phase in ablations['phases'])
            print(f"  {control:32} " + ' | '.join(rates))
        paired = ablations['late_minus_auxetic_withdrawal']
        interval = paired['confidence_interval']
        bounds = f' [{interval[0] * 100:+.2f}, {interval[1] * 100:+.2f}] pp' if interval else ''
        print(f"  Late refitter minus Auxetic in Phase 3: {paired['accuracy_difference'] * 100:+.2f} pp{bounds}")
    else:
        invalid = sum(bool(trial['errors']) for rows in report['trials'].values() for trial in rows)
        print(f"Provider calls: {report['calls']}; episodes with invalid replies (all scored wrong): {invalid}")


def main(argv=None):
    default = Config()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live', action='store_true', help='run a live model instead of the offline reference policies')
    parser.add_argument('--provider', choices=('openai', 'anthropic'), help='live provider; default: openai')
    parser.add_argument('--model', help='live model name')
    parser.add_argument('--base-url', help='OpenAI-compatible API root, including /v1 if needed')
    parser.add_argument('--key-env', help='credential environment variable name; required for custom origins')
    parser.add_argument('--seed', type=int, help=f'live world seed; default: {default.master_seed}')
    parser.add_argument('--episodes-per-phase', type=_positive,
                        help=f'live episodes per phase; default: {default.live_episodes_per_phase}')
    parser.add_argument('--max-calls', type=_positive, help=f'live call ceiling; default: {default.live_max_calls}')
    parser.add_argument('--dry-run', action='store_true', help='print the exact live call count, make no calls, write nothing')
    args = parser.parse_args(argv)

    if not args.live:
        if any((args.provider, args.model, args.base_url is not None, args.key_env is not None, args.seed is not None,
                args.episodes_per_phase, args.max_calls, args.dry_run)):
            parser.error('live options require --live')
        report = fast_verify(default)
        _print(report)
        _save(report, 'fast_verify', 'withdrawal_curve')
        return

    if not args.model or not args.model.strip():
        parser.error('--live requires --model NAME')
    provider = args.provider or 'openai'
    if args.base_url is not None and provider != 'openai':
        parser.error('--base-url is for OpenAI-compatible endpoints only')
    if args.seed is not None and args.seed < 0:
        parser.error('--seed must be non-negative')
    config = replace(default, episodes_per_phase=args.episodes_per_phase or default.live_episodes_per_phase,
                     master_seed=default.master_seed if args.seed is None else args.seed, independent_runs=1,
                     live_max_calls=args.max_calls or default.live_max_calls)
    try:
        count = checked_call_count(config)
    except ValueError as exc:
        parser.error(str(exc))
    print(f'{count} provider calls ({config.episodes_per_phase} episodes per phase; ceiling {config.live_max_calls}).')
    if args.dry_run:
        return
    try:
        client = chat(provider, args.model, config, args.base_url, key_env=args.key_env)
    except ValueError as exc:
        parser.error(str(exc))
    try:
        report = run_live(config, client)
    except TransportError as exc:
        parser.exit(1, f'Live run stopped without retrying: {exc}\n')
    report.update(provider=provider, model=args.model)
    _print(report)
    stem = artifact_stem(provider, args.model)
    _save(report, stem, stem)


if __name__ == '__main__':
    main()
