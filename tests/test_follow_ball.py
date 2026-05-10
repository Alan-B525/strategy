import unittest

from strategies.beginner.strategy_follow_ball import StrategyFollowBall
from tests.fixtures.mock_environment import build_environment


class TestStrategyFollowBall(unittest.TestCase):
    def test_generates_three_commands(self):
        env = build_environment(team_yellow=True)
        strategy = StrategyFollowBall(team_yellow=True)

        commands = strategy.calculate_commands(env)

        self.assertEqual(3, len(commands))
        self.assertEqual({0, 1, 2}, {cmd.id for cmd in commands})

    def test_speeds_are_clipped(self):
        env = build_environment(team_yellow=True)
        # Forzamos orientacion opuesta para elevar error angular.
        for robot in env.frame.robots_yellow:
            robot.orientation = 3.14159

        strategy = StrategyFollowBall(team_yellow=True)
        commands = strategy.calculate_commands(env)

        for cmd in commands:
            self.assertLessEqual(abs(cmd.wheel_left), strategy.MAX_SPEED)
            self.assertLessEqual(abs(cmd.wheel_right), strategy.MAX_SPEED)


if __name__ == "__main__":
    unittest.main()
