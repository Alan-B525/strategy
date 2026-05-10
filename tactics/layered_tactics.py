from skills.basic_movement import Point


class TacticalPlanner:
    """Define comportamientos tacticos sobre skills reutilizables."""

    def __init__(self, strategy, skills):
        self.strategy = strategy
        self.skills = skills

    def assign_field_roles(self, env, predicted_ball, robot_ids):
        available = []
        for robot_id in robot_ids:
            robot = self.strategy.get_robot_position(env, robot_id)
            if robot is None:
                continue
            d = self.strategy.distance(robot, predicted_ball)
            available.append((d, robot_id, robot))
        available.sort(key=lambda it: it[0])
        return available

    def goalie_tactic(self, env, robot_id, predicted_ball):
        robot = self.strategy.get_robot_position(env, robot_id)
        if robot is None:
            return None

        half_length = self.strategy.field_half_length(env)
        goal_half = self.strategy.goal_width_half(env)
        own_goal_x = -half_length if self.strategy.team_yellow else half_length
        guard_x = own_goal_x + 0.10 if self.strategy.team_yellow else own_goal_x - 0.10

        target_y = self.skills.clip(predicted_ball.y * 0.9, -goal_half, goal_half)
        target = Point(guard_x, target_y)

        return self.skills.drive_to_target(
            robot_id,
            robot,
            target,
            base_speed=self.strategy.GOALIE_BASE,
            kp=self.strategy.KP_GOALIE,
            max_speed=self.strategy.MAX_SPEED,
        )

    def attack_tactic(self, env, robot_id, predicted_ball):
        robot = self.strategy.get_robot_position(env, robot_id)
        if robot is None:
            return None

        half_length = self.strategy.field_half_length(env)
        attack_goal = Point(half_length if self.strategy.team_yellow else -half_length, 0.0)
        target = self.skills.point_behind_ball_towards_goal(predicted_ball, attack_goal, offset=0.08)

        if self.strategy.distance(robot, predicted_ball) < self.strategy.SHOT_DISTANCE:
            target = attack_goal

        return self.skills.drive_to_target(
            robot_id,
            robot,
            target,
            base_speed=self.strategy.ATTACK_BASE,
            kp=self.strategy.KP_ATTACK,
            max_speed=self.strategy.MAX_SPEED,
        )

    def support_tactic(self, env, robot_id, predicted_ball):
        robot = self.strategy.get_robot_position(env, robot_id)
        if robot is None:
            return None

        half_width = self.strategy.field_half_width(env)
        attack_dir = 1.0 if self.strategy.team_yellow else -1.0
        tx = predicted_ball.x - attack_dir * 0.18
        ty = predicted_ball.y * 0.6
        target = Point(
            self.skills.clip(tx, -0.35, 0.35),
            self.skills.clip(ty, -half_width * 0.85, half_width * 0.85),
        )

        return self.skills.drive_to_target(
            robot_id,
            robot,
            target,
            base_speed=self.strategy.SUPPORT_BASE,
            kp=self.strategy.KP_SUPPORT,
            max_speed=self.strategy.MAX_SPEED,
        )

    def pressure_block_tactic(self, env, robot_id, predicted_ball):
        """Variante de presion: se coloca en linea de pase pelota->arco propio."""
        robot = self.strategy.get_robot_position(env, robot_id)
        if robot is None:
            return None

        half_length = self.strategy.field_half_length(env)
        own_goal = Point(-half_length if self.strategy.team_yellow else half_length, 0.0)
        block_target = self.skills.block_line_point(predicted_ball, own_goal, t=0.35)

        return self.skills.drive_to_target(
            robot_id,
            robot,
            block_target,
            base_speed=self.strategy.SUPPORT_BASE,
            kp=self.strategy.KP_SUPPORT,
            max_speed=self.strategy.MAX_SPEED,
        )