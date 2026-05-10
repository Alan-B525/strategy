import math
from core.strategy_base import StrategyBase


class StrategyProTactical(StrategyBase):
    """
    Estrategia demo inspirada en patrones competitivos:
    - Portero fijo (robot 0)
    - Atacante y soporte dinamicos (robots 1 y 2)
    - Prediccion de pelota, approach por detras y cobertura inteligente
    """

    MAX_SPEED = 92.0
    ROTATE_SPEED = 52.0
    GOALIE_BASE = 34.0
    ATTACK_BASE = 52.0
    SUPPORT_BASE = 44.0

    KP_GOALIE = 18.0
    KP_ATTACK = 15.0
    KP_SUPPORT = 14.0

    DANGER_X_MARGIN = 0.30
    SHOT_DISTANCE = 0.09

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

    def _goal_width_half(self, env):
        goal_width = getattr(env.field, "goal_width", 0.0)
        return (goal_width / 2.0) if goal_width > 0 else 0.24

    def _normalize_vector(self, x, y):
        norm = math.hypot(x, y)
        if norm < 1e-6:
            return 0.0, 0.0
        return x / norm, y / norm

    def _predict_ball(self, ball, dt, env):
        half_length = self._field_half_length(env)
        half_width = self._field_half_width(env)
        px = ball.x + ball.vx * dt
        py = ball.y + ball.vy * dt
        px = self._clip(px, -half_length, half_length)
        py = self._clip(py, -half_width, half_width)
        return self._Point(px, py)

    def _drive_to_target(self, robot_id, robot, target, base_speed, kp):
        angle = self.angle_to(robot, target)
        dist = self.distance(robot, target)

        if dist < 0.03:
            return self.create_move_command(robot_id, 0.0, 0.0)

        if abs(angle) > 1.65:
            spin = self.ROTATE_SPEED if angle > 0 else -self.ROTATE_SPEED
            left = -spin
            right = spin
        else:
            gain = 1.0 if dist > 0.2 else (0.35 + 3.0 * dist)
            v_base = base_speed * self._clip(gain, 0.25, 1.0)
            left = v_base - angle * kp
            right = v_base + angle * kp

        left = self._clip(left, -self.MAX_SPEED, self.MAX_SPEED)
        right = self._clip(right, -self.MAX_SPEED, self.MAX_SPEED)
        return self.create_move_command(robot_id, left, right)

    def _goalie_target(self, env, ball):
        half_length = self._field_half_length(env)
        goal_half = self._goal_width_half(env)

        own_goal_x = -half_length if self.team_yellow else half_length
        protect_x = own_goal_x + 0.10 if self.team_yellow else own_goal_x - 0.10

        target_y = self._clip(ball.y * 0.9, -goal_half, goal_half)
        return self._Point(protect_x, target_y)

    def _attack_target(self, env, predicted_ball):
        half_length = self._field_half_length(env)
        attack_goal_x = half_length if self.team_yellow else -half_length
        goal = self._Point(attack_goal_x, 0.0)

        vx = goal.x - predicted_ball.x
        vy = goal.y - predicted_ball.y
        ux, uy = self._normalize_vector(vx, vy)

        # Aproximacion por detras de la pelota para empujar al arco rival.
        return self._Point(predicted_ball.x - ux * 0.08, predicted_ball.y - uy * 0.08)

    def _support_target(self, env, predicted_ball):
        half_width = self._field_half_width(env)
        attack_dir = 1.0 if self.team_yellow else -1.0

        tx = predicted_ball.x - attack_dir * 0.18
        ty = predicted_ball.y * 0.6

        tx = self._clip(tx, -0.35, 0.35)
        ty = self._clip(ty, -half_width * 0.85, half_width * 0.85)
        return self._Point(tx, ty)

    def calculate_commands(self, env):
        ball = self.get_ball_position(env)
        if ball is None:
            return []

        predicted_ball = self._predict_ball(ball, 0.18, env)

        goalie_id = 0
        fielders = [1, 2]

        available = []
        for robot_id in [0, 1, 2]:
            robot = self.get_robot_position(env, robot_id)
            if robot is not None:
                available.append((robot_id, robot))

        if not available:
            return []

        commands = []

        goalie_robot = self.get_robot_position(env, goalie_id)
        if goalie_robot is not None:
            own_half_sign = 1.0 if self.team_yellow else -1.0
            defending_threat = (predicted_ball.x * own_half_sign) < -self.DANGER_X_MARGIN
            goalie_target = predicted_ball if defending_threat else self._goalie_target(env, predicted_ball)
            commands.append(
                self._drive_to_target(goalie_id, goalie_robot, goalie_target, self.GOALIE_BASE, self.KP_GOALIE)
            )

        field_candidates = []
        for robot_id in fielders:
            robot = self.get_robot_position(env, robot_id)
            if robot is None:
                continue
            field_candidates.append((self.distance(robot, predicted_ball), robot_id, robot))

        field_candidates.sort(key=lambda x: x[0])

        if len(field_candidates) >= 1:
            _, attacker_id, attacker = field_candidates[0]
            attack_target = self._attack_target(env, predicted_ball)

            if self.distance(attacker, predicted_ball) < self.SHOT_DISTANCE:
                half_length = self._field_half_length(env)
                shot_goal = self._Point(half_length if self.team_yellow else -half_length, 0.0)
                attack_target = shot_goal

            commands.append(
                self._drive_to_target(attacker_id, attacker, attack_target, self.ATTACK_BASE, self.KP_ATTACK)
            )

        if len(field_candidates) >= 2:
            _, support_id, support = field_candidates[1]
            support_target = self._support_target(env, predicted_ball)
            commands.append(
                self._drive_to_target(support_id, support, support_target, self.SUPPORT_BASE, self.KP_SUPPORT)
            )

        return commands
