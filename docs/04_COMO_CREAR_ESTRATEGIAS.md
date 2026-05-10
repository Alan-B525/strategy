# 04 - Como Crear Estrategias

## Plantilla Basica

1. Crear un archivo nuevo, por ejemplo `strategy_mi_estrategia.py`.
2. Heredar de `StrategyBase`.
3. Implementar `calculate_commands(env)`.
4. Retornar una lista de `RobotCommand`.
5. Registrar la estrategia en `runner.py`.

## Checklist de Calidad

- Manejar ausencia de robots (retornar lista vacia o ignorar IDs faltantes).
- Limitar velocidades maximas.
- Evitar oscilaciones fuertes (ajustar `kp` y `base_speed`).
- Documentar objetivo y parametros al inicio de la clase.

## Recomendaciones Didacticas

- Empezar con reglas simples por robot.
- Medir comportamiento antes de optimizar.
- Cambiar un parametro por vez.

## Registro en Runner

Agregar import y rama `elif` para exponer la estrategia por CLI.
