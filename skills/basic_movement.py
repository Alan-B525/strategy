import math


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y


class SkillSet:
    """Primitivas reutilizables para tacticas VSSS."""

    def __init__(self, base_strategy):
        self.base = base_strategy

    def clip(self, value, low, high):
        return max(low, min(high, value))

    def drive_to_target(
        self,
        robot_id,
        robot,
        target,
        base_speed,
        kp,
        max_speed,
        stop_distance=0.03,
        rotate_threshold=1.7,
        rotate_speed=55.0,
    ):
        angle = self.base.angle_to(robot, target)
        dist = self.base.distance(robot, target)

        if dist < stop_distance:
            return self.base.create_move_command(robot_id, 0.0, 0.0)

        if abs(angle) > rotate_threshold:
            spin = rotate_speed if angle > 0 else -rotate_speed
            left, right = -spin, spin
        else:
            gain = 1.0 if dist > 0.2 else (0.35 + 3.0 * dist)
            v = base_speed * self.clip(gain, 0.20, 1.0)
            left = v - angle * kp
            right = v + angle * kp

        left = self.clip(left, -max_speed, max_speed)
        right = self.clip(right, -max_speed, max_speed)
        return self.base.create_move_command(robot_id, left, right)

    def predict_ball(self, ball, dt, half_length, half_width):
        px = self.clip(ball.x + ball.vx * dt, -half_length, half_length)
        py = self.clip(ball.y + ball.vy * dt, -half_width, half_width)
        return Point(px, py)

    def point_behind_ball_towards_goal(self, ball_point, goal_point, offset=0.08):
        vx = goal_point.x - ball_point.x
        vy = goal_point.y - ball_point.y
        norm = math.hypot(vx, vy)
        if norm < 1e-6:
            return Point(ball_point.x, ball_point.y)
        ux, uy = vx / norm, vy / norm
        return Point(ball_point.x - ux * offset, ball_point.y - uy * offset)

    def block_line_point(self, source, target, t):
        """Punto interpolado en la linea source->target para bloqueo de pase."""
        return Point(source.x * (1.0 - t) + target.x * t, source.y * (1.0 - t) + target.y * t)