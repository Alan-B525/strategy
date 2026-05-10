# 02 - Estrategias

## Base Comun (`StrategyBase`)

Todas las estrategias heredan de `StrategyBase` y usan:

- `get_robot_position(env, robot_id)`
- `get_ball_position(env)`
- `distance(p1, p2)`
- `angle_to(robot, target)`
- `create_move_command(robot_id, v_left, v_right)`

## Follow Ball (`StrategyFollowBall`)

Objetivo: los 3 robots persiguen la pelota.

Caracteristicas:

- Usa el error angular real para girar.
- Aplica saturacion de velocidades.
- Se detiene cuando el robot esta muy cerca de la pelota.

## Roles (`StrategyRoles`)

Objetivo: asignacion fija por ID.

- Robot 0: portero
- Robot 1: atacante
- Robot 2: apoyo

Es util para explicar responsabilidades estaticas.

## Attack-Defense (`StrategyAttackDefense`)

Objetivo: asignacion dinamica por distancia a la pelota.

- Mas cercano: atacante
- Segundo: soporte
- Tercero: defensor

El defensor protege su zona de arco y el soporte se posiciona para sostener la jugada.

## Pro Tactical (`StrategyProTactical`)

Estrategia de demostracion competitiva inspirada en patrones de equipos reales:

- Portero fijo para estabilidad defensiva.
- Atacante y soporte asignados dinamicamente.
- Prediccion de pelota y approach por detras para definir al arco.

Es una opcion fuerte para partidos de demostracion.

## Press Counter (`StrategyPressCounter`)

Estrategia de demostracion competitiva orientada al ritmo:

- Presion alta en campo rival.
- Bloqueo de linea de pase cuando hay amenaza.
- Contraataque rapido al recuperar control territorial.

Funciona bien como oponente de `StrategyProTactical`.

## Conceptos Matemáticos

- Normalizacion de angulos en rango $[-\pi, \pi]$.
- Control proporcional para direccionar el robot.
- Saturacion para evitar comandos fuera de rango.
