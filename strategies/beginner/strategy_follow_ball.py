from core.strategy_base import StrategyBase

class StrategyFollowBall(StrategyBase):
    """
    Estrategia Simple: Seguir la Pelota.
    Todos los robots intentan ir directamente hacia la posición de la pelota.
    Es ideal para entender cómo calcular ángulos y velocidades básicas.
    """
    KP = 16.0
    BASE_SPEED = 28.0
    MAX_SPEED = 80.0
    STOP_DISTANCE = 0.05

    def _clip(self, value, low, high):
        return max(low, min(high, value))

    def calculate_commands(self, env):
        commands = []
        ball = self.get_ball_position(env)
        
        # Iteramos sobre los 3 robots (asumiendo 3v3)
        for robot_id in range(3):
            robot = self.get_robot_position(env, robot_id)
            if not robot: continue

            # 1. Calculamos el ángulo hacia la pelota
            angle = self.angle_to(robot, ball)
            dist = self.distance(robot, ball)

            if dist < self.STOP_DISTANCE:
                v_left = 0.0
                v_right = 0.0
            else:
                # Control diferencial simple: avanzar y corregir giro por error angular.
                v_left = self.BASE_SPEED - angle * self.KP
                v_right = self.BASE_SPEED + angle * self.KP

            v_left = self._clip(v_left, -self.MAX_SPEED, self.MAX_SPEED)
            v_right = self._clip(v_right, -self.MAX_SPEED, self.MAX_SPEED)

            commands.append(self.create_move_command(robot_id, v_left, v_right))
        
        return commands
