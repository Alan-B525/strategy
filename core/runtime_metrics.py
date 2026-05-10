import json
import time


class RuntimeMetrics:
    """Recolecta métricas simples del ciclo de control para observabilidad y benchmark."""

    def __init__(self):
        self.start_ts = time.time()
        self.last_tick_ts = self.start_ts
        self.last_report_ts = self.start_ts

        self.loop_iterations = 0
        self.vision_packets = 0
        self.command_packets = 0
        self.commanded_robots = 0
        self.saturated_wheels = 0
        self.parse_errors = 0
        self.no_vision_warnings = 0

    def tick_loop(self):
        self.loop_iterations += 1
        self.last_tick_ts = time.time()

    def on_vision_packet(self):
        self.vision_packets += 1

    def on_command_packet(self, robot_commands):
        self.command_packets += 1
        self.commanded_robots += len(robot_commands)
        for cmd in robot_commands:
            if abs(cmd.wheel_left) >= 90.0 or abs(cmd.wheel_right) >= 90.0:
                self.saturated_wheels += 1

    def on_parse_error(self):
        self.parse_errors += 1

    def on_no_vision_warning(self):
        self.no_vision_warnings += 1

    def _elapsed(self):
        return max(1e-6, time.time() - self.start_ts)

    def snapshot(self):
        elapsed = self._elapsed()
        return {
            "uptime_s": round(elapsed, 3),
            "loop_iterations": self.loop_iterations,
            "loop_hz": round(self.loop_iterations / elapsed, 2),
            "vision_packets": self.vision_packets,
            "vision_hz": round(self.vision_packets / elapsed, 2),
            "command_packets": self.command_packets,
            "commands_hz": round(self.command_packets / elapsed, 2),
            "commanded_robots": self.commanded_robots,
            "avg_robots_per_packet": round(self.commanded_robots / max(1, self.command_packets), 2),
            "saturated_wheels": self.saturated_wheels,
            "parse_errors": self.parse_errors,
            "no_vision_warnings": self.no_vision_warnings,
        }

    def should_report(self, interval_s):
        now = time.time()
        if (now - self.last_report_ts) >= interval_s:
            self.last_report_ts = now
            return True
        return False

    def format_human(self):
        snap = self.snapshot()
        return (
            "[METRICS] "
            f"up={snap['uptime_s']:.1f}s "
            f"loop={snap['loop_hz']:.1f}Hz "
            f"vision={snap['vision_hz']:.1f}Hz "
            f"cmd={snap['commands_hz']:.1f}Hz "
            f"robots/cmd={snap['avg_robots_per_packet']:.2f} "
            f"sat={snap['saturated_wheels']} "
            f"err={snap['parse_errors']}"
        )

    def append_jsonl(self, file_path, extra_fields=None):
        payload = self.snapshot()
        if extra_fields:
            payload.update(extra_fields)
        payload["ts"] = time.time()

        with open(file_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=True) + "\n")