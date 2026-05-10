from core.strategy_base import StrategyBase


class StrategySimple(StrategyBase):
        """Estrategia de ejemplo simple.

        Comportamiento:
        - Para los 3 robots (ids 0,1,2) calcula velocidades de las ruedas
            para mover cada robot hacia el centro del campo (0,0).

        Notas:
        - Usa un control proporcional muy simple basado en el "ángulo" hacia
            el objetivo para ajustar las velocidades izquierda/derecha.
        - Los parámetros `BASE_SPEED`, `KP` y `MAX_SPEED` controlan el
            comportamiento básico del controlador.
        """

        # Velocidad base aplicada a ambas ruedas (mm/s o la unidad usada por el sistema)
        BASE_SPEED = 20.0
        # Ganancia proporcional para convertir el error de orientación en diferencia
        # de velocidad entre ruedas (cuanto mayor, más fuerte la corrección)
        KP = 14.0
        # Límite absoluto para las velocidades de las ruedas
        MAX_SPEED = 70.0

        class _Point:
                """Estructura ligera para guardar coordenadas x,y."""

                def __init__(self, x, y):
                        self.x = x
                        self.y = y

        def _clip(self, value, low, high):
                """Recorta `value` al rango [low, high].

                Se usa para asegurar que las velocidades no excedan `MAX_SPEED`.
                """
                return max(low, min(high, value))

        def calculate_commands(self, env):
                """Construye y devuelve la lista de comandos de movimiento.

                Parámetros:
                - env: objeto con el estado del entorno (posiciones, sensores, etc.)

                Flujo:
                1. Crea el punto objetivo `center` en (0,0).
                2. Para cada robot (0..2):
                     - obtiene su posición con `get_robot_position`.
                     - si no está disponible, lo omite.
                     - calcula el `angle` entre la orientación/posición del robot
                         y el centro con `angle_to` (se asume método de la base).
                     - ajusta las velocidades de las ruedas: la diferencia entre
                         izquierda/derecha es proporcional a `angle * KP`.
                     - recorta las velocidades con `_clip` y añade el comando
                         generado por `create_move_command`.
                """
                commands = []
                center = self._Point(0.0, 0.0)

                # Iteramos sobre los tres robots predefinidos
                for robot_id in range(3):
                        # Obtiene la posición/estado del robot desde el entorno
                        robot = self.get_robot_position(env, robot_id)
                        if not robot:
                                # Si no hay datos del robot (p. ej. fuera de visión), lo saltamos
                                continue

                        # `angle` representa el error angular hacia el objetivo.
                        # Dependiendo de la implementación de `angle_to`, puede ser
                        # un valor negativo/positivo indicando hacia dónde girar.
                        angle = self.angle_to(robot, center)

                        # Ajuste diferencial sencillo: restamos/añadimos una proporción
                        # del error al `BASE_SPEED` para cada rueda.
                        v_left = self.BASE_SPEED - angle * self.KP
                        v_right = self.BASE_SPEED + angle * self.KP

                        # Evitamos exceder los límites de velocidad
                        v_left = self._clip(v_left, -self.MAX_SPEED, self.MAX_SPEED)
                        v_right = self._clip(v_right, -self.MAX_SPEED, self.MAX_SPEED)

                        # `create_move_command` forma el comando concreto esperado por
                        # el runner/ejecutor (definido en StrategyBase).
                        commands.append(self.create_move_command(robot_id, v_left, v_right))

                return commands
