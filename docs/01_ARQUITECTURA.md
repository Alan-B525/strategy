# 01 - Arquitectura

## Componentes

- `runner.py`: recibe vision y envia comandos.
- `strategy_base.py`: utilidades compartidas para estrategias.
- `strategy_follow_ball.py`: estrategia simple funcional.
- `strategy_roles.py`: estrategia de roles fijos.
- `strategy_attack_defense.py`: estrategia dinamica (ataque-defensa).

## Ciclo de Control

1. Recibir paquete de vision por UDP (`127.0.0.1:10002`).
2. Parsear `Environment` (protobuf).
3. Ejecutar `calculate_commands(env)` de la estrategia activa.
4. Empaquetar comandos y enviar por UDP (`127.0.0.1:20011`).
5. Esperar ~16 ms (aprox. 60 FPS).

## Modelo de Comando

Cada robot recibe:

- `id`
- `yellowteam`
- `wheel_left`
- `wheel_right`

El control diferencial usa:

- `wheel_left = base_speed - angle_error * kp`
- `wheel_right = base_speed + angle_error * kp`

## Principio de Diseno

La logica de red esta separada de la logica de juego:

- `runner.py` maneja sockets y parsing.
- Las estrategias solo deciden velocidades por robot.
