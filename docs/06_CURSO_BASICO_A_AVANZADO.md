# 06 - Curso Basico a Avanzado (Universidad)

Este modulo organiza el repositorio como ruta formativa completa para estudiantes.

## Objetivo General

Pasar de control diferencial basico a estrategias competitivas reutilizables en 5 niveles.

## Nivel 0 - Fundamentos y Setup

Objetivo:
- Entender el ciclo vision -> decision -> comando.

Practica:
1. Levantar entorno y ejecutar `follow`.
2. Confirmar paquetes de vision y comandos con smoke tests.

Criterio de logro:
- El alumno explica el flujo de `runner.py` y ejecuta una estrategia sin errores.

## Nivel 1 - Control Basico

Objetivo:
- Dominar angulo al objetivo, control proporcional y saturacion de ruedas.

Practica:
1. Ajustar `KP` y `BASE_SPEED` en `strategy_follow_ball.py`.
2. Comparar estabilidad para 3 configuraciones.

Criterio de logro:
- Menos oscilacion visual y convergencia estable a la pelota.

## Nivel 2 - Roles Fijos

Objetivo:
- Disenar responsabilidades por robot.

Practica:
1. Modificar posiciones de apoyo y portero en `strategy_roles.py`.
2. Jugar scrimmage `roles` vs `follow`.

Criterio de logro:
- Se distingue claramente comportamiento de portero, atacante y apoyo.

## Nivel 3 - Roles Dinamicos

Objetivo:
- Asignar funciones segun contexto del frame.

Practica:
1. Inspeccionar `strategy_attack_defense.py`.
2. Cambiar criterio de asignacion (distancia + amenaza territorial).

Criterio de logro:
- Transiciones de rol fluidas sin conflictos repetidos entre robots.

## Nivel 4 - Arquitectura por Capas

Objetivo:
- Separar estrategia en capas para escalar complejidad.

Componentes:
- Skills: `skills_basic.py`
- Tacticas: `tactics_layered.py`
- Estrategia: `strategy_layered_competitive.py`

Practica:
1. Ejecutar `layered` vs `press`.
2. Agregar una tactica nueva de soporte sin tocar skills base.

Criterio de logro:
- El alumno implementa una tactica nueva reutilizando primitives existentes.

## Nivel 5 - Competencia Balanceada

Objetivo:
- Construir una estrategia robusta de torneo de entrada.

Linea recomendada:
1. Positional build-up.
2. High press + counter.
3. Low block + transition.

KPIs sugeridos:
- Diferencia de gol promedio en 10 partidas.
- Tiempo medio de transicion ataque/defensa.
- Recuperaciones en campo rival por minuto.

Criterio de logro:
- Estrategia con mejora medible frente a baseline (`follow` y `roles`).

## Evaluacion Docente

Rubrica simple por laboratorio (0-2 por item):
1. Comprension del modelo de control.
2. Calidad de decisiones tacticas.
3. Orden del codigo (modularidad y claridad).
4. Validacion experimental (pruebas y comparacion).

Puntaje objetivo final del curso: 6/8 o superior.

## Ruta Recomendada de 12 Semanas

1. Semanas 1-2: Niveles 0 y 1.
2. Semanas 3-4: Nivel 2.
3. Semanas 5-7: Nivel 3.
4. Semanas 8-10: Nivel 4.
5. Semanas 11-12: Nivel 5 + mini-liga interna.