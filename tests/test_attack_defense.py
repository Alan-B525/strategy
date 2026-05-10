import unittest

from strategies.intermediate.strategy_attack_defense import StrategyAttackDefense
from tests.fixtures.mock_environment import build_environment


class TestStrategyAttackDefense(unittest.TestCase):
    def test_generates_commands_for_all_robots(self):
        env = build_environment(team_yellow=True)
        strategy = StrategyAttackDefense(team_yellow=True)

        commands = strategy.calculate_commands(env)

        self.assertEqual(3, len(commands))
        self.assertEqual({0, 1, 2}, {cmd.id for cmd in commands})

    def test_speeds_are_clipped(self):
        env = build_environment(team_yellow=False)
        strategy = StrategyAttackDefense(team_yellow=False)

        commands = strategy.calculate_commands(env)

        for cmd in commands:
            self.assertLessEqual(abs(cmd.wheel_left), strategy.MAX_SPEED)
            self.assertLessEqual(abs(cmd.wheel_right), strategy.MAX_SPEED)


if __name__ == "__main__":
    unittest.main()
