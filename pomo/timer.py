"""Core timer logic: build a Pomodoro plan and run its countdowns."""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Callable, Iterable

FOCUS = "focus"
SHORT_BREAK = "short_break"
LONG_BREAK = "long_break"

LABELS = {
    FOCUS: "Focus",
    SHORT_BREAK: "Short break",
    LONG_BREAK: "Long break",
}


@dataclass(frozen=True)
class Phase:
    """A single timed phase of the Pomodoro cycle."""

    kind: str
    minutes: float

    @property
    def seconds(self) -> float:
        return self.minutes * 60

    @property
    def label(self) -> str:
        return LABELS[self.kind]


def build_plan(
    focus: float = 25,
    short_break: float = 5,
    long_break: float = 15,
    cycles: int = 4,
    rounds: int = 1,
) -> list[Phase]:
    """Return the ordered list of phases for the requested schedule.

    A long break replaces the short break after every ``cycles`` focus
    sessions. ``rounds`` repeats the whole cycle that many times.
    """
    if focus <= 0 or short_break <= 0 or long_break <= 0:
        raise ValueError("durations must be positive")
    if cycles < 1 or rounds < 1:
        raise ValueError("cycles and rounds must be >= 1")

    plan: list[Phase] = []
    for _ in range(rounds):
        for cycle_index in range(1, cycles + 1):
            plan.append(Phase(FOCUS, focus))
            if cycle_index == cycles:
                plan.append(Phase(LONG_BREAK, long_break))
            else:
                plan.append(Phase(SHORT_BREAK, short_break))
    return plan


def run_plan(
    plan: Iterable[Phase],
    on_phase_start: Callable[[int, Phase], None] | None = None,
    on_phase_end: Callable[[int, Phase], None] | None = None,
    sleep: Callable[[float], None] = time.sleep,
    clock: Callable[[], float] = time.monotonic,
) -> None:
    """Run every phase in order, sleeping for its full duration.

    ``sleep`` and ``clock`` are injectable so the countdown loop can be
    tested without waiting in real time.
    """
    for index, phase in enumerate(plan, start=1):
        if on_phase_start is not None:
            on_phase_start(index, phase)

        deadline = clock() + phase.seconds
        while True:
            remaining = deadline - clock()
            if remaining <= 0:
                break
            sleep(min(remaining, 1.0))

        if on_phase_end is not None:
            on_phase_end(index, phase)


def format_seconds(seconds: float) -> str:
    """Format a duration as ``MM:SS``."""
    total = max(0, int(round(seconds)))
    minutes, secs = divmod(total, 60)
    return f"{minutes:02d}:{secs:02d}"