"""Command line interface for pomo-cli."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .storage import DEFAULT_STATS_FILE, add_record, load_records, summarize
from .timer import FOCUS, Phase, build_plan, format_seconds, run_plan


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pomo",
        description="A tiny Pomodoro timer for your terminal.",
    )
    parser.add_argument(
        "--stats-file",
        type=Path,
        default=DEFAULT_STATS_FILE,
        help="where focus statistics are stored (default: ~/.pomo_stats.json)",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    start = sub.add_parser("start", help="start a focus session")
    start.add_argument("--focus", type=float, default=25, help="focus length in minutes (default: 25)")
    start.add_argument("--short-break", type=float, default=5, help="short break in minutes (default: 5)")
    start.add_argument("--long-break", type=float, default=15, help="long break in minutes (default: 15)")
    start.add_argument("--cycles", type=int, default=4, help="focus sessions before a long break (default: 4)")
    start.add_argument("--rounds", type=int, default=1, help="how many cycles to run (default: 1)")

    stats = sub.add_parser("stats", help="show focus statistics")
    stats.add_argument("--json", action="store_true", dest="as_json", help="print raw JSON")
    return parser


def _print_start(index: int, phase: Phase) -> None:
    print(f"\n[{index}] {phase.label} - {format_seconds(phase.seconds)}")
    sys.stdout.flush()


def _print_end(index: int, phase: Phase) -> None:
    print(f"[{index}] {phase.label} finished.")


def cmd_start(args: argparse.Namespace) -> int:
    try:
        plan = build_plan(
            focus=args.focus,
            short_break=args.short_break,
            long_break=args.long_break,
            cycles=args.cycles,
            rounds=args.rounds,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    def record_on_end(index: int, phase: Phase) -> None:
        _print_end(index, phase)
        if phase.kind == FOCUS:
            add_record(phase.minutes, path=args.stats_file)
            print(f"Recorded {phase.minutes:g} focus minute(s).")

    print(f"Starting {len(plan)} phase(s). Press Ctrl+C to stop.")
    try:
        run_plan(plan, on_phase_start=_print_start, on_phase_end=record_on_end)
    except KeyboardInterrupt:
        print("\nStopped early; unfinished focus time was not recorded.")
        return 130

    print("\nAll done. Nice work!")
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    summary = summarize(load_records(args.stats_file))
    if args.as_json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Today: {summary['today_sessions']} session(s), {summary['today_minutes']} minute(s)")
        print(f"Total: {summary['total_sessions']} session(s), {summary['total_minutes']} minute(s)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "start":
        return cmd_start(args)
    if args.command == "stats":
        return cmd_stats(args)
    parser.print_help()
    return 2