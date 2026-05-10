import math
from core.strategy_base import StrategyBase

class StrategyRoles(StrategyBase):
    """
    Estrategia de Roles: Portero, Atacante y Apoyo.
    Esta estrategia demuestra cómo asignar diferentes comportamientos según el ID del robot.
    """
    def calculate_commands(self, env):
        commands = []
        ball = self.get_ball_position(env)
        
        # Robot 0: Portero
        commands.append(self.goalie_logic(env, 0, ball))
        
        # Robot 1: Atacante (Sigue la pelota)
        commands.append(self.attacker_logic(env, 1, ball))
        
        # Robot 2: Apoyo (Se posiciona a media cancha)
        commands.append(self.support_logic(env, 2, ball))
        
        return [c for c in commands if c is not None]

    def goalie_logic(self, env, robot_id, ball):
        robot = self.get_robot_position(env, robot_id)
        if not robot: return None

        # El portero se mueve solo en el eje Y (vertical) dentro de su área
        target_x = -0.7 if self.team_yellow else 0.7 # Depende del lado del campo
        target_y = max(min(ball.y, 0.2), -0.2) # Limitamos su movimiento al ancho de la portería
        
        # Usamos un punto virtual para que el robot intente llegar
        class Point: pass
        target = Point(); target.x = target_x; target.y = target_y
        
        angle = self.angle_to(robot, target)
        dist = self.distance(robot, target)
        
        v_base = 30.0 if dist > 0.05 else 0.0
        kp = 20.0
        return self.create_move_command(robot_id, v_base - angle*kp, v_base + angle*kp)

    def attacker_logic(self, env, robot_id, ball):
        robot = self.get_robot_position(env, robot_id)
        if not robot: return None

        angle = self.angle_to(robot, ball)
        # El atacante va más rápido
        v_base = 40.0
        kp = 15.0
        return self.create_move_command(robot_id, v_base - angle*kp, v_base + angle*kp)

    def support_logic(self, env, robot_id, ball):
        robot = self.get_robot_position(env, robot_id)
        if not robot: return None

        # Se queda cerca del centro esperando rebotes
        target_x = 0.0
        target_y = ball.y * 0.5
        
        class Point: pass
        target = Point(); target.x = target_x; target.y = target_y
        
        angle = self.angle_to(robot, target)
        dist = self.distance(robot, target)
        
        v_base = 25.0 if dist > 0.1 else 0.0
        kp = 15.0
        return self.create_move_command(robot_id, v_base - angle*kp, v_base + angle*kp)
