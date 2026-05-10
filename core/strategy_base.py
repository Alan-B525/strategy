import math
from core.protobuf import packet_pb2
from core.protobuf import command_pb2

class StrategyBase:
    """
    Clase base para crear estrategias. 
    Proporciona utilidades comunes y define la estructura que deben seguir las estrategias.
    """
    def __init__(self, team_yellow=True):
        self.team_yellow = team_yellow

    def calculate_commands(self, env):
        """
        Este método debe ser implementado por cada estrategia.
        Recibe el entorno (env) y devuelve una lista de comandos para los robots.
        """
        raise NotImplementedError("Debes implementar calculate_commands")

    def get_robot_position(self, env, robot_id):
        """Busca la posición de un robot específico en el entorno."""
        robots = env.frame.robots_yellow if self.team_yellow else env.frame.robots_blue
        for robot in robots:
            # En el protobuf de vision el campo es robot_id.
            if robot.robot_id == robot_id:
                return robot
        return None

    def get_ball_position(self, env):
        """Devuelve la posición de la pelota."""
        return env.frame.ball

    def distance(self, p1, p2):
        """Calcula la distancia euclidiana entre dos puntos."""
        return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

    def angle_to(self, from_robot, target_pos):
        """Calcula el ángulo hacia un objetivo relativo a la orientación del robot."""
        target_angle = math.atan2(target_pos.y - from_robot.y, target_pos.x - from_robot.x)
        diff = target_angle - from_robot.orientation
        
        # Normalizar el ángulo entre -pi y pi
        while diff > math.pi: diff -= 2 * math.pi
        while diff < -math.pi: diff += 2 * math.pi
        return diff

    def create_move_command(self, robot_id, v_left, v_right):
        """Crea un objeto de comando para un robot."""
        cmd = command_pb2.Command()
        cmd.id = robot_id
        cmd.yellowteam = self.team_yellow
        cmd.wheel_left = v_left
        cmd.wheel_right = v_right
        return cmd
