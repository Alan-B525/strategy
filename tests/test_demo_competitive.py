import unittest

from strategies.competitive.strategy_pro_tactical import StrategyProTactical
from strategies.competitive.strategy_press_counter import StrategyPressCounter
from tests.fixtures.mock_environment import build_environment


class TestDemoCompetitiveStrategies(unittest.TestCase):
    def test_pro_tactical_generates_valid_commands(self):
        env = build_environment(team_yellow=True)
        strategy = StrategyProTactical(team_yellow=True)

        commands = strategy.calculate_commands(env)

        self.assertTrue(1 <= len(commands) <= 3)
        for cmd in commands:
            self.assertIn(cmd.id, {0, 1, 2})
            self.assertLessEqual(abs(cmd.wheel_left), strategy.MAX_SPEED)
            self.assertLessEqual(abs(cmd.wheel_right), strategy.MAX_SPEED)

    def test_press_counter_generates_valid_commands(self):
        env = build_environment(team_yellow=False)
        strategy = StrategyPressCounter(team_yellow=False)

        commands = strategy.calculate_commands(env)

        self.assertTrue(1 <= len(commands) <= 3)
        for cmd in commands:
            self.assertIn(cmd.id, {0, 1, 2})
            self.assertLessEqual(abs(cmd.wheel_left), strategy.MAX_SPEED)
            self.assertLessEqual(abs(cmd.wheel_right), strategy.MAX_SPEED)


if __name__ == "__main__":
    unittest.main()
