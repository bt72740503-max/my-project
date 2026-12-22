import unittest

from pomo.timer import (
    FOCUS,
    LONG_BREAK,
    SHORT_BREAK,
    Phase,
    build_plan,
    format_seconds,
    run_plan,
)


class BuildPlanTests(unittest.TestCase):
    def test_default_plan_has_expected_order(self):
        plan = build_plan(cycles=2, rounds=1)
        self.assertEqual(
            [phase.kind for phase in plan],
            [FOCUS, SHORT_BREAK, FOCUS, LONG_BREAK],
        )

    def test_rounds_repeat_the_cycle(self):
        plan = build_plan(cycles=2, rounds=2)
        self.assertEqual(len(plan), 8)
        self.assertEqual(plan[0], plan[4])

    def test_durations_are_used(self):
        plan = build_plan(focus=10, short_break=2, long_break=8, cycles=1)
        self.assertEqual(plan[0].minutes, 10)
        self.assertEqual(plan[1].kind, LONG_BREAK)
        self.assertEqual(plan[1].minutes, 8)

    def test_invalid_values_are_rejected(self):
        with self.assertRaises(ValueError):
            build_plan(focus=0)
        with self.assertRaises(ValueError):
            build_plan(cycles=0)
        with self.assertRaises(ValueError):
            build_plan(rounds=0)


class RunPlanTests(unittest.TestCase):
    def test_run_plan_waits_for_each_phase(self):
        fake_now = [0.0]

        def fake_clock():
            return fake_now[0]

        def fake_sleep(seconds):
            fake_now[0] += seconds

        started = []
        ended = []
        plan = [Phase(FOCUS, 1), Phase(SHORT_BREAK, 0.5)]
        run_plan(
            plan,
            on_phase_start=lambda index, phase: started.append((index, phase.kind)),
            on_phase_end=lambda index, phase: ended.append((index, phase.kind)),
            sleep=fake_sleep,
            clock=fake_clock,
        )

        self.assertEqual(started, [(1, FOCUS), (2, SHORT_BREAK)])
        self.assertEqual(ended, [(1, FOCUS), (2, SHORT_BREAK)])
        self.assertAlmostEqual(fake_now[0], 90.0)


class FormatTests(unittest.TestCase):
    def test_format_seconds(self):
        self.assertEqual(format_seconds(0), "00:00")
        self.assertEqual(format_seconds(65), "01:05")
        self.assertEqual(format_seconds(1500), "25:00")


if __name__ == "__main__":
    unittest.main()