import os
import tempfile
import unittest

from core.runtime_metrics import RuntimeMetrics


class DummyCmd:
    def __init__(self, left, right):
        self.wheel_left = left
        self.wheel_right = right


class TestRuntimeMetrics(unittest.TestCase):
    def test_snapshot_contains_expected_fields(self):
        metrics = RuntimeMetrics()
        metrics.tick_loop()
        metrics.on_vision_packet()
        metrics.on_command_packet([DummyCmd(10.0, 10.0)])

        snap = metrics.snapshot()

        self.assertIn("uptime_s", snap)
        self.assertIn("loop_hz", snap)
        self.assertIn("vision_packets", snap)
        self.assertIn("command_packets", snap)
        self.assertEqual(1, snap["vision_packets"])
        self.assertEqual(1, snap["command_packets"])
        self.assertEqual(1, snap["commanded_robots"])

    def test_saturated_wheels_count(self):
        metrics = RuntimeMetrics()
        metrics.on_command_packet([
            DummyCmd(91.0, 30.0),
            DummyCmd(30.0, -95.0),
            DummyCmd(80.0, 80.0),
        ])

        snap = metrics.snapshot()
        self.assertEqual(2, snap["saturated_wheels"])

    def test_append_jsonl_writes_line(self):
        metrics = RuntimeMetrics()
        metrics.tick_loop()

        with tempfile.TemporaryDirectory() as tmp:
            output = os.path.join(tmp, "metrics.jsonl")
            metrics.append_jsonl(output, extra_fields={"event": "test"})

            with open(output, "r", encoding="utf-8") as f:
                lines = f.readlines()

        self.assertEqual(1, len(lines))
        self.assertIn('"event": "test"', lines[0])


if __name__ == "__main__":
    unittest.main()