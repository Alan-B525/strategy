from core.strategy_base import StrategyBase
from skills.basic_movement import SkillSet
from tactics.layered_tactics import TacticalPlanner


class StrategyLayeredCompetitive(StrategyBase):
    """
    Estrategia competitiva por capas:
    State -> Roles -> Tactica -> Skills
    """

    MAX_SPEED = 92.0

    GOALIE_BASE = 34.0
    ATTACK_BASE = 52.0
    SUPPORT_BASE = 44.0

    KP_GOALIE = 18.0
    KP_ATTACK = 15.0
    KP_SUPPORT = 14.0

    SHOT_DISTANCE = 0.09
    DANGER_X_MARGIN = 0.20

    def __init__(self, team_yellow=True):
        super().__init__(team_yellow=team_yellow)
        self.skills = SkillSet(self)
        self.tactics = TacticalPlanner(self, self.skills)

    def field_half_length(self, env):
        length = getattr(env.field, "length", 0.0)
        return (length / 2.0) if length > 0 else 0.75

    def field_half_width(self, env):
        width = getattr(env.field, "width", 0.0)
        return (width / 2.0) if width > 0 else 0.65

    def goal_width_half(self, env):
        goal_width = getattr(env.field, "goal_width", 0.0)
        return (goal_width / 2.0) if goal_width > 0 else 0.24

    def game_state(self, predicted_ball):
        attack_dir = 1.0 if self.team_yellow else -1.0
        own_half_value = predicted_ball.x * attack_dir
        return "defending" if own_half_value < -self.DANGER_X_MARGIN else "attacking"

    def calculate_commands(self, env):
        ball = self.get_ball_position(env)
        if ball is None:
            return []

        half_length = self.field_half_length(env)
        half_width = self.field_half_width(env)
        predicted_ball = self.skills.predict_ball(ball, 0.18, half_length, half_width)
        state = self.game_state(predicted_ball)

        commands = []

        goalie_cmd = self.tactics.goalie_tactic(env, 0, predicted_ball)
        if goalie_cmd is not None:
            commands.append(goalie_cmd)

        candidates = self.tactics.assign_field_roles(env, predicted_ball, [1, 2])
        if not candidates:
            return commands

        _, attacker_id, _ = candidates[0]
        attacker_cmd = self.tactics.attack_tactic(env, attacker_id, predicted_ball)
        if attacker_cmd is not None:
            commands.append(attacker_cmd)

        if len(candidates) >= 2:
            _, support_id, _ = candidates[1]
            if state == "defending":
                support_cmd = self.tactics.pressure_block_tactic(env, support_id, predicted_ball)
            else:
                support_cmd = self.tactics.support_tactic(env, support_id, predicted_ball)
            if support_cmd is not None:
                commands.append(support_cmd)

        return commands