import unittest

from strategies.competitive.strategy_layered_competitive import StrategyLayeredCompetitive
from tests.fixtures.mock_environment import build_environment


class TestStrategyLayeredCompetitive(unittest.TestCase):
    def test_generates_commands_and_limits_speed(self):
        env = build_environment(team_yellow=True)
        strategy = StrategyLayeredCompetitive(team_yellow=True)

        commands = strategy.calculate_commands(env)

        self.assertTrue(1 <= len(commands) <= 3)
        for cmd in commands:
            self.assertIn(cmd.id, {0, 1, 2})
            self.assertLessEqual(abs(cmd.wheel_left), strategy.MAX_SPEED)
            self.assertLessEqual(abs(cmd.wheel_right), strategy.MAX_SPEED)

    def test_defending_state_uses_blocking_support(self):
        env = build_environment(team_yellow=True)
        # Pelota en campo propio amarillo para forzar estado defensivo.
        env.frame.ball.x = -0.5
        env.frame.ball.y = 0.1

        strategy = StrategyLayeredCompetitive(team_yellow=True)
        commands = strategy.calculate_commands(env)

        self.assertTrue(any(cmd.id in {1, 2} for cmd in commands))


if __name__ == "__main__":
    unittest.main()