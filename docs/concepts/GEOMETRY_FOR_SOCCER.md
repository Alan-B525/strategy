# Conceptos: Geometría para Fútbol Robótico

> **Lo que aprenderás:** Cómo usar la geometría para que el robot se posicione inteligentemente y patee al arco rival.
> **Prerrequisitos:** Conceptos de vectores (magnitud, dirección, normalización).
> **Tiempo estimado:** 20 minutos | **Nivel:** Intermedio

## 1. El Problema del "Perseguidor de Pelotas"

Si tu robot simplemente va hacia la pelota, lo más probable es que la empuje hacia las paredes o su propio arco. Un buen atacante necesita **posicionarse detrás de la pelota**.

## 2. Punto de Approach (Aproximación)

El **Punto de Approach** es un objetivo virtual situado unos centímetros detrás de la pelota, alineado con el arco rival.

```mermaid
graph TD
    G[Arco Rival] --- B[Pelota]
    B --- P[Punto de Approach]
    R[Robot] -.-> P
```

### Cálculo del Vector
Para calcular este punto:
1. Calculamos el vector desde el arco hacia la pelota.
2. Normalizamos ese vector (longitud = 1).
3. Lo multiplicamos por un *offset* (ej: 10cm).
4. Se lo sumamos a la posición de la pelota.

Mira la implementación en `skills/basic_movement.py`:
```python
def point_behind_ball_towards_goal(ball_point, goal_point, offset=0.08):
    vx = goal_point.x - ball_point.x
    vy = goal_point.y - ball_point.y
    norm = math.hypot(vx, vy)
    ux, uy = vx / norm, vy / norm
    return Point(ball_point.x - ux * offset, ball_point.y - uy * offset)
```

## 3. Predicción de la Pelota

La visión tiene latencia. Cuando el comando llega al robot, la pelota ya se movió. Además, si interceptamos la pelota donde *está*, siempre llegaremos tarde. Debemos interceptar donde *estará*.

Usamos **Cinemática Lineal**:
$$P_{futura} = P_{actual} + V \cdot \Delta t$$

> **Tip:** En VSSS, un $\Delta t$ de 0.1 a 0.2 segundos suele ser suficiente para una buena intercepción.

## 4. El Ángulo del Portero

El portero no debe mirar solo a la pelota. Debe cubrir el **bisector del ángulo de tiro**. Es decir, la línea que divide en dos el ángulo formado por los dos postes y la pelota.

## 5. Reto Práctico: El Simulador de Predicción

Hemos preparado una herramienta para que visualices la predicción.
1. Abre `docs/tools/ball_prediction_sim.html`.
2. Mueve la pelota y observa cómo el punto azul (predicción) se adelanta según la velocidad.
3. **Desafío:** Intenta predecir dónde rebotará la pelota en la pared lateral. ¿Cómo modificarías la fórmula para incluir rebotes?

## Resumen
- El fútbol robótico es un problema de **Geometría Computacional**.
- Ir al **Punto de Approach** garantiza que pateemos hacia el arco rival.
- La **Predicción** compensa la latencia y facilita la intercepción.

---

**Siguiente Paso:** [Laboratorio 1: Tu Primera Táctica](../08_LABS_HANDS_ON.md)
