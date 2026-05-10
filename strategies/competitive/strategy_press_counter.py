import math
from core.strategy_base import StrategyBase


class StrategyPressCounter(StrategyBase):
    """
    Estrategia demo 2 para sparring competitivo.

    Comportamiento:
    - Presion alta cuando la pelota esta en campo rival
    - Bloque medio/bajo y contraataque cuando la pelota cae en campo propio
    - Interceptacion por prediccion de velocidad de pelota
    """

    MAX_SPEED = 94.0
    ROTATE_SPEED = 56.0

    PRESS_BASE = 50.0
    MARK_BASE = 43.0
    SWEEP_BASE = 39.0

    KP_PRESS = 16.0
    KP_MARK = 15.0
    KP_SWEEP = 17.0

    class _Point:
        def __init__(self, x, y):
            self.x = x
            self.y = y

    def _clip(self, value, low, high):
        return max(low, min(high, value))

    def _field_half_length(self, env):
        length = getattr(env.field, "length", 0.0)
        return (length / 2.0) if length > 0 else 0.75

    def _field_half_width(self, env):
        width = getattr(env.field, "width", 0.0)
        return (width / 2.0) if width > 0 else 0.65

    def _predict_ball(self, ball, dt, env):
        half_length = self._field_half_length(env)
        half_width = self._field_half_width(env)
        px = self._clip(ball.x + ball.vx * dt, -half_length, half_length)
        py = self._clip(ball.y + ball.vy * dt, -half_width, half_width)
        return self._Point(px, py)

    def _drive(self, robot_id, robot, target, base_speed, kp):
        angle = self.angle_to(robot, target)
        dist = self.distance(robot, target)

        if dist < 0.03:
            return self.create_move_command(robot_id, 0.0, 0.0)

        if abs(angle) > 1.70:
            spin = self.ROTATE_SPEED if angle > 0 else -self.ROTATE_SPEED
            left, right = -spin, spin
        else:
            gain = 1.0 if dist > 0.22 else (0.30 + 3.1 * dist)
            v = base_speed * self._clip(gain, 0.25, 1.0)
            left = v - angle * kp
            right = v + angle * kp

        left = self._clip(left, -self.MAX_SPEED, self.MAX_SPEED)
        right = self._clip(right, -self.MAX_SPEED, self.MAX_SPEED)
        return self.create_move_command(robot_id, left, right)

    def _distance(self, robot, point):
        return math.hypot(robot.x - point.x, robot.y - point.y)

    def calculate_commands(self, env):
        ball = self.get_ball_position(env)
        if ball is None:
            return []

        half_length = self._field_half_length(env)
        half_width = self._field_half_width(env)
        attack_dir = 1.0 if self.team_yellow else -1.0

        predicted = self._predict_ball(ball, 0.20, env)
        threat = (predicted.x * attack_dir) < -0.06

        robots = []
        for robot_id in range(3):
            robot = self.get_robot_position(env, robot_id)
            if robot is not None:
                robots.append((robot_id, robot))

        if not robots:
            return []

        ranked = sorted(robots, key=lambda it: self._distance(it[1], predicted))

        commands = []

        # 1) Presionador/interceptor
        press_id, press_robot = ranked[0]
        press_target = predicted
        if not threat:
            # Cuando atacamos, nos posicionamos apenas detras para finalizar mejor.
            press_target = self._Point(predicted.x - attack_dir * 0.06, predicted.y)
        commands.append(self._drive(press_id, press_robot, press_target, self.PRESS_BASE, self.KP_PRESS))

        # 2) Marcador de linea de pase (entre pelota y nuestro arco)
        if len(ranked) >= 2:
            mark_id, mark_robot = ranked[1]
            own_goal_x = -half_length if self.team_yellow else half_length
            mark_x = predicted.x * 0.65 + own_goal_x * 0.35
            mark_y = predicted.y * 0.80
            mark_x = self._clip(mark_x, -half_length * 0.75, half_length * 0.75)
            mark_y = self._clip(mark_y, -half_width * 0.90, half_width * 0.90)
            mark_target = self._Point(mark_x, mark_y)
            commands.append(self._drive(mark_id, mark_robot, mark_target, self.MARK_BASE, self.KP_MARK))

        # 3) Sweeper/ultimo hombre
        if len(ranked) >= 3:
            sweep_id, sweep_robot = ranked[2]
            own_goal_x = -half_length if self.team_yellow else half_length
            sweep_x = own_goal_x + 0.16 if self.team_yellow else own_goal_x - 0.16
            if not threat:
                sweep_x += attack_dir * 0.10
            sweep_y = self._clip(predicted.y * 0.55, -half_width * 0.70, half_width * 0.70)
            sweep_target = self._Point(sweep_x, sweep_y)
            commands.append(self._drive(sweep_id, sweep_robot, sweep_target, self.SWEEP_BASE, self.KP_SWEEP))

        return commands
