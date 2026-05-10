from core.strategy_base import StrategyBase


class StrategyAttackDefense(StrategyBase):
    """
    Estrategia de roles dinamicos.

    En cada frame se asignan los roles segun cercania a la pelota:
    - Atacante: robot mas cercano
    - Soporte: segundo mas cercano
    - Defensor: mas lejano, protege zona de porteria
    """

    ATTACK_BASE_SPEED = 42.0
    SUPPORT_BASE_SPEED = 30.0
    DEFEND_BASE_SPEED = 26.0
    KP_ATTACK = 14.0
    KP_SUPPORT = 15.0
    KP_DEFEND = 18.0
    MAX_SPEED = 85.0

    SUPPORT_X_OFFSET = 0.20
    DEFENSE_X_OFFSET = 0.15
    DEFENSE_Y_CLAMP = 0.28
    STOP_DISTANCE = 0.04

    class _Point:
        def __init__(self, x, y):
            self.x = x
            self.y = y

    def _clip(self, value, low, high):
        return max(low, min(high, value))

    def _field_half_length(self, env):
        # Si el simulador no informa longitud, usamos un valor conservador.
        length = getattr(env.field, "length", 0.0)
        return (length / 2.0) if length > 0 else 0.75

    def _command_to_target(self, robot_id, robot, target, base_speed, kp):
        angle = self.angle_to(robot, target)
        dist = self.distance(robot, target)

        if dist < self.STOP_DISTANCE:
            v_left, v_right = 0.0, 0.0
        else:
            v_left = base_speed - angle * kp
            v_right = base_speed + angle * kp

        v_left = self._clip(v_left, -self.MAX_SPEED, self.MAX_SPEED)
        v_right = self._clip(v_right, -self.MAX_SPEED, self.MAX_SPEED)
        return self.create_move_command(robot_id, v_left, v_right)

    def _build_support_target(self, ball):
        # El soporte se coloca detras de la pelota para sostener la jugada.
        if self.team_yellow:
            support_x = ball.x - self.SUPPORT_X_OFFSET
        else:
            support_x = ball.x + self.SUPPORT_X_OFFSET

        return self._Point(support_x, ball.y * 0.6)

    def _build_defense_target(self, env, ball):
        half_length = self._field_half_length(env)
        goal_x = -half_length if self.team_yellow else half_length

        defend_x = goal_x + self.DEFENSE_X_OFFSET if self.team_yellow else goal_x - self.DEFENSE_X_OFFSET
        defend_y = self._clip(ball.y, -self.DEFENSE_Y_CLAMP, self.DEFENSE_Y_CLAMP)

        return self._Point(defend_x, defend_y)

    def calculate_commands(self, env):
        robots_data = []
        ball = self.get_ball_position(env)

        for robot_id in range(3):
            robot = self.get_robot_position(env, robot_id)
            if not robot:
                continue
            robots_data.append((self.distance(robot, ball), robot_id, robot))

        if not robots_data:
            return []

        robots_data.sort(key=lambda item: item[0])

        commands = []

        # Atacante: robot mas cercano a la pelota.
        _, attacker_id, attacker_robot = robots_data[0]
        commands.append(
            self._command_to_target(
                attacker_id,
                attacker_robot,
                ball,
                self.ATTACK_BASE_SPEED,
                self.KP_ATTACK,
            )
        )

        if len(robots_data) >= 2:
            _, support_id, support_robot = robots_data[1]
            support_target = self._build_support_target(ball)
            commands.append(
                self._command_to_target(
                    support_id,
                    support_robot,
                    support_target,
                    self.SUPPORT_BASE_SPEED,
                    self.KP_SUPPORT,
                )
            )

        if len(robots_data) >= 3:
            _, defender_id, defender_robot = robots_data[2]
            defense_target = self._build_defense_target(env, ball)
            commands.append(
                self._command_to_target(
                    defender_id,
                    defender_robot,
                    defense_target,
                    self.DEFEND_BASE_SPEED,
                    self.KP_DEFEND,
                )
            )

        return commands
